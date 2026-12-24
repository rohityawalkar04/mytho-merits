# Mytho-Merits

Hindi Hindu-mythology Shorts generator. Creates a vertical MP4 for manual download from GitHub Actions Artifacts. It does **not** upload to YouTube, use Google Drive, run n8n, or require a VPS.

## Production target
- 9:16, approximately 60 seconds, 10 scenes.
- Hindi narration and burned-in Hindi scene captions.
- Cinematic image motion using FFmpeg zoom/pan with a stronger opening push-in.
- A deliberate 0–3 second hook, plus story-retention beats.
- Target estimated production spend ₹18; hard estimated spend cap ₹20 per reel.

## Voice and narration
- Sarvam Bulbul model: `bulbul:v4-flash`
- Speaker: `nachiket_hi_devotional`
- Language: Hindi (`hi-IN`), speech sample rate: 24 kHz.
- The repository is Python-based, so it calls Sarvam's REST TTS endpoint and saves WAV audio for the existing FFmpeg render pipeline. This uses the same model, speaker, and sample-rate settings as the Node streaming example; it does not require adding the Node SDK or changing the project to JavaScript.
- The speaker ID is taken from the Sarvam code example supplied for this project. The first paid run must still verify that the ID is enabled for the account and supported by the selected model.

## Category selection and story uniqueness

The production workflow presents 25 selectable mythology categories (including Ganesha, Mahadev, Krishna, Rama, Hanuman, Ramayana and Mahabharata). The menu is a roadmap, not a claim that all 25 are ready for production: **only Krishna is currently enabled**, because only the Sudama and Govardhana episodes have curated source dossiers. Choosing any other category fails closed with a clear source-library message; it will not ask Groq to invent scriptural details. Add a category to `src/topic_catalog.py`'s `ENABLED_EPISODES` only after adding and reviewing its source dossier in `src/scriptural_validator.py`.

For an enabled category, the workflow selects the least-used curated episode from the persistent story history. Groq receives previous stories as context, and a deterministic fingerprint/Jaccard similarity check rejects exact or near duplicates (threshold 0.72) and retries up to three generations. The history is carried between serialized GitHub Actions runs using the Actions cache. This is a practical duplicate-reduction mechanism, not a mathematical guarantee that every possible retelling is unique. If three attempts remain too similar, generation stops before image/voice rendering.

## Scriptural accuracy gate (fail-closed)

Story creation is gated by a curated source dossier before any Groq generation tokens are spent. The current registry includes:
- Sudama and Krishna: Bhagavata Purana, Canto 10, chapters 10.80–10.81.
- Govardhana lifting: Bhagavata Purana, Canto 10, chapter 10.25.

After Groq drafts and the Hindi editor reviews a story, a separate Groq review pass checks scene claims against the selected dossier. The reviewer must produce a scene-by-scene claim audit; deterministic code rejects missing scene coverage, unsupported/contradicted final claims, invalid source statuses, or malformed audit records. It can automatically repair a rejected draft once; if the second check does not pass, the workflow stops before Fal images or Sarvam voice generation. The output JSON records the tradition, passage references, claims checked, corrections, and an explicit note that a textual religious tradition is not independent historical verification.

**Important limitation:** this is an AI-assisted comparison against curated source notes, not a scholarly certification or a guarantee against every interpretive difference. Topics without a reviewed dossier are deliberately blocked. Add a new topic only after its primary-text passages and factual anchors have been checked and added to `src/scriptural_validator.py`. Newly written dialogue is not treated as a verbatim scripture quotation.

## Character consistency: honest limitation
The pipeline creates a detailed character bible for each story and repeats the exact facial, hair, costume, jewelry, body-proportion and color descriptions in every scene prompt. It also uses a controlled seed family and consistent visual direction.

True image-reference conditioning is **not enabled** in the ₹20 production path. The FLUX.2 text-to-image endpoint used for budget control does not accept reference images; fal's reference-edit endpoint is priced significantly higher and is not included in the current budget path. So this approach improves consistency but cannot guarantee the same face in every image.

## GitHub setup
Add these repository Actions secrets (never commit keys):
- `FAL_KEY`
- `SARVAM_API_KEY`
- `GROQ_API_KEY`

Optional repository variables:
- `GROQ_MODEL` (default: `openai/gpt-oss-120b`)
- `FAL_IMAGE_MODEL` (default: `fal-ai/flux-2`)
- `SARVAM_TTS_MODEL` (default: `bulbul:v4-flash`)
- `SARVAM_SPEAKER` (default: `nachiket_hi_devotional`)
- `SARVAM_SPEECH_SAMPLE_RATE` (default: `24000`)

The workflow is manual-only. It will fail safely if secrets are missing. It will not run automatically on push and no paid generation is triggered by adding these files.

## First run
1. Add the three secrets in **Settings → Secrets and variables → Actions**.
2. Open **Actions → Generate Hindi Mythology Short → Run workflow**.
3. Enter a story topic (for example, `कर्ण ने अपना कवच-कुंडल क्यों दान किया?`).
4. Download the `mytho-merits-short` artifact from the completed run.

## Budget safety
The app estimates each provider call before starting and stops when the configured estimate would exceed ₹20. Current estimates are placeholders based on previous test assumptions: ₹1.40 per scene image, ₹2 for narration and ₹0.10 for LLM. At 10 scenes, this totals an estimated ₹16.10. Provider billing can differ; this is an estimated-spend guard, not a guaranteed invoice cap. No automatic retries or AI video generation are enabled.

## Credentials
Provider credentials are supplied to GitHub Actions only through repository Actions secrets. The repository does not require a committed `.env` file or `.env.example`. For local development, export the required environment variables in your shell without committing them.

## Groq model note
The previous default `llama-3.3-70b-versatile` was retired for free/developer accounts by Groq on 2026-08-16. The workflows now default to `openai/gpt-oss-120b`. If a repository Actions variable named `GROQ_MODEL` already exists, update it to `openai/gpt-oss-120b` or remove it so the new default applies.

## First-run validation needed
- Confirm the selected fal image model is enabled for the account and validate generated image quality.
- Verify `nachiket_hi_devotional` is accepted by the account's `bulbul:v4-flash` TTS endpoint.
- Inspect Hindi subtitle font, narration pronunciation and timing.
- Character identity is prompt-constrained, not guaranteed pixel-perfect.
