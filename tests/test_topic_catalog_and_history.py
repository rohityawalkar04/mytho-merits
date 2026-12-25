import pytest

from src.topic_catalog import CATEGORIES, ENABLED_EPISODES, episodes_for_category
from src.story_history import find_duplicate, similarity, story_fingerprint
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
