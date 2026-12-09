# VAAI Voice Assistant

**Voice-Augmented AI assistant: cloud LLM reasoning with local, voice-cloned speech synthesis on Apple Silicon.**

Stack: Python, FastAPI, HTTPX, Uvicorn, Google Gemini, Qwen3-TTS, MLX Audio, SillyTavern

<img src="VAAI%20Hybrid%20AI%20Voice%20Assistant%20Diagram.png" alt="VAAI architecture diagram" width="100%">

## Overview

VAAI pairs a cloud language model (Google Gemini) with a locally hosted neural text-to-speech model (Qwen3-TTS, run through MLX Audio) to build a personalized, character-driven voice assistant. Speech is generated zero-shot from a short reference recording and its transcript, with no fine-tuning.

The piece of code in this repo is a small FastAPI adapter (`shim.py`) that exposes an OpenAI-compatible `/v1/audio/speech` endpoint. It forwards each request to the local MLX Audio server and injects the reference audio and transcript, so any OpenAI-compatible client (SillyTavern in this prototype) can use a cloned voice without knowing anything about the TTS backend.

It was built and tested on an Apple M1 Pro with 16 GB of unified memory.

## Architecture

```
SillyTavern ──► Gemini API                      (dialogue generation)
     │
     └────────► FastAPI adapter :8001           (shim.py)
                     │  adds ref_audio + ref_text, model config
                     ▼
                MLX Audio server :8000
                     │
                     ▼
                Qwen3-TTS 1.7B (8-bit)  ──►  WAV audio
```

| Layer | Component | Role |
|---|---|---|
| Conversation | Google Gemini via SillyTavern | Reasoning, dialogue, character conditioning |
| Middleware | FastAPI + HTTPX adapter (`shim.py`) | OpenAI-compatible endpoint, request translation, reference conditioning |
| Speech | Qwen3-TTS through MLX Audio | Local zero-shot voice cloning |

Because the adapter sits behind a standard HTTP API, the frontend and the TTS backend can be swapped independently.

## Results

Direct HTTP benchmarks against the adapter endpoint, isolating TTS from LLM and frontend time:

| Metric | Initial | Optimized |
|---|---:|---:|
| Reference audio duration | 136.14 s | 3.50 s |
| Request latency | 19.99 s | 6.24 s |
| Generated audio duration | 3.92 s | 4.80 s |
| Real-time factor (latency / audio) | 5.10 | 1.30 |

That is roughly a 69% latency reduction (about 3.2x faster). The main change was trimming the reference clip from over two minutes to 3.5 seconds, plus restarting the backend to clear stale state.

> These are preliminary single-run measurements, not statistically validated benchmarks. The two runs also changed more than one variable, so the individual effect of each change is not isolated.

Models evaluated under the 16 GB constraint: `Qwen3-TTS-12Hz-0.6B-Base-4bit` and `Qwen3-TTS-12Hz-1.7B-Base-8bit` (current).

## Setup

Requirements: macOS on Apple Silicon, Python 3.10+, [mlx-audio](https://github.com/Blaizzy/mlx-audio), `fastapi`, `uvicorn`, `httpx`, and a SillyTavern install with a Gemini API key.

```bash
pip install -r requirements.txt
```

You supply your own reference clip and transcript, which are not included in this repo:

- `ref.wav`: a short (about 3 to 5 s), clean, mono recording of the target voice
- `ref_text.txt`: the exact transcript of that clip

Only clone voices you have the right to use.

By default `shim.py` reads them from `~/Desktop/vaai/`. Override with environment variables: `VAAI_DIR`, `VAAI_REF_AUDIO`, `VAAI_REF_TEXT`, `VAAI_MODEL`, `VAAI_BACKEND_URL`.

See [`voice-assistant-runbook.md`](voice-assistant-runbook.md) for the full startup sequence, SillyTavern settings and a curl test.

Quick version:

```bash
# terminal 1: TTS backend
python -m mlx_audio.server --port 8000

# terminal 2: adapter
python -m uvicorn shim:app --port 8001
```

Then point SillyTavern's OpenAI-compatible TTS provider at `http://127.0.0.1:8001/v1/audio/speech`.

## Lessons learned

- Long reference audio caused large processing overhead and inconsistent voice. Short, clean references worked better.
- The reference transcript has to match the audio exactly, and the adapter must be restarted after changing it.
- Isolating the TTS endpoint with direct benchmarks made it much easier to tell frontend, middleware and model problems apart.

## Roadmap

Ideas, not implemented yet: streaming audio and sentence-level synthesis, running LLM generation and TTS concurrently, reference-conditioning cache, automated benchmarking, a native client.

## Status

Functional experimental prototype.

## License

MIT. See [LICENSE](LICENSE).
