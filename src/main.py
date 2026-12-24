import argparse, json, os, shutil
from pathlib import Path
import yaml
from src.story import generate_story
from src.providers import fal_generate_image, sarvam_tts
from src.render import render
from src.budget import Budget
from src.topic_catalog import CATEGORIES, episodes_for_category, category_label
from src.story_history import load_history, find_duplicate, append_story

ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--topic", default=None, help="Explicit source-backed episode (optional when --category is used)")
    p.add_argument("--category", choices=[key for key, _ in CATEGORIES], default=None, help="Mythology category; the pipeline selects a source-backed episode")
    p.add_argument("--output",default="output/mytho-merits-short.mp4")
    args=p.parse_args()
    if not args.topic and not args.category:
        p.error("Provide --category or --topic")
    cfg=yaml.safe_load((ROOT/"config/defaults.yaml").read_text())
    cap=float(os.getenv("MAX_BUDGET_INR",cfg["budget"]["max_inr"]))
    if cap>20: raise ValueError("MAX_BUDGET_INR cannot exceed ₹20")
    budget=Budget(cap)
    history_path=ROOT/".cache"/"story-history.json"
    history=load_history(history_path)
    category=args.category or "custom"
    topic=args.topic
    if args.category:
        eligible=episodes_for_category(args.category)
        counts={candidate: sum(1 for item in history if item.get("category")==args.category and item.get("topic")==candidate) for candidate in eligible}
        topic=min(eligible, key=lambda candidate: counts[candidate])
        print(f"Selected category: {category_label(args.category)}; source-backed episode: {topic}")
    for secret in ("FAL_KEY","SARVAM_API_KEY","GROQ_API_KEY"):
        if not os.getenv(secret): raise RuntimeError(f"Missing required environment variable: {secret}")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("FFmpeg and ffprobe must be installed")
    work=ROOT/"output"/"work"
    if work.exists(): shutil.rmtree(work)
    work.mkdir(parents=True)
    b=cfg["budget"]
    budget.reserve(b["llm_cost_inr"],"story generation")
    story=None
    prior=[item.get("story") for item in history if item.get("category")==category and isinstance(item.get("story"),dict)]
    for generation_attempt in range(1,4):
        candidate=generate_story(topic,cfg["story"]["scene_count"],previous_stories=prior)
        duplicate=find_duplicate(candidate, [item for item in history if item.get("category")==category])
        if duplicate is None:
            story=candidate
            break
        print(f"Near-duplicate story rejected (attempt {generation_attempt}/3; similarity={duplicate['similarity']}; previous={duplicate['title']}). Retrying with prior-story context.")
        prior=prior+[candidate]
    if story is None:
        raise RuntimeError("UNIQUE_STORY_NOT_FOUND: Groq produced a duplicate/near-duplicate after 3 attempts; no story will be rendered.")
    history=append_story(history_path,history,story,category,topic)
    if not story["scenes"][0]["narration"].strip().startswith(story["selected_hook"].strip()):
        story["scenes"][0]["narration"]=story["selected_hook"].strip()+" "+story["scenes"][0]["narration"].strip()
    (work/"story.json").write_text(json.dumps(story,ensure_ascii=False,indent=2))
    budget.reserve(b["image_cost_inr"]*len(story["scenes"]),"scene images")
    # Identity continuity within the cap: strict reusable character descriptions,
    # consistent palette, framing rules and deterministic seed family.
    bible="\n".join(f'{c["name"]}: {c["visual_lock"]}' for c in story["character_bible"])
    style=cfg["visual"]["style"]
    images=[]
    for scene in story["scenes"]:
        char_details=" ".join(c["visual_lock"] for c in story["character_bible"] if c["name"] in scene.get("characters",[]))
        prompt=(f"{style}. Vertical 9:16 cinematic frame. Character continuity bible: {bible}. "
                f"Characters visible in this scene: {char_details}. Scene: {scene['visual']}. "
                "Keep the same facial structure, skin tone, hairstyle, costume, ornaments, signature colors and body proportions across all scenes. "
                "Consistent cinematic art direction, expressive respectful depiction, no text, no watermark.")
        path=work/f"scene_{scene['n']:02d}.jpg"
        fal_generate_image(prompt,path,seed=74129+scene["n"])
        images.append(path)
    budget.reserve(b["tts_cost_inr"],"Hindi narration")
    narration=" ".join(s["narration"] for s in story["scenes"])+" "+story["closing_line"]
    audio=work/"narration.wav"
    sarvam_tts(narration,audio)
    output=ROOT/args.output
    duration=render(images,audio,output,story["scenes"],
        cfg["video"]["width"],cfg["video"]["height"],cfg["video"]["fps"])
    (output.parent/"story.json").write_text(json.dumps(story,ensure_ascii=False,indent=2))
    (output.parent/"budget-report.txt").write_text(budget.report()+"\nProvider billing may differ; this is an estimate.")
    print(f"Created {output} ({duration:.1f}s). {budget.report()}")

if __name__=="__main__": main()
