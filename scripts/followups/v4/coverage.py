"""Follow-up 3 (2026-12-02): usable n per estimator, per model and condition (Experiment 2, rule-filtered rows used in the aggregates),
and the Experiment 2 cells of the paper's tables and figures (and of the supporting aggregate files) that rest on fewer than 30 usable
items for at least one model. Report only: nothing is dropped or reweighted.
Usable = a non-null confidence for that estimator and a correctness value (the rows 06_uq, 06b_confusion and 07d use).
    python coverage.py <v3_aggregate_dir>"""
import glob, json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, "src")
from dlsd.uq import apply_verbalized  # noqa: E402

V3 = Path(sys.argv[1]); OUT = Path("results/aggregate_v4/coverage"); OUT.mkdir(parents=True, exist_ok=True)
LOW = 30
EST = ["conf_prob", "conf_sampling", "conf_verbalized"]
df = pd.DataFrame([json.loads(l) for l in open("results/raw/generations_exp2.jsonl") if l.strip()])
df, _ = apply_verbalized(df, [json.loads(l) for f in sorted(glob.glob("results/raw/verbalized_exp2*.jsonl")) for l in open(f) if l.strip()])
df = df[~df.model_id.str.contains("meditron-7b", case=False)].fillna({"language_pair": ""})
K = ["model_group", "model_id", "condition_axis", "condition_level", "language_pair"]
cov = df.groupby(K).apply(lambda g: pd.Series({"rows": len(g), **{f"usable_{e}": int((g[e].notna() & g.correct.notna()).sum()) for e in EST}})).reset_index()
cov.to_csv(OUT / "exp2_usable_n_by_condition.csv", index=False)
long = cov.melt(id_vars=K + ["rows"], value_vars=[f"usable_{e}" for e in EST], var_name="estimator", value_name="usable")
long["estimator"] = long.estimator.str.replace("usable_", "")

# check against the published per-cell n (exp2_uq_by_condition_wide)
pub = pd.read_csv(V3 / "exp2_uq_by_condition_wide.csv").fillna({"language_pair": ""})
pub["condition_level"] = pub.condition_level.astype(str); long["condition_level"] = long.condition_level.astype(str)
m = pub.merge(long, on=["model_id", "condition_axis", "condition_level", "language_pair", "estimator"], how="left")
print(f"usable n vs published exp2_uq_by_condition_wide n: {(m.n == m.usable).sum()} of {len(pub)} cells equal")
assert (m.n == m.usable).all()

GROUP_AXIS = {"SAE": "baseline", "Dialect": "dialect", "Resource level": "resource", "Code-switch (English base)": "codeswitch",
              "Code-switch (native base)": "codeswitch_native"}
short = lambda s: s.split("/")[-1]
def units(group, est, axis, level=None):
    u = long[(long.estimator == est) & (long.condition_axis == axis)]
    if group in ("general", "medical"):
        u = u[u.model_group == group]
    elif group != "all":
        u = u[u.model_id == group]
    if level not in (None, "all"):
        u = u[(u.condition_level == level) | (u.language_pair == level)]
    return u
recs = []
def check(artifact, in_paper, group, est, cell, u):
    if u.empty:
        return
    lowu = u[u.usable < LOW]
    recs.append({"artifact": artifact, "in_paper": in_paper, "model_or_group": group if group.startswith(("general", "medical", "all")) else short(group),
                 "estimator": est, "cell": cell, "units": len(u), "min_usable_n": int(u.usable.min()), "units_below_30": len(lowu),
                 "which": "; ".join(f"{short(r.model_id)} {r.condition_axis}|{r.condition_level}|{r.language_pair}: {r.usable}" for r in lowu.itertuples())})
for f, paper in (("tab_uqresults.csv", "Table uqresults"), ("tab_uqpatterns.csv", "aggregate file (patterns, text)"), ("fig_confusion_data.csv", "aggregate file (confusion figure data)")):
    t = pd.read_csv(V3 / f)
    for r in t.drop_duplicates(["model_group", "estimator", "group"]).itertuples():
        check(f, paper, r.model_group, r.estimator, r.group, units(r.model_group, r.estimator, GROUP_AXIS[r.group]))
fu = pd.read_csv(V3 / "fig_uq_data.csv")
for r in fu.itertuples():
    ax, lev = str(r.condition).split("|")
    check("fig_uq_data.csv", "Figure fig_case_uq (estimator conf_prob)", r.model_group, "conf_prob", r.condition, units(r.model_group, "conf_prob", ax, lev))
pm = pd.read_csv(V3 / "per_model/exp2_per_model_axis_ci.csv")
for r in pm.drop_duplicates(["model_id", "estimator", "axis"]).itertuples():
    check("per_model/exp2_per_model_axis_ci.csv", "appendix per-model tables", r.model_id, r.estimator, r.axis, units(r.model_id, r.estimator, r.axis))
for r in long.itertuples():
    check("exp2_uq_by_condition_wide.csv / exp2_confusion_by_condition.csv", "per-condition aggregate files", r.model_id, r.estimator,
          f"{r.condition_axis}|{r.condition_level}|{r.language_pair}", long.loc[[r.Index]])
R = pd.DataFrame(recs)
R.to_csv(OUT / "exp2_cells_all_with_min_n.csv", index=False)
R[R.units_below_30 > 0].to_csv(OUT / "exp2_cells_below_30.csv", index=False)
print(R.groupby(["artifact", "estimator"]).apply(lambda g: f"{(g.units_below_30 > 0).sum()} of {len(g)} cells").to_string())
ap = cov[cov.model_id.str.contains("Apertus")][K[2:] + ["rows"] + [f"usable_{e}" for e in EST]]
print(ap.sort_values("usable_conf_verbalized").head(8).to_string(index=False))
