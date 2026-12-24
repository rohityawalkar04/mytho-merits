import argparse
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.story import generate_story
from src.story_validator import build_narration


def main():
    parser = argparse.ArgumentParser(description="Ollama-only Hindi mythology story test")
    parser.add_argument("--topic", default="श्रीकृष्ण द्वारा गोवर्धन पर्वत उठाना")
    parser.add_argument("--scenes", type=int, default=10)
    parser.add_argument("--output", default="output/ollama-test")
    args = parser.parse_args()

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    try:
        if os.getenv("LLM_PROVIDER", "").lower() != "ollama":
            raise RuntimeError("This test must run with LLM_PROVIDER=ollama.")
        story = generate_story(args.topic, args.scenes)
        (out / "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=2), encoding="utf-8")
        (out / "narration.txt").write_text(build_narration(story), encoding="utf-8")
        report = {
            "provider": "ollama",
            "model": os.getenv("OLLAMA_MODEL", "qwen2.5:7b"),
            "topic": args.topic,
            "scenes": len(story["scenes"]),
            "scriptural_status": story.get("scriptural_accuracy", {}).get("status"),
            "scriptural_tradition": story.get("scriptural_accuracy", {}).get("tradition"),
            "review_warnings": story.get("review_warnings", []),
        }
        (out / "validation-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print("OLLAMA_TEST=PASS")
        print(json.dumps(report, ensure_ascii=False, indent=2))
    except Exception as exc:
        (out / "error.txt").write_text(f"{type(exc).__name__}: {exc}\n", encoding="utf-8")
        raise


if __name__ == "__main__":
    main()
