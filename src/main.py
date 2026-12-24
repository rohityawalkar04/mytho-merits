import argparse, json, os, shutil
from pathlib import Path
from dotenv import load_dotenv
import yaml
from src.story import generate_story
from src.providers import fal_generate_image, sarvam_tts, upload_reference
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
    if cap>20: raise ValueError("MAX_BUDGET_INR cannot exceed ₹20")
    budget=Budget(cap)
    for secret in ("FAL_KEY","SARVAM_API_KEY","GROQ_API_KEY"):
        if not os.getenv(secret): raise RuntimeError(f"Missing required environment variable: {secret}")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("FFmpeg and ffprobe must be installed")
    work=ROOT/"output"/"work"
    if work.exists(): shutil.rmtree(work)
    work.mkdir(parents=True)
    b=cfg["budget"]
    budget.reserve(b["llm_cost_inr"],"story generation")
    story=generate_story(args.topic,cfg["story"]["scene_count"])
    # Guarantee that the chosen hook is actually spoken at the beginning.
    if not story["scenes"][0]["narration"].strip().startswith(story["selected_hook"].strip()):
        story["scenes"][0]["narration"]=story["selected_hook"].strip()+" "+story["scenes"][0]["narration"].strip()
    (work/"story.json").write_text(json.dumps(story,ensure_ascii=False,indent=2))
    budget.reserve(b["image_cost_inr"]*(len(story["scenes"])+1),"character reference and scene images")
    bible="\n".join(f'{c["name"]}: {c["visual_lock"]}' for c in story["character_bible"])
    style=cfg["visual"]["style"]
    reference_path=work/"character_reference.jpg"
    ref_prompt=f"Character identity reference sheet, clear front-facing portrait and full-body views, neutral uncluttered background. {style}. {bible}. Preserve exact facial features, hair, costume, ornaments, colors and proportions."
    fal_generate_image(ref_prompt,reference_path,seed=74129)
    reference_url=upload_reference(reference_path)
    images=[]
    for scene in story["scenes"]:
        char_details=" ".join(c["visual_lock"] for c in story["character_bible"] if c["name"] in scene.get("characters",[]))
        prompt=(f"{style}. Vertical 9:16 cinematic frame. Preserve exact character identity from the supplied reference image. "
                f"Character identity lock: {char_details}. Scene: {scene['visual']}. "
                "Do not redesign faces, hairstyle, costume, ornaments or colors. High-end 3D CGI, expressive respectful depiction, no text, no watermark.")
        path=work/f"scene_{scene['n']:02d}.jpg"
        fal_generate_image(prompt,path,seed=74129+scene["n"],reference_url=reference_url)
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
