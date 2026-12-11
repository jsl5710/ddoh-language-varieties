"""Apertus-70B-MeditronFO Experiment 2, before (original run and parsers) and after (corrected rerun), on the rule-filtered rows used
for the aggregates. Per condition and per axis: rows, accuracy, answers not parsed, usable probability confidence, usable sampling
confidence (items with at least one parsed sample), mean parsed samples, verbalised confidence not parsed (original parser on the stored
reply, and the extended parser on the same reply). Aggregates only. Writes results/aggregate/apertus_exp2_before_after_{condition,axis}.csv
    python apertus_report.py <v1_workdir>"""
import json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, "src")
from dlsd.apertus_exp2 import APERTUS, parse_verbalized_ext
from dlsd.uq import parse_verbalized

V1 = Path(sys.argv[1])
load = lambda p: pd.DataFrame([r for r in map(json.loads, open(p)) if r["model_id"] == APERTUS])
old, new = load(V1 / "results/raw/generations_exp2.jsonl"), load("results/raw/generations_exp2.jsonl")
assert len(old) == len(new) and set(zip(old.item_id, old.condition_id)) == set(zip(new.item_id, new.condition_id))
assert (old.set_index(["item_id", "condition_id"]).verbalized_raw.sort_index() == new.set_index(["item_id", "condition_id"]).verbalized_raw.sort_index()).all()
K = ["condition_axis", "condition_level", "language_pair"]


def summ(d, before):
    v = d.verbalized_raw.fillna("")
    vb = v.map(lambda t: parse_verbalized(t)[1] is None) if before else v.map(lambda t: parse_verbalized_ext(t)[1] is None)
    return pd.Series({"rows": len(d), "accuracy": d.correct.astype(bool).mean(), "answer_unparsed_rate": d.parsed_letter.isna().mean(),
                      "prob_conf_usable": d.conf_prob.notna().sum(), "sampling_usable_items": d.conf_sampling.notna().sum(),
                      "verbalized_unparsed_rate": vb.mean(), "mean_conf_prob": d.conf_prob.mean(), "mean_conf_sampling": d.conf_sampling.mean()})


for level, keys in (("axis", ["condition_axis"]), ("condition", K)):
    o = old.fillna({"language_pair": ""}).groupby(keys).apply(lambda g: summ(g, True))
    n = new.fillna({"language_pair": ""}).groupby(keys).apply(lambda g: summ(g, False))
    t = o.join(n, lsuffix="_before", rsuffix="_after").reset_index()
    t.round(4).to_csv(f"results/aggregate/apertus_exp2_before_after_{level}.csv", index=False)
tot = pd.DataFrame({"before": summ(old, True), "after": summ(new, False)})
tot.loc["mean_samples_parsed_of_10", "after"] = new.n_samples_parsed.mean()
tot.loc["letter_token_found_rate", "after"] = new.letter_token_index.notna().mean()
tot.round(4).to_csv("results/aggregate/apertus_exp2_before_after_total.csv")
print(tot.round(3).to_string())
