"""Relationship-aware dialogue guidance for Hindu mythology storytelling.

This is a reasoning guide, not a rigid honorific replacement dictionary. The model must
infer the specific relationship and scene context, and must avoid flattening all voices.
"""


def relationship_guidance() -> str:
    return """RELATIONSHIP-AWARE LANGUAGE RULES:
- Build an internal relationship map for the characters relevant to this story before writing dialogue.
- For each line, reason about speaker, listener, kinship/devotional relationship, relative role, emotional state and purpose.
- Keep narration and dialogue registers separate. Narration can use forms such as प्रभु श्रीराम, हनुमान जी, माता सीता, भगवान श्रीकृष्ण, महादेव. These are examples, not mandatory prefixes on every occurrence.
- In direct dialogue, choose a natural form of address. A revered figure may address a devoted follower by name without adding जी; family members may use familiar names or kinship language where appropriate.
- A devotee addressing a deity should generally convey reverence through wording and tone, without repetitive honorific stuffing.
- Do not infer that every relationship follows one universal hierarchy. Respect the source tradition and the specific scene.
- Never change a character's relationship merely to make dialogue dramatic. When uncertain, avoid explicit address and use indirect speech.
- Dialogue should sound like something that character would plausibly say in that context, not like narration with quotation marks."""
