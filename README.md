# Mytho-Merits

Hindi Hindu-mythology Shorts generator. It creates a vertical MP4 for manual download from GitHub Actions Artifacts. It does **not** upload to YouTube, use Google Drive, run n8n, or require a VPS.

## Story selection: 25 categories

The selector includes all 25 requested categories: Ganesha, Mahadev, Krishna, Rama, Hanuman, Parvati, Durga, Lakshmi, Saraswati, Kartikeya, Vishnu, Narasimha, Surya, Krishna's childhood, Shiva–Parvati, Ramayana, Mahabharata, Bhagavad Gita, Shiva Purana, Vishnu Purana, Bhagavata Purana, Garuda Purana, Devi Bhagavata, Samudra Manthan and devotee stories.

The source registry currently contains **54 source-anchored episode dossiers**, with at least two episode choices mapped to each category. Several episodes are intentionally shared across deity/epic categories when the source text supports that connection. Hanuman's Sanjeevani episode follows Valmiki Ramayana Yuddha-kāṇḍa 6.101 and distinguishes the four named herbs from the popular shorthand 'Sanjeevani Booti'. The selector prefers an episode not previously used in that category; after all choices have been used, it chooses the least-used episode.

Source registry:
- `src/source_library.py` contains category mappings, episode dossiers, textual traditions, chapter/section references, factual anchors and prohibited embellishments.
- `src/topic_catalog.py` exposes the category selector.
- `src/scriptural_validator.py` retrieves the exact episode dossier and blocks any topic that does not resolve to one unique dossier.

**Source-quality limitation:** the registry is source-anchored and AI-assisted; it is not a scholarly edition or a human scholar's certification. At generation time, the reviewer checks the stored passage summaries and factual guardrails; it does not fetch and collate the full primary text live. The URLs are reference anchors for human verification. It uses named translations and online text editions. Garuda Purana entries explicitly identify an abridged translation where applicable. Bhagavad Gita options are dialogue/teaching retellings, not separate action adventures. Different Puranas and regional traditions can tell the same episode differently; each dossier requires the model to stay within the named version. Human review remains appropriate before public release.

## Automatic story generation and quality gates

The story-only test pipeline runs with Ollama and does not require Groq, Fal or Sarvam credentials:
1. Choose one of the 25 categories.
2. Select the least-used eligible source episode, preferring episodes never used in that category.
3. Generate a Hindi story with 10 scenes, hook options, a character bible and narration.
4. Run the Hindi story review.
5. Run a separate source-grounded scriptural review against the selected dossier. The review must return a scene-by-scene claim audit; deterministic code rejects missing scene coverage, invalid statuses, malformed audit records or a rejected review.
6. Run deterministic story schema validation.
7. Compare against the complete story history. Exact or near duplicates (Jaccard token similarity threshold 0.72) are rejected and generation retries up to three times.
8. Only after all gates pass, append the story and its provenance metadata to history and upload the story JSON, narration and validation report as an artifact.

The source-grounded review can automatically repair a rejected draft once. If the second review does not pass, the pipeline stops. No story is manually rewritten or substituted outside the model pipeline.

### Story history and uniqueness

`data/story-history.json` is the append-only history store, persisted back to the repository by the GitHub Actions workflows. Each entry stores:
- selected category and source episode;
- story title and generated plot summary;
- character names;
- source tradition and passage references;
- story fingerprint and creation timestamp;
- the full validated story and scriptural review status.

The initial repository history also preserves five earlier Groq-generated artifacts. They are explicitly marked `LEGACY_UNVALIDATED`; their narration is retained only for duplicate detection and is never treated as scriptural evidence.

Duplicate checks run across categories, not just within the selected category. This is a practical duplicate-reduction system, not a mathematical guarantee that every possible retelling is unique. If three attempts remain too similar, generation stops before production image/voice rendering.

## Ollama story-only verification

Open **Actions → Test Ollama Story Generation → Run workflow**, select a category, and run it. The workflow installs Ollama, pulls `qwen2.5:7b`, runs unit tests, generates the story, performs Hindi and scriptural review, and uploads:
- `story.json`
- `narration.txt`
- `validation-report.json`
- `history-snapshot.json`

It uses no paid image or TTS provider. It is separate from the production MP4 workflow. The same workflow also runs on relevant code/test changes to catch regressions.

A successful unit-test run is not proof of live model generation. A successful model-generation run is not proof of scholarly accuracy. The validation report and actual artifact must be inspected before calling the end-to-end pipeline verified.

## Production video target

- 9:16, approximately 60 seconds, 10 scenes.
- Hindi narration and burned-in Hindi scene captions.
- Cinematic image motion using FFmpeg zoom/pan with a stronger opening push-in.
- A deliberate 0–3 second hook, plus story-retention beats.
- Target estimated production spend ₹18; hard estimated spend cap ₹20 per reel.

The separate production workflow remains manual-only and requires Groq, Fal and Sarvam credentials. **Do not run it as part of the Ollama story-only test.** No Fal or Sarvam call is made by the Ollama workflow.

## Production voice and narration

- Sarvam Bulbul model: `bulbul:v4-flash`
- Speaker: `nachiket_hi_devotional`
- Language: Hindi (`hi-IN`), speech sample rate: 24 kHz.
- The production Python pipeline calls Sarvam's REST TTS endpoint and saves WAV audio for the FFmpeg render pipeline.
- The speaker ID is a project setting; the first paid run must still verify that the ID is enabled for the account and supported by the selected model.

## Character consistency: honest limitation

The pipeline creates a detailed character bible for each story and repeats the exact facial, hair, costume, jewelry, body-proportion and color descriptions in every scene prompt. It also uses a controlled seed family and consistent visual direction.

True image-reference conditioning is **not enabled** in the ₹20 production path. Prompt consistency can improve continuity but cannot guarantee the same face in every image.

## GitHub setup

For the production MP4 workflow only, add these repository Actions secrets (never commit keys):
- `FAL_KEY`
- `SARVAM_API_KEY`
- `GROQ_API_KEY`

Optional repository variables:
- `GROQ_MODEL` (default: `openai/gpt-oss-120b`)
- `FAL_IMAGE_MODEL` (default: `fal-ai/flux-2`)
- `SARVAM_TTS_MODEL` (default: `bulbul:v4-flash`)
- `SARVAM_SPEAKER` (default: `nachiket_hi_devotional`)
- `SARVAM_SPEECH_SAMPLE_RATE` (default: `24000`)

The production workflow is manual-only. The Ollama story-only workflow is separate and requires no provider secrets.

## Budget safety

The production app estimates each provider call before starting and stops when the configured estimate would exceed ₹20. Current estimates are placeholders based on previous test assumptions: ₹1.40 per scene image, ₹2 for narration and ₹0.10 for LLM. At 10 scenes, this totals an estimated ₹16.10. Provider billing can differ; this is an estimated-spend guard, not a guaranteed invoice cap.

## Credentials

Provider credentials are supplied to GitHub Actions only through repository Actions secrets. The repository does not require a committed `.env` file or `.env.example`. The Ollama test uses a local Ollama server inside the GitHub runner and does not need an API key.

## Groq model note

The previous default `llama-3.3-70b-versatile` was retired for free/developer accounts by Groq on 2026-08-16. The production workflow defaults to `openai/gpt-oss-120b`. The Ollama test workflow uses `qwen2.5:7b` and does not call Groq.
