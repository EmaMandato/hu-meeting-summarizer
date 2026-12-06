"""WER of the Whisper model on 100 Hungarian utterances from Google FLEURS (test split).

Usage (Colab with GPU recommended):
    pip install -r requirements.txt -r eval/requirements-eval.txt
    python eval/wer_fleurs.py --model small --n 100

Outputs:
    results/wer_<model>.csv       one row per utterance (reference, hypothesis, errors)
    results/wer_<model>.json      corpus WER, CER, 95% bootstrap confidence interval
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import unicodedata
from pathlib import Path

import jiwer
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from transcribe import transcribe  # noqa: E402


def normalize(text: str) -> str:
    """Lowercase, drop punctuation, keep Hungarian letters (á é í ó ö ő ú ü ű), collapse spaces."""
    text = unicodedata.normalize("NFC", text).lower()
    text = re.sub(r"[^\w\s]", " ", text)
    text = text.replace("_", " ")
    return re.sub(r"\s+", " ", text).strip()


def bootstrap_wer(errors: np.ndarray, ref_words: np.ndarray, n_boot: int = 10_000, seed: int = 0):
    """95% CI of corpus WER by resampling utterances with replacement."""
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(errors), size=(n_boot, len(errors)))
    wers = errors[idx].sum(axis=1) / ref_words[idx].sum(axis=1)
    return float(np.percentile(wers, 2.5)), float(np.percentile(wers, 97.5))


def load_fleurs(n: int):
    from datasets import load_dataset

    ds = load_dataset("google/fleurs", "hu_hu", split="test", trust_remote_code=True)
    return ds.select(range(min(n, len(ds))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="small", help="Whisper size: tiny, base, small, medium, large-v3")
    ap.add_argument("--n", type=int, default=100)
    args = ap.parse_args()

    ds = load_fleurs(args.n)
    rows, t0 = [], time.time()
    for i, ex in enumerate(ds):
        audio = np.asarray(ex["audio"]["array"], dtype=np.float32)  # FLEURS is 16 kHz
        hyp = transcribe(audio, args.model, vad=False)
        ref_n, hyp_n = normalize(ex["transcription"]), normalize(hyp)
        out = jiwer.process_words(ref_n, hyp_n)
        errors = out.substitutions + out.deletions + out.insertions
        rows.append({
            "id": ex["id"], "reference": ref_n, "hypothesis": hyp_n,
            "ref_words": len(ref_n.split()), "errors": errors,
            "sub": out.substitutions, "del": out.deletions, "ins": out.insertions,
        })
        print(f"[{i + 1}/{len(ds)}] errors={errors}/{len(ref_n.split())}")

    errors = np.array([r["errors"] for r in rows])
    ref_words = np.array([r["ref_words"] for r in rows])
    wer = errors.sum() / ref_words.sum()
    lo, hi = bootstrap_wer(errors, ref_words)
    cer = jiwer.cer([r["reference"] for r in rows], [r["hypothesis"] for r in rows])
    summary = {
        "model": args.model, "dataset": "google/fleurs hu_hu test", "n_utterances": len(rows),
        "wer": round(float(wer), 4), "wer_95ci": [round(lo, 4), round(hi, 4)], "cer": round(float(cer), 4),
        "substitutions": int(sum(r["sub"] for r in rows)), "deletions": int(sum(r["del"] for r in rows)),
        "insertions": int(sum(r["ins"] for r in rows)), "seconds": round(time.time() - t0, 1),
    }

    out_dir = Path(__file__).resolve().parent.parent / "results"
    out_dir.mkdir(exist_ok=True)
    import csv

    with open(out_dir / f"wer_{args.model}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    (out_dir / f"wer_{args.model}.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
