"""Readable WER report from results/wer_<model>.csv files.

Usage:
    python eval/report_wer.py                     # compares small vs large-v3
    python eval/report_wer.py --models small medium large-v3

Writes results/wer_report.md (renders as tables on GitHub).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

RESULTS = Path(__file__).resolve().parent.parent / "results"


def cell(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def load(model: str) -> pd.DataFrame:
    df = pd.read_csv(RESULTS / f"wer_{model}.csv")
    df["utt_wer"] = df["errors"] / df["ref_words"]
    return df


def paired_bootstrap(e_a, e_b, ref, n_boot=10_000, seed=0):
    """95% CI of the corpus-WER difference A - B, resampling the same utterances for both."""
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(ref), size=(n_boot, len(ref)))
    diff = (e_a[idx].sum(1) - e_b[idx].sum(1)) / ref[idx].sum(1)
    return float(np.percentile(diff, 2.5)), float(np.percentile(diff, 97.5)), float((diff <= 0).mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["small", "large-v3"])
    ap.add_argument("--examples", type=int, default=8)
    args = ap.parse_args()

    frames = {m: load(m) for m in args.models}
    lines = ["# WER report – Google FLEURS Hungarian (test, 100 utterances)", ""]

    # 1. Summary table
    lines += ["## Summary", "",
              "| Model | WER | 95% CI | CER | Substitutions | Deletions | Insertions | Time (s) |",
              "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for m in args.models:
        s = json.loads((RESULTS / f"wer_{m}.json").read_text())
        lo, hi = s["wer_95ci"]
        lines.append(f"| {m} | {s['wer']:.1%} | {lo:.1%}–{hi:.1%} | {s['cer']:.1%} | "
                     f"{s['substitutions']} | {s['deletions']} | {s['insertions']} | {s['seconds']} |")
    lines.append("")

    # 2. Paired comparison of first vs last model
    a, b = args.models[0], args.models[-1]
    # FLEURS repeats the same sentence id for different speakers, so align by row position
    # (both CSVs come from the same ordered selection of the test split).
    da, db = frames[a].reset_index(drop=True), frames[b].reset_index(drop=True)
    if len(da) != len(db) or not (da["id"].to_numpy() == db["id"].to_numpy()).all():
        raise SystemExit("The two CSVs do not contain the same utterances in the same order.")
    ref = da["ref_words"].to_numpy()
    ea, eb = da["errors"].to_numpy(), db["errors"].to_numpy()
    lo, hi, p = paired_bootstrap(ea, eb, ref)
    diff = (ea.sum() - eb.sum()) / ref.sum()
    better, worse = int((eb < ea).sum()), int((eb > ea).sum())
    same = len(da) - better - worse
    lines += [f"## Paired comparison: {a} vs {b}", "",
              f"- WER difference ({a} − {b}): **{diff:.1%}**, 95% paired bootstrap CI {lo:.1%}–{hi:.1%}.",
              f"- Share of bootstrap samples where {b} is not better: {p:.4f}.",
              f"- Per utterance: {b} better on {better}, worse on {worse}, equal on {same} of {len(da)}.",
              ""]

    # 3. Distribution of per-utterance WER
    lines += ["## Per-utterance WER distribution", "",
              "| Model | Median | 75th percentile | Max | Utterances with WER = 0 |",
              "| --- | --- | --- | --- | --- |"]
    for m, df in frames.items():
        w = df["utt_wer"]
        lines.append(f"| {m} | {w.median():.1%} | {w.quantile(0.75):.1%} | {w.max():.1%} | {(w == 0).sum()} |")
    lines.append("")

    # 4. Worst utterances for the first model, with the other model's output
    lines += [f"## Hardest utterances (highest WER for {a})", "",
              f"| # | Reference | {a} | {b} | WER {a} | WER {b} |",
              "| --- | --- | --- | --- | --- | --- |"]
    worst = da.assign(w=da["errors"] / da["ref_words"]).sort_values("w", ascending=False).head(args.examples)
    for i, (pos, row) in enumerate(worst.iterrows(), 1):
        rb = db.loc[pos]
        lines.append(f"| {i} | {cell(row['reference'])} | {cell(row['hypothesis'])} | {cell(rb['hypothesis'])} | "
                     f"{row['errors'] / row['ref_words']:.0%} | {rb['errors'] / rb['ref_words']:.0%} |")
    lines.append("")

    out = RESULTS / "wer_report.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:20]))
    print(f"\nFull report: {out}")


if __name__ == "__main__":
    main()
