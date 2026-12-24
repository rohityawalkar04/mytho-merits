"""Structural and deterministic quality checks for generated mythology stories."""
import re


def validate_story(data: dict, scene_count: int) -> bool:
    if not isinstance(data, dict):
        raise ValueError("Story must be a JSON object")
    scenes = data.get("scenes", [])
    if not isinstance(scenes, list) or len(scenes) != scene_count:
        raise ValueError(f"Expected exactly {scene_count} scenes")
    if len(data.get("hook_options", [])) < 3 or not data.get("selected_hook"):
        raise ValueError("Story must include 3 hook options and a selected hook")
    if not data.get("character_bible"):
        raise ValueError("Character bible is required for visual consistency")
    names = {str(c.get("name", "")).strip() for c in data["character_bible"] if isinstance(c, dict)}
    names.discard("")
    if not names:
        raise ValueError("Character bible must contain named characters")

    all_visual_text = []
    for index, scene in enumerate(scenes, 1):
        for key in ("narration", "visual", "motion", "characters"):
            if key not in scene or scene[key] in (None, "", []):
                raise ValueError(f"Scene {index} missing {key}")
        if not isinstance(scene["dialogue"], list):
            raise ValueError(f"Scene {index} dialogue must be a list")
        all_visual_text.extend([str(scene.get("visual", "")), str(scene.get("motion", ""))])
        for line in scene.get("dialogue", []):
            for key in ("speaker", "listener", "relationship", "text"):
                if not line.get(key):
                    raise ValueError(f"Scene {index} dialogue missing {key}")
            if "is_scriptural_quote" not in line:
                raise ValueError(f"Scene {index} dialogue must declare is_scriptural_quote")
            if line["is_scriptural_quote"] is True:
                raise ValueError("Unverified dialogue must not be labelled as a scriptural quote")

    bible_text = " ".join(
        str(c.get("visual_lock", "")) for c in data["character_bible"] if isinstance(c, dict)
    )
    hanuman_present = any("हनुमान" in name for name in names)
    if hanuman_present and re.search(r"पंख|wing(s)?", bible_text + " " + " ".join(all_visual_text), re.I):
        raise ValueError("Hanuman is described with wings; remove this unsupported generic visual trait")

    narration = " ".join(str(s.get("narration", "")) for s in scenes)
    if re.search(r"राम का द्वार धड़क", narration):
        raise ValueError("Detected nonsensical Hindi phrase: 'राम का द्वार धड़क'")
    return True


def build_narration(data: dict) -> str:
    """Build voiceover text without repeating hook or adjacent duplicate lines."""
    hook = (data.get("selected_hook") or "").strip()
    parts = [hook] if hook else []
    for scene in data.get("scenes", []):
        narration = (scene.get("narration") or "").strip()
        if not narration:
            continue
        if hook and narration == hook:
            continue
        if hook and narration.startswith(hook):
            narration = narration[len(hook):].lstrip(" ।.!?—-")
        if narration and (not parts or narration != parts[-1]):
            parts.append(narration)
    closing = (data.get("closing_line") or "").strip()
    if closing and (not parts or closing != parts[-1]):
        parts.append(closing)
    return "\n\n".join(parts) + ("\n" if parts else "")
