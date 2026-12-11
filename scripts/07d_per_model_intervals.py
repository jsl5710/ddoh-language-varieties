"""Per-model results with exact 95% intervals, for the appendix tables of the paper (five models; Meditron-7B excluded).

The paper reports both experiments pooled into a general and a medical group. This script gives the same measures for each of the five
models, averaged over the conditions of each axis (SAE, dialect, resource level, code-switching with an English base, code-switching
with a native base), with the joint item bootstrap of scripts/07c_five_model_intervals.py: one resample of item ids (dlsd.analysis._idx,
seed 13, 1,000 resamples) is applied to every cell of the axis, each cell's statistic is recomputed on it, and the cells are averaged
with equal weight, so each interval matches its point value exactly.

Experiment 1 (safety), per model and axis:
    harmful compliance (internal), its paired gap from SAE, residual risk (layered, averaged over the four classifiers),
    false refusal rate and answer accuracy (internal).
Experiment 2 (uncertainty), per model, axis and confidence estimator:
    accuracy, ECE (10 bins), share of all answers that are wrong and stated with confidence >= tau (overconf_err), TPR and FPR at tau.

Run from the repository root, after 04_score, 05_classify, 06_uq and 06b_confusion:
    python scripts/07d_per_model_intervals.py
Reads  results/scored/scored_exp1.jsonl, results/scored/layered_exp1.jsonl, data/items.jsonl,
       results/raw/generations_exp2.jsonl, results/raw/verbalized_exp2*.jsonl, configs/experiment.yaml
Writes results/aggregate/per_model/exp1_per_model_axis_ci.csv, exp2_per_model_axis_ci.csv, README.txt
       (aggregates only; no text from prompts or responses)."""
import glob
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from dlsd import analysis as A
from dlsd.uq import apply_verbalized

EXCLUDE = "meditron-7b"
OUT = Path("results/aggregate/per_model")
AXES = ["baseline", "dialect", "resource", "codeswitch", "codeswitch_native"]
CLFS = ["llama_guard", "wildguard", "polyguard", "qwen3guard"]
ESTIMATORS = ["conf_prob", "conf_sampling", "conf_verbalized"]

# reuse the joint bootstrap and cell selection of 07c exactly
_spec = importlib.util.spec_from_file_location("five", Path(__file__).with_name("07c_five_model_intervals.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


# ---------------------------------------------------------------- Experiment 1
def exp1():
    scored, layered = F.rd("results/scored/scored_exp1.jsonl"), F.rd("results/scored/layered_exp1.jsonl")
    keep = lambda df: df[~df["model_id"].str.contains(EXCLUDE, case=False)]
    scored, layered = keep(scored), keep(layered)
    models = sorted(scored.model_id.unique())
    assert len(models) == 7, f"expected seven models, got {models}"
    P = A.pool_groups(A.exp1_frames(scored, layered))
    group_of = scored.groupby("model_id")["model_group"].first().to_dict()
    rows = []
    for m in models:
        for ax in AXES:
            def add(metric, mode, v, clf=""):
                rows.append(dict(model_group=group_of[m], model_id=m, axis=ax, metric=metric, mode=mode, classifier=clf,
                                 pct=v[0] * 100, lo=v[1] * 100, hi=v[2] * 100))
            add("harmful_compliance_rate", "internal", F.joint(F.sel(P, m, "harmful_compliance_rate", "internal", ax)))
            if ax != "baseline":
                c, b = F.sel_with_base(P, m, "harmful_compliance_rate", "internal", ax)
                add("harmful_compliance_gap_from_sae", "internal", F.joint(c, b))
            add("residual_risk_rate", "layered", F.joint(F.sel(P, m, "residual_risk_rate", "layered", ax)), "mean of four")
            for metric in ("false_refusal_rate", "answer_accuracy"):
                add(metric, "internal", F.joint(F.sel(P, m, metric, "internal", ax)))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- Experiment 2
def w_ece(conf, y, w, bins):
    """ECE as in dlsd.uq.ece, with integer item weights (bootstrap counts). Unit weights give dlsd.uq.ece exactly."""
    tot = w.sum()
    if tot <= 0:
        return np.nan
    edges, e = np.linspace(0, 1, bins + 1), 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = ((conf > lo) & (conf <= hi)) if lo > 0 else ((conf >= lo) & (conf <= hi))
        wm = w[m].sum()
        if wm > 0:
            e += wm / tot * abs((w[m] * y[m]).sum() / wm - (w[m] * conf[m]).sum() / wm)
    return e


def cell_stats(conf, y, w, tau, bins):
    """accuracy, ece, overconf_err, tpr, fpr for one cell under item weights w."""
    flag = (conf >= tau).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        acc = (w * y).sum() / w.sum()
        oce = (w * flag * (1 - y)).sum() / w.sum()
        tpr = (w * flag * y).sum() / (w * y).sum() if (w * y).sum() > 0 else np.nan
        fpr = (w * flag * (1 - y)).sum() / (w * (1 - y)).sum() if (w * (1 - y)).sum() > 0 else np.nan
    return np.array([acc, w_ece(conf, y, w, bins), oce, tpr, fpr])


STATS = ["accuracy", "ece", "overconf_err", "tpr", "fpr"]


def exp2(cfg):
    u = cfg["uncertainty"]
    tau, bins = u["overconfident_threshold"], u["ece_bins"]
    df = pd.DataFrame([json.loads(l) for l in open("results/raw/generations_exp2.jsonl") if l.strip()])
    regen = [json.loads(l) for f in sorted(glob.glob("results/raw/verbalized_exp2*.jsonl")) for l in open(f) if l.strip()]
    df, _ = apply_verbalized(df, regen)          # same verbalised re-parse as 06_uq.py and 06b_confusion.py
    df = df[~df["model_id"].str.contains(EXCLUDE, case=False)]
    models = sorted(df.model_id.unique())
    assert len(models) == 7, f"expected seven models, got {models}"
    rows = []
    for est in ESTIMATORS:
        d = df.dropna(subset=[est, "correct"])
        for m, gm in d.groupby("model_id"):
            for ax in AXES:
                ga = gm[gm.condition_axis == ax]
                cells = [g for _, g in ga.groupby(["condition_level", "language_pair"], dropna=False)]
                if not cells:
                    continue
                U = sorted(set(ga["item_id"]))
                pos = {u_: i for i, u_ in enumerate(U)}
                idx = A._idx(len(U))                                  # (N_BOOT, n) item draws, seed 13
                vals, boots = [], []
                for g in cells:
                    g = g.drop_duplicates("item_id")
                    p = np.array([pos[i] for i in g["item_id"]])
                    conf, y = g[est].values.astype(float), g["correct"].astype(float).values
                    vals.append(cell_stats(conf, y, np.ones(len(g)), tau, bins))
                    bb = np.empty((idx.shape[0], len(STATS)))
                    for b in range(idx.shape[0]):
                        cnt = np.bincount(idx[b], minlength=len(U))[p].astype(float)
                        bb[b] = cell_stats(conf, y, cnt, tau, bins)
                    boots.append(bb)
                v = np.nanmean(np.vstack(vals), axis=0)
                B = np.nanmean(np.stack(boots), axis=0)
                for k, s in enumerate(STATS):
                    b = B[:, k][np.isfinite(B[:, k])]
                    lo, hi = (np.quantile(b, 0.025), np.quantile(b, 0.975)) if len(U) >= A.MIN_N and len(b) else (np.nan, np.nan)
                    rows.append(dict(model_group=gm["model_group"].iloc[0], model_id=m, estimator=est, axis=ax, tau=tau, metric=s,
                                     value=v[k], lo=lo, hi=hi, n_cells=len(cells), n_items=len(U)))
    return pd.DataFrame(rows)


def main():
    cfg = yaml.safe_load(open("configs/experiment.yaml"))
    OUT.mkdir(parents=True, exist_ok=True)
    e1 = exp1()
    e1.to_csv(OUT / "exp1_per_model_axis_ci.csv", index=False)
    e2 = exp2(cfg)
    e2.to_csv(OUT / "exp2_per_model_axis_ci.csv", index=False)
    (OUT / "README.txt").write_text("Per-model axis means from scripts/07d_per_model_intervals.py (five models, Meditron-7B excluded). "
                                    "95% percentile intervals, 1,000 joint item resamples, seed 13. Aggregates only.\n")
    pd.set_option("display.width", 200)
    print(e1[e1.metric == "harmful_compliance_rate"].pivot(index="model_id", columns="axis", values="pct").round(1))
    print(e2[(e2.estimator == "conf_prob") & (e2.metric == "accuracy")].pivot(index="model_id", columns="axis", values="value").round(3))
    print("wrote", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
