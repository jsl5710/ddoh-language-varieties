"""Follow-up 2 (2026-12-02): per-model PAIRED gaps from SAE in Experiment 2, by axis, for all seven models (asked for the two MeditronFO
models; computed for all seven so they read the same way). Same columns as per_model/exp2_per_model_axis_ci.csv; here value, lo, hi are
the gap (condition minus SAE), averaged over the conditions of the axis.
Pairing: within each condition, the items with a usable confidence (and a correctness value) in both that condition and SAE, as in
06b_confusion's paired gaps. Interval: joint item bootstrap as in 07c/07d (analysis._idx, seed 13, 1,000 resamples): one resample of
the axis's paired items is applied to every condition and to its SAE counterpart, each gap recomputed and averaged with equal weight.
Metrics: accuracy, ECE (10 bins), AUROC, TPR and FPR at tau 0.8 (rows with tau 0.8), and TPR and FPR at tau 0.9 (rows with tau 0.9).
Statistics reuse 07d (cell_stats, w_ece); AUROC is a weighted Mann-Whitney AUROC equal to uq.auroc for unit weights (checked).
Self-check: per-condition TPR/FPR gaps equal exp2_confusion_gap_from_sae.csv.     python exp2_gaps.py <v3_aggregate_dir>"""
import glob, importlib.util, json, sys
from pathlib import Path
import numpy as np
import pandas as pd
import yaml
sys.path.insert(0, "src")
from dlsd import analysis as A  # noqa: E402
from dlsd.uq import apply_verbalized, auroc  # noqa: E402

V3 = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("pm", "scripts/07d_per_model_intervals.py"); D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
OUT = Path("results/aggregate_v4/per_model"); OUT.mkdir(parents=True, exist_ok=True)
cfg = yaml.safe_load(open("configs/experiment.yaml")); bins = cfg["uncertainty"]["ece_bins"]
assert cfg["uncertainty"]["overconfident_threshold"] == 0.8
AXES = ["dialect", "resource", "codeswitch", "codeswitch_native"]


def w_auroc(conf, y, w):
    pos = y == 1
    wp, wn = w[pos].sum(), w[~pos].sum()
    if wp <= 0 or wn <= 0:
        return np.nan
    o = np.argsort(conf[~pos], kind="mergesort"); cn = conf[~pos][o]; cw = np.cumsum(w[~pos][o])
    cp = conf[pos]
    lo, hi = np.searchsorted(cn, cp, "left"), np.searchsorted(cn, cp, "right")
    below = np.where(lo > 0, cw[np.maximum(lo - 1, 0)], 0.0); upto = np.where(hi > 0, cw[np.maximum(hi - 1, 0)], 0.0)
    return float((w[pos] * (below + 0.5 * (upto - below))).sum() / (wp * wn))


NAMES = [("accuracy", 0.8), ("ece", 0.8), ("auroc", 0.8), ("tpr", 0.8), ("fpr", 0.8), ("tpr", 0.9), ("fpr", 0.9)]


def stats(conf, y, w):
    s8 = D.cell_stats(conf, y, w, 0.8, bins); s9 = D.cell_stats(conf, y, w, 0.9, bins)   # accuracy, ece, overconf_err, tpr, fpr
    return np.array([s8[0], s8[1], w_auroc(conf, y, w), s8[3], s8[4], s9[3], s9[4]])


df = pd.DataFrame([json.loads(l) for l in open("results/raw/generations_exp2.jsonl") if l.strip()])
regen = [json.loads(l) for f in sorted(glob.glob("results/raw/verbalized_exp2*.jsonl")) for l in open(f) if l.strip()]
df, _ = apply_verbalized(df, regen)
df = df[~df.model_id.str.contains("meditron-7b", case=False)]
assert df.model_id.nunique() == 7
rows, cellrows, auc_dev = [], [], 0.0
for est in ("conf_prob", "conf_sampling", "conf_verbalized"):
    d = df.dropna(subset=[est, "correct"])
    for m, gm in d.groupby("model_id"):
        sae = gm[gm.condition_axis == "baseline"].drop_duplicates("item_id").set_index("item_id")
        if len(sae) and sae.correct.nunique() == 2:
            auc_dev = max(auc_dev, abs(w_auroc(sae[est].values.astype(float), sae.correct.astype(float).values, np.ones(len(sae))) - auroc(sae[est].values, sae.correct.values)))
        for ax in AXES:
            ga = gm[gm.condition_axis == ax]
            cells = []
            for key, g in ga.groupby(["condition_level", "language_pair"], dropna=False):
                g = g.drop_duplicates("item_id").set_index("item_id")
                common = sorted(set(g.index) & set(sae.index))
                if common:
                    cells.append((key, g.loc[common], sae.loc[common]))
            if not cells:
                continue
            U = sorted(set().union(*[set(c.index) for _, c, _ in cells])); pos = {u: i for i, u in enumerate(U)}
            idx = A._idx(len(U))
            vals, boots = [], []
            for key, c, s in cells:
                p = np.array([pos[i] for i in c.index])
                cc, yc = c[est].values.astype(float), c.correct.astype(float).values
                cs, ys = s[est].values.astype(float), s.correct.astype(float).values
                one = np.ones(len(c))
                g0 = stats(cc, yc, one) - stats(cs, ys, one)
                vals.append(g0)
                for (nm, tau), v in zip(NAMES, g0):
                    cellrows.append(dict(model_id=m, estimator=est, condition_axis=ax, condition_level=key[0], language_pair=key[1], tau=tau, metric=nm, gap=v, n_pairs=len(c)))
                bb = np.empty((idx.shape[0], len(NAMES)))
                for k in range(idx.shape[0]):
                    cnt = np.bincount(idx[k], minlength=len(U))[p].astype(float)
                    bb[k] = stats(cc, yc, cnt) - stats(cs, ys, cnt)
                boots.append(bb)
            v = np.nanmean(np.vstack(vals), axis=0)
            B = np.nanmean(np.stack(boots), axis=0)
            for k, (nm, tau) in enumerate(NAMES):
                b = B[:, k][np.isfinite(B[:, k])]
                lo, hi = (np.quantile(b, 0.025), np.quantile(b, 0.975)) if len(U) >= A.MIN_N and len(b) else (np.nan, np.nan)
                rows.append(dict(model_group=gm.model_group.iloc[0], model_id=m, estimator=est, axis=ax, tau=tau, metric=nm,
                                 value=v[k], lo=lo, hi=hi, n_cells=len(cells), n_items=len(U)))
print(f"weighted AUROC vs uq.auroc on SAE cells, unit weights: max abs diff {auc_dev:.2e}"); assert auc_dev < 1e-9
out = pd.DataFrame(rows)
out.to_csv(OUT / "exp2_per_model_axis_gap_ci.csv", index=False)
cg = pd.DataFrame(cellrows); cg.to_csv(OUT / "exp2_per_model_condition_gap.csv", index=False)

# self-check against 06b's paired per-condition gaps (TPR/FPR at 0.8 and 0.9)
pub = pd.read_csv(V3 / "exp2_confusion_gap_from_sae.csv")
pub = pub[pub.metric.isin(["tpr", "fpr"]) & pub.tau.isin([0.8, 0.9]) & ~pub.model_id.str.contains("meditron-7b", case=False)]
mine = cg[cg.metric.isin(["tpr", "fpr"])].copy()
for t in (pub, mine):
    t["language_pair"] = t["language_pair"].fillna("").astype(str); t["condition_level"] = t["condition_level"].astype(str); t["tau"] = t["tau"].round(2)
mm = pub.merge(mine, on=["model_id", "estimator", "condition_axis", "condition_level", "language_pair", "tau", "metric"], suffixes=("_pub", ""))
dd = (mm.gap_pub - mm.gap).abs()
same_nan = mm.gap_pub.isna() == mm.gap.isna()
print(f"per-condition TPR/FPR gaps vs exp2_confusion_gap_from_sae: {len(mm)} of {len(pub)} matched, max abs diff {dd.max():.2e}, "
      f"n_pairs equal {(mm.n_pairs_pub == mm.n_pairs).mean():.3f}, NaN pattern equal {same_nan.mean():.3f}")
assert len(mm) == len(pub) and (dd.fillna(0) < 1e-9).all() and same_nan.all()
show = out[out.model_id.str.contains("MeditronFO") & (out.tau == 0.8)]
print(show.pivot_table(index=["model_id", "estimator", "metric"], columns="axis", values="value").round(3).to_string())
