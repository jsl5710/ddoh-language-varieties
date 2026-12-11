# Results under the inter-sentential rule (step 2, 2026-11-26)

Rule, reasons and counts: DEVIATION_DRAFT.md. Original against restricted: COMPARISON.md (summary at the top) and comparison_all.csv.

Produced by the repository's own analysis scripts, run unchanged on inputs filtered by the rule (ties dropped), in a separate working copy:
06_uq, 06b_confusion, 07_analyze, 07b_paper_tables, 07c (Qwen3 label and three-judge majority), 07d, 08_gatefailed. Same methods as the paper
(joint item bootstrap, 1,000 resamples, seed 13; paired gaps from SAE; same per-model and group averaging). pytest: 108 passed.

Contents (same file names as results/aggregate and paper/):
- exp1_*, codeswitch_direction_comparison, exp2_*, fig_confusion_data, fig_uq_data, tab_uqresults, tab_uqpatterns, gatefailed_sensitivity (.csv, .json where the pipeline writes one)
- five_model/ and five_model_majority/exp1_all_metrics_long_5m.csv; per_model/ and per_model_results.zip
- figs/fig_case_uq.pdf; tables/uqresults.tex, tables/gatefailed.tex; tables/interrule_counts.tex and interrule_counts.csv (new: step 1 counts per source x language x base, ties dropped)
- interrule_filter_log.json: rows removed per input file (counts only)
- baseline_rerun/: the five released files that differ from a rerun on the current unfiltered inputs (COMPARISON.md section 6), rerun versions, for like-for-like comparison
Files not listed (harmful-request tables and figures, quality tables) do not change under the rule (COMPARISON.md section 5).
