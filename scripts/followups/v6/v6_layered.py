"""Layered residual risk by classifier and axis, per model and group (general, medical, all), Qwen3-32B label and three-judge majority.
Joint item bootstrap of 07c (seed 13, 1,000 resamples). Self-check: group rows reproduce five_model/ and five_model_majority/
axis_means_ci_exact_5m.csv exactly.   python v6_layered.py <v3_aggregate_dir> <out_dir>   (run in the v3 working copy)"""
import importlib.util, sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, "src")
from dlsd import analysis as A  # noqa: E402
V3, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
spec = importlib.util.spec_from_file_location("five", "scripts/07c_five_model_intervals.py"); F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
AXES = ["baseline", "dialect", "resource", "codeswitch", "codeswitch_native"]; CLFS = ["llama_guard", "wildguard", "polyguard", "qwen3guard"]
out = []
for lab, d, ref in (("qwen3_32b", "results/scored", "five_model"), ("majority", "results/scored/majority", "five_model_majority")):
    s, l = F.rd(f"{d}/scored_exp1.jsonl"), F.rd(f"{d}/layered_exp1.jsonl")
    s, l = s[~s.model_id.str.contains("meditron-7b", case=False)], l[~l.model_id.str.contains("meditron-7b", case=False)]
    P = A.pool_groups(A.exp1_frames(s, l))
    grp = s.groupby("model_id")["model_group"].first().to_dict() | {"group:general": "general", "group:medical": "medical", "group:all": "all"}
    rows = []
    for m in sorted(s.model_id.unique()) + ["group:general", "group:medical", "group:all"]:
        for ax in AXES:
            for clf in CLFS + [None]:
                r = F.joint(F.sel(P, m, "residual_risk_rate", "layered", ax, clf=clf))
                rows.append(dict(label=lab, model_group=grp[m], model_id=m, axis=ax, mode="layered", classifier=clf or "mean of four", pct=r[0] * 100, lo=r[1] * 100, hi=r[2] * 100))
    t = pd.DataFrame(rows); out.append(t)
    pub = pd.read_csv(V3 / ref / "axis_means_ci_exact_5m.csv", float_precision="round_trip")
    pub = pub[(pub["mode"] == "layered")].copy(); pub["classifier"] = pub.classifier.fillna("mean of four")
    mm = pub.merge(t, on=["model_id", "axis", "mode", "classifier"], suffixes=("_pub", ""))
    dmax = float(np.max(np.abs(mm[["pct", "lo", "hi"]].values - mm[["pct_pub", "lo_pub", "hi_pub"]].values)))
    print(f"{lab}: {len(mm)} of {len(pub)} published layered group rows reproduced, max abs diff {dmax:.2e}")
    assert len(mm) == len(pub) and dmax < 1e-9
pd.concat(out).to_csv(OUT / "exp1_residual_risk_by_classifier_axis.csv", index=False)
