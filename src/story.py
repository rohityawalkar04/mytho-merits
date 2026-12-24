import json, os, re, requests

SYSTEM = """You are a careful Hindi storyteller adapting Hindu epic and puranic traditions into a short educational story.
Do not invent quotations, events, relationships, motivations or scriptural claims. If versions differ, use cautious wording.
Return ONLY valid JSON matching the requested schema. Write natural spoken Hindi in Devanagari.
Create a compelling but truthful hook; no fake shock, misleading claims or disrespectful sensationalism.
Keep one consistent visual identity per named character. Describe each character's age impression, face, hair, clothing, ornaments, colors and distinguishing features.
"""

def generate_story(topic: str, scene_count: int = 10) -> dict:
    key = os.environ["GROQ_API_KEY"]
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    schema = {
      "title":"Hindi title", "source_note":"tradition/source or note that versions vary",
      "character_bible":[{"name":"character","visual_lock":"stable detailed appearance prompt"}],
      "hook_options":[{"text":"Hindi hook","type":"question|revelation|conflict","visual":"opening visual idea"}],
      "selected_hook":"one hook",
      "scenes":[{"n":1,"duration":6,"narration":"Hindi narration","visual":"scene description","motion":"specific cinematic movement","sfx":"sound design cue","characters":["name"],"retention_beat":"curiosity/emotion/reveal"}],
      "closing_line":"Hindi closing line"
    }
    prompt = f"""Topic: {topic}
Create exactly {scene_count} scenes for a ~60-second Short.
Return JSON with keys: title, source_note, character_bible, hook_options, selected_hook, scenes, closing_line.
Give 3 distinct hooks. First scene must land the selected hook within 0-3 seconds: immediate visual impact + concise spoken question/revelation + transition.
Each scene narration should be short enough for a 6-second beat. Keep story progression accurate and coherent.
Every scene must specify a non-identical motion instruction. Add a curiosity/emotional/reveal beat roughly every 5-8 seconds.
For scene 1, motion must be especially dynamic. Include character names from character_bible in scenes.
Schema guidance: {json.dumps(schema,ensure_ascii=False)}"""
    r = requests.post("https://api.groq.com/openai/v1/chat/completions",
      headers={"Authorization":f"Bearer {key}","Content-Type":"application/json"},
      json={"model":model,"temperature":0.65,"response_format":{"type":"json_object"},
            "messages":[{"role":"system","content":SYSTEM},{"role":"user","content":prompt}]},timeout=90)
    if not r.ok:
        try:
            detail = r.json().get("error", {}).get("message", r.text)
        except ValueError:
            detail = r.text
        raise RuntimeError(f"Groq API returned HTTP {r.status_code}: {detail}")
    data=json.loads(r.json()["choices"][0]["message"]["content"])
    validate_story(data, scene_count)
    return data

def validate_story(data: dict, scene_count: int):
    if len(data.get("scenes",[])) != scene_count:
        raise ValueError(f"Expected exactly {scene_count} scenes")
    if len(data.get("hook_options",[])) < 3 or not data.get("selected_hook"):
        raise ValueError("Story must include 3 hook options and a selected hook")
    if not data.get("character_bible"):
        raise ValueError("Character bible is required for visual consistency")
    for i,s in enumerate(data["scenes"],1):
        for k in ("narration","visual","motion","characters"):
            if k not in s: raise ValueError(f"Scene {i} missing {k}")
    return True
