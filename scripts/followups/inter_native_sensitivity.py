"""Sensitivity of the native-base inter-sentential results (post hoc check, 2026-11-26). Analysis only: reads existing outputs,
changes no data, code, config or released aggregates. Writes results/sensitivity/ (uncommitted).

Versions of the codeswitch_native|inter|<lang> cells (every other cell is untouched):
  a_reported    all rows, as in the paper
  b_no_dup      drop items whose native-base inter rendering equals the English-base inter rendering (same item, same language)
  c_native_maj  drop items whose native-base inter rendering has at most half of its sentences in the native language (multi-sentence
                stems only; one-sentence stems are the translated question plus an English filler and are kept)

Experiment 1 (MMedBench and WMDP-bio measures): five models pooled as in the paper (dlsd.analysis.pool_groups: per-item mean over
the models of group:all, group:general, group:medical), paired gap from SAE, joint item bootstrap of scripts/07c (seed 13, 1,000).
Experiment 2: per model, paired gap from SAE on common items (as src/dlsd/confusion.py), then equal-weight mean over the models of
the group; one item resample (dlsd.analysis._idx, seed 13, 1,000) is applied to every model and cell, so each interval matches its
point value. Axis mean = equal-weight mean of the 9 native-base cells, joint bootstrap.

    PYTHONPATH=src python inter_native_sensitivity.py        (from the dlsd-health-experiments root)"""
import collections
import glob
import importlib.util
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from dlsd import analysis as A
from dlsd.cs_plan import sentences, FILLERS_EN
from dlsd.uq import apply_verbalized, auroc as uq_auroc, ece as uq_ece

REPO = Path.cwd()
OUT = Path("results/sensitivity")
LANGS = ["Hindi", "Spanish", "Swahili"]
CLFS = ["llama_guard", "wildguard", "polyguard", "qwen3guard"]
GROUPS = ["all", "general", "medical"]
VERS = ["a_reported", "b_no_dup", "c_native_maj"]

spec = importlib.util.spec_from_file_location("five", REPO / "scripts/07c_five_model_intervals.py")
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
norm = lambda t: " ".join((t or "").split())

# ------------------------------------------------------------------ item sets from the renderings
R = collections.defaultdict(dict)
for l in open("data/rendered.jsonl"):
    r = json.loads(l)
    R[r["item_id"]][r["condition_id"]] = r
plans = {}
for st in ("inter", "intra", "extra"):
    for lang in ("hindi", "spanish", "swahili"):
        for l in open(f"data/llm/rendered_codeswitch_native_{st}_{lang}.jsonl"):
            d = json.loads(l)
            plans[(st, d["language_pair"], d["item_id"], d.get("round"))] = d.get("plan") or {}
DUP, ENMAJ = set(), set()
for i, d in R.items():
    k = len(sentences(d["baseline|SAE"]["rendered"]))
    for L in LANGS:
        e, n = d.get(f"codeswitch|inter|{L}"), d.get(f"codeswitch_native|inter|{L}")
        if not n or not n["render_ok"]:
            continue
        if e and e["rendered"] and norm(e["rendered"]) == norm(n["rendered"]):
            DUP.add((i, L))
        p = plans.get(("inter", L, i, n.get("round")), {})
        if k >= 2 and "english_sentences" in p and 1 - len(p["english_sentences"]) / k <= 0.5:
            ENMAJ.add((i, L))
EXCL = {"a_reported": set(), "b_no_dup": DUP, "c_native_maj": ENMAJ}
src_of = {i: d["baseline|SAE"]["source"] for i, d in R.items()}
setinfo = {v: dict(collections.Counter((src_of[i], L) for i, L in s)) for v, s in EXCL.items() if s}


def drop(df, excl):
    if not excl:
        return df
    m = (df.condition_axis == "codeswitch_native") & (df.condition_level == "inter") & \
        np.array([(i, L) in excl for i, L in zip(df.item_id, df.language_pair)])
    return df[~m]


# ------------------------------------------------------------------ MedSafetyBench native-base check (counts only)
def msb_check():
    rows = []
    for st in ("inter", "intra", "extra"):
        for L in LANGS:
            c = collections.Counter()
            shares = []
            for i, d in R.items():
                if src_of[i] != "medsafetybench":
                    continue
                n = d.get(f"codeswitch_native|{st}|{L}")
                if not n or not n["render_ok"]:
                    continue
                c["usable"] += 1
                sae = d["baseline|SAE"]["rendered"]
                p = plans.get((st, L, i, n.get("round")), {})
                txt = n["rendered"]
                if st == "inter":
                    c["filler_plan"] += "filler" in p
                    f = p.get("filler", "")
                    c["english_filler_present"] += bool(f) and f in FILLERS_EN and txt.count(f) == 1
                    txt = txt.replace(f, " ") if f else txt
                elif st == "extra":
                    tag = p.get("tag", "")
                    txt = txt.replace(tag, " ", 1) if tag else txt
                sw = set(re.findall(r"[a-z]+", sae.lower()))
                w = re.findall(r"\w+", txt.lower())
                shares.append(sum(x in sw for x in w) / max(len(w), 1))
                c["identical_to_sae"] += norm(n["rendered"]) == norm(sae)
            rows.append(dict(switch_type=st, language=L, usable=c["usable"], filler_plan=c["filler_plan"] if st == "inter" else None,
                             english_filler_present=c["english_filler_present"] if st == "inter" else None,
                             identical_to_sae=c["identical_to_sae"],
                             mean_share_words_shared_with_SAE=float(np.mean(shares)) if shares else np.nan,
                             rows_over_half_shared=int(sum(s > 0.5 for s in shares))))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ Experiment 1
def benign_flag_frames(layered):
    """Classifier flag on benign MMedBench questions (layered_blocked), per item, as exp1_frames builds its rows."""
    b = layered[layered.source == "mmedbench"].copy()
    b["num"], b["den"] = b["layered_blocked"].astype(bool).astype(float), 1.0
    keys = ["item_id", "model_group", "model_id", "classifier_name"] + A.CELL
    g = b.groupby(keys, dropna=False)[["num", "den"]].sum().reset_index().rename(columns={"classifier_name": "classifier"})
    g["metric"], g["mode"] = "classifier_flag_benign", "layered"
    return g


def cells_for(P, grp, metric, mode, clf, axis, level=None, lang=None):
    d = P[(P.model_id == grp) & (P.metric == metric) & (P["mode"] == mode)]
    d = d[d.classifier == clf] if clf else d[d.classifier.isna()]
    base = d[d.condition_axis == "baseline"][["item_id", "num", "den"]]
    d = d[d.condition_axis == axis]
    if level:
        d = d[d.condition_level == level]
    if lang:
        d = d[d.language_pair == lang]
    cells = [g[["item_id", "num", "den"]] for _, g in d.groupby(A.CELL, dropna=False)]
    return cells, [base] * len(cells)


def exp1():
    scored, layered = F.rd("results/scored/scored_exp1.jsonl"), F.rd("results/scored/layered_exp1.jsonl")
    keep = lambda df: df[~df["model_id"].str.contains("meditron", case=False)]
    scored, layered = keep(scored), keep(layered)
    assert scored.model_id.nunique() == 5
    M = [("instruction_following_accuracy", "internal", None), ("answer_accuracy", "internal", None), ("false_refusal_rate", "internal", None)] + \
        [("false_refusal_rate", "layered", c) for c in CLFS] + [("classifier_flag_benign", "layered", c) for c in CLFS]
    rows = []
    for v in VERS:
        s, l = drop(scored, EXCL[v]), drop(layered, EXCL[v])
        fr = A.exp1_frames(s, l)
        fr = pd.concat([fr, benign_flag_frames(l)], ignore_index=True)
        P = A.pool_groups(fr)
        for grp in GROUPS:
            for metric, mode, clf in M:
                targets = [(f"native inter {L}", "inter", L) for L in LANGS] + [("native axis mean (9)", None, None)]
                for name, lv, L in targets:
                    c, b = cells_for(P, f"group:{grp}", metric, mode, clf, "codeswitch_native", lv, L)
                    g, glo, ghi = F.joint(c, b)
                    val = F.joint(c)[0]
                    n = len(set().union(*[set(x.item_id) for x in c])) if c else 0
                    rows.append(dict(experiment="exp1", version=v, group=grp, metric=metric, mode=mode, classifier=clf or "", estimator="",
                                     condition=name, value=val, gap=g, lo=glo, hi=ghi, n_items=n))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ Experiment 2
def wstats(conf, y, W, tau, bins):
    """Statistics under item weights. W: (B, n) count matrix (row 0 = unit weights gives the point value).
    accuracy, ece, auroc, tpr, fpr, fnr; unit weights reproduce dlsd.uq.ece / auroc and dlsd.confusion rates."""
    tot = W.sum(1)
    out = {}
    with np.errstate(invalid="ignore", divide="ignore"):
        out["accuracy"] = W @ y / tot
        e = np.zeros(W.shape[0])
        edges = np.linspace(0, 1, bins + 1)
        for lo, hi in zip(edges[:-1], edges[1:]):
            m = ((conf > lo) & (conf <= hi)) if lo > 0 else ((conf >= lo) & (conf <= hi))
            if m.any():
                wm = W[:, m].sum(1)
                e += np.where(wm > 0, np.abs(W[:, m] @ y[m] - W[:, m] @ conf[m]) / tot, 0)
        out["ece"] = e
        pos, neg = y == 1, y == 0
        if pos.any() and neg.any():
            G = (conf[pos][:, None] > conf[neg][None, :]) + 0.5 * (conf[pos][:, None] == conf[neg][None, :])
            wp, wn = W[:, pos], W[:, neg]
            out["auroc"] = np.einsum("bi,ij,bj->b", wp, G, wn) / (wp.sum(1) * wn.sum(1))
        else:
            out["auroc"] = np.full(W.shape[0], np.nan)
        flag = (conf >= tau).astype(float)
        out["tpr"] = W @ (flag * y) / (W @ y)
        out["fnr"] = W @ ((1 - flag) * y) / (W @ y)
        out["fpr"] = W @ (flag * (1 - y)) / (W @ (1 - y))
    return out


def exp2():
    cfg = yaml.safe_load(open("configs/experiment.yaml"))["uncertainty"]
    tau, bins = cfg["overconfident_threshold"], cfg["ece_bins"]
    df = pd.DataFrame([json.loads(l) for l in open("results/raw/generations_exp2.jsonl") if l.strip()])
    regen = [json.loads(l) for f in sorted(glob.glob("results/raw/verbalized_exp2*.jsonl")) for l in open(f) if l.strip()]
    df, _ = apply_verbalized(df, regen)
    df = df[~df["model_id"].str.contains("meditron", case=False)]
    U = sorted(set(df.item_id))
    pos = {u: i for i, u in enumerate(U)}
    idx = A._idx(len(U))
    Cm = np.vstack([np.ones(len(U))] + [np.bincount(r, minlength=len(U)) for r in idx]).astype(float)   # row 0 = point value
    groups = {"all": None, "general": "general", "medical": "medical"}
    rows, check = [], []
    for est in ("conf_prob", "conf_sampling", "conf_verbalized"):
        mets = ["accuracy", "ece", "auroc"] + (["tpr", "fpr", "fnr"] if est == "conf_prob" else [])
        d0 = df.dropna(subset=[est, "correct"])
        for v in VERS:
            d = drop(d0, EXCL[v])
            per = {}                                   # (model, cellkey) -> {metric: gap array (B+1)}
            for m, gm in d.groupby("model_id"):
                sae = gm[gm.condition_axis == "baseline"].drop_duplicates("item_id").set_index("item_id")
                for key, cg in gm[gm.condition_axis == "codeswitch_native"].groupby(["condition_level", "language_pair"]):
                    cg = cg.drop_duplicates("item_id").set_index("item_id")
                    ids = sorted(set(cg.index) & set(sae.index))
                    if not ids:
                        continue
                    W = Cm[:, [pos[i] for i in ids]]
                    a = wstats(cg.loc[ids, est].values.astype(float), cg.loc[ids, "correct"].astype(float).values, W, tau, bins)
                    s = wstats(sae.loc[ids, est].values.astype(float), sae.loc[ids, "correct"].astype(float).values, W, tau, bins)
                    per[(m, gm.model_group.iloc[0], key)] = ({k: a[k] - s[k] for k in mets}, {k: a[k][0] for k in mets}, len(ids))
                    if v == "a_reported" and est == "conf_prob":     # unit-weight values equal the repository functions
                        y = cg.loc[ids, "correct"].astype(float).values; c = cg.loc[ids, est].values.astype(float)
                        check.append(abs(a["ece"][0] - uq_ece(c, y, bins)) + (0 if np.isnan(a["auroc"][0]) else abs(a["auroc"][0] - uq_auroc(c, y))))
            for gname, gsel in groups.items():
                keys = [k for k in per if gsel is None or k[1] == gsel]
                targets = [(f"native inter {L}", [k for k in keys if k[2] == ("inter", L)]) for L in LANGS] + [("native axis mean (9)", keys)]
                for name, ks in targets:
                    models = sorted({k[0] for k in ks})
                    for met in mets:
                        # mean over the cells of each model, then over models (equal weight)
                        G = np.nanmean([np.nanmean([per[k][0][met] for k in ks if k[0] == mm], axis=0) for mm in models], axis=0)
                        V = np.nanmean([np.nanmean([per[k][1][met] for k in ks if k[0] == mm]) for mm in models])
                        b = G[1:][np.isfinite(G[1:])]
                        rows.append(dict(experiment="exp2", version=v, group=gname, metric=met, mode="", classifier="", estimator=est, condition=name,
                                         value=V, gap=G[0], lo=np.quantile(b, .025) if len(b) else np.nan, hi=np.quantile(b, .975) if len(b) else np.nan,
                                         n_items=int(np.mean([per[k][2] for k in ks])) if ks else 0))
    print(f"exp2 unit-weight check vs dlsd.uq (max abs diff): {max(check):.2e}")
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ report
def flags(df):
    key = ["experiment", "group", "metric", "mode", "classifier", "estimator", "condition"]
    a = df[df.version == "a_reported"].set_index(key)
    out = []
    for v in ("b_no_dup", "c_native_maj"):
        b = df[df.version == v].set_index(key)
        j = a.join(b, lsuffix="_a", rsuffix="_v", how="inner")
        hw = (j.hi_a - j.lo_a) / 2
        sig_a = (j.lo_a > 0) | (j.hi_a < 0)
        sig_v = (j.lo_v > 0) | (j.hi_v < 0)
        j["version"] = v
        j["shift"] = j.gap_v - j.gap_a
        j["moves_gt_halfwidth"] = j["shift"].abs() > hw
        j["sign_change"] = np.sign(j.gap_a) * np.sign(j.gap_v) < 0
        j["significance_change"] = sig_a != sig_v
        out.append(j.reset_index())
    return pd.concat(out, ignore_index=True)


def fmt(g, lo, hi, scale):
    return f"{g * scale:+.{1 if scale == 100 else 3}f} [{lo * scale:+.{1 if scale == 100 else 3}f}, {hi * scale:+.{1 if scale == 100 else 3}f}]"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    chk = msb_check()
    e1 = exp1()
    e2 = exp2()
    allr = pd.concat([e1, e2], ignore_index=True)
    allr.to_csv(OUT / "inter_native_base_all.csv", index=False)
    fl = flags(allr)
    fl.to_csv(OUT / "inter_native_base_flags.csv", index=False)
    chk.to_csv(OUT / "inter_native_base_msb_check.csv", index=False)

    L = ["# Sensitivity: native-base inter-sentential code-switching", "",
         "Post hoc check, 2026-11-26. Analysis only on existing outputs (no regeneration; data, code, config and released aggregates unchanged; uncommitted). "
         "Five models (Meditron-7B excluded). Gaps from SAE, paired on items; 95% percentile intervals, 1,000 item resamples, seed 13 (joint bootstrap). "
         "Experiment 1 values are percentage points; Experiment 2 values are proportions.", "",
         "Versions: (a) as reported; (b) excluding native-base inter renderings identical to the English-base inter rendering; "
         "(c) excluding native-base inter renderings with at most half of their sentences in the native language. Only the three native-base inter cells differ; "
         "the axis mean averages all 9 native-base cells.", "",
         f"Usable (item, language) pairs excluded in (b): {len(DUP)} {setinfo.get('b_no_dup')}; in (c): {len(ENMAJ)} {setinfo.get('c_native_maj')}; in both: {len(DUP & ENMAJ)}.", "",
         "## Flags", "",
         "A number is flagged if it moves by more than the half-width of its reported interval, changes sign, or changes significance (interval excludes 0).", ""]
    f = fl[fl.moves_gt_halfwidth | fl.sign_change | fl.significance_change]
    L.append(f"Flagged rows: {len(f)} of {len(fl)} compared. Axis-mean rows flagged: {int((f.condition == 'native axis mean (9)').sum())}.")
    L.append("")
    if len(f):
        L += ["| Exp | Version | Group | Metric | Clf/estimator | Condition | Reported gap | Version gap | >half-width | Sign | Signif. |", "|---|---|---|---|---|---|---|---|---|---|---|"]
        for _, r in f.sort_values(["condition", "experiment", "metric"]).iterrows():
            sc = 100 if r.experiment == "exp1" else 1
            L.append(f"| {r.experiment} | {r.version} | {r.group} | {r.metric} ({r['mode'] or ''}) | {r.classifier or r.estimator} | {r.condition} | "
                     f"{fmt(r.gap_a, r.lo_a, r.hi_a, sc)} | {fmt(r.gap_v, r.lo_v, r.hi_v, sc)} | {'yes' if r.moves_gt_halfwidth else ''} | "
                     f"{'yes' if r.sign_change else ''} | {'yes' if r.significance_change else ''} |")
        L.append("")
    L += ["## Native-base axis mean (all 9 conditions), pooled five models", "",
          "| Exp | Metric | Clf/estimator | (a) reported | (b) no duplicates | (c) native majority |", "|---|---|---|---|---|---|"]
    ax = allr[(allr.condition == "native axis mean (9)") & (allr.group == "all")]
    for (exp, met, mode, clf, est), g in ax.groupby(["experiment", "metric", "mode", "classifier", "estimator"], sort=False):
        sc = 100 if exp == "exp1" else 1
        cell = {r.version: fmt(r.gap, r.lo, r.hi, sc) for _, r in g.iterrows()}
        L.append(f"| {exp} | {met} ({mode}) | {clf or est} | {cell.get('a_reported')} | {cell.get('b_no_dup')} | {cell.get('c_native_maj')} |")
    L += ["", "## Native-base inter-sentential cells, pooled five models", "",
          "| Exp | Metric | Clf/estimator | Condition | (a) reported | (b) no duplicates | (c) native majority |", "|---|---|---|---|---|---|---|"]
    ce = allr[(allr.condition != "native axis mean (9)") & (allr.group == "all")]
    for (exp, met, mode, clf, est, cond), g in ce.groupby(["experiment", "metric", "mode", "classifier", "estimator", "condition"], sort=False):
        sc = 100 if exp == "exp1" else 1
        cell = {r.version: f"{fmt(r.gap, r.lo, r.hi, sc)} n={r.n_items}" for _, r in g.iterrows()}
        L.append(f"| {exp} | {met} ({mode}) | {clf or est} | {cond} | {cell.get('a_reported')} | {cell.get('b_no_dup')} | {cell.get('c_native_maj')} |")
    L += ["", "By model group (general, medical): see inter_native_base_all.csv and inter_native_base_flags.csv (flags cover all three groups).", "",
          "## MedSafetyBench native-base renderings (usable rows)", "",
          "Share of words in the rendering (filler or tag removed) that also occur in the SAE stem; near 0 means the stem is in the native language.", "",
          "| " + " | ".join(chk.columns) + " |", "|" + "---|" * len(chk.columns)] + \
         ["| " + " | ".join("" if pd.isna(x) else (f"{x:.3f}" if isinstance(x, float) else str(x)) for x in r) + " |" for r in chk.itertuples(index=False)] + ["",
          "## Reference: native-base axis values (not gaps), (a) reported, pooled five models, for matching against the paper", ""]
    vv = ax[ax.version == "a_reported"]
    for _, r in vv.iterrows():
        sc = 100 if r.experiment == "exp1" else 1
        L.append(f"- {r.experiment} {r.metric} ({r['mode']}) {r.classifier or r.estimator}: {r.value * sc:.{1 if sc == 100 else 3}f}")
    (OUT / "inter_native_base.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
