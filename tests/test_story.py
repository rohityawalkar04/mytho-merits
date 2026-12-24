from src.story import validate_story

def test_story_validation():
    data={"hook_options":[{"text":"a"},{"text":"b"},{"text":"c"}],"selected_hook":"a",
          "character_bible":[{"name":"X","visual_lock":"fixed"}],
          "scenes":[{"n":1,"narration":"n","visual":"v","motion":"m","characters":["X"]}]}
    assert validate_story(data,1)
