"""Aggregate the human ratings in eval/ratings.csv (one row per sample and rater).

Prints and saves:
  - mean score per criterion (averaged over raters and samples)
  - per-sample mean of the raters
  - inter-rater agreement when there are two raters: exact agreement, agreement within ±1 and
    mean absolute difference, over the score pairs both raters gave (a blank cell = not rated)
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

CRITERIA = ["faithfulness", "coverage", "action_items", "readability"]
root = Path(__file__).resolve().parent.parent

df = pd.read_csv(root / "eval" / "ratings.csv").dropna(subset=CRITERIA, how="all")
if df.empty:
    raise SystemExit("ratings.csv has no ratings yet.")
df[CRITERIA] = df[CRITERIA].astype(float)  # half points (e.g. 3.5) and blanks allowed
df["overall"] = df[CRITERIA].mean(axis=1)  # mean of the criteria the rater scored
raters = sorted(df["rater"].unique())

lines = ["# Human rating of 5 summaries", "",
         f"Raters: {len(raters)} native Hungarian speakers; scale 1–5.", "",
         "## Mean score per criterion", "",
         "| | " + " | ".join(c.replace("_", " ").capitalize() for c in CRITERIA) + " | Overall |",
         "| --- " * (len(CRITERIA) + 2) + "|"]
for r in raters:
    m = df[df["rater"] == r][CRITERIA + ["overall"]].mean()
    lines.append(f"| Rater {r} | " + " | ".join("–" if pd.isna(v) else f"{v:.1f}" for v in m) + " |")
m = df[CRITERIA + ["overall"]].mean()
lines.append("| **All raters** | " + " | ".join(f"**{v:.1f}**" for v in m) + " |")

lines += ["", "## Per sample (mean of raters)", "",
          "| Sample | " + " | ".join(c.replace("_", " ").capitalize() for c in CRITERIA) + " | Overall |",
          "| --- " * (len(CRITERIA) + 2) + "|"]
for sid, g in df.groupby("sample_id"):
    v = g[CRITERIA + ["overall"]].mean()
    lines.append(f"| {sid} | " + " | ".join(f"{x:.1f}" for x in v) + " |")

agreement = {}
if len(raters) == 2:
    a = df[df["rater"] == raters[0]].set_index("sample_id")[CRITERIA]
    b = df[df["rater"] == raters[1]].set_index("sample_id")[CRITERIA]
    common = a.index.intersection(b.index)
    x, y = a.loc[common].to_numpy().ravel(), b.loc[common].to_numpy().ravel()
    both = ~(pd.isna(x) | pd.isna(y))
    diff = abs(x[both] - y[both])
    agreement = {
        "pairs": int(both.sum()), "exact": float((diff == 0).mean()), "within_1": float((diff <= 1).mean()),
        "mean_abs_diff": float(diff.mean()),
    }
    lines += ["", "## Inter-rater agreement", "",
              f"- Score pairs compared: {agreement['pairs']} (criteria scored by both raters)",
              f"- Exact agreement: {agreement['exact']:.0%}",
              f"- Agreement within ±1 point: {agreement['within_1']:.0%}",
              f"- Mean absolute difference: {agreement['mean_abs_diff']:.2f} points"]

notes = df.dropna(subset=["notes"])
if not notes.empty:
    lines += ["", "## Rater comments", ""]
    lines += [f"- **{r.sample_id} / {r.rater}:** {r.notes}" for r in notes.itertuples()]

out = root / "results"
out.mkdir(exist_ok=True)
(out / "human_rating.md").write_text("\n".join(lines), encoding="utf-8")
(out / "human_rating.json").write_text(json.dumps({"means": m.round(2).to_dict(), "agreement": agreement}, indent=2))
print("\n".join(lines))
