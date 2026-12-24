# Mytho-Merits

Hindi Hindu-mythology Shorts generator. Creates a vertical MP4 for manual download from GitHub Actions Artifacts. It does **not** upload to YouTube, use Google Drive, run n8n, or require a VPS.

## Production target
- 9:16, approximately 60 seconds, 10 scenes.
- Hindi narration and burned-in subtitles.
- Cinematic image motion throughout (FFmpeg camera moves, parallax-style layers/effects, transitions and atmospheric overlays).
- A deliberate 0–3 second hook, plus story-retention beats.
- Target estimated production spend ₹18; hard estimated spend cap ₹20 per reel.
- Character reference sheets and locked character descriptions for visual continuity.

## Important: consistency
The pipeline creates a character reference image and reuses it as a visual reference for scene generation where the selected fal model supports reference-image conditioning. Prompt anchors, seeds, palette and costume descriptions are also locked. This improves continuity but does not guarantee pixel-perfect identity; inspect the first rendered reel before scaling production.

## GitHub setup
Add these repository Actions secrets (never commit keys):
- `FAL_KEY`
- `SARVAM_API_KEY`
- `GROQ_API_KEY`

Optional repository variables:
- `GROQ_MODEL` (default: `llama-3.3-70b-versatile`)
- `FAL_IMAGE_MODEL` (default: `fal-ai/flux-2/dev`)
- `SARVAM_TTS_MODEL` (default: `bulbul:v2`)
- `MAX_BUDGET_INR` (default: `20`)

The workflow is manual-only. It will fail safely if secrets are missing. It will not run automatically on push and no paid generation is triggered by adding these files.

## First run
1. Add the three secrets in **Settings → Secrets and variables → Actions**.
2. Open **Actions → Generate Hindi Mythology Short → Run workflow**.
3. Enter a story topic (for example, `कर्ण ने अपना कवच-कुंडल क्यों दान किया?`).
4. Download the `mytho-merits-short` artifact from the completed run.

## Budget safety
The app estimates each provider call before starting and stops when the configured estimate would exceed ₹20. Provider billing can differ due to taxes, currency conversion, retries or provider-side charges; therefore the cap is an estimated-spend guard, not a guaranteed invoice cap. The workflow defaults to one image attempt per scene and no automatic expensive video generation.

## Local development
Python 3.11+, FFmpeg and the requirements in `requirements.txt` are needed.
```bash
pip install -r requirements.txt
python -m src.main --topic "अभिमन्यु चक्रव्यूह में कैसे फँसे?"
```

## Current limitations
- Generated character consistency is reference-assisted, not guaranteed. The first test must be visually reviewed.
- TTS endpoint/model availability and fal model input schema can change; the pipeline validates provider responses and preserves logs.
- Motion is cinematic image motion, not AI-generated video footage.
