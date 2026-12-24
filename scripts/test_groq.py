import argparse
import json
import os
from pathlib import Path
import sys

# Make the repository root importable when this file is run as a script.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.story import generate_story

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

    narration = []
    narration.append(story["selected_hook"])
    narration.extend(scene["narration"] for scene in story["scenes"])
    narration.append(story["closing_line"])
    (out / "narration.txt").write_text("\n\n".join(narration), encoding="utf-8")

    print("GROQ_TEST=PASS")
    print(f"Title: {story['title']}")
    print(f"Topic: {args.topic}")
    print(f"Scenes: {len(story['scenes'])}")
    print(f"Hook options: {len(story['hook_options'])}")
    print(f"Characters: {len(story['character_bible'])}")
    print(f"Narration characters: {sum(len(x) for x in narration)}")
    print(f"Saved: {out / 'story.json'}")
    print(f"Saved: {out / 'narration.txt'}")

if __name__ == "__main__":
    main()
