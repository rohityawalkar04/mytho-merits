import pytest

from src.topic_catalog import CATEGORIES, episodes_for_category
from src.story_history import find_duplicate, similarity, story_fingerprint


def test_category_catalog_has_25_unique_options():
    ids = [item[0] for item in CATEGORIES]
    assert len(ids) == 25
    assert len(ids) == len(set(ids))


def test_krishna_category_exposes_only_reviewed_episodes():
    episodes = episodes_for_category("krishna")
    assert len(episodes) == 2
    assert any("सुदामा" in episode for episode in episodes)
    assert any("गोवर्धन" in episode for episode in episodes)


@pytest.mark.parametrize("category", ["ganesha", "mahadev", "mahabharata", "ramayana"])
def test_categories_without_curated_dossiers_fail_closed(category):
    with pytest.raises(ValueError, match="SOURCE_LIBRARY_NOT_READY"):
        episodes_for_category(category)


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
