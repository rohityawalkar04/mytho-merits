import pytest

from src.story_validator import build_narration, validate_story


def sample_story():
    return {
        "hook_options": [{"text": "a"}, {"text": "b"}, {"text": "c"}],
        "selected_hook": "क्या हनुमान जी पूरा पर्वत उठा लाए?",
        "character_bible": [{"name": "हनुमान", "visual_lock": "fixed"}],
        "scenes": [{
            "n": 1, "narration": "क्या हनुमान जी पूरा पर्वत उठा लाए? फिर वे आगे बढ़े।",
            "visual": "v", "motion": "m", "characters": ["हनुमान"],
            "dialogue": [{
                "speaker": "श्रीराम", "listener": "हनुमान",
                "relationship": "प्रभु और भक्त",
                "text": "हे हनुमान, लक्ष्मण के प्राण बचाने के लिए संजीवनी बूटी लेकर आओ।",
                "is_scriptural_quote": False
            }]
        }],
        "closing_line": "भक्ति की शक्ति अद्भुत है।"
    }


def test_story_validation_accepts_relationship_aware_dialogue():
    assert validate_story(sample_story(), 1)


def test_narration_does_not_repeat_hook():
    text = build_narration(sample_story())
    assert text.count("क्या हनुमान जी पूरा पर्वत उठा लाए?") == 1


def test_dialogue_requires_relationship_context():
    data = sample_story()
    del data["scenes"][0]["dialogue"][0]["relationship"]
    with pytest.raises(ValueError, match="relationship"):
        validate_story(data, 1)


def test_story_validation_rejects_wrong_scene_count():
    with pytest.raises(ValueError, match="Expected exactly"):
        validate_story(sample_story(), 2)
