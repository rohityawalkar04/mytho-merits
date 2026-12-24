"""Persistent story history and conservative near-duplicate detection."""
import hashlib
import json
import re
from pathlib import Path


def _tokens(story: dict) -> set[str]:
    pieces = [
        story.get("title", ""),
        story.get("selected_hook", ""),
        story.get("closing_line", ""),
        *[scene.get("narration", "") for scene in story.get("scenes", [])],
    ]
    text = " ".join(str(x) for x in pieces).casefold()
    return set(re.findall(r"[\u0900-\u097f]+|[a-z0-9]+", text))


def story_fingerprint(story: dict) -> str:
    canonical = " ".join(sorted(_tokens(story)))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def similarity(left: dict, right: dict) -> float:
    a, b = _tokens(left), _tokens(right)
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def load_history(path: str | Path) -> list[dict]:
    file_path = Path(path)
    if not file_path.exists():
        return []
    try:
        payload = json.loads(file_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Could not read story history safely: {exc}") from exc
    if not isinstance(payload, list):
        raise RuntimeError("Story history must be a JSON array; refusing to overwrite it.")
    return [item for item in payload if isinstance(item, dict)]


def find_duplicate(story: dict, history: list[dict], threshold: float = 0.72) -> dict | None:
    fingerprint = story_fingerprint(story)
    for item in history:
        if item.get("fingerprint") == fingerprint:
            return {"similarity": 1.0, "title": item.get("title", "previous story")}
        previous = item.get("story")
        if isinstance(previous, dict):
            score = similarity(story, previous)
            if score >= threshold:
                return {"similarity": round(score, 3), "title": item.get("title", "previous story")}
    return None


def append_story(path: str | Path, history: list[dict], story: dict, category: str, topic: str) -> list[dict]:
    updated = list(history)
    updated.append({
        "fingerprint": story_fingerprint(story),
        "title": story.get("title", ""),
        "category": category,
        "topic": topic,
        "story": story,
    })
    # Retain a bounded history while preserving enough context to detect repeats.
    updated = updated[-100:]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(updated, ensure_ascii=False, indent=2), encoding="utf-8")
    return updated
