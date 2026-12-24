"""Resilient Groq chat client and JSON response parser.

Avoids provider-side JSON-mode validation failures by validating JSON locally.
"""
import json
import re
import time

import requests


def groq_chat_completion(*, api_key: str, model: str, messages: list, temperature: float,
                         timeout: int = 90, max_attempts: int = 4) -> dict:
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    # Do not use response_format=json_object here. Groq can reject otherwise
    # valid prompts server-side with json_validate_failed before returning text.
    # Both caller prompts explicitly request JSON; parse and validate it locally.
    payload = {
        "model": model,
        "temperature": temperature,
        "messages": messages,
    }

    last_error = None
    for attempt in range(1, max_attempts + 1):
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=timeout)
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
        return response.json()

    raise RuntimeError(f"Groq request failed: {last_error}")


def parse_json_response(result: dict, stage: str) -> dict:
    """Extract the first complete JSON object from a model response."""
    try:
        choice = result["choices"][0]
        message = choice["message"]
        content = message.get("content") or ""
        finish_reason = choice.get("finish_reason")
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError(f"Groq {stage} response is missing choices/message content") from exc

    decoder = json.JSONDecoder()
    for index, char in enumerate(content):
        if char != "{":
            continue
        try:
            parsed, _ = decoder.raw_decode(content[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            return parsed

    preview = content[:240].replace("\n", " ")
    raise RuntimeError(
        f"Groq {stage} did not return a complete JSON object "
        f"(finish_reason={finish_reason!r}, content_preview={preview!r})"
    )
