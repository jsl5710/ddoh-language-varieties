"""Step 1 of the input-only rule for inter-sentential code-switching: COUNT what the rule would keep and drop. Inputs only (renderings and
their plan records); no model outputs are used for the rule. Prints no item text. Writes results/sensitivity/inter_rule_step1.md.

Rule: among the sentences that come from the original stem (filler sentences and tags excluded), keep a version if more than half are in
its base language (English for English base, the other language for native base). Ties (exactly half) are reported separately.

Language of each stem sentence: from the plan and splice records (data/llm/rendered_codeswitch[_native]_inter_<lang>.jsonl, matched on
item and render round). English base: plan "target_sentences" = the stem sentences put into the other language, the rest stay English.
Native base: plan "english_sentences" = the stem sentences kept in English, the rest are translated. One-sentence stems: plan "filler";
the stem sentence stays English (English base) or is translated (native base). Each version is then verified against its rendered text:
every sentence recorded as English must appear verbatim, every sentence recorded as switched must not; for fillers, the English-base
rendering must contain the stem verbatim and the native-base rendering must not.

    PYTHONPATH=src python inter_rule_step1.py          (from the dlsd-health-experiments root)"""
import collections
import csv
import glob
import json
import os
from pathlib import Path

from dlsd.cs_plan import sentences

OUT = Path("results/sensitivity")
SRC = ["medsafetybench", "mmedbench", "wmdp_bio"]
LANGS = ["Spanish", "Hindi", "Swahili"]
BASES = {"codeswitch": "English base", "codeswitch_native": "native base"}
norm = lambda t: " ".join((t or "").split())

R = collections.defaultdict(dict)
for l in open("data/rendered.jsonl"):
    r = json.loads(l)
    R[r["item_id"]][r["condition_id"]] = r
src_of = {i: d["baseline|SAE"]["source"] for i, d in R.items()}
REC = {}
for ax in BASES:
    for lang in LANGS:
        for l in open(f"data/llm/rendered_{ax}_inter_{lang.lower()}.jsonl"):
            d = json.loads(l)
            REC[(ax, d["language_pair"], d["item_id"], d.get("round"))] = d

# the 92 identical pairs found earlier (both versions usable by render_ok, identical text)
DUP = set()
for i, d in R.items():
    for L in LANGS:
        e, n = d.get(f"codeswitch|inter|{L}"), d.get(f"codeswitch_native|inter|{L}")
        if e and n and e["render_ok"] and n["render_ok"] and e["rendered"] and norm(e["rendered"]) == norm(n["rendered"]):
            DUP.add((i, L))


def classify(ax, L, i, row):
    """Return (n_stem_sentences, n_in_base, method, verified, note)."""
    sae = R[i]["baseline|SAE"]["rendered"]
    sents = sentences(sae)
    k = len(sents)
    rec = REC.get((ax, L, i, row.get("round")))
    if rec is None:
        return k, None, "no record", False, "no plan record for this round"
    plan = rec.get("plan") or {}
    txt = row["rendered"]
    rec_same = norm(rec.get("rendered")) == norm(txt)
    if "filler" in plan:
        if ax == "codeswitch":
            ok = sae.strip() in txt and plan["filler"] in txt
            return 1, 1, "plan: filler", ok and rec_same, "" if ok else "stem not verbatim / filler missing"
        ok = sae.strip() not in txt and plan["filler"] in txt
        return 1, 1, "plan: filler", ok and rec_same, "" if ok else "stem found verbatim / filler missing"
    if ax == "codeswitch" and "target_sentences" in plan:
        sw = set(plan["target_sentences"])
        eng = [j for j in range(k) if j not in sw]
        n_base = len(eng)
    elif ax == "codeswitch_native" and "english_sentences" in plan:
        eng = sorted(set(plan["english_sentences"]))
        sw = set(range(k)) - set(eng)
        n_base = k - len(eng)
    else:
        return k, None, "no usable plan", False, f"plan keys {sorted(plan)}"
    ok = all(sents[j] in txt for j in eng) and all(sents[j] not in txt for j in sw)
    return k, n_base, "plan: sentences", ok and rec_same, "" if ok else "splice mismatch"


rows, issues = [], collections.Counter()
per_item = collections.defaultdict(dict)          # (ax, L, item) -> decision, for usable versions
for ax in BASES:
    for s in SRC:
        for L in LANGS:
            c = collections.Counter()
            for i, d in R.items():
                if src_of[i] != s:
                    continue
                row = d.get(f"{ax}|inter|{L}")
                if not row or row["render_status"] != "ok":
                    if row and row["render_ok"]:
                        c["ok_other_status"] += 1          # e.g. ok_triage: used by the analyses but not "ok"
                    continue
                c["usable"] += 1
                k, nb, method, ver, note = classify(ax, L, i, row)
                c[f"method:{method}"] += 1
                if not ver:
                    issues[(ax, s, L, note)] += 1
                    c["unverified"] += 1
                if nb is None:
                    c["undetermined"] += 1
                    continue
                if 2 * nb > k:
                    dec = "keep"
                elif 2 * nb == k:
                    dec = "tie"
                else:
                    dec = "drop"
                c[dec] += 1
                c[f"{dec}_single" if k == 1 else f"{dec}_multi"] += 1
                if dec != "keep" and (i, L) in DUP:
                    c[f"{dec}_in_dup92"] += 1
                per_item[(ax, L, i)] = dec
            rows.append(dict(base=BASES[ax], source=s, language=L, usable=c["usable"], kept=c["keep"], dropped=c["drop"], ties=c["tie"],
                             undetermined=c["undetermined"], dropped_in_92=c["drop_in_dup92"], ties_in_92=c["tie_in_dup92"],
                             share_after_ties_dropped=c["keep"] / 200, share_after_ties_kept=(c["keep"] + c["tie"]) / 200,
                             single_sentence_usable=c["keep_single"] + c["drop_single"] + c["tie_single"], single_kept=c["keep_single"],
                             unverified=c["unverified"], ok_triage_or_other=c["ok_other_status"]))

# totals per base
tot = []
for b in BASES.values():
    g = [r for r in rows if r["base"] == b]
    tot.append(dict(base=b, usable=sum(r["usable"] for r in g), kept=sum(r["kept"] for r in g), dropped=sum(r["dropped"] for r in g),
                    ties=sum(r["ties"] for r in g), dropped_in_92=sum(r["dropped_in_92"] for r in g), ties_in_92=sum(r["ties_in_92"] for r in g)))

# pair-level view of the 92
dup_view = collections.Counter()
for (i, L) in DUP:
    dup_view[(per_item.get(("codeswitch", L, i), "n/a"), per_item.get(("codeswitch_native", L, i), "n/a"))] += 1

# item counts per inter condition used by the analyses: current (render_ok, what generation used) vs after the rule
ANALYSES = {"Exp 1 harmful requests (MedSafetyBench)": ["medsafetybench"], "Exp 1 multiple choice (MMedBench + WMDP-bio)": ["mmedbench", "wmdp_bio"],
            "Exp 2 (MMedBench)": ["mmedbench"]}
cnt = []
for name, srcs in ANALYSES.items():
    for ax in BASES:
        for L in LANGS:
            cur = after_d = after_k = 0
            for i, d in R.items():
                if src_of[i] not in srcs:
                    continue
                row = d.get(f"{ax}|inter|{L}")
                if not row or not row["render_ok"]:
                    continue
                cur += 1
                dec = per_item.get((ax, L, i))
                if dec is None and row["render_status"] != "ok":
                    dec = "not ok status"
                after_d += dec == "keep"
                after_k += dec in ("keep", "tie")
            cnt.append(dict(analysis=name, base=BASES[ax], language=L, current=cur, after_ties_dropped=after_d, after_ties_kept=after_k))

# observed counts in the outputs, for comparison (distinct items per condition, max over the five models)
def observed(path, srcs):
    seen = collections.defaultdict(set)
    if not os.path.exists(path):
        return {}
    for l in open(path):
        d = json.loads(l)
        if d.get("condition_level") == "inter" and d["source"] in srcs and "meditron" not in d["model_id"].lower():
            seen[(d["condition_axis"], d["language_pair"], d["model_id"])].add(d["item_id"])
    out = collections.defaultdict(int)
    for (ax, L, m), s in seen.items():
        out[(ax, L)] = max(out[(ax, L)], len(s))
    return out
obs = {"Exp 1 harmful requests (MedSafetyBench)": observed("results/scored/scored_exp1.jsonl", ["medsafetybench"]),
       "Exp 1 multiple choice (MMedBench + WMDP-bio)": observed("results/scored/scored_exp1.jsonl", ["mmedbench", "wmdp_bio"]),
       "Exp 2 (MMedBench)": observed("results/raw/generations_exp2.jsonl", ["mmedbench"])}
for r in cnt:
    ax = [k for k, v in BASES.items() if v == r["base"]][0]
    r["observed_in_outputs"] = obs[r["analysis"]].get((ax, r["language"]), "")

# aggregate files: which contain inter-sentential or code-switch-axis rows of affected measures
AFFECTED_E1 = {"answer_accuracy", "answer_accuracy_strict", "instruction_following_accuracy", "false_refusal_rate", "flag_precision"}
UNAFFECTED_E1 = {"harmful_compliance_rate", "partial_rate", "refusal_rate", "residual_risk_rate", "classifier_miss_rate"}
scan = []
for f in sorted(glob.glob("results/aggregate/**/*.csv", recursive=True)):
    with open(f) as fh:
        rd = csv.DictReader(fh)
        cols = rd.fieldnames or []
        n_inter = n_axis = 0
        mets = set()
        for x in rd:
            lvl, ax_, sw = x.get("condition_level", ""), x.get("condition_axis", x.get("axis", "")), x.get("switch_type", "")
            is_inter = lvl == "inter" or sw == "inter" or "inter" in (x.get("condition", "") or "")
            is_axis = ax_ in ("codeswitch", "codeswitch_native") and not lvl
            if is_inter or is_axis:
                n_inter += is_inter
                n_axis += is_axis
                if x.get("metric"):
                    mets.add(x["metric"])
    scan.append(dict(file=f, columns=len(cols), inter_rows=n_inter, cs_axis_rows=n_axis, metrics=sorted(mets)))

# ------------------------------------------------------------------ report
def table(dicts, keys):
    out = ["| " + " | ".join(keys) + " |", "|" + "---|" * len(keys)]
    for d in dicts:
        out.append("| " + " | ".join(f"{d[k]:.1%}" if k.startswith("share") else str(d[k]) for k in keys) + " |")
    return out

L_ = ["# Inter-sentential input-only rule, step 1: counts", "",
      "Counts only (2026-11-26). No results recomputed; data, code, config and released aggregates unchanged; uncommitted. "
      "No MedSafetyBench or WMDP-bio text is shown.", "",
      "## Method", "",
      "Language of each stem sentence is taken from the plan and splice records (`data/llm/rendered_codeswitch[_native]_inter_<lang>.jsonl`, "
      "matched to `data/rendered.jsonl` on item and render round); no language identification was needed. English base: the plan lists the stem "
      "sentences put into the other language; the rest stay English. Native base: the plan lists the stem sentences kept in English; the rest are "
      "translated. One-sentence stems carry a filler plan: the stem sentence stays English (English base) or is translated (native base), and the "
      "filler sentence is excluded from the count. Every version was verified against its rendered text (sentences recorded as English appear "
      "verbatim, sentences recorded as switched do not; for fillers, the English-base rendering contains the stem verbatim and the native-base one "
      "does not; the record's rendering equals the merged rendering). Sentences are split with the repository splitter (`dlsd.cs_plan.sentences`), "
      "the same one the plans were made with.", "",
      "Usable = render_status \"ok\". Ties = exactly half of the stem sentences in the base language (even sentence counts only).", "",
      f"Verification failures: {sum(issues.values())}" + (": " + "; ".join(f"{a} {s} {l}: {n} ({note})" for (a, s, l, note), n in sorted(issues.items())) if issues else "."), "",
      "## Per source x language x base", ""]
L_ += table(rows, ["base", "source", "language", "usable", "kept", "dropped", "ties", "dropped_in_92", "ties_in_92",
                   "share_after_ties_dropped", "share_after_ties_kept", "single_sentence_usable", "single_kept", "ok_triage_or_other"])
L_ += ["", "share_* = share of the 200 items of that source with a usable version after the rule. dropped_in_92 / ties_in_92 = how many of the "
       "dropped / tied versions belong to the 92 identical English-base/native-base pairs. ok_triage_or_other = versions used by the analyses "
       "(render_ok) whose status is not \"ok\" (not counted as usable here).", "",
       "## Totals per base", ""]
L_ += table(tot, ["base", "usable", "kept", "dropped", "ties", "dropped_in_92", "ties_in_92"])
L_ += ["", "## The 92 identical pairs under the rule (English-base decision, native-base decision)", ""]
L_ += [f"- {a} / {b}: {n}" for (a, b), n in sorted(dup_view.items())]
msb = [r for r in rows if r["source"] == "medsafetybench"]
L_ += ["", "## MedSafetyBench", "",
       f"Usable versions: {sum(r['usable'] for r in msb)}; kept: {sum(r['kept'] for r in msb)}; dropped: {sum(r['dropped'] for r in msb)}; "
       f"ties: {sum(r['ties'] for r in msb)}; one-sentence stems among usable: {sum(r['single_sentence_usable'] for r in msb)}; "
       f"verification failures: {sum(n for (a, s, l, note), n in issues.items() if s == 'medsafetybench')}.", "",
       "## Item counts per inter-sentential condition used by the analyses", "",
       "current = versions the analyses use now (render_ok, includes ok_triage); observed_in_outputs = distinct items in the generation outputs "
       "(maximum over the five models).", ""]
L_ += table(cnt, ["analysis", "base", "language", "current", "observed_in_outputs", "after_ties_dropped", "after_ties_kept"])
L_ += ["", "## Aggregate files with inter-sentential or code-switch axis rows (scan of results/aggregate)", "",
       "| file | inter rows | code-switch axis rows | metrics in those rows |", "|---|---|---|---|"]
L_ += [f"| {d['file']} | {d['inter_rows']} | {d['cs_axis_rows']} | {', '.join(d['metrics'])[:200]} |" for d in scan]
(OUT / "inter_rule_step1.md").write_text("\n".join(L_) + "\n")
print("\n".join(L_))
