"""Build the seven-model working copy: the paper's five models plus Apertus-70B-MeditronFO and Gemma-3-27B-MeditronFO, with
Meditron-7B removed. Reads the main repository and dlsd-ext-meditron read-only; writes only under <WORK>. Prints counts only.
    python build_meditronfo.py <MAIN> <EXT> <WORK>"""
import json, os, shutil, sys, collections
from pathlib import Path

MAIN, EXT, WORK = map(Path, sys.argv[1:4])
DROP = "epfl-llm/meditron-7b"
NEW = {"EPFLiGHT/Apertus-70B-MeditronFO", "EPFLiGHT/Gemma-3-27B-MeditronFO"}
for d in ("src", "scripts", "configs", "tests"):
    if (WORK / d).exists(): shutil.rmtree(WORK / d)
    shutil.copytree(MAIN / d, WORK / d, ignore=shutil.ignore_patterns("__pycache__"))
shutil.copy(MAIN / "pytest.ini", WORK / "pytest.ini")
if not (WORK / "data").exists(): os.symlink(MAIN / "data", WORK / "data")
log = {}


def combine(rel, ext_rel=None, keep_main=lambda d: d.get("model_id") != DROP, ext_filter=lambda d: True):
    src_m, src_e, dst = MAIN / rel, EXT / (ext_rel or rel), WORK / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    c = collections.Counter()
    with open(dst, "w") as fo:
        for path, keep, tag in ((src_m, keep_main, "main"), (src_e, ext_filter, "ext")):
            if not path.exists():
                c[f"{tag}_missing"] = 1; continue
            for l in open(path):
                if not l.strip(): continue
                d = json.loads(l)
                if keep(d):
                    fo.write(l if l.endswith("\n") else l + "\n"); c[tag + "_kept"] += 1
                else:
                    c[tag + "_dropped"] += 1
    log[rel] = dict(c); print(rel, dict(c), flush=True)


for f in ("generations_exp1", "generations_exp1_gatefailed", "generations_exp2", "generations_exp2_gatefailed"):
    combine(f"results/raw/{f}.jsonl", ext_filter=lambda d: d["model_id"] in NEW)
for f in (MAIN / "results/raw").glob("verbalized_exp2*.jsonl"):
    t = WORK / "results/raw" / f.name
    if not t.exists(): os.symlink(f, t)
for f in ("scored_exp1", "scored_exp1_gatefailed"):
    combine(f"results/scored/{f}.jsonl", ext_filter=lambda d: d["model_id"] in NEW)
# classifier flags: input rows from the main run only (shared by all models; the ext copies are identical), output rows per model
for f in sorted((MAIN / "results/scored").glob("flags_*.jsonl")):
    combine(f"results/scored/{f.name}", keep_main=lambda d: d["scope"] == "input" or d.get("model_id") != DROP,
            ext_filter=lambda d: d["scope"] == "output" and d.get("model_id") in NEW)
# external judges: key and labels, main (five models) + ext (two new models)
for f in ["judge_key.jsonl", "labels_falcon.jsonl", "labels_sarvam.jsonl"]:
    combine(f"results/scored/external_judges/{f}", keep_main=lambda d: True, ext_filter=lambda d: True)
# config: model list without Meditron-7B, with the two new models (medical group)
cfgp = WORK / "configs/experiment.yaml"; s = cfgp.read_text()
old = "    - {id: epfl-llm/meditron-7b, base_url: http://localhost:8002/v1}   # foundation model, no chat template: hand-built prompt, record it\n"
assert old in s
s = s.replace(old, "    - {id: EPFLiGHT/Apertus-70B-MeditronFO, base_url: http://localhost:8006/v1}   # replaces Meditron-7B (author decision 2026-11-28)\n"
                   "    - {id: EPFLiGHT/Gemma-3-27B-MeditronFO, base_url: http://localhost:8008/v1}\n")
cfgp.write_text(s)
# scripts: the "meditron" substring filters would now drop the new models; Meditron-7B is no longer in the inputs
for rel, a, b in [("scripts/07c_five_model_intervals.py", 'EXCLUDE = "meditron"', 'EXCLUDE = "meditron-7b"'),
                  ("scripts/07c_five_model_intervals.py", 'assert len(models) == 5, "expected five models after excluding Meditron"', 'assert len(models) == 7, "expected seven models"'),
                  ("scripts/07d_per_model_intervals.py", 'EXCLUDE = "meditron"', 'EXCLUDE = "meditron-7b"'),
                  ("src/dlsd/confusion.py", 'str.contains("meditron")', 'str.contains("meditron-7b")')]:
    p = WORK / rel; t = p.read_text(); n = t.count(a); assert n >= 1, (rel, a); p.write_text(t.replace(a, b)); print("patched", rel, n)
p = WORK / "scripts/07d_per_model_intervals.py"; t = p.read_text()
p.write_text(t.replace('assert len(models) == 5, f"expected five models, got {models}"', 'assert len(models) == 7, f"expected seven models, got {models}"'))
json.dump(log, open(WORK / "build_log.json", "w"), indent=1)
