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


def transcribe(audio, model_name: str = DEFAULT_MODEL, vad: bool = True) -> str:
    """Transcribe Hungarian audio.

    `audio` is a file path or a 16 kHz mono float32 numpy array.
    """
    model = load_model(model_name)
    segments, _info = model.transcribe(
        audio,
        language="hu",
        task="transcribe",
        beam_size=5,
        vad_filter=vad,
    )
    return " ".join(seg.text.strip() for seg in segments).strip()
