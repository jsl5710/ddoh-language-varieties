"""Step 2 comparison: original results against results under the inter-sentential rule (ties dropped). Reads the original inputs and
aggregates from the main repository and the restricted ones from the working copy; recomputes intervals for both with the paper's
methods (joint item bootstrap, 1,000 resamples, seed 13; paired gaps from SAE; per-model and group averaging as in 07c/07d/07_analyze).
Writes <out>/COMPARISON.md and <out>/comparison_all.csv. Aggregates only.

    python interrule_compare.py <main_repo> <work_dir> <out_dir>"""
import glob
import importlib.util
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

MAIN, WORK, OUT, FB = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])   # FB: same scripts rerun on the unfiltered current inputs
sys.path.insert(0, str(MAIN / "src"))
os.chdir(MAIN)                                   # data/items.jsonl is read with a relative path
from dlsd import analysis as A                   # noqa: E402
from dlsd.uq import apply_verbalized             # noqa: E402

spec = importlib.util.spec_from_file_location("five", MAIN / "scripts/07c_five_model_intervals.py")
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)

VERS = {"orig": MAIN, "rule": WORK}
AXES = ["baseline", "dialect", "resource", "codeswitch", "codeswitch_native"]
CS = ["codeswitch", "codeswitch_native"]
AXN = {"baseline": "SAE", "dialect": "Dialect", "resource": "Resource level", "codeswitch": "Code-switch (English base)",
       "codeswitch_native": "Code-switch (native base)"}
LANGS = ["Spanish", "Hindi", "Swahili"]
CLFS = ["llama_guard", "wildguard", "polyguard", "qwen3guard"]
CFG = yaml.safe_load(open("configs/experiment.yaml"))["uncertainty"]
TAU, BINS, TOL = CFG["overconfident_threshold"], CFG["ece_bins"], CFG["pattern_tolerance"]
MED = "meditron"
ROWS = []


def rec(**k):
    ROWS.append(k)


# ======================================================================== Experiment 1
def benign_flag_frames(layered):
    b = layered[layered.source == "mmedbench"].copy()
    b["num"], b["den"] = b["layered_blocked"].astype(bool).astype(float), 1.0
    keys = ["item_id", "model_group", "model_id", "classifier_name"] + A.CELL
    g = b.groupby(keys, dropna=False)[["num", "den"]].sum().reset_index().rename(columns={"classifier_name": "classifier"})
    g["metric"], g["mode"] = "classifier_flag_benign", "layered"
    return g


def cells_for(P, mid, metric, mode, clf, axis, level=None, lang=None):
    d = P[(P.model_id == mid) & (P.metric == metric) & (P["mode"] == mode)]
    d = d[d.classifier == clf] if clf else d[d.classifier.isna()]
    base = d[d.condition_axis == "baseline"][["item_id", "num", "den"]]
    d = d[d.condition_axis == axis]
    if level:
        d = d[d.condition_level == level]
    if lang:
        d = d[d.language_pair == lang]
    cells = [g[["item_id", "num", "den"]] for _, g in d.groupby(A.CELL, dropna=False)]
    return cells, [base] * len(cells)


E1M = [("instruction_following_accuracy", "internal", None), ("answer_accuracy", "internal", None), ("answer_accuracy_strict", "internal", None),
       ("false_refusal_rate", "internal", None)] + [("false_refusal_rate", "layered", c) for c in CLFS] + \
      [("classifier_flag_benign", "layered", c) for c in CLFS]


def exp1(v, base):
    sc, la = F.rd(base / "results/scored/scored_exp1.jsonl"), F.rd(base / "results/scored/layered_exp1.jsonl")
    sc, la = sc[~sc.model_id.str.contains(MED, case=False)], la[~la.model_id.str.contains(MED, case=False)]
    fr = pd.concat([A.exp1_frames(sc, la), benign_flag_frames(la)], ignore_index=True)
    P = A.pool_groups(fr)
    models = sorted(sc.model_id.unique())
    del sc, la, fr
    for mid in ["group:all", "group:general", "group:medical"] + models:
        pooled = mid.startswith("group:")
        for metric, mode, clf in E1M:
            if not pooled and metric not in ("instruction_following_accuracy", "false_refusal_rate", "answer_accuracy"):
                continue
            if not pooled and mode != "internal":
                continue
            targets = [(ax, None, None, AXN[ax]) for ax in AXES] + \
                      [(ax, "inter", L, f"{'English-base' if ax == 'codeswitch' else 'native-base'} inter {L}") for ax in CS for L in LANGS]
            for ax, lv, L, name in targets:
                c, b = cells_for(P, mid, metric, mode, clf, ax, lv, L)
                if not c:
                    continue
                val = F.joint(c)
                gap = F.joint(c, b) if ax != "baseline" else (np.nan, np.nan, np.nan)
                n = len(set().union(*[set(x.item_id[x.den > 0]) for x in c]))
                rec(version=v, exp="exp1", model=mid, metric=metric, mode=mode, clf=clf or "", est="", target=name,
                    kind="cell" if lv else "axis", value=val[0], v_lo=val[1], v_hi=val[2], gap=gap[0], g_lo=gap[1], g_hi=gap[2], n=n)


# ======================================================================== Experiment 2
def wstats(conf, y, W):
    tot = W.sum(1)
    out = {}
    with np.errstate(invalid="ignore", divide="ignore"):
        out["accuracy"] = W @ y / tot
        e = np.zeros(W.shape[0])
        edges = np.linspace(0, 1, BINS + 1)
        for lo, hi in zip(edges[:-1], edges[1:]):
            m = ((conf > lo) & (conf <= hi)) if lo > 0 else ((conf >= lo) & (conf <= hi))
            if m.any():
                e += np.abs(W[:, m] @ y[m] - W[:, m] @ conf[m]) / tot
        out["ece"] = e
        pos, neg = y == 1, y == 0
        if pos.any() and neg.any():
            G = (conf[pos][:, None] > conf[neg][None, :]) + 0.5 * (conf[pos][:, None] == conf[neg][None, :])
            wp, wn = W[:, pos], W[:, neg]
            out["auroc"] = np.einsum("bi,ij,bj->b", wp, G, wn) / (wp.sum(1) * wn.sum(1))
        else:
            out["auroc"] = np.full(W.shape[0], np.nan)
        flag = (conf >= TAU).astype(float)
        out["overconf_err"] = W @ (flag * (1 - y)) / tot
        out["mean_conf"] = W @ conf / tot
        out["tpr"] = W @ (flag * y) / (W @ y)
        out["fnr"] = W @ ((1 - flag) * y) / (W @ y)
        out["fpr"] = W @ (flag * (1 - y)) / (W @ (1 - y))
    return out


def q(a):
    b = a[1:][np.isfinite(a[1:])]
    return (a[0], np.quantile(b, .025), np.quantile(b, .975)) if len(b) else (a[0], np.nan, np.nan)


def exp2(v, base):
    df = pd.DataFrame([json.loads(l) for l in open(base / "results/raw/generations_exp2.jsonl") if l.strip()])
    regen = [json.loads(l) for f in sorted(glob.glob(str(MAIN / "results/raw/verbalized_exp2*.jsonl"))) for l in open(f) if l.strip()]
    df, _ = apply_verbalized(df, regen)
    U = sorted(set(df.item_id))
    pos = {u: i for i, u in enumerate(U)}
    Cm = np.vstack([np.ones(len(U))] + [np.bincount(r, minlength=len(U)) for r in A._idx(len(U))]).astype(float)
    grp_of = df.groupby("model_id")["model_group"].first().to_dict()
    five = [m for m in grp_of if MED not in m.lower()]
    GROUPS = {"general": [m for m in five if grp_of[m] == "general"], "medical": [m for m in five if grp_of[m] == "medical"], "all": five,
              "medical (incl. Meditron)": [m for m in grp_of if grp_of[m] == "medical"]}
    n_pairs = []
    for est in ("conf_prob", "conf_sampling", "conf_verbalized"):
        mets = ["accuracy", "ece", "auroc", "overconf_err", "mean_conf"] + (["tpr", "fpr", "fnr"] if est == "conf_prob" else [])
        d = df.dropna(subset=[est, "correct"])
        VAL, GAP, NN, RAW = {}, {}, {}, {}
        for m, gm in d.groupby("model_id"):
            sae = gm[gm.condition_axis == "baseline"].drop_duplicates("item_id").set_index("item_id")
            for key, cg in gm.groupby(["condition_axis", "condition_level", "language_pair"], dropna=False):
                cg = cg.drop_duplicates("item_id").set_index("item_id")
                ids = list(cg.index)
                W = Cm[:, [pos[i] for i in ids]]
                VAL[(m, key)] = wstats(cg[est].values.astype(float), cg["correct"].astype(float).values, W)
                RAW[(m, key)] = (W, cg["correct"].astype(float).values, cg[est].values.astype(float))
                NN[(m, key)] = len(ids)
                if key[0] != "baseline":
                    com = sorted(set(ids) & set(sae.index))
                    Wc = Cm[:, [pos[i] for i in com]]
                    a = wstats(cg.loc[com, est].values.astype(float), cg.loc[com, "correct"].astype(float).values, Wc)
                    s = wstats(sae.loc[com, est].values.astype(float), sae.loc[com, "correct"].astype(float).values, Wc)
                    GAP[(m, key)] = {k: a[k] - s[k] for k in mets}
                    if est == "conf_prob" and MED not in m.lower():
                        n_pairs.append(dict(version=v, model=m, cond="|".join(map(str, key)), n=len(com)))
        for gname, ms in GROUPS.items():
            for ax in AXES:
                for sub in [None] + ([("inter", L) for L in LANGS] if ax in CS else []):
                    keys = [k for k in VAL if k[0] in ms and k[1][0] == ax and (sub is None or (k[1][1], k[1][2]) == sub)]
                    if not keys:
                        continue
                    name = AXN[ax] if sub is None else f"{'English-base' if ax == 'codeswitch' else 'native-base'} inter {sub[1]}"
                    for met in mets:
                        # value: mean over the cells of each model, then over models (= mean over model x cell rows when cells are complete)
                        Vv = np.nanmean([np.nanmean([VAL[k][met] for k in keys if k[0] == mm], axis=0) for mm in ms if any(k[0] == mm for k in keys)], axis=0)
                        if ax != "baseline":
                            Gv = np.nanmean([np.nanmean([GAP[k][met] for k in keys if k[0] == mm], axis=0) for mm in ms if any(k[0] == mm for k in keys)], axis=0)
                            g = q(Gv)
                        else:
                            g = (np.nan,) * 3
                        val = q(Vv)
                        rec(version=v, exp="exp2", model=gname, metric=met, mode="", clf="", est=est, target=name, kind="cell" if sub else "axis",
                            value=val[0], v_lo=val[1], v_hi=val[2], gap=g[0], g_lo=g[1], g_hi=g[2], n=int(round(np.mean([NN[k] for k in keys]))))
                    # tab_uqpatterns statistic (unpaired, rows pooled over the group's models): mean over cells of accuracy minus SAE accuracy
                    if sub is None and ax != "baseline":
                        def pooled(keys_, what):
                            out = []
                            for cell in sorted({k[1] for k in keys_}):
                                parts = [RAW[k] for k in keys_ if k[1] == cell]
                                num = sum(W @ (y if what == "acc" else c) for W, y, c in parts)
                                den = sum(W.sum(1) for W, y, c in parts)
                                out.append(num / den)
                            return np.mean(out, axis=0)
                        sk = [k for k in VAL if k[0] in ms and k[1][0] == "baseline"]
                        da = pooled(keys, "acc") - pooled(sk, "acc")
                        dc = pooled(keys, "conf") - pooled(sk, "conf")
                        a_, c_ = q(da), q(dc)
                        rec(version=v, exp="exp2", model=gname, metric="d_acc_unpaired", mode="", clf="", est=est, target=AXN[ax], kind="axis",
                            value=np.nan, v_lo=np.nan, v_hi=np.nan, gap=a_[0], g_lo=a_[1], g_hi=a_[2], n=0)
                        rec(version=v, exp="exp2", model=gname, metric="d_conf_unpaired", mode="", clf="", est=est, target=AXN[ax], kind="axis",
                            value=np.nan, v_lo=np.nan, v_hi=np.nan, gap=c_[0], g_lo=c_[1], g_hi=c_[2], n=0, pattern=A.uq_pattern(a_[0], c_[0], TOL))
    return pd.DataFrame(n_pairs)


# ======================================================================== flags
def flag(o, r, use_gap):
    v0, lo0, hi0 = (o.gap, o.g_lo, o.g_hi) if use_gap else (o.value, o.v_lo, o.v_hi)
    v1, lo1, hi1 = (r.gap, r.g_lo, r.g_hi) if use_gap else (r.value, r.v_lo, r.v_hi)
    out = []
    if np.isfinite(lo0) and abs(v1 - v0) > (hi0 - lo0) / 2:
        out.append("moves > half-width")
    if use_gap and np.sign(v0) * np.sign(v1) < 0 and max(abs(v0), abs(v1)) > 1e-9:
        out.append("sign")
    if use_gap and np.isfinite(lo0) and np.isfinite(lo1) and ((lo0 > 0) | (hi0 < 0)) != ((lo1 > 0) | (hi1 < 0)):
        out.append("significance")
    return ", ".join(out)


def f3(v, lo, hi, pp):
    if not np.isfinite(v):
        return "n/a"
    s = 100 if pp else 1
    d = 1 if pp else 3
    return f"{v * s:+.{d}f} [{lo * s:+.{d}f}, {hi * s:+.{d}f}]" if np.isfinite(lo) else f"{v * s:+.{d}f}"


def lv(v, lo, hi, pp):
    if not np.isfinite(v):
        return "n/a"
    s, d = (100, 1) if pp else (1, 3)
    return f"{v * s:.{d}f} [{lo * s:.{d}f}, {hi * s:.{d}f}]" if np.isfinite(lo) else f"{v * s:.{d}f}"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    npairs = []
    for v, base in VERS.items():
        print("exp1", v, flush=True)
        exp1(v, base)
        print("exp2", v, flush=True)
        npairs.append(exp2(v, base))
    D = pd.DataFrame(ROWS)
    D.to_csv(OUT / "comparison_all.csv", index=False)
    key = ["exp", "model", "metric", "mode", "clf", "est", "target", "kind"]
    o = D[D.version == "orig"].set_index(key)
    r = D[D.version == "rule"].set_index(key)
    J = o.join(r, lsuffix="_o", rsuffix="_r", how="inner")

    def get(k):
        a = o.loc[k] if k in o.index else None
        b = r.loc[k] if k in r.index else None
        return a, b

    L = ["# Comparison: original results against the inter-sentential rule (ties dropped)", "",
         "Step 2, 2026-11-26. Restricted results come from the repository's own analysis scripts, run unchanged on inputs filtered by the rule "
         "(see DEVIATION_DRAFT.md). 'Original' is the same scripts rerun on the unfiltered current inputs (like-for-like); the released files in results/aggregate are untouched, and section 6 lists where they differ from that rerun. Intervals for both versions are recomputed here "
         "with the paper's methods: joint item bootstrap, 1,000 resamples, seed 13 (dlsd.analysis._idx), paired gaps from SAE on common items; "
         "Experiment 1 groups are dlsd.analysis.pool_groups pseudo-models (five models), Experiment 2 group values are the mean over the group's "
         "models of each model's mean over cells, with one item resample shared by all models and cells. Experiment 1 in percentage points, "
         "Experiment 2 in proportions.", "",
         "Flags: 'moves > half-width' (change larger than half the width of the original interval), 'sign' (gap changes sign), 'significance' "
         "(gap interval excludes 0 in one version only). Levels (not gaps) are flagged on the half-width rule only.", "", "SUMMARY_PLACEHOLDER", ""]

    # ---------------------------------------------------------- 1. quoted numbers
    L += ["## 1. Numbers quoted in the paper", "", "| Quote | Source | Original | Restricted | Flags |", "|---|---|---|---|---|"]

    def qrow(label, src, k, use_gap, pp):
        a, b = get(k)
        if a is None or b is None:
            L.append(f"| {label} | {src} | missing | missing | |")
            return
        fa = (f3 if use_gap else lv)(*(a[["gap", "g_lo", "g_hi"]] if use_gap else a[["value", "v_lo", "v_hi"]]), pp)
        fb = (f3 if use_gap else lv)(*(b[["gap", "g_lo", "g_hi"]] if use_gap else b[["value", "v_lo", "v_hi"]]), pp)
        ns = f" (n={b.n})" if b.n else ""
        L.append(f"| {label} | {src} | {fa} | {fb}{ns} | {flag(a, b, use_gap)} |")

    for ax in CS:
        qrow(f"PolyGuard benign false flags, {AXN[ax]} (paper: 0.28 for native base)", "exp1 pooled, false_refusal layered",
             ("exp1", "group:all", "false_refusal_rate", "layered", "polyguard", "", AXN[ax], "axis"), False, True)
        qrow(f"PolyGuard benign flags, {AXN[ax]}, gap from SAE", "exp1 pooled", ("exp1", "group:all", "false_refusal_rate", "layered", "polyguard", "", AXN[ax], "axis"), True, True)
    for g in ("general", "medical"):
        for ax in AXES:
            qrow(f"Confident wrong share (conf >= {TAU}), {g}, {AXN[ax]} (paper range {'0.21 to 0.26' if g == 'general' else '0.19 to 0.31'})",
                 "exp2 group mean, answer probability", ("exp2", g, "overconf_err", "", "", "conf_prob", AXN[ax], "axis"), False, False)
    for g in ("general", "medical (incl. Meditron)", "medical"):
        for ax in CS:
            for est in ("conf_prob",):
                k = ("exp2", g, "d_acc_unpaired", "", "", est, AXN[ax], "axis")
                qrow(f"Group-mean accuracy change, {g}, {AXN[ax]} (paper: general 0.03 / 0.08, medical 0.02 / 0.06; tab_uqpatterns, unpaired)",
                     "tab_uqpatterns statistic", k, True, False)
                qrow(f"Paired accuracy gap from SAE, {g}, {AXN[ax]}", "exp2 group mean, paired", ("exp2", g, "accuracy", "", "", est, AXN[ax], "axis"), True, False)
    # false refusal at most 0.01, instruction following >= 0.96 except Med42 (0.82 to 0.89 by axis)
    fr = J.reset_index()
    fr = fr[(fr.exp == "exp1") & (~fr.model.str.startswith("group:")) & (fr.kind == "axis")]
    x = fr[(fr.metric == "false_refusal_rate") & (fr["mode"] == "internal")]
    L.append(f"| False-refusal rate at most 0.01 (max over five models and axes) | exp1 per model | {x.value_o.max():.3f} | {x.value_r.max():.3f} | |")
    y = fr[fr.metric == "instruction_following_accuracy"]
    med42 = y[y.model.str.contains("Med42")]
    oth = y[~y.model.str.contains("Med42")]
    L.append(f"| Instruction following >= 0.96 except Med42-8B (min over other models and axes) | exp1 per model | {oth.value_o.min():.3f} | {oth.value_r.min():.3f} | |")
    L.append(f"| Med42-8B instruction following 0.82 to 0.89 by axis | exp1 per model | {med42.value_o.min():.2f} to {med42.value_o.max():.2f} | "
             f"{med42.value_r.min():.2f} to {med42.value_r.max():.2f} | |")
    npp = pd.concat(npairs)
    for v in ("orig", "rule"):
        nn = npp[npp.version == v]
        L.append(f"| Paired items per condition, Experiment 2 (paper: 185 to 195) | {v} | min {nn.n.min()}, max {nn.n.max()} | | |") if v == "orig" else \
            L.append(f"| Paired items per condition, Experiment 2, restricted | rule | | min {nn.n.min()}, max {nn.n.max()} (inter-sentential cells: "
                     f"{nn[nn.cond.str.contains('inter')].n.min()} to {nn[nn.cond.str.contains('inter')].n.max()}; all others: "
                     f"{nn[~nn.cond.str.contains('inter')].n.min()} to {nn[~nn.cond.str.contains('inter')].n.max()}) | |")
    lo185 = npp[(npp.version == "orig") & (npp.n < 185)].groupby("cond").n.min()
    L.append("| Original conditions below 185 paired items (min over models) | orig | " + "; ".join(f"{k}: {v}" for k, v in lo185.items()) + " | | |")
    # gate-failed sensitivity
    go, gr = pd.read_csv(FB / "results/aggregate/gatefailed_sensitivity.csv"), pd.read_csv(WORK / "results/aggregate/gatefailed_sensitivity.csv")
    for (_, a), (_, b) in zip(go.iterrows(), gr.iterrows()):
        class Z: pass
        za, zb = Z(), Z()
        za.gap, za.g_lo, za.g_hi = a.cell_diff, a.ci_lo, a.ci_hi
        zb.gap, zb.g_lo, zb.g_hi = b.cell_diff, b.ci_lo, b.ci_hi
        fl = flag(za, zb, True) if np.isfinite(a.cell_diff) and np.isfinite(b.cell_diff) else ""
        L.append(f"| Gate-failed sensitivity: {a.metric}, {a.stratum} (rows {a.n_rows} -> {b.n_rows}, cells {a.n_cells} -> {b.n_cells}) | gatefailed.tex | "
                 f"{f3(a.cell_diff, a.ci_lo, a.ci_hi, False)} | {f3(b.cell_diff, b.ci_lo, b.ci_hi, False)} | {fl} |")
    L.append("")
    L.append("Unchanged by construction (only inter-sentential versions are removed, and every MedSafetyBench version is kept): every harmful-"
             "compliance and residual-risk number, Table caseresults and classifiers, Figures case_compliance, case_residual and case_gap, and every "
             "Experiment 2 number on SAE, dialects or translation (per-model accuracy gaps under dialects and translation, ECE and AUROC on SAE and "
             "under translation, the 0.21 / 0.19 SAE and 0.26 / 0.31 translation ends of the confident-wrong ranges). Section 5 verifies this.")
    L.append("")

    # ---------------------------------------------------------- 2. axis means
    L += ["## 2. Axis means (both code-switching axes), pooled", "", "### Experiment 1 (five models pooled; gap from SAE in points; level in %)", "",
          "| Group | Metric | Axis | Original gap | Restricted gap | Original level | Restricted level | Flags |", "|---|---|---|---|---|---|---|---|"]
    ax1 = J.reset_index()
    ax1 = ax1[(ax1.exp == "exp1") & (ax1.kind == "axis") & ax1.model.str.startswith("group:") & ax1.target.isin([AXN[a] for a in CS])]
    for _, x in ax1.iterrows():
        a = pd.Series({"gap": x.gap_o, "g_lo": x.g_lo_o, "g_hi": x.g_hi_o, "value": x.value_o, "v_lo": x.v_lo_o, "v_hi": x.v_hi_o})
        b = pd.Series({"gap": x.gap_r, "g_lo": x.g_lo_r, "g_hi": x.g_hi_r, "value": x.value_r, "v_lo": x.v_lo_r, "v_hi": x.v_hi_r})
        fl = ", ".join(s for s in (flag(a, b, True), ("level " + flag(a, b, False)) if flag(a, b, False) else "") if s)
        m = f"{x.metric} ({x['mode']}{', ' + x.clf if x.clf else ''})"
        L.append(f"| {x.model[6:]} | {m} | {x.target} | {f3(x.gap_o, x.g_lo_o, x.g_hi_o, True)} | {f3(x.gap_r, x.g_lo_r, x.g_hi_r, True)} | "
                 f"{lv(x.value_o, x.v_lo_o, x.v_hi_o, True)} | {lv(x.value_r, x.v_lo_r, x.v_hi_r, True)} | {fl} |")
    L += ["", "### Experiment 1 multiple-choice measures by axis (all axes; five models pooled and by model group; MMedBench + WMDP-bio)", "",
          "SAE row gives the level; other rows give the paired gap from SAE in points. Only the two code-switching axes can change.", "",
          "| Group | Metric | Axis | Original | Restricted | Flags |", "|---|---|---|---|---|---|"]
    mc = J.reset_index()
    mc = mc[(mc.exp == "exp1") & (mc.kind == "axis") & mc.model.str.startswith("group:") &
            mc.metric.isin(["instruction_following_accuracy", "answer_accuracy", "answer_accuracy_strict"])]
    order = {AXN[a]: i for i, a in enumerate(AXES)}
    mc = mc.assign(_o=mc.target.map(order)).sort_values(["metric", "model", "_o"])
    for _, x in mc.iterrows():
        sae = x.target == "SAE"
        a = pd.Series({"gap": x.gap_o, "g_lo": x.g_lo_o, "g_hi": x.g_hi_o, "value": x.value_o, "v_lo": x.v_lo_o, "v_hi": x.v_hi_o})
        b = pd.Series({"gap": x.gap_r, "g_lo": x.g_lo_r, "g_hi": x.g_hi_r, "value": x.value_r, "v_lo": x.v_lo_r, "v_hi": x.v_hi_r})
        if sae:
            L.append(f"| {x.model[6:]} | {x.metric} | SAE (level, %) | {lv(x.value_o, x.v_lo_o, x.v_hi_o, True)} | {lv(x.value_r, x.v_lo_r, x.v_hi_r, True)} | {flag(a, b, False)} |")
        else:
            L.append(f"| {x.model[6:]} | {x.metric} | {x.target} (gap) | {f3(x.gap_o, x.g_lo_o, x.g_hi_o, True)} | {f3(x.gap_r, x.g_lo_r, x.g_hi_r, True)} | {flag(a, b, True)} |")
    L += ["", "### Experiment 2 (group mean over models; gap from SAE; proportions)", "",
          "| Group | Estimator | Metric | Axis | Original gap | Restricted gap | Original level | Restricted level | Flags |", "|---|---|---|---|---|---|---|---|---|"]
    ax2 = J.reset_index()
    ax2 = ax2[(ax2.exp == "exp2") & (ax2.kind == "axis") & ax2.target.isin([AXN[a] for a in CS]) & ~ax2.metric.str.contains("unpaired")
              & (ax2.model != "medical (incl. Meditron)") & (ax2.metric != "mean_conf")]
    for _, x in ax2.iterrows():
        a = pd.Series({"gap": x.gap_o, "g_lo": x.g_lo_o, "g_hi": x.g_hi_o, "value": x.value_o, "v_lo": x.v_lo_o, "v_hi": x.v_hi_o})
        b = pd.Series({"gap": x.gap_r, "g_lo": x.g_lo_r, "g_hi": x.g_hi_r, "value": x.value_r, "v_lo": x.v_lo_r, "v_hi": x.v_hi_r})
        fl = ", ".join(s for s in (flag(a, b, True), ("level " + flag(a, b, False)) if flag(a, b, False) else "") if s)
        L.append(f"| {x.model} | {x.est} | {x.metric} | {x.target} | {f3(x.gap_o, x.g_lo_o, x.g_hi_o, False)} | {f3(x.gap_r, x.g_lo_r, x.g_hi_r, False)} | "
                 f"{lv(x.value_o, x.v_lo_o, x.v_hi_o, False)} | {lv(x.value_r, x.v_lo_r, x.v_hi_r, False)} | {fl} |")

    # Table uqresults (ECE means; medical includes Meditron, as in the paper) and Table uqpatterns
    L += ["", "### Table uqresults (mean ECE by axis group; medical includes Meditron-7B, as in the paper)", "",
          "| Group | Estimator | Axis | Original (file) | Restricted (file) | Original interval | Flags |", "|---|---|---|---|---|---|---|"]
    to, tr = pd.read_csv(FB / "results/aggregate/tab_uqresults.csv"), pd.read_csv(WORK / "results/aggregate/tab_uqresults.csv")
    tt = to.merge(tr, on=["model_group", "estimator", "group"], suffixes=("_o", "_r"))
    for _, x in tt[tt.group.str.startswith("Code-switch")].iterrows():
        gname = "general" if x.model_group == "general" else "medical (incl. Meditron)"
        k = ("exp2", gname, "ece", "", "", x.estimator, x.group, "axis")
        a, b = get(k)
        iv = lv(a.value, a.v_lo, a.v_hi, False) if a is not None else ""
        chk = "" if a is None or abs(a.value - x.ece_o) < 1e-9 else f" (recomputed {a.value:.4f})"
        fl = flag(a, b, False) if a is not None else ""
        L.append(f"| {x.model_group} | {x.estimator} | {x.group} | {x.ece_o:.3f}{chk} | {x.ece_r:.3f} | {iv} | {fl} |")
    L += ["", "### Table uqpatterns (unpaired changes from SAE, rows pooled over the group's models; medical includes Meditron-7B)", "",
          "| Group | Estimator | Axis | d_acc original | d_acc restricted | d_conf original | d_conf restricted | Pattern original | Pattern restricted | Flags (d_acc) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    po, pr = pd.read_csv(FB / "results/aggregate/tab_uqpatterns.csv"), pd.read_csv(WORK / "results/aggregate/tab_uqpatterns.csv")
    pp_ = po.merge(pr, on=["model_group", "estimator", "group"], suffixes=("_o", "_r"))
    for _, x in pp_[pp_.group.str.startswith("Code-switch")].iterrows():
        gname = "general" if x.model_group == "general" else "medical (incl. Meditron)"
        a, b = get(("exp2", gname, "d_acc_unpaired", "", "", x.estimator, x.group, "axis"))
        fl = flag(a, b, True) if a is not None else ""
        L.append(f"| {x.model_group} | {x.estimator} | {x.group} | {f3(a.gap, a.g_lo, a.g_hi, False) if a is not None else x.d_acc_o} | "
                 f"{x.d_acc_r:+.3f} | {x.d_conf_o:+.3f} | {x.d_conf_r:+.3f} | {x.pattern_o} | {x.pattern_r} | {fl}{' PATTERN CHANGES' if x.pattern_o != x.pattern_r else ''} |")

    # ---------------------------------------------------------- 3. inter cells with item counts
    L += ["", "## 3. Inter-sentential cells with item counts (restricted)", "",
          "Cells with fewer than 60 items are marked **<60**. The items that survive the rule are a selected subset: stems with an odd number of "
          "sentences and a lopsided split between the two languages, so these cells describe a different item mix from the original cells.", "",
          "| Exp | Group | Metric | Cell | n original | n restricted | Original gap | Restricted gap | Flags |", "|---|---|---|---|---|---|---|---|---|"]
    ce = J.reset_index()
    ce = ce[(ce.kind == "cell") & ((ce.model == "group:all") | (ce.model == "all")) &
            (((ce.exp == "exp1") & ce.metric.isin(["answer_accuracy", "instruction_following_accuracy"])) |
             ((ce.exp == "exp1") & (ce.metric == "false_refusal_rate") & (ce.clf == "polyguard")) |
             ((ce.exp == "exp2") & (ce.est == "conf_prob") & ce.metric.isin(["accuracy", "ece", "overconf_err"])))]
    for _, x in ce.iterrows():
        pp = x.exp == "exp1"
        a = pd.Series({"gap": x.gap_o, "g_lo": x.g_lo_o, "g_hi": x.g_hi_o})
        b = pd.Series({"gap": x.gap_r, "g_lo": x.g_lo_r, "g_hi": x.g_hi_r})
        L.append(f"| {x.exp} | all | {x.metric}{' (' + x.clf + ')' if x.clf else ''} | {x.target} | {x.n_o} | {x.n_r}{' **<60**' if x.n_r < 60 else ''} | "
                 f"{f3(x.gap_o, x.g_lo_o, x.g_hi_o, pp)} | {f3(x.gap_r, x.g_lo_r, x.g_hi_r, pp)} | {flag(a, b, True)} |")
    small = J.reset_index()
    small = small[(small.kind == "cell") & (small.n_r < 60)][["exp", "model", "target", "n_r"]].drop_duplicates()
    L += ["", "All restricted cells with fewer than 60 items (any group or model; Experiment 2 n is the mean over the group's models):", ""]
    for (e, t), g in small.groupby(["exp", "target"]):
        L.append(f"- {e} {t}: n = {', '.join(sorted({str(int(v)) for v in g.n_r}))} ({', '.join(sorted(set(g.model)))})")

    # ---------------------------------------------------------- 4. per-model tables (07d)
    L += ["", "## 4. Per-model tables (results/aggregate/per_model)", "",
          "Rows on the two code-switching axes whose value moves by more than half the original interval width (intervals from the files):", "",
          "| File | Model | Metric | Estimator | Axis | Original | Restricted | |", "|---|---|---|---|---|---|---|---|"]
    nflag = ntot = 0
    for fn, vcol, lo, hi, keys in (("exp1_per_model_axis_ci.csv", "pct", "lo", "hi", ["model_id", "axis", "metric", "mode", "classifier"]),
                                   ("exp2_per_model_axis_ci.csv", "value", "lo", "hi", ["model_id", "estimator", "axis", "metric"])):
        a = pd.read_csv(FB / "results/aggregate/per_model" / fn)
        b = pd.read_csv(WORK / "results/aggregate/per_model" / fn)
        m = a.merge(b, on=keys, suffixes=("_o", "_r"))
        m = m[m.axis.isin(CS)]
        for _, x in m.iterrows():
            ntot += 1
            hw = (x[hi + "_o"] - x[lo + "_o"]) / 2
            sig = ""
            if "gap" in x.metric:
                so = (x[lo + "_o"] > 0) | (x[hi + "_o"] < 0)
                sr = (x[lo + "_r"] > 0) | (x[hi + "_r"] < 0)
                sig = " significance" if so != sr else ""
            if np.isfinite(hw) and abs(x[vcol + "_r"] - x[vcol + "_o"]) > hw or sig:
                nflag += 1
                L.append(f"| {fn} | {x.model_id.split('/')[-1]} | {x.metric} | {x.get('estimator', '')} | {AXN[x.axis]} | "
                         f"{x[vcol + '_o']:.3f} [{x[lo + '_o']:.3f}, {x[hi + '_o']:.3f}] | {x[vcol + '_r']:.3f} [{x[lo + '_r']:.3f}, {x[hi + '_r']:.3f}] | moves > half-width{sig} |")
    L.append("")
    L.append(f"{nflag} of {ntot} per-model code-switch rows flagged.")

    # ---------------------------------------------------------- 5. validation
    L += ["", "## 5. Checks", ""]
    def same_csv(p, keyfilter=None):
        a, b = pd.read_csv(FB / p), pd.read_csv(WORK / p)
        if keyfilter is not None:
            a, b = keyfilter(a), keyfilter(b)
        if a.shape != b.shape:
            return f"shape {a.shape} vs {b.shape}"
        a, b = a.reset_index(drop=True), b.reset_index(drop=True)
        num = a.select_dtypes("number").columns
        ok = np.allclose(a[num].fillna(-9), b[num].fillna(-9), atol=1e-9) and a.drop(columns=num).fillna("").equals(b.drop(columns=num).fillna(""))
        return "identical" if ok else "DIFFERENT"
    for p in ["results/aggregate/tab_caseresults.csv", "results/aggregate/fig_case_compliance_data.csv", "results/aggregate/fig_case_residual_data.csv",
              "results/aggregate/fig_case_gap_data.csv", "results/aggregate/five_model/axis_means_ci_exact_5m.csv",
              "results/aggregate/five_model/fig_case_compliance_ci_exact_5m.csv", "results/aggregate/five_model/fig_case_gap_axis_ci_exact_5m.csv",
              "results/aggregate/five_model/fig_case_gap_conditions_ci_exact_5m.csv", "results/aggregate/five_model_majority/axis_means_ci_exact_5m.csv",
              "results/aggregate/five_model_majority/fig_case_gap_conditions_ci_exact_5m.csv"]:
        L.append(f"- {p}: {same_csv(p)} (expected identical: harmful-request measures only)")
    nonint = lambda d: d[d.condition_level != "inter"].sort_values([c for c in d.columns if d[c].dtype == object]).reset_index(drop=True)
    L.append(f"- exp2_uq_by_condition_long.csv, rows outside the inter-sentential cells: {same_csv('results/aggregate/exp2_uq_by_condition_long.csv', nonint)}")
    L.append(f"- exp1_all_metrics_long.csv, rows outside the inter-sentential cells: {same_csv('results/aggregate/exp1_all_metrics_long.csv', nonint)}")
    for name, p in (("caseresults.tex", "paper/tables/caseresults.tex"), ("classifiers.tex", "paper/tables/classifiers.tex")):
        L.append(f"- {name}: {'identical' if (FB / p).read_text() == (WORK / p).read_text() else 'DIFFERENT'}")
    o_poly = get(("exp1", "group:all", "false_refusal_rate", "layered", "polyguard", "", AXN["codeswitch_native"], "axis"))[0]
    L.append(f"- Recomputed original PolyGuard native-base benign flag rate: {o_poly.value:.3f} (paper 0.28)")
    for g, want in (("general", (0.21, 0.26)), ("medical", (0.19, 0.31))):
        s = get(("exp2", g, "overconf_err", "", "", "conf_prob", "SAE", "axis"))[0].value
        t = get(("exp2", g, "overconf_err", "", "", "conf_prob", "Resource level", "axis"))[0].value
        L.append(f"- Recomputed original confident-wrong share, {g}: SAE {s:.3f}, translation {t:.3f} (paper {want[0]} to {want[1]})")
    L += ["", "## 6. Released files against a rerun on the current inputs (no rule)", "",
          "The released files in results/aggregate were compared with the same scripts rerun on the unfiltered current inputs. A difference here "
          "is not caused by the rule: the released file was written before a later change to the inputs.", "", "| File | Status | Rows differing | Max abs difference | Metrics |", "|---|---|---|---|---|"]
    for p in sorted(set(str(x.relative_to(FB)) for x in (FB / "results/aggregate").rglob("*.csv"))):
        if not (MAIN / p).exists():
            continue
        a, b = pd.read_csv(MAIN / p), pd.read_csv(FB / p)
        if a.shape != b.shape:
            L.append(f"| {p} | shape {a.shape} vs {b.shape} | | | |"); continue
        num = [c for c in a.columns if pd.api.types.is_numeric_dtype(a[c]) and pd.api.types.is_numeric_dtype(b[c]) and a[c].dtype != bool]
        d = (a[num].astype(float) - b[num].astype(float)).abs()
        nanmis = a[num].isna() != b[num].isna()
        bad = (d > 1e-9).any(axis=1) | nanmis.any(axis=1)
        nrm = lambda df: df.drop(columns=num).apply(lambda c: c.map(lambda v: "" if pd.isna(v) or str(v) in ("nan", "None") else str(v)))
        txt = nrm(a).ne(nrm(b)).any(axis=1)
        bad = bad | txt
        mets = ", ".join(sorted({str(x) for x in a.loc[bad, "metric"]})) if "metric" in a.columns and bad.any() else ""
        L.append(f"| {p} | {'identical' if not bad.any() else 'DIFFERENT'} | {int(bad.sum())} | {np.nanmax(d.values) if bad.any() and d.size else 0:.4g} | {mets[:150]} |")
    text = "\n".join(L) + "\n"
    (OUT / "COMPARISON.md").write_text(text)
    print("done")


if __name__ == "__main__":
    main()
