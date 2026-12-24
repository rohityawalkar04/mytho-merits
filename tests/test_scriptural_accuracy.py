import pytest

from src.scriptural_validator import get_source_dossier


def test_sudama_topic_resolves_to_bhagavata_source_dossier():
    dossier = get_source_dossier("श्रीकृष्ण और सुदामा की मित्रता")
    assert dossier["tradition"] == "Bhagavata Purana, Tenth Canto, chapters 10.80–10.81"
    assert any("four handfuls of flattened rice" in item["supports"]
               for item in dossier["references"])


def test_govardhan_topic_resolves_to_bhagavata_source_dossier():
    dossier = get_source_dossier("श्रीकृष्ण द्वारा गोवर्धन पर्वत उठाना")
    assert "10.25" in dossier["tradition"]


def test_unknown_topic_fails_closed_before_generation():
    with pytest.raises(ValueError, match="SCRIPTURAL_SOURCE_NOT_CONFIGURED"):
        get_source_dossier("कर्ण और अर्जुन का अंतिम युद्ध")


def test_claim_audit_requires_coverage_for_every_scene():
    from src.scriptural_validator import validate_claim_audit

    claims = [
        {"claim": "Krishna welcomes Sudama", "status": "SUPPORTED", "scene_numbers": [1, 2]},
        {"claim": "No additional factual claim; visual transition only", "status": "REMOVED", "scene_numbers": [3]},
    ]
    assert validate_claim_audit(claims, 3) is None


def test_claim_audit_rejects_uncovered_scene():
    from src.scriptural_validator import validate_claim_audit

    claims = [
        {"claim": "Krishna welcomes Sudama", "status": "SUPPORTED", "scene_numbers": [1, 2]},
    ]
    assert "does not cover scenes [3]" in validate_claim_audit(claims, 3)


def test_claim_audit_rejects_contradicted_or_unsupported_claims():
    from src.scriptural_validator import validate_claim_audit

    claims = [
        {"claim": "Sudama receives gold at the palace", "status": "CONTRADICTED", "scene_numbers": [1]},
    ]
    assert "non-final status" in validate_claim_audit(claims, 1)


def test_claim_audit_rejects_invalid_scene_numbers():
    from src.scriptural_validator import validate_claim_audit

    claims = [
        {"claim": "A factual claim", "status": "SUPPORTED", "scene_numbers": [0]},
    ]
    assert "invalid scene number" in validate_claim_audit(claims, 1)
