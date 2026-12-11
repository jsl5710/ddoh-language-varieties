# Follow-up scripts (seven-model analysis, 2026-11-26 to 2026-12-04)

These are the scripts that produced the `results/aggregate_sevenmodel*/` folders. They were run from
working copies of this repository, so input and output paths are passed on the command line or set at the top of each script;
adjust them to your own copy before running. They read only aggregate inputs or the local-only files `results/raw/` and
`results/scored/` (not distributed), and they write aggregates only.

| Scripts | Purpose | Output |
|---|---|---|
| interrule_filter.py, interrule_compare.py, inter_rule_step1.py, inter_native_sensitivity.py | Inter-sentential base-language rule and its sensitivity checks | earlier five-model working folders (not included); the seven-model check is scripts/rule_check_sevenmodel.py |
| build_meditronfo.py, seven_extras.py | Seven-model set (Meditron-7B replaced by the two MeditronFO models) | superseded by v3 (not included) |
| prep_v2.py, regen_exp2_apertus.py, v2_checks.py, judge_rule_variant.py, apertus_report.py | Apertus Experiment 2 fix; judge agreement two ways | superseded by v3 (not included) |
| prep_v3.py, v3_checks.py | Spanish and Swahili answer forms | results/aggregate_sevenmodel_v3/ |
| v4/ | False refusal two ways, paired Experiment 2 gaps, coverage | results/aggregate_sevenmodel_v4_followups/ |
| v5/ | Trust flag at tau 0.95 and 0.99 | results/aggregate_sevenmodel_v5_thresholds/ |
| v6/ | Three-judge majority label: provenance and tables | results/aggregate_sevenmodel_v6_majority/ |

Each output folder has a README with the checks that were run.
