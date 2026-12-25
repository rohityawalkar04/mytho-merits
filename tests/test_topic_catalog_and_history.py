import pytest

from src.topic_catalog import CATEGORIES, ENABLED_EPISODES, episodes_for_category, select_next_episode
from src.story_history import append_story, find_duplicate, load_history, similarity, story_fingerprint
from src.source_library import SOURCE_DOSSIERS, get_source_dossier


def test_category_catalog_has_25_unique_options():
    ids = [item[0] for item in CATEGORIES]
    assert len(ids) == 25
    assert len(ids) == len(set(ids))


def test_all_25_categories_have_at_least_two_source_backed_episode_choices():
    assert set(ENABLED_EPISODES) == {key for key, _ in CATEGORIES}
    for category_id, _ in CATEGORIES:
        episodes = episodes_for_category(category_id)
        assert len(episodes) >= 2, category_id
        assert len(episodes) == len(set(episodes)), category_id
        for episode in episodes:
            dossier = get_source_dossier(episode)
            assert dossier["references"], episode
            assert dossier["must_preserve"], episode
            assert dossier["forbidden_or_unsupported"], episode


def test_krishna_category_keeps_original_reviewed_episodes():
    episodes = episodes_for_category("krishna")
    assert any("सुदामा" in episode for episode in episodes)
    assert any("गोवर्धन" in episode for episode in episodes)


def test_unknown_category_fails_closed():
    with pytest.raises(ValueError, match="Unknown mythology category"):
        episodes_for_category("not-a-real-category")


def test_story_fingerprint_is_stable():
    story = {"title": "कथा", "selected_hook": "प्रश्न", "scenes": [{"narration": "भक्ति और मित्रता"}]}
    assert story_fingerprint(story) == story_fingerprint(story)


def test_history_duplicate_detection_rejects_exact_repeat():
    story = {"title": "कथा", "selected_hook": "प्रश्न", "closing_line": "समापन",
             "scenes": [{"narration": "भक्ति और मित्रता"}]}
    history = [{"fingerprint": story_fingerprint(story), "title": "पहली कथा", "story": story}]
    duplicate = find_duplicate(story, history)
    assert duplicate is not None
    assert duplicate["similarity"] == 1.0


def test_similarity_is_zero_for_disjoint_stories():
    left = {"title": "राम", "scenes": [{"narration": "वन यात्रा"}]}
    right = {"title": "कृष्ण", "scenes": [{"narration": "समुद्र मंथन"}]}
    assert similarity(left, right) == 0.0



def test_episode_selector_uses_unused_episode_before_repeating():
    episodes = episodes_for_category("krishna")
    history = [{"category": "krishna", "topic": episodes[0]}]
    assert select_next_episode("krishna", history) == episodes[1]


def test_story_history_persists_provenance_and_character_metadata(tmp_path):
    path = tmp_path / "data" / "story-history.json"
    story = {
        "title": "कथा",
        "character_bible": [{"name": "श्रीकृष्ण"}, {"name": "सुदामा"}],
        "scenes": [{"narration": "मित्रता और भक्ति"}],
        "scriptural_accuracy": {
            "status": "AI_SOURCE_GROUNDED_PASS",
            "tradition": "Bhagavata Purana",
            "references": [{"passage": "10.80", "url": "https://example.org"}],
        },
    }
    append_story(path, [], story, "krishna", "श्रीकृष्ण और सुदामा की मित्रता")
    saved = load_history(path)
    assert len(saved) == 1
    assert saved[0]["category"] == "krishna"
    assert saved[0]["topic"] == "श्रीकृष्ण और सुदामा की मित्रता"
    assert saved[0]["created_at"]
    assert "मित्रता" in saved[0]["plot_summary"]
    assert saved[0]["characters"] == ["श्रीकृष्ण", "सुदामा"]
    assert saved[0]["source_references"][0]["passage"] == "10.80"
    assert saved[0]["scriptural_status"] == "AI_SOURCE_GROUNDED_PASS"


def test_story_history_is_append_only_and_not_truncated(tmp_path):
    existing = [
        {"fingerprint": str(i), "title": f"story-{i}", "story": {}}
        for i in range(125)
    ]
    updated = append_story(
        tmp_path / "story-history.json", existing,
        {"title": "नया", "scenes": [{"narration": "नई कथा"}]},
        "krishna", "episode"
    )
    assert len(updated) == 126
    assert updated[-1]["title"] == "नया"



def test_legacy_unvalidated_history_is_still_used_for_duplicate_detection():
    story = {"title": "पुरानी कथा", "scenes": [{"narration": "कृष्ण ने सुदामा का स्वागत किया और चावल स्वीकार किए।"}]}
    history = [{
        "fingerprint": "legacy-no-fingerprint-match",
        "title": "पुरानी कथा",
        "category": "krishna",
        "topic": "श्रीकृष्ण और सुदामा की मित्रता",
        "legacy_narration": "कृष्ण ने सुदामा का स्वागत किया और चावल स्वीकार किए।",
        "scriptural_status": "LEGACY_UNVALIDATED",
    }]
    assert find_duplicate(story, history) is not None



def test_repository_history_preserves_legacy_unvalidated_artifacts():
    from pathlib import Path
    repository_root = Path(__file__).resolve().parents[1]
    history = load_history(repository_root / "data" / "story-history.json")
    legacy = [item for item in history if item.get("legacy_status") == "LEGACY_UNVALIDATED_ARTIFACT"]
    assert len(legacy) >= 5
    assert all(item.get("scriptural_status") == "LEGACY_UNVALIDATED" for item in legacy)
    assert all(not item.get("source_references") for item in legacy)



def test_compressed_legacy_narration_is_checked_for_duplicates():
    import base64
    import zlib
    narration = "हनुमान ने हिमालय से औषधियों वाला पर्वत शिखर लाकर सुषेण को दिया।"
    compressed = base64.b64encode(zlib.compress(narration.encode("utf-8"), 9)).decode("ascii")
    story = {"title": "हनुमान की कथा", "scenes": [{"narration": narration}]}
    history = [{
        "fingerprint": "not-the-same-fingerprint",
        "title": "हनुमान की कथा",
        "legacy_narration_zlib_b64": compressed,
        "scriptural_status": "LEGACY_UNVALIDATED",
    }]
    assert find_duplicate(story, history) is not None



def test_repository_legacy_history_payloads_are_decodable():
    import base64
    import zlib
    from pathlib import Path
    repository_root = Path(__file__).resolve().parents[1]
    history = load_history(repository_root / "data" / "story-history.json")
    legacy = [item for item in history if item.get("legacy_status") == "LEGACY_UNVALIDATED_ARTIFACT"]
    assert len(legacy) >= 5
    for item in legacy:
        narration = zlib.decompress(
            base64.b64decode(item["legacy_narration_zlib_b64"], validate=True)
        ).decode("utf-8")
        assert len(narration) > 100
