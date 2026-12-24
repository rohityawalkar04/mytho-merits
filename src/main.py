import argparse, json, os, random, shutil, subprocess
from pathlib import Path
from dotenv import load_dotenv
import yaml
from src.story import generate_story
from src.providers import fal_generate_image, sarvam_tts
from src.render import render
from src.budget import Budget

ROOT=Path(__file__).resolve().parents[1]
def main():
    load_dotenv()
    p=argparse.ArgumentParser()
    p.add_argument("--topic",required=True)
    p.add_argument("--output",default="output/mytho-merits-short.mp4")
    args=p.parse_args()
    cfg=yaml.safe_load((ROOT/"config/defaults.yaml").read_text())
    cap=float(os.getenv("MAX_BUDGET_INR",cfg["budget"]["max_inr"]))
    budget=Budget(cap)
    for secret in ("FAL_KEY","SARVAM_API_KEY","GROQ_API_KEY"):
        if not os.getenv(secret): raise RuntimeError(f"Missing required environment variable: {secret}")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("FFmpeg and ffprobe must be installed")
    work=ROOT/"output"/"work"
    if work.exists(): shutil.rmtree(work)
    work.mkdir(parents=True)
    # Reserve conservative estimates before any billable call.
    b=cfg["budget"]
    budget.reserve(b["llm_cost_inr"],"story generation")
    story=generate_story(args.topic,cfg["story"]["scene_count"])
    (work/"story.json").write_text(json.dumps(story,ensure_ascii=False,indent=2))
    budget.reserve(b["image_cost_inr"]*len(story["scenes"]),"scene images")
    # Build locked character prompt. Character sheet first, then use as reference for scenes.
    bible="\n".join(f'{c["name"]}: {c["visual_lock"]}' for c in story["character_bible"])
    style=cfg["visual"]["style"]
    reference_path=work/"character_reference.jpg"
    ref_prompt=f"Character reference sheet, full-body and portrait views, neutral uncluttered background. {style}. {bible}. Maintain exact facial features, costume, jewelry, colors and proportions."
    fal_generate_image(ref_prompt,reference_path,seed=74129)
    # Upload reference to fal storage is required for image_urls conditioning; until a storage URL
    # is configured, keep locked textual identity anchors and fixed seed for each scene.
    # This is deliberately explicit rather than pretending local files are remote references.
    images=[]
    for scene in story["scenes"]:
        char_details=" ".join(c["visual_lock"] for c in story["character_bible"] if c["name"] in scene.get("characters",[]))
        prompt=(f"{style}. Vertical 9:16 cinematic frame. Character identity lock: {char_details}. "
                f"Scene: {scene['visual']}. Keep facial identity, hairstyle, costume, ornaments and colors identical to character bible. "
                "High-end 3D CGI, detailed environment, expressive but respectful mythological depiction, no text, no watermark.")
        path=work/f"scene_{scene['n']:02d}.jpg"
        fal_generate_image(prompt,path,seed=74129+scene["n"])
        images.append(path)
    budget.reserve(b["tts_cost_inr"],"Hindi narration")
    # Single narration assembled from scene lines and closing line.
    narration=" ".join(s["narration"] for s in story["scenes"])+" "+story["closing_line"]
    audio=work/"narration.wav"
    sarvam_tts(narration,audio)
    # Render with one continuous narration track. Per-scene stills are timed to six seconds.
    output=ROOT/args.output
    duration=render(images,[audio]*len(images),output,
        cfg["video"]["width"],cfg["video"]["height"],cfg["video"]["fps"])
    (output.parent/"story.json").write_text(json.dumps(story,ensure_ascii=False,indent=2))
    (output.parent/"budget-report.txt").write_text(budget.report()+"\nProvider billing may differ; this is an estimate.")
    print(f"Created {output} ({duration:.1f}s). {budget.report()}")

if __name__=="__main__": main()
