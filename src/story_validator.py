"""Structural and basic quality checks for generated mythology stories."""


def validate_story(data: dict, scene_count: int) -> bool:
    scenes = data.get("scenes", [])
    if len(scenes) != scene_count:
        raise ValueError(f"Expected exactly {scene_count} scenes")
    if len(data.get("hook_options", [])) < 3 or not data.get("selected_hook"):
        raise ValueError("Story must include 3 hook options and a selected hook")
    if not data.get("character_bible"):
        raise ValueError("Character bible is required for visual consistency")

    for index, scene in enumerate(scenes, 1):
        for key in ("narration", "visual", "motion", "characters"):
            if key not in scene:
                raise ValueError(f"Scene {index} missing {key}")
        for line in scene.get("dialogue", []):
            for key in ("speaker", "listener", "relationship", "text"):
                if not line.get(key):
                    raise ValueError(f"Scene {index} dialogue missing {key}")
            if "is_scriptural_quote" not in line:
                raise ValueError(f"Scene {index} dialogue must declare is_scriptural_quote")
    return True


def build_narration(data: dict) -> str:
    """Build voiceover text without repeating the selected hook in scene narration."""
    hook = (data.get("selected_hook") or "").strip()
    parts = []
    if hook:
        parts.append(hook)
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
    return "\\n\\n".join(parts) + ("\\n" if parts else "")
