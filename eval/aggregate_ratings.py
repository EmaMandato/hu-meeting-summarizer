"""Aggregate the human ratings in eval/ratings.csv into a summary table."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

CRITERIA = ["faithfulness", "coverage", "action_items", "readability"]
root = Path(__file__).resolve().parent.parent

df = pd.read_csv(root / "eval" / "ratings.csv").dropna(subset=CRITERIA)
if df.empty:
    raise SystemExit("ratings.csv has no complete rows yet.")
df["overall"] = df[CRITERIA].mean(axis=1)

table = df[CRITERIA + ["overall"]].agg(["mean", "std", "min", "max"]).round(2)
print(df[["sample_id"] + CRITERIA + ["overall"]].to_string(index=False))
print("\n", table.to_string())

out = root / "results"
out.mkdir(exist_ok=True)
(out / "human_rating.json").write_text(json.dumps(table.to_dict(), indent=2))
(out / "human_rating.md").write_text(table.to_markdown())
