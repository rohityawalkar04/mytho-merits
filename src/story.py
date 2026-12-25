import json
import os
from src.groq_client import groq_json_completion

from src.relationship_engine import relationship_guidance
from src.story_validator import validate_story
from src.hindi_story_reviewer import review_story
from src.scriptural_validator import get_source_dossier, review_scriptural_accuracy


SYSTEM = """You are a culturally careful Hindi storyteller adapting Hindu epic and puranic traditions.
Do not invent quotations, events, relationships, motivations or scriptural claims. If traditions differ, identify the version or use cautious wording.
Return ONLY valid JSON matching the requested schema. Write natural, fluent spoken Hindi in Devanagari.
Treat revered figures with dignity, but do not mechanically append 'जी' to every mention.
Distinguish narration from direct dialogue: narration may use devotional titles; dialogue must sound natural for the speaker, listener, relationship, emotional situation and era.
Never make every character speak in the same register. Do not use modern casual slang unless the story context genuinely calls for it.
Do not present newly written dialogue as a verbatim scripture quotation.
Create a compelling but truthful hook; no fake shock, misleading claims or disrespectful sensationalism.
Keep one consistent visual identity per named character. Describe each character's appearance and distinguishing features.
"""


def ensure_story_title(data: dict, topic: str) -> dict:
    """Provide a truthful topic-based title if the model omitted one."""
    if not isinstance(data, dict):
        raise ValueError("Model story draft must be a JSON object")
    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        if not isinstance(topic, str) or not topic.strip():
            raise ValueError("Cannot derive a safe title: topic is empty")
        data["title"] = topic.strip()
        warnings = data.setdefault("review_warnings", [])
        if not isinstance(warnings, list):
            warnings = [str(warnings)]
            data["review_warnings"] = warnings
        warnings.append(
            "Initial model draft omitted 'title'; the supplied topic was used as a "
            "descriptive title. Human review required."
        )
    return data


def generate_story(topic: str, scene_count: int = 10, previous_stories: list[dict] | None = None) -> dict:
    # Fail before spending model tokens if no curated source dossier exists.
    dossier = get_source_dossier(topic)
    key = os.getenv("GROQ_API_KEY", "ollama-local")
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:7b") if os.getenv("LLM_PROVIDER", "groq").lower() == "ollama" else os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    schema = {
        "title": "Hindi title",
        "source_note": "tradition/source or note that versions vary",
        "character_bible": [{"name": "character", "visual_lock": "stable detailed appearance prompt"}],
        "hook_options": [{"text": "Hindi hook", "type": "question|revelation|conflict", "visual": "opening visual idea"}],
        "selected_hook": "one hook",
        "scenes": [{
            "n": 1, "duration": 6, "narration": "Hindi narration",
            "dialogue": [{"speaker": "character", "listener": "character", "relationship": "contextual relationship",
                          "text": "natural Hindi dialogue", "is_scriptural_quote": False}],
            "visual": "scene description", "motion": "specific cinematic movement",
            "sfx": "sound design cue", "characters": ["name"],
            "retention_beat": "curiosity/emotion/reveal"
        }],
        "closing_line": "Hindi closing line"
    }
    previous_context = []
    for previous in (previous_stories or [])[-12:]:
        if isinstance(previous, dict):
            previous_context.append({
                "title": previous.get("title", ""),
                "hook": previous.get("selected_hook", ""),
                "plot": " ".join(s.get("narration", "") for s in previous.get("scenes", []) if isinstance(s, dict))[:900],
            })
    uniqueness_instruction = (
        "Previously generated stories across this history (avoid repeating their plot, hook, scene sequence, or emotional payoff):\n"
        + json.dumps(previous_context, ensure_ascii=False)
        + "\nCreate a genuinely distinct retelling angle while remaining strictly within the supplied source dossier. "
        "Do not add events or facts merely to make it different. If the source cannot support a distinct story, fail rather than fabricate."
        if previous_context else "This is the first recorded story in this category; choose a clear, source-supported narrative angle."
    )
    prompt = f"""Topic: {topic}
SOURCE DOSSIER — THE ONLY PERMITTED FACTUAL BASIS:
{json.dumps(dossier, ensure_ascii=False)}
Use only the source dossier for plot facts, chronology, character relationships, objects and outcomes. Do not add events or dialogue details from memory or other versions. If the dossier is too brief to support a distinct 10-scene story, return a clear generation failure instead of inventing details.
{uniqueness_instruction}
Create exactly {scene_count} scenes for a ~60-second Short.
Return JSON with keys: title, source_note, character_bible, hook_options, selected_hook, scenes, closing_line.
Give 3 distinct hooks. First scene must land the selected hook within 0-3 seconds: immediate visual impact + concise spoken question/revelation + transition.
Each scene narration should be short enough for a 6-second beat. Keep story progression accurate and coherent.
Every scene must specify a non-identical motion instruction. Add a curiosity/emotional/reveal beat roughly every 5-8 seconds.
For scene 1, motion must be especially dynamic. Include character names from character_bible in scenes.
{relationship_guidance()}
Dialogue must be represented separately from narration using the dialogue array. For every dialogue line, identify speaker, listener and their relationship/context. Choose forms of address based on the relationship and emotional context, not a blanket honorific rule.
Example of the distinction: narration can say "प्रभु श्रीराम ने हनुमान जी से कहा"; the dialogue may naturally be "हे हनुमान, लक्ष्मण के प्राण बचाने के लिए संजीवनी बूटी लेकर आओ।" Do not force "जी" into a speaker's direct address when it sounds unnatural. Likewise, do not make intimate family members sound like strangers.
Keep honorifics in narration appropriate and consistent. Use respectful references for revered figures, but allow natural shorter references within dialogue and when context makes the relationship clear.
Avoid repetitive honorifics, awkward Hindi, unnatural word order, repeated hooks, and overly formal or machine-translated phrases.
Do not add dialogue merely to fill scenes. If a dialogue's exact scriptural wording is unknown, mark is_scriptural_quote false.
Schema guidance: {json.dumps(schema, ensure_ascii=False)}"""
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": prompt},
    ]
    data = groq_json_completion(
        api_key=key, model=model, temperature=0.55,
        messages=messages, stage="story generation",
    )

    # Models sometimes return a valid JSON object but omit the scenes array or
    # return the wrong number of scenes. JSON parsing alone cannot detect that.
    # Run bounded semantic repair attempts and validate the actual structure.
    for repair_attempt in range(1, 4):
        scenes = data.get("scenes") if isinstance(data, dict) else None
        if isinstance(scenes, list) and len(scenes) == scene_count:
            break

        actual = len(scenes) if isinstance(scenes, list) else "missing"
        returned_keys = sorted(data.keys()) if isinstance(data, dict) else []
        repair_prompt = f"""The previous response is a valid JSON object but is not a valid story.
It contains {actual} scenes; exactly {scene_count} scenes are required.
Its top-level keys are: {returned_keys}.
Return a complete corrected JSON object with ALL required top-level keys:
title, source_note, character_bible, hook_options, selected_hook, scenes, closing_line.
The scenes value MUST be an array containing exactly {scene_count} scene objects numbered
1 through {scene_count}. Every scene must contain n, duration, narration, dialogue,
visual, motion, sfx, characters, retention_beat.
Do not return an explanation, a partial object, or an object without scenes.
Do not invent new plot events, characters, obstacles, quotations or facts. Split the
existing episode into chronological visual beats when needed. Keep Hindi natural and
the source uncertainty explicit. Return JSON only.

Previous response:
{json.dumps(data, ensure_ascii=False)}"""
        data = groq_json_completion(
            api_key=key, model=model, temperature=0.15,
            messages=[
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": repair_prompt},
            ],
            stage=f"scene-count repair attempt {repair_attempt}",
        )
    scenes = data.get("scenes") if isinstance(data, dict) else None
    if not isinstance(scenes, list) or len(scenes) != scene_count:
        actual = len(scenes) if isinstance(scenes, list) else "missing"
        returned_keys = sorted(data.keys()) if isinstance(data, dict) else []
        raise ValueError(
            f"The model generated {actual} scenes after 3 semantic repair attempts; "
            f"expected exactly {scene_count}. Returned top-level keys: {returned_keys}. "
            "Story review was not run."
        )

    # Repair the one metadata field that can be safely derived from the user's topic.
    # Do this before review so the editor can preserve it if it omits the field.
    data = ensure_story_title(data, topic)

    # Only a correctly sized draft is sent to the editorial reviewer.
    reviewed = review_story(data, scene_count)
    # Final independent source-grounded check runs after editorial rewriting so
    # any factual drift introduced by either model pass is caught before render.
    reviewed = review_scriptural_accuracy(reviewed, topic)
    validate_story(reviewed, scene_count)
    return reviewed
