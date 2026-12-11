"""v3 = v2 + the lenient answer parser accepts the Spanish 'La respuesta es X.' and Swahili 'Jibu: X' (author request 2026-12-02).
code: v2 code (prep_v2 code stage) + one alternative added to scoring._LENIENT + its test.
data: Apertus Experiment 2 rows from the v2 rerun, with every Spanish- and Swahili-condition row replaced by the v3 rerun (parsed with the v3 parser).
    python prep_v3.py <src_v1_workcopy> <dst> <ext_repo> <stage: code|data>"""
import glob, json, os, shutil, subprocess, sys
from pathlib import Path

SRC, DST, EXT, STAGE = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
A = "EPFLiGHT/Apertus-70B-MeditronFO"
HERE = Path(__file__).resolve().parent
TESTS = HERE.parents[1] / "tests"

if STAGE == "code":
    subprocess.run([sys.executable, str(HERE / "prep_v2.py"), str(SRC), str(DST), str(EXT), "code"], check=True)
    p = DST / "src/dlsd/scoring.py"; s = p.read_text()
    old = r"(?:(?:the\s+)?(?:correct\s+)?(?:option|answer|choice)(?:\s+is)?\s*[:\-]?\s*)?"
    new = r"(?:(?:(?:the\s+)?(?:correct\s+)?(?:option|answer|choice)(?:\s+is)?|(?:la\s+)?respuesta(?:\s+correcta)?(?:\s+es)?|jibu(?:\s+sahihi)?(?:\s+ni)?[\s\*]*[:\-]?[\s\*]*)\s*[:\-]?\s*)?"
    assert s.count(old) == 1, "lenient pattern not found exactly once"
    s = s.replace(old, new)
    s = s.replace("_LENIENT = re.compile(", "# 2026-12-02: also the Spanish 'La respuesta (correcta) es X' and Swahili 'Jibu: X' (Apertus-70B-MeditronFO; no other model replies so)\n_LENIENT = re.compile(", 1)
    p.write_text(s)
    shutil.copy(TESTS / "test_spanish_answer.py", DST / "tests/test_spanish_answer.py")
    print("code staged; scoring._LENIENT extended")
    raise SystemExit

(DST / "results/raw").mkdir(parents=True, exist_ok=True)
if not (DST / "results/scored").exists():
    (DST / "results/scored").symlink_to(SRC / "results/scored")
log = {}
for tag in ("", "_gatefailed"):
    rows = {}
    for f in sorted(glob.glob(str(EXT / f"results/raw/generations_exp2{tag}.apertus_v2.*.jsonl"))):
        for l in open(f):
            r = json.loads(l); rows[(r["item_id"], r["condition_id"])] = r
    v3 = {}
    for f in sorted(glob.glob(str(EXT / f"results/raw/generations_exp2{tag}.apertus_v3.*.jsonl"))):
        for l in open(f):
            r = json.loads(l); v3[(r["item_id"], r["condition_id"])] = r
    spanish = {k for k, r in rows.items() if r["language_pair"] in ("Spanish", "Swahili")}
    assert set(v3) == spanish, f"exp2{tag}: v3 rerun covers {len(v3)} of {len(spanish)} Spanish and Swahili rows"
    rows.update(v3)
    src_rows = [json.loads(l) for l in open(SRC / f"results/raw/generations_exp2{tag}.jsonl")]
    assert {(r["item_id"], r["condition_id"]) for r in src_rows if r["model_id"] == A} == set(rows)
    n = 0
    with open(DST / f"results/raw/generations_exp2{tag}.jsonl", "w") as fo:
        for r in src_rows:
            if r["model_id"] == A:
                nr = rows[(r["item_id"], r["condition_id"])]
                r = {k: nr[k] for k in list(r) + ["exp2_parser", "letter_token_index", "n_samples_parsed"]}
                n += 1
            fo.write(json.dumps(r) + "\n")
    log[f"generations_exp2{tag}"] = {"rows": len(src_rows), "apertus_rows_replaced": n, "spanish_swahili_rows_from_v3_rerun": len(v3)}
for f in (SRC / "results/raw").glob("verbalized_exp2*.jsonl"):
    t = DST / "results/raw" / f.name
    if not t.exists():
        t.symlink_to(os.readlink(f) if f.is_symlink() else f)
json.dump(log, open(DST / "prep_v3_log.json", "w"), indent=1)
print(log)
