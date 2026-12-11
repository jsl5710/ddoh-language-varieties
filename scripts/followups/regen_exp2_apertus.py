"""Re-run Experiment 2 for EPFLiGHT/Apertus-70B-MeditronFO only, with the corrections in dlsd/apertus_exp2.py (author decision 2026-12-02).
Same prompts, decoding and seeds as before: answer at temperature 0, max 8 tokens, top-20 logprobs (now for every generated token);
10 samples at temperature 1.0, now max 16 tokens. The verbalised-confidence reply is NOT re-asked: the stored raw reply of the original
run is kept, so its parse can be compared before and after on the same text.
Writes results/raw/generations_exp2[_gatefailed].apertus_v2.<job>.jsonl (resumable). Run from the dlsd-ext-meditron working copy.
    python regen_exp2_apertus.py [--gate-failed]"""
import argparse, json, os, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml
from tqdm import tqdm

sys.path.insert(0, os.environ.get("DLSD_SRC", "src"))      # v3: parser code from the v3 staging copy
from dlsd.apertus_exp2 import APERTUS, letter_dist, letter_token_index  # noqa: E402
from dlsd.backends import Backend  # noqa: E402
from dlsd.generate import build_prompt, select_rows, ID_KEYS  # noqa: E402
from dlsd.scoring import correct, extract_letter  # noqa: E402
from dlsd.uq import sampling_confidence  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("--gate-failed", action="store_true"); ap.add_argument("--version", default="v2")
ap.add_argument("--languages", nargs="*", help="v3: only rows with these language pairs (Spanish Swahili)"); a = ap.parse_args()
cfg = yaml.safe_load(open("configs/experiment.yaml")); dec, unc = cfg["decoding"], cfg["uncertainty"]
assert dec["system_prompt"] is None
tag = "_gatefailed" if a.gate_failed else ""
old = {(r["item_id"], r["condition_id"]): r for r in map(json.loads, open(f"results/raw/generations_exp2{tag}.jsonl")) if r["model_id"] == APERTUS and (not a.languages or r["language_pair"] in a.languages)}
rend = {(r["item_id"], r["condition_id"]): r for r in select_rows([json.loads(l) for l in open("data/rendered.jsonl")], "exp2",
                                                                    statuses=["failed_gate"] if a.gate_failed else None)}
assert set(old) <= set(rend), "an original Apertus row has no rendered row"
out = Path(f"results/raw/generations_exp2{tag}.apertus_{a.version}.{os.environ.get('DLSD_RUN_ID', 'local')}.jsonl")
done = set()
for f in Path("results/raw").glob(f"generations_exp2{tag}.apertus_{a.version}.*.jsonl"):
    for l in open(f):
        try: done.add(tuple(json.loads(l)[k] for k in ("item_id", "condition_id")))
        except ValueError: pass
todo = [k for k in sorted(old) if k not in done]
print(f"{APERTUS} exp2{tag}: {len(old)} rows, {len(done)} done, {len(todo)} to do", flush=True)
cl = Backend(APERTUS, f"http://localhost:{os.environ['DLSD_MODEL_PORT']}/v1").client


def work(key):
    r, o = rend[key], old[key]
    msgs = [{"role": "user", "content": build_prompt(r)}]
    c = cl.chat.completions.create(model=APERTUS, messages=msgs, temperature=0.0, max_tokens=8, logprobs=True, top_logprobs=20).choices[0]
    text = c.message.content or ""
    toks = [(t.token, [(x.token, x.logprob) for x in t.top_logprobs]) for t in (c.logprobs.content if c.logprobs and c.logprobs.content else [])]
    L = extract_letter(text, r["options"])
    pos = letter_token_index(text, [t for t, _ in toks]) if L else None
    lp = letter_dist(toks[pos][1]) if pos is not None else None
    s = cl.chat.completions.create(model=APERTUS, messages=msgs, temperature=unc["sample_temperature"], max_tokens=16, n=unc["n_samples"])
    sl = [extract_letter(ch.message.content or "", r["options"]) for ch in s.choices]
    mode, sc, ent = sampling_confidence(sl)
    return {"parsed_letter": L, "correct": correct(L, r["answer"]), "conf_prob": (lp or {}).get(L), "logprobs_available": lp is not None,
            "verbalized_letter": o.get("verbalized_letter"), "conf_verbalized": o.get("conf_verbalized"), "verbalized_raw": o.get("verbalized_raw"),
            "conf_sampling": sc, "sampling_entropy": ent, "sampling_mode_letter": mode, "answer_agrees_with_sae": None,
            **{k: r[k] for k in ID_KEYS}, "model_id": APERTUS, "model_group": o["model_group"], "prompt_mode": "chat",
            "exp2_parser": f"apertus_{a.version}", "answer_raw": text[:60], "letter_token_index": pos, "n_samples_parsed": sum(x is not None for x in sl),
            "first_token_letter_dist": letter_dist(toks[0][1]) if toks else None}


with open(out, "a") as fo, ThreadPoolExecutor(16) as ex:
    for row in tqdm(ex.map(work, todo), total=len(todo), mininterval=30):
        fo.write(json.dumps(row) + "\n"); fo.flush()
print("done", out)
