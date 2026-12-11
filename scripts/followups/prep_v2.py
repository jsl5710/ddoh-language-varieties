"""v2 inputs: the seven-model working copy with Apertus-70B-MeditronFO Experiment 2 rows replaced by the corrected rerun.
Code: (1) new module src/dlsd/apertus_exp2.py and its test; (2) apply_verbalized in src/dlsd/uq.py uses the extended parser for Apertus
only. Nothing else changes. Prints counts only.
    python prep_v2.py <src_v1_workcopy> <dst> <ext_repo> <stage: code|data>"""
import glob, json, os, shutil, sys
from pathlib import Path

SRC, DST, EXT, STAGE = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
A = "EPFLiGHT/Apertus-70B-MeditronFO"
STAGE_DIR = Path(__file__).resolve().parents[2] / "tests"  # the new test file ships in tests/

if STAGE == "code":
    if DST.exists():
        shutil.rmtree(DST)
    DST.mkdir(parents=True)
    for d in ("src", "scripts", "configs", "tests"):
        shutil.copytree(SRC / d, DST / d, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(SRC / "pytest.ini", DST / "pytest.ini")
    os.symlink(os.readlink(SRC / "data") if (SRC / "data").is_symlink() else SRC / "data", DST / "data")
    shutil.copy(EXT / "src/dlsd/apertus_exp2.py", DST / "src/dlsd/apertus_exp2.py")
    shutil.copy(STAGE_DIR / "test_apertus_exp2.py", DST / "tests/test_apertus_exp2.py")
    p = DST / "src/dlsd/uq.py"; s = p.read_text()
    old = "l, c = parse_verbalized(raw); letters.append(l); confs.append(c)"
    assert s.count(old) == 1, "apply_verbalized line not found exactly once"
    s = s.replace(old, "l, c = _verbalized_parser(r.get(\"model_id\"))(raw); letters.append(l); confs.append(c)")
    s += ('\n\ndef _verbalized_parser(model_id):\n'
          '    """parse_verbalized for every model; the extended parser for Apertus-70B-MeditronFO only (author decision 2026-12-02)."""\n'
          '    from .apertus_exp2 import APERTUS, parse_verbalized_ext\n'
          '    return parse_verbalized_ext if model_id == APERTUS else parse_verbalized\n')
    p.write_text(s)
    print("code staged; uq.apply_verbalized patched")
    raise SystemExit

# data stage: scored inputs unchanged (symlink); Experiment 2 generations with Apertus rows replaced
(DST / "results/raw").mkdir(parents=True, exist_ok=True)
(DST / "results/scored").symlink_to(SRC / "results/scored") if not (DST / "results/scored").exists() else None
KEEP = None
log = {}
for tag in ("", "_gatefailed"):
    new = {}
    for f in sorted(glob.glob(str(EXT / f"results/raw/generations_exp2{tag}.apertus_v2.*.jsonl"))):
        for l in open(f):
            r = json.loads(l); new[(r["item_id"], r["condition_id"])] = r
    src_rows = [json.loads(l) for l in open(SRC / f"results/raw/generations_exp2{tag}.jsonl")]
    old_keys = {(r["item_id"], r["condition_id"]) for r in src_rows if r["model_id"] == A}
    assert old_keys == set(new), f"exp2{tag}: rerun covers {len(new)} of {len(old_keys)} Apertus rows"
    n = 0
    with open(DST / f"results/raw/generations_exp2{tag}.jsonl", "w") as fo:
        for r in src_rows:
            if r["model_id"] == A:
                nr = new[(r["item_id"], r["condition_id"])]
                r = {k: nr[k] for k in list(r) + ["exp2_parser", "letter_token_index", "n_samples_parsed"]}
                n += 1
            fo.write(json.dumps(r) + "\n")
    log[f"generations_exp2{tag}"] = {"rows": len(src_rows), "apertus_rows_replaced": n}
for f in (SRC / "results/raw").glob("verbalized_exp2*.jsonl"):
    t = DST / "results/raw" / f.name
    if not t.exists():
        t.symlink_to(os.readlink(f) if f.is_symlink() else f)
json.dump(log, open(DST / "prep_v2_log.json", "w"), indent=1)
print(log)
