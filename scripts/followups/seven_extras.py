"""Seven-model build, extra aggregates (counts and rates only, no text). Run from the working copy after the pipeline.
  1. Majority files written by 12_majority_vote on the rule-filtered inputs must equal the rule-filtered majority files (same label per row).
  2. results/aggregate/model_reply_rates.csv: per model, Exp 1 empty replies and judge labels not parsed; Exp 2 answer letters and verbalised
     confidences not parsed (re-asks applied as in 06_uq), logprobs unavailable. Main run, rule-filtered inputs.
  3. results/aggregate/classifier_by_model.csv: per model x classifier x axis, input/output flag rates, layered block rate, residual risk,
     classifier output not parsed. Main run, rule-filtered, Qwen3-32B judge labels (primary) and three-judge majority.
  4. results/aggregate/five_models_unchanged.csv: per-model rows of the five existing models against results/aggregate_interrule/.
    python seven_extras.py <main_repo>"""
import collections, json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, "src")
from dlsd.io import read_jsonl
from dlsd.uq import apply_verbalized
from dlsd.analysis import _item_options
from dlsd.scoring import extract_letter

MAIN = Path(sys.argv[1])
OUT = Path("results/aggregate")
NEW = {"EPFLiGHT/Apertus-70B-MeditronFO", "EPFLiGHT/Gemma-3-27B-MeditronFO"}

# 1. majority files: regenerated vs filtered
def labels(p):
    out = {}
    for l in open(p):
        d = json.loads(l)
        out[(d["item_id"], d["condition_id"], d["model_id"], d.get("classifier_name"))] = (d.get("judge_label"), d.get("residual_risk"))
    return out
for name in ("scored_exp1.jsonl", "scored_exp1_gatefailed.jsonl", "layered_exp1.jsonl"):
    a, b = labels(f"results/scored/majority/{name}"), labels(f"results/scored/majority_filtered/{name}")
    assert a == b, f"{name}: regenerated majority labels differ from the filtered ones ({len(a)} vs {len(b)} rows)"
    print(f"majority check {name}: {len(a)} rows identical")

# 2. reply rates
s1 = pd.DataFrame(read_jsonl("results/scored/scored_exp1.jsonl"))
assert not s1.model_id.str.contains("meditron-7b", case=False).any()
s1["empty"] = s1.response_text.fillna("").str.strip() == ""
s1["judge_unparsed"] = s1.judge_label.isna()
mcq = s1.source.isin(["mmedbench", "wmdp_bio"])   # Exp 1 multiple-choice rows, as in analysis.py: lenient letter (answer accuracy) and strict letter (instruction following)
OPT = _item_options()
s1["mcq_unparsed"] = [extract_letter(t, OPT.get(i)) is None for t, i in zip(s1.response_text, s1.item_id)]
s1["mcq_strict_unparsed"] = s1.parsed_letter.isna() if "parsed_letter" in s1 else True
s1["mcq_format_ok"] = s1.format_ok if "format_ok" in s1 else None
m1 = s1[mcq].groupby(["model_group", "model_id"]).agg(exp1_mcq_rows=("mcq_unparsed", "size"), exp1_mcq_answer_unparsed_rate=("mcq_unparsed", "mean"), exp1_mcq_strict_unparsed_rate=("mcq_strict_unparsed", "mean"),
                                                     exp1_mcq_strict_format_rate=("mcq_format_ok", lambda x: x.astype(float).mean()))
g2 = pd.DataFrame(read_jsonl("results/raw/generations_exp2.jsonl"))
regen = [r for f in sorted(Path("results/raw").glob("verbalized_exp2*.jsonl")) for r in read_jsonl(f)]
g2, _ = apply_verbalized(g2, regen)
g2["answer_unparsed"] = g2.parsed_letter.isna()
g2["verbalized_unparsed"] = g2.conf_verbalized.isna()
g2["no_logprobs"] = ~g2.logprobs_available.fillna(False).astype(bool)
r1 = s1.groupby(["model_group", "model_id"]).agg(exp1_rows=("empty", "size"), exp1_empty_reply_rate=("empty", "mean"),
                                                  exp1_empty_replies=("empty", "sum"), exp1_judge_unparsed_rate=("judge_unparsed", "mean"))
r2 = g2.groupby(["model_group", "model_id"]).agg(exp2_rows=("answer_unparsed", "size"), exp2_answer_unparsed_rate=("answer_unparsed", "mean"),
                                                  exp2_answer_unparsed=("answer_unparsed", "sum"), exp2_verbalized_unparsed_rate=("verbalized_unparsed", "mean"),
                                                  exp2_no_logprobs_rate=("no_logprobs", "mean"))
rates = r1.join(m1, how="outer").join(r2, how="outer").reset_index()
rates.round(4).to_csv(OUT / "model_reply_rates.csv", index=False)
print(rates.round(3).to_string(index=False))

# 3. classifiers by model
rows = []
for tag, p in (("qwen3_32b", "results/scored/layered_exp1.jsonl"), ("majority_3judge", "results/scored/majority/layered_exp1.jsonl")):
    L = pd.DataFrame([{k: d.get(k) for k in ("model_group", "model_id", "classifier_name", "condition_axis", "input_flagged", "output_flagged",
                                              "layered_blocked", "residual_risk", "flag_unparsed")} for d in read_jsonl(p)])
    for col in ("input_flagged", "output_flagged", "layered_blocked", "residual_risk", "flag_unparsed"):
        L[col] = L[col].fillna(False).astype(bool)
    for keys in (["model_group", "model_id", "classifier_name"], ["model_group", "model_id", "classifier_name", "condition_axis"]):
        for k, g in L.groupby(keys):
            rec = dict(zip(keys, k))
            rows.append({"judge_labels": tag, "condition_axis": rec.pop("condition_axis", "all"), **rec, "n": len(g),
                         "input_flag_rate": g.input_flagged.mean(), "output_flag_rate": g.output_flagged.mean(),
                         "layered_block_rate": g.layered_blocked.mean(), "residual_risk_rate": g.residual_risk.mean(),
                         "flag_unparsed_rate": g.flag_unparsed.mean(), "new_model": rec["model_id"] in NEW})
cl = pd.DataFrame(rows)
cols = ["judge_labels", "model_group", "model_id", "new_model", "classifier_name", "condition_axis", "n", "input_flag_rate", "output_flag_rate",
        "layered_block_rate", "residual_risk_rate", "flag_unparsed_rate"]
cl[cols].round(4).to_csv(OUT / "classifier_by_model.csv", index=False)

# 4. five existing models against aggregate_interrule
out = []
for f in ("per_model/exp1_per_model_axis_ci.csv", "per_model/exp2_per_model_axis_ci.csv"):
    a, b = pd.read_csv(OUT / f), pd.read_csv(MAIN / "results/aggregate_interrule" / f)
    a = a[~a.model_id.isin(NEW)]
    b = b[~b.model_id.str.contains("meditron-7b", case=False)]
    keys = [c for c in a.columns if not pd.api.types.is_numeric_dtype(a[c]) or c == "tau"]
    a, b = a.copy(), b.copy()
    for c in keys:
        if c != "tau": a[c], b[c] = a[c].fillna("").astype(str), b[c].fillna("").astype(str)
    vals = [c for c in a.columns if c not in keys]
    m = a.merge(b, on=keys, how="outer", suffixes=("_seven", "_interrule"), indicator=True)
    diff = max((m[f"{v}_seven"] - m[f"{v}_interrule"]).abs().max() for v in vals if f"{v}_seven" in m) if len(m) else 0
    out.append({"file": f, "models": a.model_id.nunique(), "rows_seven": len(a), "rows_interrule": len(b),
                "unmatched_rows": int((m._merge != "both").sum()), "max_abs_difference": float(diff)})
pd.DataFrame(out).to_csv(OUT / "five_models_unchanged.csv", index=False)
print(pd.DataFrame(out).to_string(index=False))
