import pytest

from src.story_validator import build_narration, validate_story


def sample_story():
    return {
        "hook_options": [{"text": "a"}, {"text": "b"}, {"text": "c"}],
        "selected_hook": "क्या हनुमान जी पूरा पर्वत उठा लाए?",
        "character_bible": [{"name": "हनुमान", "visual_lock": "बलशाली वानर योद्धा"}],
        "scenes": [{
            "n": 1, "narration": "क्या हनुमान जी पूरा पर्वत उठा लाए? फिर वे आगे बढ़े।",
            "visual": "हनुमान पर्वत की ओर उड़ते हैं", "motion": "कैमरा उनके साथ आगे बढ़ता है",
            "characters": ["हनुमान"], "dialogue": [{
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


def test_hanuman_wings_are_rejected():
    data = sample_story()
    data["character_bible"][0]["visual_lock"] += " बड़े पंख"
    with pytest.raises(ValueError, match="Hanuman.*wings"):
        validate_story(data, 1)


def test_nonsensical_hindi_phrase_is_rejected():
    data = sample_story()
    data["scenes"][0]["narration"] = "राम का द्वार धड़क रहा था।"
    with pytest.raises(ValueError, match="nonsensical Hindi"):
        validate_story(data, 1)


def test_unverified_dialogue_cannot_claim_scriptural_quote():
    data = sample_story()
    data["scenes"][0]["dialogue"][0]["is_scriptural_quote"] = True
    with pytest.raises(ValueError, match="Unverified dialogue"):
        validate_story(data, 1)


def test_preserve_scene_count_restores_original_scenes_and_warns():
    from src.hindi_story_reviewer import preserve_scene_count

    original = {
        "title": "मूल", "source_note": "परंपरा",
        "character_bible": [{"name": "हनुमान"}],
        "hook_options": [{"text": "1"}, {"text": "2"}, {"text": "3"}],
        "selected_hook": "मूल हुक", "scenes": [{"n": 1}, {"n": 2}],
        "closing_line": "मूल समापन",
    }
    reviewed = {"scenes": [{"n": 1}], "title": "संपादित"}
    result = preserve_scene_count(original, reviewed, 2)
    assert result["scenes"] == original["scenes"]
    assert result["title"] == "संपादित"
    assert result["review_warnings"]
    assert len(result["hook_options"]) == 3
    assert result["selected_hook"] == "मूल हुक"


def test_preserve_scene_count_keeps_valid_review_scenes():
    from src.hindi_story_reviewer import preserve_scene_count

    original = {
        "title": "मूल", "source_note": "परंपरा",
        "character_bible": [{"name": "हनुमान"}],
        "hook_options": [{"text": "1"}, {"text": "2"}, {"text": "3"}],
        "selected_hook": "मूल हुक", "scenes": [{"n": 1}, {"n": 2}],
        "closing_line": "मूल समापन",
    }
    reviewed = {
        "title": "संपादित", "source_note": "परंपरा",
        "character_bible": [{"name": "हनुमान"}],
        "hook_options": [{"text": "a"}, {"text": "b"}, {"text": "c"}],
        "selected_hook": "नया हुक",
        "scenes": [{"n": 1, "narration": "सुधरा"}, {"n": 2}],
        "closing_line": "नया समापन",
    }
    result = preserve_scene_count(original, reviewed, 2)
    assert result["scenes"][0]["narration"] == "सुधरा"
    assert "review_warnings" not in result


def test_parse_json_response_extracts_object_after_prose():
    from src.groq_client import parse_json_response

    result = {"choices": [{
        "message": {"content": "Here is the result: {\"title\":\"परीक्षा\"}"},
        "finish_reason": "stop"
    }]}
    assert parse_json_response(result, "test") == {"title": "परीक्षा"}


def test_parse_json_response_reports_truncated_output():
    from src.groq_client import parse_json_response

    result = {"choices": [{
        "message": {"content": "{\"title\":\"अधूरा\""},
        "finish_reason": "length"
    }]}
    with pytest.raises(RuntimeError, match="finish_reason='length'"):
        parse_json_response(result, "test")


def test_groq_client_does_not_use_provider_json_mode(monkeypatch):
    from src import groq_client

    class Response:
        status_code = 200
        ok = True
        def json(self):
            return {"choices": []}

    captured = {}
    def fake_post(url, headers, json, timeout):
        captured.update(json)
        return Response()

    monkeypatch.setattr(groq_client.requests, "post", fake_post)
    groq_client.groq_chat_completion(
        api_key="test-key", model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": "Return JSON only"}],
        temperature=0.2,
    )
    assert "response_format" not in captured
    assert captured["model"] == "openai/gpt-oss-120b"


def test_groq_json_completion_retries_invalid_model_output(monkeypatch):
    from src import groq_client

    responses = iter([
        {"choices": [{"message": {"content": "not json"}, "finish_reason": "stop"}]},
        {"choices": [{"message": {"content": "{\"title\":\"सही\"}"}, "finish_reason": "stop"}]},
    ])
    calls = []
    def fake_completion(**kwargs):
        calls.append(kwargs["messages"])
        return next(responses)

    monkeypatch.setattr(groq_client, "groq_chat_completion", fake_completion)
    parsed = groq_client.groq_json_completion(
        api_key="test-key", model="test-model",
        messages=[{"role": "user", "content": "Return JSON"}],
        temperature=0.2, stage="unit test",
    )
    assert parsed == {"title": "सही"}
    assert len(calls) == 2
    assert "previous" in calls[1][-1]["content"].lower()


def test_groq_json_completion_fails_after_bounded_retries(monkeypatch):
    from src import groq_client

    monkeypatch.setattr(
        groq_client, "groq_chat_completion",
        lambda **kwargs: {"choices": [{"message": {"content": "still not json"}}]},
    )
    with pytest.raises(RuntimeError, match="after 2 attempts"):
        groq_client.groq_json_completion(
            api_key="test-key", model="test-model",
            messages=[{"role": "user", "content": "Return JSON"}],
            temperature=0.2, stage="unit test",
        )


def test_preserve_scene_count_restores_required_scene_fields():
    from src.hindi_story_reviewer import preserve_scene_count

    source_scene = {
        "n": 1, "narration": "मूल वर्णन", "visual": "मूल दृश्य",
        "motion": "कैमरा आगे बढ़े", "characters": ["हनुमान"], "dialogue": [],
    }
    original = {
        "title": "मूल", "source_note": "परंपरा",
        "character_bible": [{"name": "हनुमान"}],
        "hook_options": [{"text": "1"}, {"text": "2"}, {"text": "3"}],
        "selected_hook": "मूल हुक", "scenes": [source_scene],
        "closing_line": "मूल समापन",
    }
    reviewed = {
        "title": "संपादित", "source_note": "परंपरा",
        "character_bible": [{"name": "हनुमान"}],
        "hook_options": [{"text": "a"}, {"text": "b"}, {"text": "c"}],
        "selected_hook": "नया हुक",
        "scenes": [{"n": 1, "narration": "सुधरा वर्णन", "dialogue": []}],
        "closing_line": "नया समापन",
    }
    result = preserve_scene_count(original, reviewed, 1)
    assert result["scenes"][0]["narration"] == "सुधरा वर्णन"
    assert result["scenes"][0]["visual"] == "मूल दृश्य"
    assert result["scenes"][0]["motion"] == "कैमरा आगे बढ़े"
    assert result["review_warnings"]


def test_missing_source_note_gets_explicit_unverified_placeholder():
    from src.hindi_story_reviewer import preserve_scene_count

    original = {
        "title": "मूल",
        "character_bible": [{"name": "हनुमान"}],
        "hook_options": [{"text": "1"}, {"text": "2"}, {"text": "3"}],
        "selected_hook": "मूल हुक",
        "scenes": [{
            "n": 1, "narration": "मूल वर्णन", "visual": "मूल दृश्य",
            "motion": "कैमरा आगे बढ़े", "characters": ["हनुमान"], "dialogue": [],
        }],
        "closing_line": "मूल समापन",
    }
    reviewed = {
        "title": "संपादित",
        "character_bible": [{"name": "हनुमान"}],
        "hook_options": [{"text": "a"}, {"text": "b"}, {"text": "c"}],
        "selected_hook": "नया हुक",
        "scenes": [{
            "n": 1, "narration": "सुधरा वर्णन", "visual": "सुधरा दृश्य",
            "motion": "कैमरा आगे बढ़े", "characters": ["हनुमान"], "dialogue": [],
        }],
        "closing_line": "नया समापन",
    }
    result = preserve_scene_count(original, reviewed, 1)
    assert "स्रोत-परंपरा" in result["source_note"]
    assert any("Human source verification is mandatory" in warning
               for warning in result["review_warnings"])


def test_missing_title_is_derived_from_user_supplied_topic():
    from src.story import ensure_story_title

    data = {"scenes": []}
    result = ensure_story_title(data, "हनुमान जी और संजीवनी बूटी")
    assert result["title"] == "हनुमान जी और संजीवनी बूटी"
    assert any("supplied topic was used" in warning
               for warning in result["review_warnings"])


def test_existing_title_is_not_overwritten():
    from src.story import ensure_story_title

    data = {"title": "मॉडल का शीर्षक"}
    result = ensure_story_title(data, "विषय")
    assert result["title"] == "मॉडल का शीर्षक"
    assert "review_warnings" not in result



def test_parse_json_response_does_not_extract_nested_character_from_top_level_array():
    from src.groq_client import parse_json_response

    result = {"choices": [{
        "message": {"content": '[{"name":"हनुमान","visual":"वानर योद्धा"}]'},
        "finish_reason": "stop"
    }]}
    with pytest.raises(RuntimeError, match="top-level JSON must be an object"):
        parse_json_response(result, "story generation")


def test_parse_json_response_preserves_complete_story_object_with_nested_objects():
    from src.groq_client import parse_json_response

    story = {
        "title": "संजीवनी बूटी",
        "character_bible": [{"name": "हनुमान", "visual_lock": "वानर योद्धा"}],
        "scenes": [{"n": 1, "visual": "पर्वत"}],
    }
    content = "यह रहा JSON:\\n" + __import__("json").dumps(story, ensure_ascii=False)
    result = {"choices": [{
        "message": {"content": content},
        "finish_reason": "stop"
    }]}
    assert parse_json_response(result, "story generation") == story
