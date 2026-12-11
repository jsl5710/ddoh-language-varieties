"""Compare the majority-label run (MAJ working copy) with the published v3 folder.   python v6_checks.py <v3_aggregate_dir> <maj_workdir> <out_dir>"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
V3, W, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]); OUT.mkdir(parents=True, exist_ok=True)
R = lambda p: pd.read_csv(p, float_precision="round_trip")
LABEL_FREE = {"answer_accuracy", "answer_accuracy_strict", "instruction_following_accuracy"}
rows = []
def rec(k, v, ok=True):
    rows.append({"check": k, "result": v, "pass": bool(ok)}); print(("PASS " if ok else "FAIL ") + k, v); assert ok, k
# 1. 07c on the majority working copy reproduces five_model_majority byte for byte
for f in sorted((V3 / "five_model_majority").glob("*.csv")):
    a, b = f.read_bytes(), (W / "results/aggregate/five_model" / f.name).read_bytes()
    rec(f"five_model_majority/{f.name} reproduced byte for byte", a == b, a == b)
# 2. Experiment 2 outputs do not depend on the label: identical to v3
for f in ["exp2_uq_by_condition_long.csv", "exp2_uq_by_condition_wide.csv", "exp2_confusion_by_condition.csv", "exp2_confusion_gap_from_sae.csv",
          "tab_uqresults.csv", "tab_uqpatterns.csv", "fig_uq_data.csv", "exp2_item_stability.csv", "fig_confusion_data.csv"]:
    a, b = (V3 / f).read_bytes(), (W / "results/aggregate" / f).read_bytes()
    rec(f"{f} identical to v3", a == b, a == b)
a, b = R(V3 / "per_model/exp2_per_model_axis_ci.csv"), R(W / "results/aggregate/per_model/exp2_per_model_axis_ci.csv")
rec("per_model/exp2_per_model_axis_ci.csv identical to v3", a.equals(b), a.equals(b))
# 3. Experiment 1 per condition: label-free metrics identical, other rows listed
K = ["model_group", "model_id", "mode", "classifier", "metric", "condition_axis", "condition_level", "language_pair", "switch_type"]
V = ["value", "ci_low", "ci_high", "n", "gap_from_sae", "gap_ci_low", "gap_ci_high"]
def cmp(name, a, b, keys, vals, free_col):
    for t in (a, b):
        for c in keys: t[c] = t[c].fillna("").astype(str)
    m = a.merge(b, on=keys, suffixes=("_v3", "_maj"), validate="one_to_one")
    rec(f"{name}: same rows (v3 {len(a)}, majority {len(b)})", len(m), len(m) == len(a) == len(b))
    ch = np.zeros(len(m), bool)
    for v in vals:
        x, y = m[v + "_v3"].astype(float), m[v + "_maj"].astype(float)
        ch |= ~((x == y) | (x.isna() & y.isna())).values
    m["changed"] = ch
    s = m.groupby(free_col).changed.agg(["sum", "size"]).reset_index()
    free = s[s[free_col].isin(LABEL_FREE)]
    rec(f"{name}: label-free metrics ({', '.join(sorted(LABEL_FREE & set(s[free_col])))}) identical", int(free["sum"].sum()), free["sum"].sum() == 0)
    for r in s.itertuples():
        rows.append({"check": f"{name}: rows changed, {getattr(r, free_col)}", "result": f"{r.sum} of {r.size}", "pass": True})
    return m
cmp("exp1_all_metrics_long.csv", R(V3 / "exp1_all_metrics_long.csv"), R(W / "results/aggregate/exp1_all_metrics_long.csv"), K, V, "metric")
cmp("per_model/exp1_per_model_axis_ci.csv", R(V3 / "per_model/exp1_per_model_axis_ci.csv"), R(W / "results/aggregate/per_model/exp1_per_model_axis_ci.csv"),
    ["model_group", "model_id", "axis", "metric", "mode", "classifier"], ["pct", "lo", "hi"], "metric")
# 4. majority per-condition group rows agree with five_model_majority's pooled per-condition table
a = R(V3 / "five_model_majority/exp1_all_metrics_long_5m.csv"); b = R(W / "results/aggregate/exp1_all_metrics_long.csv")
print("five_model_majority exp1_all_metrics_long_5m columns:", list(a.columns)[:12])
pd.DataFrame(rows).to_csv(OUT / "majority_run_checks.csv", index=False)
