"""Small Groq HTTP helper with bounded 429 backoff."""
import re
import time

import requests


def groq_chat_completion(*, api_key: str, model: str, messages: list, temperature: float,
                         timeout: int = 90, max_attempts: int = 4) -> dict:
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": model,
        "temperature": temperature,
        "response_format": {"type": "json_object"},
        "messages": messages,
    }

    for attempt in range(1, max_attempts + 1):
        response = requests.post(url, headers=headers, json=payload, timeout=timeout)
        if response.status_code == 429 and attempt < max_attempts:
            message = ""
            try:
                message = response.json().get("error", {}).get("message", "")
            except ValueError:
                message = response.text
            retry_after = response.headers.get("retry-after")
            match = re.search(r"try again in ([0-9.]+)s", message, re.I)
            wait_seconds = float(retry_after) if retry_after else (float(match.group(1)) if match else 15 * attempt)
            time.sleep(min(max(wait_seconds + 1, 1), 60))
            continue
        if not response.ok:
            try:
                detail = response.json().get("error", {}).get("message", response.text)
            except ValueError:
                detail = response.text
            raise RuntimeError(f"Groq API returned HTTP {response.status_code}: {detail}")
        return response.json()

    raise RuntimeError("Groq API rate limit persisted after bounded retries")
