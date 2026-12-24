"""Source-grounded scriptural accuracy review.

Only topics with a curated source dossier are eligible. The independent reviewer
must compare every plot beat against that dossier; model memory is not evidence.
"""
import json
import os

from src.groq_client import groq_json_completion

# Dossiers are deliberately explicit and narrow. Add a topic only after its
# primary-text references and factual anchors have been checked.
SOURCE_DOSSIERS = {
    "sudama": {
        "match_terms": ["सुदामा", "sudama", "श्रीकृष्ण और सुदामा", "krishna and sudama"],
        "tradition": "Bhagavata Purana, Tenth Canto, chapters 10.80–10.81",
        "references": [
            {
                "passage": "Bhagavata Purana 10.80.6–15",
                "url": "https://en.mouseia.org/texts/bhagavata-purana/book-11",
                "supports": "Krishna's friend is a poor Brahmin householder; his wife urges him to visit Krishna in Dvaraka; she obtains four handfuls of flattened rice from neighbours, ties it in cloth, and gives it as a gift; he travels to Dvaraka."
            },
            {
                "passage": "Bhagavata Purana 10.80.18–27",
                "url": "https://en.mouseia.org/texts/bhagavata-purana/book-11",
                "supports": "Krishna rises, embraces his friend, honours him, washes his feet; Rukmini serves/fans him; the two recall their earlier days at their teacher's house."
            },
            {
                "passage": "Bhagavata Purana 10.80.35–43",
                "url": "https://en.mouseia.org/texts/bhagavata-purana/book-11",
                "supports": "Krishna recalls the two students gathering firewood, being caught in a storm in the forest, and their teacher Sandipani finding them the next morning."
            },
            {
                "passage": "Bhagavata Purana 10.81.3–14",
                "url": "https://en.mouseia.org/texts/bhagavata-purana/book-11",
                "supports": "Krishna asks about the gift, takes the flattened rice, eats one handful and is about to eat a second when Rukmini catches his hand; Sudama leaves without asking for or receiving money directly."
            },
            {
                "passage": "Bhagavata Purana 10.81.20–38",
                "url": "https://en.mouseia.org/texts/bhagavata-purana/book-11",
                "supports": "On returning, Sudama finds his home transformed into extraordinary prosperity; he understands it as Krishna's grace and remains detached."
            }
        ],
        "must_preserve": [
            "The gift is flattened rice (poha/चिवड़ा), not ordinary cooked dal-rice.",
            "The wife obtains four handfuls from neighbouring Brahmins and ties them in a cloth.",
            "Krishna personally welcomes and embraces Sudama.",
            "Krishna eats one handful; Rukmini stops him as he reaches for the second.",
            "Sudama does not receive gold or money directly at the palace; the prosperity is discovered after he returns home.",
            "The two friends recall their student days in the teacher's house; the forest storm/firewood episode is part of that recollection."
        ],
        "forbidden_or_unsupported": [
            "Krishna magically turns the rice grains or the cloth bag into gold.",
            "Sudama's bag becomes filled with gold coins at the palace.",
            "The setting is Vrindavan; this episode takes place in Dvaraka.",
            "Invented dialogue presented as verbatim scripture.",
            "Claiming that a detail appears in Bhagavata Purana unless supported by the listed passages."
        ]
    },
    "govardhan": {
        "match_terms": ["गोवर्धन", "govardhan", "गोवर्धन पर्वत", "govardhana"],
        "tradition": "Bhagavata Purana, Tenth Canto, chapter 10.25",
        "references": [
            {
                "passage": "Bhagavata Purana 10.25.1–18",
                "url": "https://indike.org/pramana/in.purana.bhagavata%2Astiehl.10.25",
                "supports": "Indra becomes angry after the Vraja residents redirect worship; he sends destructive rain and storms; Krishna resolves to protect the cowherd community."
            },
            {
                "passage": "Bhagavata Purana 10.25.19–26",
                "url": "https://indike.org/pramana/in.purana.bhagavata%2Astiehl.10.25",
                "supports": "Krishna lifts Govardhana with one hand; the cowherds and their cattle take shelter beneath it; after the storm ends, Krishna tells them to come out."
            }
        ],
        "must_preserve": [
            "Krishna lifts Govardhana Hill with one hand to protect the Vraja community.",
            "The cowherds and cattle take shelter beneath the hill.",
            "Indra's storm ends and the people emerge safely."
        ],
        "forbidden_or_unsupported": [
            "Hanuman or other unrelated characters participate in the episode.",
            "Krishna uses a modern machine or external tool to lift the hill.",
            "Invented dialogue presented as verbatim scripture.",
            "Claiming a detail appears in Bhagavata Purana unless supported by the listed passages."
        ]
    }
}


def get_source_dossier(topic: str) -> dict:
    normalized = (topic or "").casefold()
    matches = [
        dossier for dossier in SOURCE_DOSSIERS.values()
        if any(term.casefold() in normalized for term in dossier["match_terms"])
    ]
    if len(matches) != 1:
        raise ValueError(
            "SCRIPTURAL_SOURCE_NOT_CONFIGURED: No unique, curated source dossier "
            "matches this topic. Story generation is blocked to avoid inventing "
            "scriptural facts. Add a verified source dossier before using this topic."
        )
    return matches[0]



def validate_claim_audit(claims_checked: object, scene_count: int) -> str | None:
    """Deterministically reject incomplete or contradictory reviewer audit records."""
    if not isinstance(claims_checked, list) or not claims_checked:
        return "claims_checked must be a non-empty list"
    covered = set()
    for index, item in enumerate(claims_checked):
        if not isinstance(item, dict):
            return f"claim audit item {index + 1} is not an object"
        status = str(item.get("status", "")).upper()
        if status not in {"SUPPORTED", "REMOVED"}:
            return f"claim audit item {index + 1} has non-final status {status!r}"
        scene_numbers = item.get("scene_numbers")
        if not isinstance(scene_numbers, list) or not scene_numbers:
            return f"claim audit item {index + 1} has no scene_numbers"
        for number in scene_numbers:
            if not isinstance(number, int) or isinstance(number, bool) or not 1 <= number <= scene_count:
                return f"claim audit item {index + 1} has invalid scene number {number!r}"
            covered.add(number)
        if not isinstance(item.get("claim"), str) or not item["claim"].strip():
            return f"claim audit item {index + 1} has no claim description"
    missing = sorted(set(range(1, scene_count + 1)) - covered)
    if missing:
        return f"claim audit does not cover scenes {missing}"
    return None


def review_scriptural_accuracy(story: dict, topic: str) -> dict:
    """Return an independently reviewed story or fail closed."""
    dossier = get_source_dossier(topic)
    key = os.getenv("GROQ_API_KEY", "ollama-local")
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:7b") if os.getenv("LLM_PROVIDER", "groq").lower() == "ollama" else os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    system = """You are an independent Hindu scripture fact-checker, not the story author.
Use ONLY the supplied source dossier as evidence. Do not use model memory to fill gaps.
A claim absent from the dossier is UNSUPPORTED, not automatically true.
Correct the story to match the source. Remove invented events, locations, objects,
causes and dialogue. Do not invent replacement plot events.
Do not present paraphrased or newly written dialogue as scripture quotation.
Preserve EVERY original story key. The nested story must include title, source_note,
character_bible, hook_options (at least 3), selected_hook, scenes (same count), and
closing_line. Every scene must retain n, duration, narration, dialogue, visual, motion,
sfx, characters, and retention_beat. Do not omit hook_options or selected_hook.
If any essential claim cannot be reconciled, mark verdict REJECT. Return one JSON object only."""
    prompt = f"""Topic: {topic}
SOURCE DOSSIER (the only permitted factual authority):
{json.dumps(dossier, ensure_ascii=False)}

Check every scene narration, dialogue, visual, character action and causal link.
Check especially:
- episode location and chronology;
- character identities and relationships;
- every object, gift, action and outcome;
- whether a detail is in the cited text or is merely later retelling/embellishment;
- whether dialogue is falsely presented as a scriptural quotation.

Return JSON with exactly these keys:
{{
  "verdict": "PASS or REJECT",
  "claims_checked": [{{"claim": "...", "status": "SUPPORTED|REMOVED", "scene_numbers": [1], "source_passage": "... or null", "reason": "..."}}],
  "corrections_made": ["..."],
  "story": {{ ... complete corrected story JSON ... }}
}}
Audit the FINAL corrected story, not the rejected draft: every remaining factual claim is SUPPORTED;
any unsupported or contradicted draft claim that you removed must be marked REMOVED.
Every scene number from 1 through {len(story.get("scenes", []))} must appear in at least one
claims_checked.scene_numbers entry. If a scene contains no factual claim, add an explicit
"no factual claim; visual transition only" audit entry for that scene.
PASS only when all final claims are SUPPORTED or REMOVED, all scenes are covered, and
every reference is present in the supplied dossier. Do not mark a contradicted claim SUPPORTED.
Keep exactly {len(story.get("scenes", []))} scenes.
Attach the dossier tradition and passage references to source_note. Never fabricate
a verse number or source reference.

STORY TO CHECK:
{json.dumps(story, ensure_ascii=False)}
"""
    previous_rejection = None
    result = None
    for attempt in range(1, 3):
        attempt_prompt = prompt
        if previous_rejection is not None:
            attempt_prompt += (
                "\n\nAUTOMATIC REPAIR ATTEMPT 2: Your previous review rejected the story. "
                "Correct every contradicted or unsupported claim using ONLY the source dossier. "
                "Do not defend the rejected draft. If it cannot be corrected without inventing "
                "facts, return REJECT.\nPrevious findings:\n"
                + json.dumps(previous_rejection, ensure_ascii=False)
            )
        result = groq_json_completion(
            api_key=key, model=model, temperature=0.0,
            messages=[{"role": "system", "content": system},
                      {"role": "user", "content": attempt_prompt}],
            stage=f"scriptural accuracy review attempt {attempt}",
        )
        verdict = str(result.get("verdict", "")).upper()
        reviewed = result.get("story")
        required_fields = ("title", "source_note", "character_bible", "hook_options", "selected_hook", "scenes", "closing_line")
        schema_ok = (
            isinstance(reviewed, dict)
            and all(field in reviewed for field in required_fields)
            and isinstance(reviewed.get("hook_options"), list)
            and len(reviewed.get("hook_options", [])) >= 3
            and isinstance(reviewed.get("selected_hook"), str)
            and len(reviewed.get("scenes", [])) == len(story.get("scenes", []))
        )
        audit_error = validate_claim_audit(
            result.get("claims_checked"), len(story.get("scenes", []))
        )
        if verdict == "PASS" and schema_ok and not audit_error:
            break
        previous_rejection = {
            "verdict": result.get("verdict"),
            "schema_error": "Reviewer omitted or invalidated required story fields" if not schema_ok else None,
            "audit_error": audit_error,
            "claims_checked": result.get("claims_checked", []),
            "corrections_made": result.get("corrections_made", []),
            "story": result.get("story"),
        }
    verdict = str((result or {}).get("verdict", "")).upper()
    reviewed = (result or {}).get("story")
    audit_error = validate_claim_audit(
        (result or {}).get("claims_checked"), len(story.get("scenes", []))
    )
    if verdict != "PASS" or not isinstance(reviewed, dict) or audit_error:
        raise ValueError(
            "SCRIPTURAL_ACCURACY_REJECTED: Independent source-grounded review "
            "failed after 2 attempts. "
            + (f" Audit error: {audit_error}." if audit_error else "")
            + json.dumps((result or {}).get("claims_checked", []), ensure_ascii=False)[:3000]
        )
    if len(reviewed.get("scenes", [])) != len(story.get("scenes", [])):
        raise ValueError("SCRIPTURAL_ACCURACY_REJECTED: reviewer changed scene count")
    reviewed["source_note"] = dossier["tradition"] + "; passages: " + ", ".join(ref["passage"] for ref in dossier["references"])
    reviewed["scriptural_accuracy"] = {
        "status": "AI_SOURCE_GROUNDED_PASS",
        "tradition": dossier["tradition"],
        "references": dossier["references"],
        "claims_checked": result.get("claims_checked", []),
        "corrections_made": result.get("corrections_made", []),
        "limitation": "AI-assisted comparison against curated source notes; not a scholarly certification.",
        "historical_status": "TEXTUAL_TRADITION_NOT_INDEPENDENTLY_HISTORICALLY_VERIFIED",
        "historical_note": "This output retells the cited religious text/tradition. It does not claim independent archaeological or modern historical verification."
    }
    return reviewed
