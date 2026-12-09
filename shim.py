
import httpx
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import Response

BACKEND = "http://127.0.0.1:8000/v1/audio/speech"
MODEL = "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit"
REF_AUDIO = str(Path.home() / "Desktop/vaai/ref.wav")
REF_TEXT = (Path.home() / "Desktop/vaai/ref_text.txt").read_text().strip()

app = FastAPI()

@app.post("/v1/audio/speech")
async def speech(req: Request):
    body = await req.json()
    payload = {
        "model": MODEL,
        "input": body["input"],
        "ref_audio": REF_AUDIO,
        "ref_text": REF_TEXT,
        "response_format": "wav"
    }
    async with httpx.AsyncClient(timeout=300) as c:
        r = await c.post(BACKEND, json=payload)
    return Response(
        r.content,
        media_type=r.headers.get("content-type", "audio/wav"),
        status_code=r.status_code
    )
