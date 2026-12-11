"""v2 against v1 (results/aggregate_sevenmodel): what must not change.
  Experiment 1: every per-model row (all seven models) and every row of exp1_all_metrics_long and the group intervals identical.
  Experiment 2: per-model rows of the six models other than Apertus identical.
Writes results/aggregate/v2_unchanged_checks.csv.    python v2_checks.py <main_repo>"""
import sys
from pathlib import Path
import pandas as pd

V1 = Path(sys.argv[1]) / "results/aggregate_sevenmodel"; V2 = Path("results/aggregate")
A = "EPFLiGHT/Apertus-70B-MeditronFO"


def cmp(f, drop_apertus):
    a, b = pd.read_csv(V2 / f), pd.read_csv(V1 / f)
    if drop_apertus:
        a, b = a[a.model_id != A], b[b.model_id != A]
    keys = [c for c in a.columns if not pd.api.types.is_numeric_dtype(a[c]) or pd.api.types.is_bool_dtype(a[c]) or c == "tau"]
    a, b = a.copy(), b.copy()
    for c in keys:
        if c != "tau" and not pd.api.types.is_bool_dtype(a[c]):
            a[c], b[c] = a[c].fillna("").astype(str), b[c].fillna("").astype(str)
    m = a.merge(b, on=keys, how="outer", suffixes=("_v2", "_v1"), indicator=True)
    vals = [c for c in a.columns if c not in keys]
    diff = max([(m[f"{v}_v2"] - m[f"{v}_v1"]).abs().max() for v in vals] + [0.0])
    return {"file": f, "models": "six (Apertus excluded)" if drop_apertus else "all seven", "rows_v2": len(a), "rows_v1": len(b),
            "unmatched_rows": int((m._merge != "both").sum()), "max_abs_difference": float(diff) if diff == diff else 0.0}


out = [cmp("per_model/exp1_per_model_axis_ci.csv", False), cmp("exp1_all_metrics_long.csv", False),
       cmp("five_model/axis_means_ci_exact_5m.csv", False), cmp("per_model/exp2_per_model_axis_ci.csv", True)]
t = pd.DataFrame(out); t.to_csv(V2 / "v2_unchanged_checks.csv", index=False); print(t.to_string(index=False))
bad = t[(t.unmatched_rows > 0) | (t.max_abs_difference > 1e-12)]
assert bad.empty, "a quantity that must not change did change"
