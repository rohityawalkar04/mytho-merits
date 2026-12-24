"""Second-pass Hindi and cultural-quality review using the already configured Groq model.

This is a language/editorial review, not an authoritative scripture fact-check.
"""
import json
import os
from src.groq_client import groq_json_completion

from src.relationship_engine import relationship_guidance


REVIEW_SYSTEM = """You are a strict editor of Hindi scripts for respectful Hindu mythology Shorts.
You must return only a corrected JSON object with the same story schema and keys.
Do not add events, dialogue, motivations, scripture quotations, relationships or visual traits.
Do not guess missing facts. If a detail is uncertain or varies by tradition, remove it or phrase it cautiously and make the source_note explicit.
Preserve the central episode and scene count. Prefer deleting unsupported embellishments over inventing explanations.
Write fluent, natural spoken Hindi in Devanagari. Correct grammar, word choice, gender/number agreement, idiom and unnatural machine-translated phrases.
Keep devotional narration respectful but natural. Make dialogue sound appropriate to the speaker-listener relationship.
Remove repeated hooks, duplicate moral statements and redundant dialogue. Do not add filler.
Keep each scene's visual character descriptions consistent with the character_bible. Hanuman is not depicted with wings unless the explicitly selected source tradition requires it; do not add wings as a generic visual trait.
Keep motion instructions physically meaningful and filmable (camera movement, subject movement, environment movement); remove nonsensical labels.
Do not turn newly written dialogue into a scripture quotation. Preserve is_scriptural_quote=false unless an exact source quotation is provided and verified.
"""


def preserve_scene_count(original: dict, reviewed: dict, scene_count: int) -> dict:
    """Keep the source draft's scene structure if the editor changes its count.

    This is an explicit safe fallback: it prevents missing/extra scenes from
    reaching rendering. The warning is persisted in story.json for human review.
    """
    if not isinstance(reviewed, dict):
        raise RuntimeError("Groq reviewer did not return a JSON object")
    scenes = reviewed.get("scenes")
    if not isinstance(scenes, list) or len(scenes) != scene_count:
        original_scenes = original.get("scenes")
        if not isinstance(original_scenes, list) or len(original_scenes) != scene_count:
            actual = len(original_scenes) if isinstance(original_scenes, list) else "missing"
            raise ValueError(
                f"Draft has {actual} scenes; expected {scene_count}. "
                "Cannot safely recover reviewer scene-count mismatch."
            )
        reviewed["scenes"] = original_scenes
        warnings = reviewed.setdefault("review_warnings", [])
        if not isinstance(warnings, list):
            warnings = [str(warnings)]
            reviewed["review_warnings"] = warnings
        warnings.append(
            "Reviewer changed scene count; original scene list restored. "
            "Scene-level editorial corrections from the review may not be applied. "
            "Human review required."
        )
    # The editor must not be allowed to drop required top-level story fields.
    # Restore invalid/missing fields from the original draft and record exactly
    # what was restored so the artifact remains inspectable.
    required_fields = {
        "title": lambda value: isinstance(value, str) and bool(value.strip()),
        "source_note": lambda value: isinstance(value, str) and bool(value.strip()),
        "character_bible": lambda value: isinstance(value, list) and bool(value),
        "hook_options": lambda value: isinstance(value, list) and len(value) >= 3,
        "selected_hook": lambda value: isinstance(value, str) and bool(value.strip()),
        "closing_line": lambda value: isinstance(value, str) and bool(value.strip()),
    }
    warnings = reviewed.setdefault("review_warnings", [])
    if not isinstance(warnings, list):
        warnings = [str(warnings)]
        reviewed["review_warnings"] = warnings
    for field, is_valid in required_fields.items():
        if not is_valid(reviewed.get(field)):
            if field in original and is_valid(original.get(field)):
                reviewed[field] = original[field]
                warnings.append(
                    f"Reviewer omitted or invalidated '{field}'; original draft value restored."
                )
            elif field == "source_note":
                # Never invent a scripture/source attribution. Preserve the draft
                # but make the missing provenance explicit and require human review.
                reviewed[field] = (
                    "स्रोत-परंपरा प्रारंभिक मसौदे में निर्दिष्ट नहीं है; "
                    "प्रकाशन से पहले कथा के विवरण की चुने गए मूल ग्रंथ/परंपरा से पुष्टि आवश्यक है।"
                )
                warnings.append(
                    "Initial Groq draft omitted 'source_note'; an explicit unverified-source "
                    "placeholder was inserted. Human source verification is mandatory."
                )
            else:
                raise ValueError(
                    f"Story draft is missing required top-level field '{field}'; "
                    "cannot safely restore reviewer output."
                )

    # Restore any validator-critical scene fields the reviewer accidentally drops.
    scene_field_validators = {
        "narration": lambda value: isinstance(value, str) and bool(value.strip()),
        "visual": lambda value: isinstance(value, str) and bool(value.strip()),
        "motion": lambda value: isinstance(value, str) and bool(value.strip()),
        "characters": lambda value: isinstance(value, list) and bool(value),
        "dialogue": lambda value: isinstance(value, list),
    }
    original_scenes = original.get("scenes", [])
    for index, scene in enumerate(reviewed.get("scenes", [])):
        if not isinstance(scene, dict):
            if index < len(original_scenes) and isinstance(original_scenes[index], dict):
                reviewed["scenes"][index] = original_scenes[index]
                warnings.append(
                    f"Reviewer returned an invalid scene at position {index + 1}; "
                    "original scene restored."
                )
            continue
        source_scene = original_scenes[index] if index < len(original_scenes) else {}
        if not isinstance(source_scene, dict):
            source_scene = {}
        for field, is_valid in scene_field_validators.items():
            if not is_valid(scene.get(field)) and is_valid(source_scene.get(field)):
                scene[field] = source_scene[field]
                warnings.append(
                    f"Reviewer omitted or invalidated scene {index + 1} '{field}'; "
                    "original value restored."
                )

    if not warnings:
        reviewed.pop("review_warnings", None)
    return reviewed


def review_story(story: dict, scene_count: int) -> dict:
    key = os.getenv("GROQ_API_KEY", "ollama-local")
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:7b") if os.getenv("LLM_PROVIDER", "groq").lower() == "ollama" else os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    prompt = f"""Review and correct this complete Hindi mythology Short.
{relationship_guidance()}

Mandatory review checklist:
1. Hindi: every narration/dialogue line must be idiomatic, grammatically correct and understandable when spoken aloud.
2. Episode integrity: remove invented subplots, attackers, obstacles, motives or causal details not established by the supplied source_note. Do not claim a detail is scriptural unless verified.
3. Relationships: correct speaker/listener relationship labels and forms of address. In particular, do not call Hanuman and Lakshman brothers unless the chosen source explicitly establishes it; Rama addressing Hanuman may use 'हे हनुमान' naturally; Rama and Lakshman are brothers.
4. Visual continuity: names and appearances must remain stable. Do not give Hanuman wings as a generic feature.
5. Scene logic: each scene must advance the episode; fix nonsensical phrases and implausible actions.
6. Production language: replace vague/non-filmable motion jargon with a concrete camera or subject movement.
7. Repetition: selected hook appears only once in the final voiceover; closing line must add something and not repeat the same moral.
8. Return exactly {scene_count} scenes, numbered 1 through {scene_count}, and preserve all required schema fields. If the draft has too few or too many scenes, repair the structure without inventing new plot events; split or consolidate existing beats where possible.

Return the corrected story JSON only. If a historical/scriptural detail cannot be confidently verified from the story context, remove the detail or state uncertainty in source_note; do not fabricate certainty.

STORY JSON:
{json.dumps(story, ensure_ascii=False)}
"""
    reviewed = groq_json_completion(
        api_key=key, model=model, temperature=0.2,
        messages=[
            {"role": "system", "content": REVIEW_SYSTEM},
            {"role": "user", "content": prompt},
        ],
        stage="story review",
    )
    return preserve_scene_count(story, reviewed, scene_count)
