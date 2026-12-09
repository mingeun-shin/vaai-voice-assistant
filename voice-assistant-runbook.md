# VAAI — Local Voice Assistant Runbook

## Start the servers

Open three separate Terminal tabs. Keep them running while using the assistant.

### 1. MLX Audio (port 8000)

Activate the Python environment where MLX Audio is installed, then run:

```bash
python -m mlx_audio.server --port 8000
```

### 2. TTS adapter (port 8001)

```bash
cd ~/Desktop/vaai
python -m uvicorn shim:app --port 8001
```

### 3. SillyTavern (port 8000 by default; use your configured port)

From your existing SillyTavern installation directory:

```bash
./start.sh
```

Open the browser URL printed by SillyTavern. If it conflicts with MLX Audio on port 8000, use your existing non-conflicting SillyTavern port (or configure one in its `config.yaml`).

## SillyTavern settings

- Chat completion: Google Gemini (existing API key and model).
- TTS provider: OpenAI Compatible.
- TTS endpoint: `http://127.0.0.1:8001/v1/audio/speech`.
- Voice: `clone`; enable automatic generation.
- Select your character card.

## Test TTS independently

```bash
curl -sS --fail --max-time 330 \
  http://127.0.0.1:8001/v1/audio/speech \
  -H 'Content-Type: application/json' \
  -d '{"input":"Hello there. This is a test of the local voice assistant.","voice":"clone","model":"tts-1"}' \
  -o /tmp/vaai-test.wav \
  -w '\nGeneration time: %{time_total}s\n' \
  && afplay /tmp/vaai-test.wav
```

## Notes

- By default `shim.py` reads `ref.wav` and `ref_text.txt` from `~/Desktop/vaai`. Override with env vars: `VAAI_DIR`, `VAAI_REF_AUDIO`, `VAAI_REF_TEXT`, `VAAI_MODEL`, `VAAI_BACKEND_URL`.
- Current TTS model: `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit`.
- Restart the shim after changing the reference transcript.
- Stop each server with `Ctrl+C`.
- Gemini requires internet access; TTS runs locally.
- The exact MLX environment name, SillyTavern installation path and configured port were not confirmed. Use your original working startup commands if they differ from the examples above.
