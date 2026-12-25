"""Source-grounded scriptural accuracy review.

Only topics with a curated source dossier are eligible. The independent reviewer
must compare every plot beat against that dossier; model memory is not evidence.
"""
import json
import os

from src.groq_client import groq_json_completion
from src.source_library import SOURCE_DOSSIERS, get_source_dossier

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
