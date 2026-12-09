import os
from pathlib import Path

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import Response

# Config is read from environment variables; defaults match the original setup.
BASE_DIR = Path(os.environ.get("VAAI_DIR", Path.home() / "Desktop/vaai"))
BACKEND = os.environ.get("VAAI_BACKEND_URL", "http://127.0.0.1:8000/v1/audio/speech")
MODEL = os.environ.get("VAAI_MODEL", "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit")
REF_AUDIO = os.environ.get("VAAI_REF_AUDIO", str(BASE_DIR / "ref.wav"))
REF_TEXT = Path(os.environ.get("VAAI_REF_TEXT", BASE_DIR / "ref_text.txt")).read_text().strip()

app = FastAPI()


@app.post("/v1/audio/speech")
async def speech(req: Request):
    body = await req.json()
    payload = {
        "model": MODEL,
        "input": body["input"],
        "ref_audio": REF_AUDIO,
        "ref_text": REF_TEXT,
        "response_format": "wav",
    }
    async with httpx.AsyncClient(timeout=300) as c:
        r = await c.post(BACKEND, json=payload)
    return Response(
        r.content,
        media_type=r.headers.get("content-type", "audio/wav"),
        status_code=r.status_code,
    )
