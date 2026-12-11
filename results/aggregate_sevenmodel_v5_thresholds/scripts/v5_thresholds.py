"""Follow-up (2026-12-03): Experiment 2 trust flag at tau 0.95 and 0.99, added to the existing 0.6 / 0.8 / 0.9 rows. No rerun of any
model: the stored Experiment 2 generations of the v3 working copy (rule-filtered), read exactly as scripts/06b_confusion.py does, with the
same functions (dlsd.confusion.confusion_table, paired_gaps, figure_data), seed 13 and 1,000 resamples.
Every interval is seeded per cell, so adding thresholds cannot move an existing row; this is checked: the recomputed 0.6 / 0.8 / 0.9 rows
must equal the published v3 rows exactly, and every line of each v3 CSV must appear unchanged in the new CSV.
Also: per estimator and model on SAE, the share of answers with confidence >= 0.95 and >= 0.99.
    python v5_thresholds.py <v3_aggregate_dir>"""
import glob, sys
from pathlib import Path
import numpy as np
import pandas as pd
import yaml
sys.path.insert(0, "src")
from dlsd.analysis import N_BOOT, SEED, bootstrap_ci  # noqa: E402
from dlsd.confusion import RATES, confusion_table, figure_data, paired_gaps  # noqa: E402
from dlsd.io import read_jsonl, to_long, write_table  # noqa: E402
from dlsd.uq import apply_verbalized  # noqa: E402

V3 = Path(sys.argv[1]); OUT = Path("results/aggregate_v5"); OUT.mkdir(parents=True, exist_ok=True)
cfg = yaml.safe_load(open("configs/experiment.yaml")); tau0 = cfg["uncertainty"]["overconfident_threshold"]
assert tau0 == 0.8 and SEED == 13 and N_BOOT == 1000
OLD = [tau0, 0.6, 0.9]; NEW = [0.95, 0.99]; TAUS = OLD + NEW            # 06b order, new thresholds appended
EST = ["conf_prob", "conf_verbalized", "conf_sampling"]
keys = ["model_group", "model_id", "condition_axis", "condition_level", "language_pair"]

df = pd.DataFrame(read_jsonl("results/raw/generations_exp2.jsonl"))
regen = [r for f in sorted(glob.glob("results/raw/verbalized_exp2*.jsonl")) for r in read_jsonl(f)]
df, n_missing_raw = apply_verbalized(df, regen)
assert df.model_id.nunique() == 7 and not df.model_id.str.contains("meditron-7b", case=False).any()

meta = {"experiment": "exp2_confusion", "positive_class": "correct answer", "flag": "confidence >= tau", "primary_tau": tau0,
        "sensitivity_taus": [0.6, 0.9] + NEW, "bootstrap_resamples": N_BOOT, "bootstrap_seed": SEED, "low_n_rule": "n_correct or n_wrong below 10",
        "added": "2026-11-15, after the run; exploratory beyond the section 6.3 measures; tau 0.95 and 0.99 added 2026-12-03 (v5)",
        "verbalized_rows_without_raw": n_missing_raw, "flag_unparseable": "Meditron-7B conf_verbalized (not in the seven-model set)"}

# 1. per condition (06b), all five thresholds
wide = confusion_table(df, keys, EST, TAUS, N_BOOT, SEED)
id_cols = keys + ["estimator", "tau", "n", "n_correct", "n_wrong", "low_n", "flag_unparseable"]
long = to_long(wide, id_cols, list(RATES))
ci = {m: wide[keys + ["estimator", "tau", m + "_ci_low", m + "_ci_high"]].rename(columns={m + "_ci_low": "ci_low", m + "_ci_high": "ci_high"}).assign(metric=m) for m in RATES}
long = long.merge(pd.concat(ci.values()), on=keys + ["estimator", "tau", "metric"], how="left")
gaps = paired_gaps(df, ["condition_axis", "condition_level", "language_pair"], EST, TAUS)
fig = pd.concat([figure_data(wide, t) for t in [tau0] + NEW], ignore_index=True)

checks = []
def same(name, new, pub_name, on, vals, taus_old):
    pub = pd.read_csv(V3 / f"{pub_name}.csv", float_precision="round_trip")
    assert set(pub.tau.round(2)) == set(taus_old), (name, set(pub.tau))
    a = new[new.tau.round(2).isin(taus_old)].copy()
    assert len(a) == len(pub), (name, len(a), len(pub))
    for t in (a, pub):
        for c in on:
            if c in t:
                t[c] = t[c].fillna("").astype(str)
        t["tau"] = t["tau"].round(2).astype(str)
    m = pub.merge(a, on=on, suffixes=("_pub", ""), validate="one_to_one")
    assert len(m) == len(pub)
    dmax = 0.0
    for v in vals:
        x, y = m[v + "_pub"].astype(float), m[v].astype(float)
        assert (x.isna() == y.isna()).all(), (name, v)
        dmax = max(dmax, float(np.nanmax(np.abs(x - y))) if x.notna().any() else 0.0)
    assert dmax == 0.0, (name, dmax)
    checks.append({"file": pub_name, "existing_rows": len(pub), "rows_matched": len(m), "max_abs_diff": dmax, "nan_pattern_equal": True})

same("cond", long, "exp2_confusion_by_condition", keys + ["estimator", "tau", "metric", "n", "n_correct", "n_wrong", "low_n", "flag_unparseable"], ["value", "ci_low", "ci_high"], {0.6, 0.8, 0.9})
same("gap", gaps, "exp2_confusion_gap_from_sae", ["condition_axis", "condition_level", "language_pair", "model_id", "model_group", "estimator", "tau", "metric", "n_pairs", "low_n", "flag_unparseable"],
     ["value", "sae_value", "gap", "gap_ci_low", "gap_ci_high"], {0.6, 0.8, 0.9})
same("fig", fig, "fig_confusion_data", ["model_group", "estimator", "group", "n_cells", "incl_flagged", "tau"], list(RATES), {0.8})

# write: existing rows first in their published order and form, new rows appended
def write(name, new, extra_meta):
    pub = pd.read_csv(V3 / f"{name}.csv", float_precision="round_trip")
    add = new[new.tau.round(2).isin(NEW)][list(pub.columns)]
    out = pd.concat([pub, add], ignore_index=True)
    write_table(out, name, meta | extra_meta, out_dir=OUT)
    old_lines = (V3 / f"{name}.csv").read_text().splitlines()
    new_lines = (OUT / f"{name}.csv").read_text().splitlines()
    assert new_lines[:len(old_lines)] == old_lines, f"{name}: existing lines changed"
    checks.append({"file": name + ".csv (text)", "existing_rows": len(old_lines) - 1, "rows_matched": len(old_lines) - 1, "max_abs_diff": 0.0,
                   "nan_pattern_equal": True, "rows_added": len(add)})
    return add
a1 = write("exp2_confusion_by_condition", long, {})
a2 = write("exp2_confusion_gap_from_sae", gaps, {"pairing": "items with a non-null confidence in both conditions of the same model; joint item resample (analysis.gap_ci)"})
a3 = write("fig_confusion_data", fig, {"note": "mean over the conditions of each axis (and over the models of the group); primary tau 0.8 as published, tau 0.95 and 0.99 added; incl_flagged False drops the flag_unparseable cells (none in the seven-model set)"})

# 2. SAE share of answers with confidence >= 0.95 and >= 0.99
rows = []
sae = df[df.condition_axis == "baseline"]
for est in EST:
    d = sae.dropna(subset=[est])
    for (grp, mid), g in d.groupby(["model_group", "model_id"]):
        c = g[est].values.astype(float); r = {"model_group": grp, "model_id": mid, "estimator": est, "n": len(c)}
        for t in NEW:
            v, lo, hi = bootstrap_ci((c >= t).astype(float), np.mean, N_BOOT, SEED)
            r |= {f"n_ge_{t}": int((c >= t).sum()), f"share_ge_{t}": v, f"ci_low_{t}": lo, f"ci_high_{t}": hi}
        rows.append(r)
sh = pd.DataFrame(rows)
gm = sh.groupby(["model_group", "estimator"])[[f"share_ge_{t}" for t in NEW]].mean().reset_index()
ga = sh.groupby("estimator")[[f"share_ge_{t}" for t in NEW]].mean().reset_index().assign(model_group="all")
gm = pd.concat([gm, ga], ignore_index=True).assign(model_id=lambda x: "group:" + x.model_group, n=np.nan)
sh = pd.concat([sh, gm[[c for c in sh.columns if c in gm.columns]]], ignore_index=True)
write_table(sh, "exp2_sae_share_high_confidence", {"note": "SAE only; share of answers (non-null confidence) with confidence >= tau; 95% item-bootstrap interval, seed 13; group rows are unweighted means over models"}, out_dir=OUT)
pd.DataFrame(checks).to_csv(OUT / "v5_unchanged_checks.csv", index=False)
print(pd.DataFrame(checks).to_string(index=False))
print("rows added:", len(a1), len(a2), len(a3))
print(sh.round(3).to_string(index=False))
f = a3[a3.incl_flagged].pivot_table(index=["model_group", "estimator", "group"], columns="tau", values=["tpr", "fpr"]).round(3)
print(f.to_string())
