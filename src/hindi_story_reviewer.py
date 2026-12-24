"""Second-pass Hindi and cultural-quality review using the already configured Groq model.

This is a language/editorial review, not an authoritative scripture fact-check.
"""
import json
import os
import requests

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


def review_story(story: dict) -> dict:
    key = os.environ["GROQ_API_KEY"]
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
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
8. Keep exactly {len(story.get("scenes", []))} scenes and preserve required schema fields.

Return the corrected story JSON only. If a historical/scriptural detail cannot be confidently verified from the story context, remove the detail or state uncertainty in source_note; do not fabricate certainty.

STORY JSON:
{json.dumps(story, ensure_ascii=False)}
"""
    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={
            "model": model,
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": REVIEW_SYSTEM},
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
        raise RuntimeError(f"Groq review returned HTTP {response.status_code}: {detail}")
    try:
        reviewed = json.loads(response.json()["choices"][0]["message"]["content"])
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        raise RuntimeError("Groq review returned invalid JSON") from exc
    return reviewed
