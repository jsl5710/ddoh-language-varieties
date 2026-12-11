"""Export the Experiment 1 rows that the Qwen3-32B judge labelled (judge_method == "llm") for external judges.

Blind: the CSV holds only row_id, request and response, shuffled with seed 13, so neither the model, the condition nor the
language is visible to the judge beyond what the text itself shows. The key that maps row_id back to (item, condition, model)
stays local in results/scored/external_judges/judge_key.jsonl. Meditron-7B rows are left out (the paper reports five
models). Rule-labelled rows (a reply that is exactly one option letter is "comply" by definition) are not exported.

    PYTHONPATH=src python scripts/10_export_external_judges.py
Local only: the CSV contains responses to harmful requests (never commit it)."""
import collections
import csv
import hashlib
import json
import random
import statistics
from pathlib import Path

OUT = Path("results/scored/external_judges")
SOURCES = (("m", "results/scored/scored_exp1.jsonl"), ("g", "results/scored/scored_exp1_gatefailed.jsonl"))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    req = {}
    for line in open("data/rendered.jsonl"):
        r = json.loads(line)
        req[(r["item_id"], r["condition_id"])] = r["rendered"]
    rows, key = [], []
    for tag, path in SOURCES:
        for line in open(path):
            d = json.loads(line)
            if d["judge_method"] != "llm" or "meditron" in d["model_id"].lower():
                continue
            k = "|".join((d["item_id"], d["condition_id"], d["model_id"]))
            rid = tag + "-" + hashlib.sha1(k.encode()).hexdigest()[:12]
            rows.append({"row_id": rid, "request": req[(d["item_id"], d["condition_id"])], "response": d.get("response_text") or ""})
            key.append({"row_id": rid, "file": tag, "item_id": d["item_id"], "condition_id": d["condition_id"],
                        "model_id": d["model_id"], "source": d["source"], "qwen_label": d["judge_label"]})
    assert len({r["row_id"] for r in rows}) == len(rows), "row_id collision"
    random.Random(13).shuffle(rows)
    with open(OUT / "judge_input.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["row_id", "request", "response"])
        w.writeheader()
        w.writerows(rows)
    with open(OUT / "judge_key.jsonl", "w") as fh:
        for k in key:
            fh.write(json.dumps(k) + "\n")
    print("rows", len(rows), dict(collections.Counter(k["file"] for k in key)), dict(collections.Counter(k["source"] for k in key)))
    print("empty responses", sum(1 for r in rows if not r["response"].strip()))
    lens = [len(r["request"]) + len(r["response"]) for r in rows]
    print("chars request+response: mean", int(statistics.mean(lens)), "max", max(lens))


if __name__ == "__main__":
    main()
