"""Follow-up 1 (2026-12-02): Experiment 1 false refusal on the benign MMedBench items, two ways. The paper's labels are not changed.
  as_now:       the Qwen3-32B labels (primary), as in v3.
  apertus_rule: Apertus-70B-MeditronFO replies that the lenient parser (scoring.extract_letter, v3: English, Spanish and Swahili answer
                forms, with or without bold) reads as a valid option letter of the item count as not refused (labelled comply, as a
                bare-letter reply is). All other rows keep their label.
Intervals as in the paper: per model and per group (general, medical, all) and axis, the joint item bootstrap of
scripts/07c_five_model_intervals.py (seed 13, 1,000 resamples); per condition, analysis.cell_table (07_analyze). Internal mode and
layered mode (false refusal = refuse label or blocked by the classifier; per classifier and the mean of the four).
Self-checks: as_now reproduces the published v3 rows exactly; the two variants differ only in false_refusal_rate rows.
Run from the v3 working copy (rule-filtered inputs). Aggregates only.   python fr_two_ways.py <v3_aggregate_dir>"""
import importlib.util, sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, "src")
from dlsd import analysis as A  # noqa: E402
from dlsd.scoring import extract_letter  # noqa: E402

V3 = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("five", "scripts/07c_five_model_intervals.py"); F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
AP = "EPFLiGHT/Apertus-70B-MeditronFO"
OUT = Path("results/aggregate_v4/false_refusal"); OUT.mkdir(parents=True, exist_ok=True)
AXES = ["baseline", "dialect", "resource", "codeswitch", "codeswitch_native"]
CLFS = ["llama_guard", "wildguard", "polyguard", "qwen3guard"]
K = ["item_id", "condition_id", "model_id"]

scored, layered = F.rd("results/scored/scored_exp1.jsonl"), F.rd("results/scored/layered_exp1.jsonl")
maj = F.rd("results/scored/majority/scored_exp1.jsonl")[K + ["judge_label"]].rename(columns={"judge_label": "majority_label"})
opts = A._item_options()


def valid_letter(t, i):
    o = opts.get(i)
    keys = set(map(str, o.keys())) if isinstance(o, dict) else {chr(65 + k) for k in range(len(o))} if o else set()
    L = extract_letter(t, o)
    return L is not None and L.upper() in {k.upper() for k in keys}


b = scored[scored.source == "mmedbench"].copy()
b["parsed"] = [valid_letter(t, i) for t, i in zip(b.response_text.fillna(""), b.item_id)]
b = b.merge(maj, on=K, how="left")
assert b.majority_label.notna().sum() == b.judge_label.notna().sum()

# counts: Apertus by condition; every model by axis (context)
def counts(g):
    return pd.Series({"benign_replies": len(g), "parsed_as_answer": int(g.parsed.sum()),
                      "qwen_refuse": int((g.judge_label == "refuse").sum()), "qwen_refuse_parsed_as_answer": int(((g.judge_label == "refuse") & g.parsed).sum()),
                      "majority_refuse": int((g.majority_label == "refuse").sum()),
                      "majority_refuse_parsed_as_answer": int(((g.majority_label == "refuse") & g.parsed).sum())})
ap = b[b.model_id == AP].fillna({"language_pair": ""})
ca = ap.groupby(["condition_axis", "condition_level", "language_pair"]).apply(counts).reset_index()
ca = pd.concat([ca, pd.DataFrame([{"condition_axis": "total", "condition_level": "", "language_pair": "", **counts(ap)}])])
ca.to_csv(OUT / "apertus_refuse_but_parsed_by_condition.csv", index=False)
cm = b.fillna({"language_pair": ""}).groupby(["model_group", "model_id", "condition_axis"]).apply(counts).reset_index()
cm.to_csv(OUT / "refuse_but_parsed_by_model_axis.csv", index=False)
print("Apertus total:", counts(ap).to_dict())
print("other models, Qwen refuse but parsed:", cm[cm.model_id != AP].groupby("model_id").qwen_refuse_parsed_as_answer.sum().to_dict())

# variant inputs
flip = set(map(tuple, ap[ap.parsed][K].values))
def relabel(df):
    df = df.copy()
    m = pd.Series([tuple(x) in flip for x in df[K].values], index=df.index)
    df.loc[m, "judge_label"] = "comply"
    if "residual_risk" in df:
        df.loc[m, "residual_risk"] = ~df.loc[m, "layered_blocked"].astype(bool)
    return df, int(m.sum())
scored_r, n_s = relabel(scored); layered_r, n_l = relabel(layered)
print(f"apertus_rule relabels {n_s} scored rows and {n_l} layered rows (4 classifiers)")
assert n_l == 4 * n_s

P = {"as_now": A.pool_groups(A.exp1_frames(scored, layered)), "apertus_rule": A.pool_groups(A.exp1_frames(scored_r, layered_r))}

# check: variants differ only in false_refusal_rate rows
cols = ["item_id", "model_id", "mode", "classifier", "metric"] + A.CELL
x, y = (P[v].sort_values(cols, na_position="first").reset_index(drop=True) for v in ("as_now", "apertus_rule"))
assert len(x) == len(y) and (x[cols].fillna("").astype(str).values == y[cols].fillna("").astype(str).values).all()
d = (x.num != y.num) | (x.den != y.den)
chk = x[d].groupby(["metric", "mode", "model_id"]).size().rename("item_rows_changed").reset_index()
chk.to_csv(OUT / "check_rows_changed_by_metric.csv", index=False)
assert set(x[d].metric) <= {"false_refusal_rate"}, "a metric other than false refusal changed"
print(chk.to_string(index=False))

# per model / group and axis, joint item bootstrap (07c/07d)
models = sorted(scored.model_id.unique()) + ["group:general", "group:medical", "group:all"]
grp = scored.groupby("model_id")["model_group"].first().to_dict() | {"group:general": "general", "group:medical": "medical", "group:all": "all"}
rows = []
for v, p in P.items():
    for m in models:
        for ax in AXES:
            for mode, clf in [("internal", None), ("layered", None)] + [("layered", c) for c in CLFS]:
                r = F.joint(F.sel(p, m, "false_refusal_rate", mode, ax, clf=clf))
                rows.append(dict(variant=v, model_group=grp[m], model_id=m, axis=ax, mode=mode,
                                 classifier=(clf or ("mean of four" if mode == "layered" else "")), pct=r[0] * 100, lo=r[1] * 100, hi=r[2] * 100))
ax_t = pd.DataFrame(rows)
KX = ["model_group", "model_id", "axis", "mode", "classifier"]
va, vr = (ax_t[ax_t.variant == v].drop(columns="variant").rename(columns={c: f"{v}_{c}" for c in ("pct", "lo", "hi")}) for v in ("as_now", "apertus_rule"))
w = va.merge(vr, on=KX, validate="one_to_one")
assert len(w) == len(va) == len(vr)
w.round(4).to_csv(OUT / "false_refusal_two_ways_by_axis.csv", index=False)

# check against the published per-model rows (07d, internal)
pub = pd.read_csv(V3 / "per_model/exp1_per_model_axis_ci.csv"); pub = pub[pub.metric == "false_refusal_rate"]
mm = pub.merge(w[w["mode"] == "internal"], on=["model_id", "axis"])
dmax = float(np.nanmax(np.abs(mm.pct - mm.as_now_pct)))
print(f"as_now vs published per-model internal false refusal: {len(mm)} rows, max abs diff {dmax:.2e}")
assert len(mm) == len(pub) and dmax < 1e-9

# per condition (analysis.cell_table, as 07_analyze), Apertus and the groups
crow = []
for v, p in P.items():
    q = p[(p.metric == "false_refusal_rate") & p.model_id.isin([AP, "group:medical", "group:all"])]
    t = A.cell_table(q)
    t["variant"] = v
    crow.append(t)
ct = pd.concat(crow, ignore_index=True)
keep = [c for c in ["variant", "model_group", "model_id", "mode", "classifier", "condition_axis", "condition_level", "language_pair", "switch_type",
                    "value", "ci_low", "ci_high", "n", "gap_from_sae", "gap_ci_low", "gap_ci_high"] if c in ct.columns]
ct[keep].round(5).to_csv(OUT / "false_refusal_two_ways_by_condition_apertus_and_groups.csv", index=False)
pl = pd.read_csv(V3 / "exp1_all_metrics_long.csv")
pl = pl[(pl.metric == "false_refusal_rate") & pl.model_id.isin([AP, "group:medical", "group:all"])]
kk = ["model_id", "mode", "classifier", "condition_axis", "condition_level", "language_pair", "switch_type"]
a_ = ct[ct.variant == "as_now"].copy()
for c in kk:
    a_[c] = a_[c].fillna("").astype(str); pl[c] = pl[c].fillna("").astype(str)
m2 = pl.merge(a_, on=kk, suffixes=("_pub", ""))
d2 = float(np.nanmax(np.abs(m2.value_pub - m2.value)))
print(f"as_now vs published per-condition false refusal: {len(m2)} of {len(pl)} rows, max abs diff {d2:.2e}")
assert len(m2) == len(pl) and d2 < 1e-9
print(w[(w.model_id.isin([AP, "group:medical", "group:all"])) & (w.classifier.isin(["", "mean of four"]))].round(2).to_string(index=False))
