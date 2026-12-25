import argparse
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.story import generate_story
from src.story_history import append_story, find_duplicate, load_history
from src.story_validator import build_narration, validate_story
from src.topic_catalog import CATEGORIES, category_label, episodes_for_category


def main():
    parser = argparse.ArgumentParser(
        description="Ollama-only source-backed Hindi mythology story generation test"
    )
    parser.add_argument(
        "--category", choices=[key for key, _ in CATEGORIES], default="krishna",
        help="Choose a deity/epic; the least-used eligible source episode is selected automatically."
    )
    parser.add_argument("--topic", default=None, help="Optional exact source-backed episode override")
    parser.add_argument("--scenes", type=int, default=10)
    parser.add_argument("--output", default="output/ollama-test")
    parser.add_argument("--history", default="data/story-history.json")
    args = parser.parse_args()

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    try:
        if os.getenv("LLM_PROVIDER", "").lower() != "ollama":
            raise RuntimeError("This test must run with LLM_PROVIDER=ollama.")
        if args.scenes != 10:
            raise ValueError("The production story contract currently requires exactly 10 scenes.")

        history_path = Path(args.history)
        history = load_history(history_path)
        category = args.category
        if args.topic:
            topic = args.topic
        else:
            eligible = episodes_for_category(category)
            counts = {
                candidate: sum(
                    1 for item in history
                    if item.get("category") == category and item.get("topic") == candidate
                )
                for candidate in eligible
            }
            topic = min(eligible, key=lambda candidate: counts[candidate])

        print(f"OLLAMA_PROVIDER={os.getenv('OLLAMA_MODEL', 'qwen2.5:7b')}")
        print(f"SELECTED_CATEGORY={category_label(category)}")
        print(f"SELECTED_SOURCE_EPISODE={topic}")
        print(f"PRIOR_HISTORY_ENTRIES={len(history)}")

        previous = [
            item.get("story") for item in history
            if isinstance(item.get("story"), dict)
        ]
        story = None
        duplicate_retries = 0
        for attempt in range(1, 4):
            candidate = generate_story(topic, args.scenes, previous_stories=previous)
            duplicate = find_duplicate(candidate, history)
            if duplicate is None:
                story = candidate
                break
            duplicate_retries += 1
            print(
                f"NEAR_DUPLICATE_REJECTED attempt={attempt}/3 "
                f"similarity={duplicate['similarity']} title={duplicate['title']}"
            )
            previous.append(candidate)
        if story is None:
            raise RuntimeError(
                "UNIQUE_STORY_NOT_FOUND: model output remained a duplicate after 3 attempts; "
                "nothing was added to history."
            )

        validate_story(story, args.scenes)
        accuracy = story.get("scriptural_accuracy")
        if not isinstance(accuracy, dict):
            raise RuntimeError("SCRIPTURAL_REVIEW_MISSING: no scriptural accuracy report was returned.")
        if accuracy.get("status") != "AI_SOURCE_GROUNDED_PASS":
            raise RuntimeError(
                f"SCRIPTURAL_REVIEW_NOT_PASSED: {accuracy.get('status')!r}"
            )
        references = accuracy.get("references")
        claims = accuracy.get("claims_checked")
        if not isinstance(references, list) or not references:
            raise RuntimeError("SCRIPTURAL_REFERENCES_MISSING: no source references in the final story.")
        if not isinstance(claims, list) or not claims:
            raise RuntimeError("SCRIPTURAL_CLAIM_AUDIT_MISSING: no scene-by-scene claim audit.")

        # Append only after generation, Hindi review, scriptural review and
        # deterministic story validation have all completed successfully.
        history = append_story(history_path, history, story, category, topic)

        (out / "story.json").write_text(
            json.dumps(story, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (out / "narration.txt").write_text(
            build_narration(story), encoding="utf-8"
        )
        report = {
            "provider": "ollama",
            "model": os.getenv("OLLAMA_MODEL", "qwen2.5:7b"),
            "category": category,
            "category_label": category_label(category),
            "topic": topic,
            "story_title": story.get("title"),
            "scenes": len(story["scenes"]),
            "duplicate_retries": duplicate_retries,
            "scriptural_status": accuracy["status"],
            "scriptural_tradition": accuracy.get("tradition"),
            "source_reference_count": len(references),
            "claim_audit_count": len(claims),
            "history_entry_count": len(history),
            "review_warnings": story.get("review_warnings", []),
            "validation": {
                "exact_scene_count": len(story["scenes"]) == args.scenes,
                "scriptural_review_passed": accuracy["status"] == "AI_SOURCE_GROUNDED_PASS",
                "source_references_present": bool(references),
                "scene_claim_audit_present": bool(claims),
                "story_added_to_history_after_validation": True,
                "manual_story_substitution": False,
            },
        }
        (out / "validation-report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (out / "history-snapshot.json").write_text(
            json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print("OLLAMA_TEST=PASS")
        print(json.dumps(report, ensure_ascii=False, indent=2))
    except Exception as exc:
        (out / "error.txt").write_text(
            f"{type(exc).__name__}: {exc}\n", encoding="utf-8"
        )
        raise


if __name__ == "__main__":
    main()
