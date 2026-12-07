"""Hungarian speech-to-text with an off-the-shelf Whisper model (faster-whisper)."""
from __future__ import annotations

import os
from functools import lru_cache

from faster_whisper import WhisperModel

DEFAULT_MODEL = os.getenv("WHISPER_MODEL", "small")


def _device() -> tuple[str, str]:
    """Pick device and precision: GPU float16 if available, otherwise CPU int8."""
    try:
        import ctranslate2

        if ctranslate2.get_cuda_device_count() > 0:
            return "cuda", "float16"
    except Exception:
        pass
    return "cpu", "int8"


@lru_cache(maxsize=2)
def load_model(name: str = DEFAULT_MODEL) -> WhisperModel:
    device, compute_type = _device()
    return WhisperModel(name, device=device, compute_type=compute_type)


BACKEND = os.getenv("WHISPER_BACKEND", "local")  # "local" (faster-whisper) or "groq" (Whisper via API)


def transcribe_groq(path: str) -> str:
    """Same off-the-shelf Whisper large-v3, run on Groq's API (for the CPU-only Space)."""
    from openai import OpenAI

    client = OpenAI(api_key=os.getenv("GROQ_API_KEY") or os.getenv("LLM_API_KEY"),
                    base_url="https://api.groq.com/openai/v1")
    with open(path, "rb") as f:
        return client.audio.transcriptions.create(
            file=f,
            model=os.getenv("GROQ_WHISPER_MODEL", "whisper-large-v3"),
            language="hu",
            response_format="text",
        ).strip()


def transcribe(audio, model_name: str = DEFAULT_MODEL, vad: bool = True) -> str:
    """Transcribe Hungarian audio.

    `audio` is a file path or a 16 kHz mono float32 numpy array.
    With WHISPER_BACKEND=groq and a file path, Whisper runs on Groq's API instead of locally.
    """
    if BACKEND == "groq" and isinstance(audio, str):
        return transcribe_groq(audio)
    model = load_model(model_name)
    segments, _info = model.transcribe(
        audio,
        language="hu",
        task="transcribe",
        beam_size=5,
        vad_filter=vad,
    )
    return " ".join(seg.text.strip() for seg in segments).strip()
