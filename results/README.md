# Aggregate results

Every file here is an aggregate (rates, gaps, intervals, counts). No prompt, response or judge text is included.
Each folder has its own README describing its contents and the checks that were run. The folders are listed in the order they were produced; every folder covers the seven models analyzed in the paper.

| Folder | What it holds | Use in the paper |
| --- | --- | --- |
| `aggregate_sevenmodel_v3/` | **Main results.** Seven models under the rule: Experiment 1 metrics (`exp1_all_metrics_long.*`), Experiment 2 uncertainty and trust-flag results (`exp2_*`, `tab_uq*`), per-model intervals (`per_model/`), pooled intervals (`five_model/` and, for the majority label, `five_model_majority/`; legacy folder names, both hold the seven models), and figure data (`fig_*`) | Main results and the appendix tables |
| `aggregate_sevenmodel_v4_followups/` | False refusal computed two ways, paired Experiment 2 gaps, coverage; `DEVIATIONS_draft.md` records the move to seven models | Appendix tables |
| `aggregate_sevenmodel_v5_thresholds/` | Experiment 2 trust flag at tau 0.95 and 0.99 | Threshold figure and appendix |
| `rule_check_sevenmodel/` | Supplementary seven-model check of the matrix-language rule across every pooled gap (the paper's Table A.8 is in `paper/tables/interrule_comparison.tex`) | Supplementary to Section 4.5 and Table A.8 |
| `aggregate_sevenmodel_v6_majority/` | Three-judge majority outcome label (Qwen3-32B, Falcon-H1-34B, Sarvam-30B): provenance and tables | Judge-dependence results |

Some READMEs mention earlier working folders (`results/aggregate/`, `aggregate_interrule/`, `sensitivity/`, `aggregate_sevenmodel/` and `aggregate_sevenmodel_v2/`). Those are earlier or superseded working folders (some with a different model set) and are not included. `results/aggregate/` is also the default output folder of the pipeline scripts.

The tables as they appear in the paper are in `paper/tables/`.
