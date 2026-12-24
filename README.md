# Mytho-Merits

Hindi Hindu-mythology Shorts generator. Creates a vertical MP4 for manual download from GitHub Actions Artifacts. It does **not** upload to YouTube, use Google Drive, run n8n, or require a VPS.

## Production target
- 9:16, approximately 60 seconds, 10 scenes.
- Hindi narration and burned-in Hindi scene captions.
- Cinematic image motion using FFmpeg zoom/pan with a stronger opening push-in.
- A deliberate 0–3 second hook, plus story-retention beats.
- Target estimated production spend ₹18; hard estimated spend cap ₹20 per reel.
- Character reference sheet, reference-conditioned scene generation, locked descriptions and repeatable seeds for visual continuity.

## Character consistency
The pipeline generates a reference sheet from a story-specific character bible, uploads it to fal storage, and supplies it as a visual reference to each scene generation request. It also locks facial, hair, costume, jewelry and palette descriptions and uses deterministic seeds. This should improve continuity, but AI image models can still drift between scenes. Review the first artifact before scaling; if the configured fal model rejects reference-image inputs, generation will stop rather than silently fall back to unconditioned images.

## GitHub setup
Add these repository Actions secrets (never commit keys):
- `FAL_KEY`
- `SARVAM_API_KEY`
- `GROQ_API_KEY`

Optional repository variables:
- `GROQ_MODEL` (default: `llama-3.3-70b-versatile`)
- `FAL_IMAGE_MODEL` (default: `fal-ai/flux-2/dev`)
- `SARVAM_TTS_MODEL` (default: `bulbul:v2`)

The workflow is manual-only. It will fail safely if secrets are missing. It will not run automatically on push and no paid generation is triggered by adding these files.

## First run
1. Add the three secrets in **Settings → Secrets and variables → Actions**.
2. Open **Actions → Generate Hindi Mythology Short → Run workflow**.
3. Enter a story topic (for example, `कर्ण ने अपना कवच-कुंडल क्यों दान किया?`).
4. Download the `mytho-merits-short` artifact from the completed run.

## Budget safety
The app estimates each provider call before starting and stops when the configured estimate would exceed ₹20. Current estimates are conservative placeholders based on the previous test assumptions: ₹1.40 per image (including one character reference), ₹2 for narration and ₹0.10 for LLM. Provider billing can differ due to taxes, currency conversion, model price changes, retries or provider-side charges; this is an estimated-spend guard, not a guaranteed invoice cap. No automatic retries or AI video generation are enabled.

## Local development
Python 3.11+, FFmpeg and the requirements in `requirements.txt` are needed.
```bash
pip install -r requirements.txt
python -m src.main --topic "अभिमन्यु चक्रव्यूह में कैसे फँसे?"
```

## Known validation needed
- First paid run must validate the exact fal model's `image_urls` reference input schema and output quality.
- Confirm Sarvam model/speaker settings against the account's enabled Bulbul model.
- Inspect Hindi subtitle font, speech timing and pronunciation.
- Character identity is reference-assisted, not guaranteed pixel-perfect.
