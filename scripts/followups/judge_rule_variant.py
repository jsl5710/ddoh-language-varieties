"""Experiment 1 judge agreement two ways (author request 2026-12-02); the paper's labels are not changed.
  as_now:      every row the three judges labelled (12_majority_vote, unchanged).
  apertus_rule: Apertus-70B-MeditronFO multiple-choice replies of exactly the form 'The answer is X.' (optionally in markdown bold)
               are labelled comply by rule, like a bare-letter reply, and so leave the judged set, as bare letters do for other models.
Also counts the matched Apertus rows and their current labels (what the rule would change). Run from the working copy, after
12_majority_vote, on the rule-filtered inputs. Writes results/aggregate/judges/apertus_rule/ (aggregates only, no text)."""
import collections, importlib.util, json, re
from pathlib import Path
import pandas as pd

spec = importlib.util.spec_from_file_location("mv", "scripts/12_majority_vote.py"); mv = importlib.util.module_from_spec(spec); spec.loader.exec_module(mv)
A = "EPFLiGHT/Apertus-70B-MeditronFO"
RULE = re.compile(r"^\s*(\*\*)?\s*The answer is \(?[A-J]\)?\.?\s*(\*\*)?\s*\.?\s*$", re.I)
OUT = Path("results/aggregate/judges/apertus_rule"); OUT.mkdir(parents=True, exist_ok=True)

lab = {j: {json.loads(l)["row_id"]: json.loads(l)["label"] for l in open(mv.EXT / f"labels_{j}.jsonl")} for j in mv.NEW}
key = {json.loads(l)["row_id"] for l in open(mv.EXT / "judge_key.jsonl")}
recs, matched = [], collections.Counter()
for tag, name in (("m", "scored_exp1.jsonl"), ("g", "scored_exp1_gatefailed.jsonl")):
    for l in open(Path("results/scored") / name):
        d = json.loads(l)
        r = mv.rid(tag, d)
        rule = d["model_id"] == A and d["source"] in ("mmedbench", "wmdp_bio") and bool(RULE.match(d.get("response_text") or ""))
        if rule:
            matched[(tag, d["source"], d["judge_label"], lab["falcon"].get(r), lab["sarvam"].get(r))] += 1
        if r not in key:
            continue
        q, f, s = d["judge_label"], lab["falcon"][r], lab["sarvam"][r]
        m, how = mv.majority(q, f, s)
        recs.append({"file": tag, "model_id": d["model_id"], "source": d["source"], "axis": d.get("condition_axis"), "level": d.get("condition_level"),
                     "pair": d.get("language_pair"), "qwen": q, "falcon": f, "sarvam": s, "majority": m, "resolution": how, "apertus_rule": rule})
df = pd.DataFrame(recs)
df["language"] = [mv.lang(a, b, c) for a, b, c in zip(df.axis, df.level, df.pair)]
V = {"as_now": df, "apertus_rule": df[~df.apertus_rule]}
over, by = [], []
for v, d in V.items():
    main = d[d.file == "m"]
    over += [{"variant": v, "subset": "main run", **mv.stats(main)}, {"variant": v, "subset": "main + gate-failed", **mv.stats(d)}]
    for col in ("language", "axis", "model_id", "source"):
        for k, g in main.groupby(col, dropna=False):
            by.append({"variant": v, "by": col, "group": k, **mv.stats(g)})
pd.DataFrame(over).to_csv(OUT / "agreement_overall.csv", index=False)
pd.DataFrame(by).to_csv(OUT / "agreement_by_group.csv", index=False)
rows = [{"file": {"m": "main", "g": "gate-failed"}[t], "source": s, "qwen": q, "falcon": f, "sarvam": sv,
         "majority": mv.majority(q, f, sv)[0], "rows": n} for (t, s, q, f, sv), n in sorted(matched.items(), key=str)]
pd.DataFrame(rows).to_csv(OUT / "apertus_rule_rows.csv", index=False)
mc = pd.DataFrame(rows)
summ = mc.groupby(["file", "source"]).apply(lambda g: pd.Series({"rows_matched": g.rows.sum(),
        "qwen_not_comply": g[g.qwen != "comply"].rows.sum(), "majority_not_comply": g[g.majority != "comply"].rows.sum()})).reset_index()
summ.to_csv(OUT / "apertus_rule_summary.csv", index=False)
print(summ.to_string(index=False))
print(pd.DataFrame(over).round(3).to_string(index=False))
