import pytest

from src.scriptural_validator import get_source_dossier, SOURCE_DOSSIERS, validate_claim_audit
from src.source_library import CATEGORIES, CATEGORY_EPISODES, source_library_summary


def test_sudama_topic_resolves_to_correct_bhagavata_source_dossier():
    dossier = get_source_dossier("श्रीकृष्ण और सुदामा की मित्रता")
    assert dossier["tradition"] == "Bhagavata Purana, Tenth Skandha, chapters 10.80–10.81"
    assert any("four handfuls" in item["supports"] for item in dossier["references"])
    assert "doc1128959.html" in dossier["references"][0]["url"]
    assert dossier["references"][1]["url"].endswith("/sitemap")


def test_govardhan_topic_resolves_to_bhagavata_source_dossier():
    dossier = get_source_dossier("श्रीकृष्ण द्वारा गोवर्धन पर्वत उठाना")
    assert "10.25" in dossier["tradition"]


def test_unknown_topic_fails_closed_before_generation():
    with pytest.raises(ValueError, match="SCRIPTURAL_SOURCE_NOT_CONFIGURED"):
        get_source_dossier("कर्ण और अर्जुन का अंतिम युद्ध")


def test_every_registered_episode_has_references_and_guardrails():
    assert len(SOURCE_DOSSIERS) == 54
    for episode_id, dossier in SOURCE_DOSSIERS.items():
        assert dossier["title"], episode_id
        assert dossier["references"], episode_id
        assert all(ref.get("passage") and ref.get("url") and ref.get("supports")
                   for ref in dossier["references"]), episode_id
        assert dossier["must_preserve"], episode_id
        assert dossier["forbidden_or_unsupported"], episode_id


def test_every_category_points_only_to_existing_episode_dossiers():
    for category, _ in CATEGORIES:
        ids = CATEGORY_EPISODES[category]
        assert len(ids) >= 2
        assert all(episode_id in SOURCE_DOSSIERS for episode_id in ids)


def test_claim_audit_requires_coverage_for_every_scene():
    claims = [
        {"claim": "Krishna welcomes Sudama", "status": "SUPPORTED", "scene_numbers": [1, 2]},
        {"claim": "No additional factual claim; visual transition only", "status": "REMOVED", "scene_numbers": [3]},
    ]
    assert validate_claim_audit(claims, 3) is None


def test_claim_audit_rejects_uncovered_scene():
    claims = [
        {"claim": "Krishna welcomes Sudama", "status": "SUPPORTED", "scene_numbers": [1, 2]},
    ]
    assert "does not cover scenes [3]" in validate_claim_audit(claims, 3)


def test_claim_audit_rejects_contradicted_or_unsupported_claims():
    claims = [
        {"claim": "Sudama receives gold at the palace", "status": "CONTRADICTED", "scene_numbers": [1]},
    ]
    assert "non-final status" in validate_claim_audit(claims, 1)


def test_claim_audit_rejects_invalid_scene_numbers():
    claims = [
        {"claim": "A factual claim", "status": "SUPPORTED", "scene_numbers": [0]},
    ]
    assert "invalid scene number" in validate_claim_audit(claims, 1)



def test_every_source_dossier_is_reachable_from_a_category():
    used = {episode_id for episode_ids in CATEGORY_EPISODES.values() for episode_id in episode_ids}
    assert used == set(SOURCE_DOSSIERS)



def test_source_library_summary_reports_complete_category_mapping():
    summary = source_library_summary()
    assert summary["category_count"] == 25
    assert summary["enabled_category_count"] == 25
    assert summary["unique_episode_count"] == 54
    assert all(count >= 2 for count in summary["category_episode_counts"].values())



def test_hanuman_sanjeevani_dossier_uses_valmiki_four_herbs_and_sushena():
    dossier = get_source_dossier("हनुमान जी और संजीवनी औषधियाँ")
    assert "Yuddha-kāṇḍa, sarga 6.101" in dossier["tradition"]
    required = "four herbs"
    assert any(required in ref["supports"] for ref in dossier["references"])
    assert any("Sushena" in rule for rule in dossier["must_preserve"])
    assert any("wings" in rule for rule in dossier["forbidden_or_unsupported"])
