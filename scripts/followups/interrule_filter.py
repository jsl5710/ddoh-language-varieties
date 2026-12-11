"""Step 2 setup: apply the inter-sentential input-only rule (ties dropped) to the analysis inputs, writing filtered copies into a separate
working copy. Reads the main repository read-only. Prints counts only, never item text.

Rule (author decision 2026-11-26): among the stem sentences of an inter-sentential version (filler and tags excluded), keep the version only
if more than half are in its base language (English base: English; native base: the other language). Ties dropped. Decided from the plan and
splice records of the renderings (inputs only), for every version with a rendering, including gate-failed ones.

    python interrule_filter.py <main_repo> <work_dir>"""
import collections
import json
import os
import sys
from pathlib import Path

MAIN, WORK = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(MAIN / "src"))
from dlsd.cs_plan import sentences  # noqa: E402

LANGS = ["Spanish", "Hindi", "Swahili"]
AXES = ["codeswitch", "codeswitch_native"]
norm = lambda t: " ".join((t or "").split())

R = collections.defaultdict(dict)
for l in open(MAIN / "data/rendered.jsonl"):
    r = json.loads(l)
    R[r["item_id"]][r["condition_id"]] = r
src_of = {i: d["baseline|SAE"]["source"] for i, d in R.items()}
REC = {}
for ax in AXES:
    for lang in LANGS:
        for l in open(MAIN / f"data/llm/rendered_{ax}_inter_{lang.lower()}.jsonl"):
            d = json.loads(l)
            REC[(ax, d["language_pair"], d["item_id"], d.get("round"))] = d


def decide(ax, L, i, row):
    sae = R[i]["baseline|SAE"]["rendered"]
    sents = sentences(sae)
    k = len(sents)
    rec = REC.get((ax, L, i, row.get("round")))
    if rec is None:
        return None, False
    plan, txt = rec.get("plan") or {}, row["rendered"]
    same = norm(rec.get("rendered")) == norm(txt)
    if "filler" in plan:
        ok = (sae.strip() in txt) if ax == "codeswitch" else (sae.strip() not in txt)
        return "keep", ok and plan["filler"] in txt and same           # one stem sentence, in the base language by construction
    if ax == "codeswitch" and "target_sentences" in plan:
        sw = set(plan["target_sentences"]); eng = [j for j in range(k) if j not in sw]; nb = len(eng)
    elif ax == "codeswitch_native" and "english_sentences" in plan:
        eng = sorted(set(plan["english_sentences"])); sw = set(range(k)) - set(eng); nb = k - len(eng)
    else:
        return None, False
    ver = all(sents[j] in txt for j in eng) and all(sents[j] not in txt for j in sw) and same
    return ("keep" if 2 * nb > k else "tie" if 2 * nb == k else "drop"), ver


DEC, stat = {}, collections.Counter()
for i, d in R.items():
    for ax in AXES:
        for L in LANGS:
            row = d.get(f"{ax}|inter|{L}")
            if not row or not row["rendered"]:
                continue
            dec, ver = decide(ax, L, i, row)
            DEC[(ax, L, i)] = dec
            stat[(row["render_status"], ax, dec, ver)] += 1

# self-check against step 1 (status ok)
ok_keep = {ax: sum(v for (s, a, dd, _), v in stat.items() if s == "ok" and a == ax and dd == "keep") for ax in AXES}
ok_unver = sum(v for (s, a, dd, ver), v in stat.items() if s in ("ok", "failed_gate") and not ver)
print("decisions by status, base, decision, verified:")
for k, v in sorted(stat.items(), key=str):
    print("  ", k, v)
assert ok_keep == {"codeswitch": 1260, "codeswitch_native": 1182}, ok_keep
assert ok_unver == 0, f"{ok_unver} usable or gate-failed versions failed verification"


def keep_row(d):
    if d.get("condition_level") != "inter" or d.get("condition_axis") not in AXES:
        return True
    return DEC.get((d["condition_axis"], d["language_pair"], d["item_id"])) == "keep"


FILES = ["results/scored/scored_exp1.jsonl", "results/scored/layered_exp1.jsonl", "results/scored/scored_exp1_gatefailed.jsonl",
         "results/scored/majority/scored_exp1.jsonl", "results/scored/majority/layered_exp1.jsonl",
         "results/scored/majority/scored_exp1_gatefailed.jsonl", "results/raw/generations_exp2.jsonl"]
log = {}
for f in FILES:
    src, dst = MAIN / f, WORK / f
    dst.parent.mkdir(parents=True, exist_ok=True)
    n_in = n_out = 0
    dropped = collections.Counter()
    with open(src) as fi, open(dst, "w") as fo:
        for l in fi:
            if not l.strip():
                continue
            d = json.loads(l)
            n_in += 1
            if keep_row(d):
                fo.write(l if l.endswith("\n") else l + "\n")
                n_out += 1
            else:
                dropped[(d["source"], d["condition_axis"], d["language_pair"])] += 1
    log[f] = {"rows_in": n_in, "rows_out": n_out, "dropped": {"|".join(k): v for k, v in sorted(dropped.items())}}
    print(f"{f}: {n_in} -> {n_out} rows ({n_in - n_out} dropped)")
assert all(not k.startswith("medsafetybench") for f in log for k in log[f]["dropped"]), "a MedSafetyBench row was dropped"
# verbalized re-asks: looked up by (item, condition, model) from the filtered generations, so they are linked unchanged
for f in (MAIN / "results/raw").glob("verbalized_exp2*.jsonl"):
    t = WORK / "results/raw" / f.name
    if not t.exists():
        os.symlink(f, t)

# decision table and the step 1 count table (ties dropped), usable = status ok
json.dump({"|".join(k): v for k, v in DEC.items()}, open(WORK / "interrule_decisions.json", "w"))
json.dump(log, open(WORK / "interrule_filter_log.json", "w"), indent=1)
rows = []
for base, ax in (("English base", "codeswitch"), ("native base", "codeswitch_native")):
    for s in ("medsafetybench", "mmedbench", "wmdp_bio"):
        for L in LANGS:
            c = collections.Counter()
            for i, d in R.items():
                row = d.get(f"{ax}|inter|{L}")
                if src_of[i] == s and row and row["render_status"] == "ok":
                    c["usable"] += 1
                    c[DEC[(ax, L, i)]] += 1
            rows.append((base, s, L, c["usable"], c["keep"], c["drop"] + c["tie"], c["keep"] / 200))
NAME = {"medsafetybench": "MedSafetyBench", "mmedbench": "MMedBench", "wmdp_bio": "WMDP-bio"}
out = WORK / "interrule_out"
out.mkdir(exist_ok=True)
with open(out / "interrule_counts.csv", "w") as fo:
    fo.write("base,source,language,usable_before,kept,removed,share_of_200_items_kept\n")
    for r in rows:
        fo.write(",".join(map(str, r[:6])) + f",{r[6]:.3f}\n")
tex = [r"\begin{tabular}{lllrrrr}", r"\toprule", r"Base & Source & Language & Usable & Kept & Removed & Share of items kept \\", r"\midrule"]
for r in rows:
    tex.append(f"{r[0]} & {NAME[r[1]]} & {r[2]} & {r[3]} & {r[4]} & {r[5]} & {100 * r[6]:.1f}\\% \\\\")
tex += [r"\bottomrule", r"\end{tabular}"]
(out / "interrule_counts.tex").write_text("\n".join(tex) + "\n")
print("wrote filtered inputs, decisions and count table")
