# Frieren — Local Voice Assistant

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
- Select the Frieren character.

## Test TTS independently

```bash
curl -sS --fail --max-time 330 \
  http://127.0.0.1:8001/v1/audio/speech \
  -H 'Content-Type: application/json' \
  -d '{"input":"Come here, dear. There is no hurry. You can rest now.","voice":"clone","model":"tts-1"}' \
  -o /tmp/frieren-test.wav \
  -w '\nGeneration time: %{time_total}s\n' \
  && afplay /tmp/frieren-test.wav
```

## Notes

- Keep `shim.py`, `ref.wav`, and `ref_text.txt` in `~/Desktop/vaai`.
- Current TTS model: `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit`.
- Restart the shim after changing the reference transcript.
- Stop each server with `Ctrl+C`.
- Gemini requires internet access; TTS runs locally.
- The exact MLX environment name, SillyTavern installation path and configured port were not confirmed. Use your original working startup commands if they differ from the examples above.
