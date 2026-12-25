"""Persistent story history and conservative near-duplicate detection."""
from datetime import datetime, timezone
import base64
import hashlib
import json
import re
import zlib
from pathlib import Path


def _tokens(story: dict) -> set[str]:
    pieces = [
        story.get("title", ""),
        story.get("selected_hook", ""),
        story.get("closing_line", ""),
        *[scene.get("narration", "") for scene in story.get("scenes", []) if isinstance(scene, dict)],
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
            return {"similarity": 1.0, "title": item.get("title", "previous story"),
                    "category": item.get("category"), "topic": item.get("topic")}
        previous = item.get("story")
        if not isinstance(previous, dict):
            legacy_text = item.get("legacy_narration")
            if not legacy_text and item.get("legacy_narration_zlib_b64"):
                try:
                    legacy_text = zlib.decompress(
                        base64.b64decode(item["legacy_narration_zlib_b64"], validate=True)
                    ).decode("utf-8")
                except (ValueError, zlib.error, UnicodeDecodeError) as exc:
                    raise RuntimeError("Legacy story history narration is corrupted; refusing to skip duplicate checks.") from exc
            if legacy_text:
                previous = {
                    "title": item.get("title", ""),
                    "scenes": [{"narration": legacy_text}],
                }
        if isinstance(previous, dict):
            score = similarity(story, previous)
            if score >= threshold:
                return {"similarity": round(score, 3), "title": item.get("title", "previous story"),
                        "category": item.get("category"), "topic": item.get("topic")}
    return None


def append_story(path: str | Path, history: list[dict], story: dict, category: str, topic: str) -> list[dict]:
    updated = list(history)
    accuracy = story.get("scriptural_accuracy") if isinstance(story.get("scriptural_accuracy"), dict) else {}
    scenes = story.get("scenes", [])
    plot_summary = " ".join(
        str(scene.get("narration", "")).strip()
        for scene in scenes if isinstance(scene, dict)
    )[:1200]
    updated.append({
        "fingerprint": story_fingerprint(story),
        "title": story.get("title", ""),
        "category": category,
        "topic": topic,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "plot_summary": plot_summary,
        "characters": [
            str(character.get("name", "")).strip()
            for character in story.get("character_bible", [])
            if isinstance(character, dict) and character.get("name")
        ],
        "source_tradition": accuracy.get("tradition"),
        "source_references": accuracy.get("references", []),
        "scriptural_status": accuracy.get("status"),
        "story": story,
    })
    # Keep the full append-only history. It is persisted in the repository by
    # the GitHub Actions workflows; no arbitrary last-100 truncation.
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(updated, ensure_ascii=False, indent=2), encoding="utf-8")
    return updated
