"""Resilient Groq chat client and JSON response parser.

Avoids provider-side JSON-mode validation failures by validating JSON locally.
"""
import json
import re
import time

import requests


def groq_chat_completion(*, api_key: str, model: str, messages: list, temperature: float,
                         timeout: int = 90, max_attempts: int = 4) -> dict:
    import os
    use_ollama = os.getenv("LLM_PROVIDER", "groq").lower() == "ollama"
    if use_ollama:
        url = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/") + "/api/chat"
        headers = {"Content-Type": "application/json"}
        payload = {
            "model": model, "messages": messages, "stream": False, "format": "json",
            "options": {"temperature": temperature,
                        "num_predict": int(os.getenv("OLLAMA_NUM_PREDICT", "8192"))},
        }
    else:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        payload = {
            "model": model, "temperature": temperature, "messages": messages,
            "max_completion_tokens": int(os.getenv("GROQ_MAX_COMPLETION_TOKENS", "16384")),
            "reasoning_effort": os.getenv("GROQ_REASONING_EFFORT", "low"),
        }

    last_error = None
    for attempt in range(1, max_attempts + 1):
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=900 if use_ollama else timeout)
        except requests.RequestException as exc:
            last_error = exc
            if attempt < max_attempts:
                time.sleep(min(2 ** attempt, 8))
                continue
            raise RuntimeError(f"Groq request failed after {max_attempts} attempts: {exc}") from exc

        if response.status_code == 429 or response.status_code >= 500:
            try:
                body = response.json()
                message = body.get("error", {}).get("message", response.text)
            except (ValueError, AttributeError):
                message = response.text
            last_error = f"HTTP {response.status_code}: {message}"
            if attempt < max_attempts:
                retry_after = response.headers.get("retry-after")
                match = re.search(r"try again in ([0-9.]+)s", str(message), re.I)
                wait_seconds = float(retry_after) if retry_after else (
                    float(match.group(1)) if match else min(2 ** attempt * 2, 20)
                )
                time.sleep(min(max(wait_seconds + 1, 1), 60))
                continue
            raise RuntimeError(f"Groq API failed after {max_attempts} attempts: {last_error}")

        if not response.ok:
            try:
                body = response.json()
                error = body.get("error", {})
                detail = error.get("message", response.text)
                code = error.get("code")
            except (ValueError, AttributeError):
                detail, code = response.text, None
            raise RuntimeError(
                f"Groq API returned HTTP {response.status_code}"
                f"{f' ({code})' if code else ''}: {detail}"
            )
        body = response.json()
        if use_ollama:
            message = body.get("message", {})
            return {"choices": [{"message": {"content": message.get("content", "")},
                                 "finish_reason": "stop" if body.get("done") else "length"}]}
        return body

    raise RuntimeError(f"Groq request failed: {last_error}")


def parse_json_response(result: dict, stage: str) -> dict:
    """Parse the top-level JSON value; never mistake a nested object for the response."""
    try:
        choice = result["choices"][0]
        message = choice["message"]
        content = message.get("content") or ""
        finish_reason = choice.get("finish_reason")
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError(f"Groq {stage} response is missing choices/message content") from exc

    content = content.strip().lstrip("\ufeff")
    # Accept a single fenced JSON response, but do not search inside arrays or
    # nested objects: the story contract requires one top-level JSON object.
    if content.startswith("```"):
        lines = content.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        content = "\n".join(lines).strip()

    starts = [position for position in (content.find("{"), content.find("[")) if position >= 0]
    if not starts:
        preview = content[:240].replace("\n", " ")
        raise RuntimeError(
            f"Groq {stage} did not return JSON "
            f"(finish_reason={finish_reason!r}, content_preview={preview!r})"
        )

    start = min(starts)
    try:
        parsed, _ = json.JSONDecoder().raw_decode(content[start:])
    except json.JSONDecodeError as exc:
        preview = content[:240].replace("\n", " ")
        raise RuntimeError(
            f"Groq {stage} returned malformed or incomplete top-level JSON "
            f"(finish_reason={finish_reason!r}, content_preview={preview!r})"
        ) from exc

    if not isinstance(parsed, dict):
        value_type = type(parsed).__name__
        raise RuntimeError(
            f"Groq {stage} top-level JSON must be an object, got {value_type} "
            f"(finish_reason={finish_reason!r})"
        )
    return parsed


def groq_json_completion(*, api_key: str, model: str, messages: list,
                         temperature: float, stage: str, max_json_attempts: int = 2) -> dict:
    """Call Groq and retry once if the model returns malformed/incomplete JSON."""
    current_messages = list(messages)
    last_error = None
    for attempt in range(1, max_json_attempts + 1):
        result = groq_chat_completion(
            api_key=api_key, model=model, messages=current_messages,
            temperature=temperature,
        )
        try:
            return parse_json_response(result, stage)
        except RuntimeError as exc:
            last_error = exc
            if attempt == max_json_attempts:
                break
            content = ""
            try:
                content = result["choices"][0]["message"].get("content") or ""
            except (KeyError, IndexError, TypeError):
                pass
            current_messages = list(messages) + [{
                "role": "user",
                "content": (
                    f"Your previous {stage} response was empty, incomplete, or invalid JSON. "
                    "Return exactly one complete JSON object only. Do not include Markdown, "
                    "commentary, or any text before or after the JSON. Preserve every required "
                    "top-level key and all requested array items. Correct the previous response "
                    "rather than changing the task.\\nPrevious response (may be truncated):\\n"
                    + content[:12000]
                ),
            }]
    raise RuntimeError(
        f"Groq {stage} failed to produce valid JSON after {max_json_attempts} attempts: {last_error}"
    ) from last_error
