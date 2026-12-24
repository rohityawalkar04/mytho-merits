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
    parser.add_argument("--topic", default="हनुमान जी और संजीवनी बूटी")
    parser.add_argument("--scenes", type=int, default=10)
    parser.add_argument("--output", default="output/groq-test")
    args = parser.parse_args()

    if not os.getenv("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY is missing.")

    story = generate_story(args.topic, args.scenes)
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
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


if __name__ == "__main__":
    main()
