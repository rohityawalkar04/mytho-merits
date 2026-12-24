"""Relationship-aware dialogue guidance for Hindu mythology storytelling.

The mappings below cover common relationships, not every regional or textual tradition.
When a story's source tradition differs or the relationship is uncertain, the model must
avoid asserting a relationship or inventing a form of address.
"""

RELATIONSHIPS = {
    ("श्रीराम", "हनुमान"): "प्रभु और भक्त; राम may address him naturally as 'हनुमान' or 'हे हनुमान'",
    ("राम", "हनुमान"): "प्रभु और भक्त; use a natural respectful command or request",
    ("हनुमान", "श्रीराम"): "भक्त addressing प्रभु श्रीराम with clear reverence",
    ("हनुमान", "राम"): "भक्त addressing प्रभु श्रीराम with clear reverence",
    ("श्रीराम", "लक्ष्मण"): "brothers; intimate familial speech, not formal stranger-like honorifics",
    ("राम", "लक्ष्मण"): "brothers; intimate familial speech, not formal stranger-like honorifics",
    ("लक्ष्मण", "श्रीराम"): "younger brother addressing elder brother and revered Lord; respectful but natural",
    ("लक्ष्मण", "राम"): "younger brother addressing elder brother and revered Lord; respectful but natural",
    ("हनुमान", "लक्ष्मण"): "allies in Rama's cause; do not invent a sibling relationship or use 'भाई' without source support",
    ("लक्ष्मण", "हनुमान"): "allies in Rama's cause; use respectful, natural address",
}


def relationship_guidance() -> str:
    mapping = "\n".join(
        f"- {speaker} → {listener}: {relationship}"
        for (speaker, listener), relationship in RELATIONSHIPS.items()
    )
    return f"""RELATIONSHIP-AWARE LANGUAGE RULES:
Known common relationship guidance (follow the selected source tradition if it differs):
{mapping}
- Build a relationship map for every character pair who speaks. Do not infer kinship from affection or teamwork.
- Keep narration and direct dialogue distinct. Narration may use devotional titles such as प्रभु श्रीराम, हनुमान जी, माता सीता, भगवान श्रीकृष्ण and महादेव, but do not mechanically repeat them.
- Direct address must fit speaker, listener, relationship, emotional situation and source tradition. A revered figure may address a devotee by name without जी.
- Family members should not sound like strangers; devotees should convey reverence without honorific stuffing.
- Do not invent dialogue and present it as scripture. Mark all newly composed dialogue is_scriptural_quote=false.
- If uncertain, omit the dialogue or use indirect narration rather than inventing a relationship or form of address.
- Every dialogue relationship field must describe the actual pair, not a generic label such as भक्त-भक्त.
"""
