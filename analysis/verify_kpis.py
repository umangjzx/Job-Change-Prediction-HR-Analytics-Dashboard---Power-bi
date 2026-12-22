"""Recompute the dashboard's numbers from the data stored inside the .pbix (no Power BI needed).

    pip install -r requirements-analysis.txt
    python analysis/verify_kpis.py        # prints a summary and writes results/verified_kpis.json
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from pbixray import PBIXRay

ROOT = Path(__file__).resolve().parents[1]
PBIX = next(ROOT.glob("*.pbix"))
TABLE = "aug_train"


def load(path: Path = PBIX) -> pd.DataFrame:
    df = PBIXRay(str(path)).get_table(TABLE)
    df["target"] = df["target"].astype(float)
    return df


def switch_pct(df: pd.DataFrame, by: str) -> dict:
    g = df.groupby(by, dropna=False)["target"].agg(["size", "mean"])
    return {str(k): {"candidates": int(v["size"]), "switch_pct": round(100 * float(v["mean"]), 1)} for k, v in g.iterrows()}


def kpis(df: pd.DataFrame) -> dict:
    return {"total_candidates": int(len(df)), "job_switchers": int(df["target"].sum()), "non_switchers": int((1 - df["target"]).sum()),
            "switch_pct": round(100 * float(df["target"].mean()), 2), "avg_training_hours": round(float(pd.to_numeric(df["training_hours"]).mean()), 2),
            "avg_city_development_index": round(float(pd.to_numeric(df["city_development_index"]).mean()), 3)}


def insights(df: pd.DataFrame) -> dict:
    out = {c: switch_pct(df, c) for c in ["relevent_experience", "education_level", "enrolled_university", "company_size", "company_type",
                                          "last_new_job", "gender"]}
    cdi = pd.to_numeric(df["city_development_index"])
    q = pd.qcut(cdi, 4, duplicates="drop")
    out["city_development_index_quartile"] = {f"{i.left:.3f}-{i.right:.3f}": {"candidates": int(v["size"]), "switch_pct": round(100 * float(v["mean"]), 1)}
                                              for i, v in df.groupby(q, observed=True)["target"].agg(["size", "mean"]).iterrows()}
    out["correlation_with_target"] = {"city_development_index": round(float(cdi.corr(df["target"])), 3),
                                      "training_hours": round(float(pd.to_numeric(df["training_hours"]).corr(df["target"])), 3)}
    unknown = lambda col: df[col] == "Unknown"  # noqa: E731  (blanks were filled with "Unknown" in Power Query)
    out["unknown_company_info"] = {"rows_pct": round(100 * float((unknown("company_size") | unknown("company_type")).mean()), 1),
                                   "switch_pct": round(100 * float(df[unknown("company_size") | unknown("company_type")]["target"].mean()), 1),
                                   "known_switch_pct": round(100 * float(df[~(unknown("company_size") | unknown("company_type"))]["target"].mean()), 1)}
    return out


def run() -> dict:
    df = load()
    return {"rows": int(len(df)), "kpis": kpis(df), "insights": insights(df)}


if __name__ == "__main__":
    r = run()
    with open(ROOT / "results" / "verified_kpis.json", "w", encoding="utf-8", newline="\n") as f:  # LF on every OS, so CI can diff it
        f.write(json.dumps(r, indent=2) + "\n")
    print(json.dumps(r["kpis"], indent=2))
    print(r["insights"]["correlation_with_target"], r["insights"]["unknown_company_info"])
