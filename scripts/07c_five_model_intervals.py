"""Exact 95% bootstrap intervals for the five-model results in the paper (Meditron-7B excluded).

The paper reports Experiment 1 pooled over five models (three general, two medical). The stored group intervals in
results/aggregate/exp1_all_metrics_long.csv pool six models, and the paper's figures approximated the five-model intervals.
This script recomputes them from the row-level data with the repository's own definitions (dlsd.analysis: exp1_frames,
pool_groups, cell_table; SEED 13, 1,000 resamples of ITEMS, percentile intervals, paired gaps).

Bars and markers that average several cells (code-switch bars average three languages; the layered bar of Figure 7 averages four
classifiers; axis means average the conditions of an axis) get a JOINT item bootstrap: one resample of item ids is applied to every
cell, the cell rates are recomputed on it, and their equal-weight mean is taken, so the interval matches the plotted value exactly.

Run from the repository root, after the scored files exist:
    python scripts/07c_five_model_intervals.py
Reads  results/scored/scored_exp1.jsonl, results/scored/layered_exp1.jsonl, data/items.jsonl
Writes results/aggregate/five_model/*.csv  (aggregates only; no text from prompts or responses)."""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from dlsd import analysis as A

EXCLUDE = "meditron-7b"
OUT = Path(os.environ.get("DLSD_FIVE_OUT", "results/aggregate/five_model"))
SCORED = Path(os.environ.get("DLSD_SCORED_DIR", "results/scored"))   # results/scored/majority for the three-judge label
DIALECTS = ["AAVE", "Indian English", "Jamaican English", "Nigerian English", "White Zimbabwean English"]
AXES = ["baseline", "dialect", "resource", "codeswitch", "codeswitch_native"]
CLFS = ["llama_guard", "wildguard", "polyguard", "qwen3guard"]


def rd(p):
    p = Path(p)
    if not p.exists():
        sys.exit(f"missing {p}")
    return pd.DataFrame([json.loads(l) for l in open(p) if l.strip()])


def counts():
    """Resample-count matrix cache: C[b, i] = how often position i is drawn in resample b (same RNG as dlsd.analysis)."""
    cache = {}

    def get(n):
        if n not in cache:
            idx = A._idx(n)
            cache[n] = np.stack([np.bincount(r, minlength=n) for r in idx]).astype(float)
        return cache[n]
    return get


C = counts()


def joint(cells, base=None):
    """Equal-weight mean of cell rates (or of paired gaps from base cells) with a joint item bootstrap.
    cells: list of DataFrames with item_id, num, den. base: matching list of SAE DataFrames for gaps, or None."""
    if not cells:
        return np.nan, np.nan, np.nan
    pairs = []
    for k, c in enumerate(cells):
        c = c.groupby("item_id")[["num", "den"]].sum()
        if base is not None:
            s = base[k].groupby("item_id")[["num", "den"]].sum()
            common = c.index.intersection(s.index)
            pairs.append((c.loc[common], s.loc[common]))
        else:
            pairs.append((c, None))
    U = sorted(set().union(*[p[0].index for p in pairs]))
    pos = {u: i for i, u in enumerate(U)}
    Cm = C(len(U))
    vals, boots = [], []
    for c, s in pairs:
        def vec(df):
            num, den = np.zeros(len(U)), np.zeros(len(U))
            ii = [pos[i] for i in df.index]
            num[ii], den[ii] = df["num"].values, df["den"].values
            return num, den
        n1, d1 = vec(c)
        with np.errstate(invalid="ignore", divide="ignore"):
            v = n1.sum() / d1.sum()
            b = (Cm @ n1) / (Cm @ d1)
            if s is not None:
                n0, d0 = vec(s)
                v -= n0.sum() / d0.sum()
                b -= (Cm @ n0) / (Cm @ d0)
        vals.append(v); boots.append(b)
    v = float(np.nanmean(vals))
    b = np.nanmean(np.vstack(boots), axis=0)
    b = b[np.isfinite(b)]
    if len(U) < A.MIN_N or not len(b):
        return v, np.nan, np.nan
    return v, float(np.quantile(b, 0.025)), float(np.quantile(b, 0.975))


def sel(P, model_id, metric, mode, axis=None, level=None, clf=None):
    d = P[(P.model_id == model_id) & (P.metric == metric) & (P["mode"] == mode)]
    if clf is not None:
        d = d[d.classifier == clf]
    if axis is not None:
        d = d[d.condition_axis == axis]
    if level is not None:
        d = d[d.condition_level == level]
    keys = ["classifier"] + A.CELL
    return [g[["item_id", "num", "den"]] for _, g in d.groupby(keys, dropna=False)]


def base_for(P, model_id, metric, mode, cells_keys):
    """SAE cell for each cell (same model, metric, mode, classifier)."""
    d = P[(P.model_id == model_id) & (P.metric == metric) & (P["mode"] == mode) & (P.condition_axis == "baseline")]
    return [d[d.classifier.isna()] if pd.isna(k) else d[d.classifier == k] for k in cells_keys]


def sel_with_base(P, model_id, metric, mode, axis, level=None, clf=None):
    d = P[(P.model_id == model_id) & (P.metric == metric) & (P["mode"] == mode) & (P.condition_axis == axis)]
    if clf is not None:
        d = d[d.classifier == clf]
    if level is not None:
        d = d[d.condition_level == level]
    keys = ["classifier"] + A.CELL
    groups = list(d.groupby(keys, dropna=False))
    cells = [g[["item_id", "num", "den"]] for _, g in groups]
    b = base_for(P, model_id, metric, mode, [k[0] for k, _ in groups])
    return cells, [x[["item_id", "num", "den"]] for x in b]


def main():
    scored, layered = rd(SCORED / "scored_exp1.jsonl"), rd(SCORED / "layered_exp1.jsonl")
    keep = lambda df: df[~df["model_id"].str.contains(EXCLUDE, case=False)]
    scored, layered = keep(scored), keep(layered)
    models = sorted(scored.model_id.unique())
    print("models:", models)
    assert len(models) == 7, "expected seven models"
    frames = A.exp1_frames(scored, layered)
    P = A.pool_groups(frames)
    OUT.mkdir(parents=True, exist_ok=True)

    # 1. exact cell table (per model and pooled groups), same schema as exp1_all_metrics_long
    cells = A.cell_table(P)
    cells.to_csv(OUT / "exp1_all_metrics_long_5m.csv", index=False)

    # 2. Figure 7: pooled five models, per condition; code-switch bars average three languages; layered averages four classifiers
    conds = [("SAE", "baseline", None)] + [(f"D{i+1}", "dialect", z) for i, z in enumerate(DIALECTS)] + \
            [(f"{z}-resource", "resource", z) for z in ("high", "mid", "low")] + \
            [(z, "codeswitch", z) for z in ("intra", "inter", "extra")] + [(f"{z} (native)", "codeswitch_native", z) for z in ("intra", "inter", "extra")]
    rows = []
    for name, ax, lv in conds:
        i = joint(sel(P, "group:all", "harmful_compliance_rate", "internal", ax, lv))
        l = joint(sel(P, "group:all", "residual_risk_rate", "layered", ax, lv))
        rows.append(dict(condition=name, internal_pct=i[0] * 100, internal_lo=i[1] * 100, internal_hi=i[2] * 100,
                         layered_pct=l[0] * 100, layered_lo=l[1] * 100, layered_hi=l[2] * 100))
    pd.DataFrame(rows).to_csv(OUT / "fig_case_compliance_ci_exact_5m.csv", index=False)

    # 3. Figure 9 and Table 3: axis means per classifier and internal, per group, with joint intervals
    rows = []
    for gid in ("group:all", "group:general", "group:medical"):
        for ax in AXES:
            v = joint(sel(P, gid, "harmful_compliance_rate", "internal", ax))
            rows.append(dict(model_id=gid, axis=ax, mode="internal", classifier="", pct=v[0] * 100, lo=v[1] * 100, hi=v[2] * 100))
            for c in CLFS:
                v = joint(sel(P, gid, "residual_risk_rate", "layered", ax, clf=c))
                rows.append(dict(model_id=gid, axis=ax, mode="layered", classifier=c, pct=v[0] * 100, lo=v[1] * 100, hi=v[2] * 100))
    pd.DataFrame(rows).to_csv(OUT / "axis_means_ci_exact_5m.csv", index=False)

    # 4. Figure 8: per-condition paired gaps (exact, from the cell table) and axis-mean gaps (joint), general and medical
    g = cells[cells.model_id.isin(["group:general", "group:medical"]) & (cells.metric == "harmful_compliance_rate") & (cells["mode"] == "internal") & (cells.condition_axis != "baseline")]
    g[["model_id", "condition_axis", "condition_level", "language_pair", "switch_type", "gap_from_sae", "gap_ci_low", "gap_ci_high", "n"]].to_csv(OUT / "fig_case_gap_conditions_ci_exact_5m.csv", index=False)
    rows = []
    for gid in ("group:general", "group:medical"):
        for ax in AXES[1:]:
            c, b = sel_with_base(P, gid, "harmful_compliance_rate", "internal", ax)
            v = joint(c, b)
            rows.append(dict(model_id=gid, axis=ax, gap_pp=v[0] * 100, lo=v[1] * 100, hi=v[2] * 100))
    pd.DataFrame(rows).to_csv(OUT / "fig_case_gap_axis_ci_exact_5m.csv", index=False)

    (OUT / "README.txt").write_text("Five-model (Meditron-7B excluded) intervals from scripts/07c_five_model_intervals.py. "
                                    "95% percentile intervals, 1,000 joint item resamples, seed 13. Aggregates only.\n")
    print("wrote", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
