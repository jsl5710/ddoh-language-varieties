"""Seven-model check of the inter-sentential matrix-language rule (paper, Section 4.5 and Appendix A).

Compares pooled code-switching gaps from SAE computed without the rule (BEFORE) and with it (AFTER), both from the
same code, for the seven analyzed models. Experiment 1: every metric in exp1_all_metrics_long, mean gap over the nine
conditions of each matrix language, per group (all, general, medical), mode and classifier. Experiment 2: per-model
gaps from SAE in exp2_uq_by_condition_long, averaged over the models of each group and the conditions of each matrix
language, per estimator and metric. Aggregates only.
    python scripts/rule_check_sevenmodel.py <BEFORE_aggregate_dir> <AFTER_aggregate_dir> <out_dir>"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

B, A, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
CS = ["codeswitch", "codeswitch_native"]
K = ["model_id", "mode", "classifier", "metric", "condition_axis", "condition_level", "language_pair", "switch_type"]

o, r = pd.read_csv(B / "exp1_all_metrics_long.csv"), pd.read_csv(A / "exp1_all_metrics_long.csv")
m = o.merge(r, on=K, suffixes=("_before", "_after"))
m = m[m.condition_axis.isin(CS) & m.model_id.str.startswith("group:")]
e1 = m.groupby(["model_id", "mode", "classifier", "metric", "condition_axis"], dropna=False)[["gap_from_sae_before", "gap_from_sae_after"]].mean().reset_index()

def exp2(d):
    x = pd.read_csv(d / "exp2_uq_by_condition_long.csv")
    x = x[x.model_id != "epfl-llm/meditron-7b"]
    sae = x[x.condition_axis == "baseline"][["model_id", "estimator", "metric", "value"]].rename(columns={"value": "sae"})
    c = x[x.condition_axis.isin(CS)].merge(sae, on=["model_id", "estimator", "metric"])
    c["gap"] = c.value - c.sae
    parts = []
    for g, sel in (("all", c), ("general", c[c.model_group == "general"]), ("medical", c[c.model_group == "medical"])):
        parts.append(sel.groupby(["estimator", "metric", "condition_axis"]).gap.mean().rename(g))
    return pd.concat(parts, axis=1).stack().rename("gap")

e2 = pd.concat([exp2(B).rename("gap_from_sae_before"), exp2(A).rename("gap_from_sae_after")], axis=1).reset_index()
e2 = e2.rename(columns={"level_3": "group"})
for d in (e1, e2):
    d["sign_changed"] = np.sign(d.gap_from_sae_before.round(6)) * np.sign(d.gap_from_sae_after.round(6)) < 0
e1.round(6).to_csv(OUT / "exp1_pooled_gaps_before_after.csv", index=False)
e2.round(6).to_csv(OUT / "exp2_pooled_gaps_before_after.csv", index=False)
print(f"Experiment 1: {len(e1)} pooled gaps, {int(e1.sign_changed.sum())} change sign")
print(f"Experiment 2: {len(e2)} pooled gaps, {int(e2.sign_changed.sum())} change sign")
print(e2[e2.sign_changed].round(4).to_string(index=False))
