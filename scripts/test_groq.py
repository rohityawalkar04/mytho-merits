import argparse
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.story import generate_story
from src.story_validator import build_narration


def main():
    parser = argparse.ArgumentParser(description="Groq-only Hindi mythology story test")
    parser.add_argument("--topic", default="श्रीकृष्ण द्वारा गोवर्धन पर्वत उठाना")
    parser.add_argument("--scenes", type=int, default=10)
    parser.add_argument("--output", default="output/groq-test")
    args = parser.parse_args()

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    try:
        if not os.getenv("GROQ_API_KEY"):
            raise RuntimeError("GROQ_API_KEY is missing.")

        story = generate_story(args.topic, args.scenes)
        (out / "story.json").write_text(
            json.dumps(story, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        narration = build_narration(story)
        (out / "narration.txt").write_text(narration, encoding="utf-8")

        print("GROQ_TEST=PASS")
        print(f"Title: {story['title']}")
        print(f"Topic: {args.topic}")
        print(f"Scenes: {len(story['scenes'])}")
        print(f"Hook options: {len(story['hook_options'])}")
        print(f"Characters: {len(story['character_bible'])}")
        print(f"Narration characters: {len(narration)}")
        print(f"Saved: {out / 'story.json'}")
        print(f"Saved: {out / 'narration.txt'}")
    except Exception as exc:
        # Keep a diagnostic artifact even when generation or review fails.
        (out / "error.txt").write_text(
            f"{type(exc).__name__}: {exc}\n", encoding="utf-8"
        )
        raise


if __name__ == "__main__":
    main()
