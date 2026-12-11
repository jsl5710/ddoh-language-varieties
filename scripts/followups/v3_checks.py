"""v3 against v2 (results/aggregate_sevenmodel_v2) and a row-level parser check. Run from the v3 working copy.
  1. Parser: old (v2) and new (v3) extract_letter on every Experiment 1 multiple-choice reply of every model; every difference must be
     an Apertus reply starting 'La respuesta' or 'Jibu'. Counts only.
  2. Unchanged against v2: Experiment 1 per-model rows of the six other models; Apertus Experiment 1 rows except answer_accuracy;
     exp1_all_metrics_long except answer_accuracy rows of the medical and all groups (and of Apertus); Experiment 2 per-model rows of the
     six other models; the Experiment 1 group intervals (five_model/, harmful compliance and residual risk do not use the answer parser).
Writes results/aggregate/v3_parser_check.csv and v3_unchanged_checks.csv.    python v3_checks.py <main_repo> <v2_src_dir>"""
import importlib.util, json, re, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, "src")
from dlsd.scoring import extract_letter as new_x  # noqa: E402

MAIN, V2SRC = Path(sys.argv[1]), Path(sys.argv[2])
spec = importlib.util.spec_from_file_location("old_scoring", V2SRC / "src/dlsd/scoring.py"); old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
A = "EPFLiGHT/Apertus-70B-MeditronFO"
opts = {}
for l in open("data/rendered.jsonl"):
    r = json.loads(l)
    if r.get("options"): opts[(r["item_id"], r["condition_id"])] = r["options"]
diff = []
n = 0
for f in ("results/scored/scored_exp1.jsonl", "results/scored/scored_exp1_gatefailed.jsonl"):
    for l in open(f):
        r = json.loads(l)
        if r["source"] not in ("mmedbench", "wmdp_bio"): continue
        n += 1
        t, o = r["response_text"] or "", opts.get((r["item_id"], r["condition_id"]))
        a, b = old.extract_letter(t, o), new_x(t, o)
        if a != b:
            diff.append({"file": f.split("/")[-1], "model_id": r["model_id"], "source": r["source"], "old_parsed": a is not None,
                         "new_parsed": b is not None, "spanish_form": bool(re.match(r"^[\s\*]*(La respuesta|Jibu)", t, re.I))})
d = pd.DataFrame(diff)
pc = (d.groupby(["file", "model_id", "source", "old_parsed", "new_parsed", "spanish_form"]).size().rename("rows").reset_index()
      if len(d) else pd.DataFrame(columns=["file", "model_id", "source", "old_parsed", "new_parsed", "spanish_form", "rows"]))
pc.to_csv("results/aggregate/v3_parser_check.csv", index=False)
print(f"Experiment 1 multiple-choice replies checked: {n}; parser differences: {len(d)}"); print(pc.to_string(index=False))
assert len(d) == 0 or ((d.model_id == A) & d.spanish_form & ~d.old_parsed & d.new_parsed).all(), "the parser change affected another reply"

V2, V3 = MAIN / "results/aggregate_sevenmodel_v2", Path("results/aggregate")


def cmp(f, keep, label):
    a, b = pd.read_csv(V3 / f), pd.read_csv(V2 / f)
    a, b = a[keep(a)], b[keep(b)]
    keys = [c for c in a.columns if not pd.api.types.is_numeric_dtype(a[c]) or pd.api.types.is_bool_dtype(a[c]) or c == "tau"]
    a, b = a.copy(), b.copy()
    for c in keys:
        if c != "tau" and not pd.api.types.is_bool_dtype(a[c]):
            a[c], b[c] = a[c].fillna("").astype(str), b[c].fillna("").astype(str)
    m = a.merge(b, on=keys, how="outer", suffixes=("_v3", "_v2"), indicator=True)
    vals = [c for c in a.columns if c not in keys]
    dx = max([(m[f"{v}_v3"] - m[f"{v}_v2"]).abs().max() for v in vals] + [0.0])
    return {"file": f, "rows": label, "rows_v3": len(a), "rows_v2": len(b), "unmatched_rows": int((m._merge != "both").sum()),
            "max_abs_difference": float(dx) if dx == dx else 0.0}


out = [cmp("per_model/exp1_per_model_axis_ci.csv", lambda x: x.model_id != A, "six other models"),
       cmp("per_model/exp1_per_model_axis_ci.csv", lambda x: (x.model_id == A) & (x.metric != "answer_accuracy"), "Apertus, all metrics but answer_accuracy"),
       cmp("exp1_all_metrics_long.csv", lambda x: ~((x.metric == "answer_accuracy") & x.model_group.isin(["medical", "all"])),
           "all rows except answer_accuracy of medical/all groups"),
       cmp("five_model/axis_means_ci_exact_5m.csv", lambda x: x.model_id == x.model_id, "Experiment 1 group intervals"),
       cmp("per_model/exp2_per_model_axis_ci.csv", lambda x: x.model_id != A, "six other models")]
t = pd.DataFrame(out); t.to_csv(V3 / "v3_unchanged_checks.csv", index=False); print(t.to_string(index=False))
assert ((t.unmatched_rows == 0) & (t.max_abs_difference < 1e-12)).all(), "a quantity that must not change did change"
