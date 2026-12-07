"""Run every audio file in eval/samples through the pipeline and save one Markdown file per sample.

Usage:
    python eval/run_samples.py                 # English summaries (for rating by a non-Hungarian speaker)
    python eval/run_samples.py --language Hungarian

Needs LLM_API_KEY / LLM_BASE_URL / LLM_MODEL like the app. Uses WHISPER_MODEL (e.g. large-v3).
Writes eval/samples/<name>.md with transcript, summary and action items.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from summarizer import summarize, to_markdown  # noqa: E402
from transcribe import DEFAULT_MODEL, transcribe  # noqa: E402

AUDIO = {".mp3", ".wav", ".m4a", ".ogg", ".webm", ".flac", ".opus"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--language", default="English", choices=["English", "Hungarian"])
    args = ap.parse_args()

    folder = ROOT / "eval" / "samples"
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in AUDIO)
    if not files:
        raise SystemExit(f"No audio files in {folder}")

    for path in files:
        t0 = time.time()
        transcript = transcribe(str(path), DEFAULT_MODEL)
        t_asr = time.time() - t0
        summary_md, actions_md = to_markdown(summarize(transcript, args.language))
        out = folder / f"{path.stem}.md"
        out.write_text(
            f"# {path.stem}\n\n"
            f"- Audio: `{path.name}`\n- Whisper model: `{DEFAULT_MODEL}` ({t_asr:.0f} s)\n"
            f"- Summary language: {args.language}\n\n"
            f"## Summary\n\n{summary_md}\n\n## Action items\n\n{actions_md}\n\n"
            f"## Transcript (Whisper)\n\n{transcript}\n",
            encoding="utf-8",
        )
        print(f"{path.name} -> {out.name} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
