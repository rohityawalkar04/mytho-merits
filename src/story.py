import json
import os
import requests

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
    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={
            "model": model,
            "temperature": 0.55,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": prompt},
            ],
        },
        timeout=90,
    )
    if not response.ok:
        try:
            detail = response.json().get("error", {}).get("message", response.text)
        except ValueError:
            detail = response.text
        raise RuntimeError(f"Groq API returned HTTP {response.status_code}: {detail}")

    data = json.loads(response.json()["choices"][0]["message"]["content"])
    validate_story(data, scene_count)

    # Independent editorial pass using the same Groq provider; no additional API/service.
    reviewed = review_story(data)
    validate_story(reviewed, scene_count)
    return reviewed
