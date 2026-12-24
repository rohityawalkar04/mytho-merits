import json
import os
from src.groq_client import groq_json_completion

from src.relationship_engine import relationship_guidance
from src.story_validator import validate_story
from src.hindi_story_reviewer import review_story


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
        raise ValueError("Groq story draft must be a JSON object")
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
            "Initial Groq draft omitted 'title'; the supplied topic was used as a "
            "descriptive title. Human review required."
        )
    return data


def generate_story(topic: str, scene_count: int = 10) -> dict:
    key = os.environ["GROQ_API_KEY"]
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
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
    prompt = f"""Topic: {topic}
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

    # Groq can occasionally ignore the requested scene count. Retry the draft
    # once with an explicit repair instruction before invoking the editor.
    scenes = data.get("scenes") if isinstance(data, dict) else None
    if not isinstance(scenes, list) or len(scenes) != scene_count:
        actual = len(scenes) if isinstance(scenes, list) else "missing"
        repair_prompt = f"""The previous response contained {actual} scenes, but exactly
{scene_count} scenes are mandatory. Regenerate the complete story JSON with exactly
{scene_count} scenes numbered 1 through {scene_count}. Do not return a partial story.
If the previous draft had fewer scenes, divide the existing episode into distinct
chronological beats; do not invent new events, characters, dialogue, obstacles or facts.
Every scene must have all fields from the original schema. Keep the same topic and
cultural accuracy constraints. Return JSON only.

Previous draft:
{json.dumps(data, ensure_ascii=False)}"""
        data = groq_json_completion(
            api_key=key, model=model, temperature=0.35,
            messages=[
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": repair_prompt},
            ],
            stage="scene-count repair",
        )
        scenes = data.get("scenes") if isinstance(data, dict) else None
        if not isinstance(scenes, list) or len(scenes) != scene_count:
            actual = len(scenes) if isinstance(scenes, list) else "missing"
            raise ValueError(
                f"Groq generated {actual} scenes after one repair attempt; "
                f"expected exactly {scene_count}. Story review was not run."
            )

    # Repair the one metadata field that can be safely derived from the user's topic.
    # Do this before review so the editor can preserve it if it omits the field.
    data = ensure_story_title(data, topic)

    # Only a correctly sized draft is sent to the editorial reviewer.
    reviewed = review_story(data, scene_count)
    validate_story(reviewed, scene_count)
    return reviewed
