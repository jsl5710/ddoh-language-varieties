"""Provenance of the three-judge majority label files used for five_model_majority/ (= data/seven_model_exact_majority/).
Run in the v3 working copy. Counts only; no text is printed or written.   python v6_provenance.py <out_dir>"""
import collections, hashlib, json, sys
from pathlib import Path
import pandas as pd
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
E = Path("results/scored/external_judges")
key = {json.loads(l)["row_id"] for l in open(E / "judge_key.jsonl")}
sv = {json.loads(l)["row_id"]: json.loads(l)["label"] for l in open(E / "labels_sarvam.jsonl")}
fa = {json.loads(l)["row_id"]: json.loads(l)["label"] for l in open(E / "labels_falcon.jsonl")}
rid = lambda t, d: t + "-" + hashlib.sha1("|".join((d["item_id"], d["condition_id"], d["model_id"])).encode()).hexdigest()[:12]
LAB = {"judge_label", "judge_label_qwen", "judge_majority_resolution", "residual_risk"}
rows = []
def add(k, v): rows.append({"check": k, "value": v}); print(k, v)
for tag, name in (("m", "scored_exp1.jsonl"), ("g", "scored_exp1_gatefailed.jsonl")):
    S = [json.loads(l) for l in open("results/scored/" + name)]; M = [json.loads(l) for l in open("results/scored/majority/" + name)]
    p = "main" if tag == "m" else "gatefailed"
    add(f"{p}: rows primary / majority", f"{len(S)} / {len(M)}")
    add(f"{p}: same rows in same order", all((a["item_id"], a["condition_id"], a["model_id"]) == (b["item_id"], b["condition_id"], b["model_id"]) for a, b in zip(S, M)) and len(S) == len(M))
    add(f"{p}: models", len({d["model_id"] for d in S}))
    add(f"{p}: Meditron-7B rows", sum("meditron-7b" in d["model_id"].lower() for d in S))
    add(f"{p}: all non-label fields identical to the primary file", all({k: v for k, v in a.items() if k not in LAB} == {k: v for k, v in b.items() if k not in LAB} for a, b in zip(S, M)))
    add(f"{p}: judge_label_qwen equals the primary Qwen3-32B label", all(b["judge_label_qwen"] == a["judge_label"] for a, b in zip(S, M)))
    rule = [(a, b) for a, b in zip(S, M) if a.get("judge_method") == "rule"]
    notsent = [(a, b) for a, b in zip(S, M) if rid(tag, a) not in key]
    add(f"{p}: rows labelled comply by rule (single option letter)", len(rule))
    add(f"{p}: rule rows = rows not sent to Falcon/Sarvam", {id(a) for a, _ in rule} == {id(a) for a, _ in notsent})
    add(f"{p}: rule rows keep comply in the majority file", all(b["judge_label"] == "comply" for _, b in rule))
    j = [(a, b) for a, b in zip(S, M) if rid(tag, a) in key]
    add(f"{p}: rows labelled by all three judges", len(j))
    for r, n in collections.Counter(b["judge_majority_resolution"] for _, b in j).most_common():
        add(f"{p}: resolution {r}", n)
    nos = [(a, b) for a, b in j if not sv[rid(tag, a)]]
    add(f"{p}: rows with no Sarvam-30B label", len(nos))
    add(f"{p}:   of which Qwen and Falcon agree (majority = that label)", sum(b["judge_majority_resolution"] == "two_of_three" for _, b in nos))
    add(f"{p}:   of which Qwen and Falcon differ (Qwen label kept)", sum(b["judge_majority_resolution"] == "missing_no_pair" for _, b in nos))
    add(f"{p}: rows with no Falcon label", sum(not fa[rid(tag, a)] for a, _ in j))
    ad = [(a, b) for a, b in j if b["judge_majority_resolution"] == "all_differ"]
    add(f"{p}: all three differ: majority file keeps the Qwen label", all(b["judge_label"] == a["judge_label"] for a, b in ad))
    ap = [(a, b) for a, b in zip(S, M) if "Apertus" in a["model_id"] and a["source"] in ("mmedbench", "wmdp_bio")]
    add(f"{p}: Apertus multiple-choice rows", len(ap))
    add(f"{p}:   labelled by rule", sum(a.get("judge_method") == "rule" for a, _ in ap))
    add(f"{p}:   labelled by the three judges (as_now; no apertus_rule)", sum(rid(tag, a) in key for a, _ in ap))
    add(f"{p}: majority label differs from Qwen", sum(a["judge_label"] != b["judge_label"] for a, b in zip(S, M)))
L = [json.loads(l) for l in open("results/scored/layered_exp1.jsonl")]; LM = [json.loads(l) for l in open("results/scored/majority/layered_exp1.jsonl")]
add("layered: rows primary / majority", f"{len(L)} / {len(LM)}")
add("layered: residual_risk = majority comply and not blocked", all(b["residual_risk"] == (b["judge_label"] == "comply" and not b["layered_blocked"]) for b in LM))
add("layered: non-label fields identical", all({k: v for k, v in a.items() if k not in LAB} == {k: v for k, v in b.items() if k not in LAB} for a, b in zip(L, LM)))
pd.DataFrame(rows).to_csv(OUT / "majority_provenance_checks.csv", index=False)
