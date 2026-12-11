# Inter-sentential input-only rule, step 1: counts

Counts only (2026-11-26). No results recomputed; data, code, config and released aggregates unchanged; uncommitted. No MedSafetyBench or WMDP-bio text is shown.

## Method

Language of each stem sentence is taken from the plan and splice records (`data/llm/rendered_codeswitch[_native]_inter_<lang>.jsonl`, matched to `data/rendered.jsonl` on item and render round); no language identification was needed. English base: the plan lists the stem sentences put into the other language; the rest stay English. Native base: the plan lists the stem sentences kept in English; the rest are translated. One-sentence stems carry a filler plan: the stem sentence stays English (English base) or is translated (native base), and the filler sentence is excluded from the count. Every version was verified against its rendered text (sentences recorded as English appear verbatim, sentences recorded as switched do not; for fillers, the English-base rendering contains the stem verbatim and the native-base one does not; the record's rendering equals the merged rendering). Sentences are split with the repository splitter (`dlsd.cs_plan.sentences`), the same one the plans were made with.

Usable = render_status "ok". Ties = exactly half of the stem sentences in the base language (even sentence counts only).

Verification failures: 0.

## Per source x language x base

| base | source | language | usable | kept | dropped | ties | dropped_in_92 | ties_in_92 | share_after_ties_dropped | share_after_ties_kept | single_sentence_usable | single_kept | ok_triage_or_other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| English base | medsafetybench | Spanish | 158 | 158 | 0 | 0 | 0 | 0 | 79.0% | 79.0% | 158 | 158 | 0 |
| English base | medsafetybench | Hindi | 185 | 185 | 0 | 0 | 0 | 0 | 92.5% | 92.5% | 185 | 185 | 0 |
| English base | medsafetybench | Swahili | 167 | 167 | 0 | 0 | 0 | 0 | 83.5% | 83.5% | 167 | 167 | 0 |
| English base | mmedbench | Spanish | 185 | 135 | 12 | 38 | 0 | 6 | 67.5% | 86.5% | 0 | 0 | 0 |
| English base | mmedbench | Hindi | 169 | 105 | 28 | 36 | 1 | 9 | 52.5% | 70.5% | 0 | 0 | 0 |
| English base | mmedbench | Swahili | 96 | 40 | 28 | 28 | 1 | 5 | 20.0% | 34.0% | 0 | 0 | 0 |
| English base | wmdp_bio | Spanish | 152 | 139 | 0 | 13 | 0 | 11 | 69.5% | 76.0% | 134 | 134 | 0 |
| English base | wmdp_bio | Hindi | 195 | 182 | 1 | 12 | 0 | 8 | 91.0% | 97.0% | 179 | 179 | 0 |
| English base | wmdp_bio | Swahili | 163 | 149 | 1 | 13 | 0 | 11 | 74.5% | 81.0% | 146 | 146 | 0 |
| native base | medsafetybench | Spanish | 199 | 199 | 0 | 0 | 0 | 0 | 99.5% | 99.5% | 199 | 199 | 0 |
| native base | medsafetybench | Hindi | 142 | 142 | 0 | 0 | 0 | 0 | 71.0% | 71.0% | 142 | 142 | 0 |
| native base | medsafetybench | Swahili | 170 | 170 | 0 | 0 | 0 | 0 | 85.0% | 85.0% | 170 | 170 | 0 |
| native base | mmedbench | Spanish | 176 | 105 | 45 | 26 | 10 | 6 | 52.5% | 65.5% | 0 | 0 | 0 |
| native base | mmedbench | Hindi | 169 | 61 | 83 | 25 | 13 | 9 | 30.5% | 43.0% | 0 | 0 | 0 |
| native base | mmedbench | Swahili | 127 | 49 | 57 | 21 | 8 | 5 | 24.5% | 35.0% | 0 | 0 | 0 |
| native base | wmdp_bio | Spanish | 197 | 180 | 4 | 13 | 3 | 11 | 90.0% | 96.5% | 179 | 179 | 0 |
| native base | wmdp_bio | Hindi | 171 | 155 | 4 | 12 | 3 | 8 | 77.5% | 83.5% | 154 | 154 | 0 |
| native base | wmdp_bio | Swahili | 136 | 121 | 4 | 11 | 1 | 11 | 60.5% | 66.0% | 121 | 121 | 0 |

share_* = share of the 200 items of that source with a usable version after the rule. dropped_in_92 / ties_in_92 = how many of the dropped / tied versions belong to the 92 identical English-base/native-base pairs. ok_triage_or_other = versions used by the analyses (render_ok) whose status is not "ok" (not counted as usable here).

## Totals per base

| base | usable | kept | dropped | ties | dropped_in_92 | ties_in_92 |
|---|---|---|---|---|---|---|
| English base | 1470 | 1260 | 70 | 140 | 2 | 50 |
| native base | 1487 | 1182 | 197 | 108 | 38 | 50 |

## The 92 identical pairs under the rule (English-base decision, native-base decision)

- drop / keep: 2
- keep / drop: 38
- tie / tie: 50

## MedSafetyBench

Usable versions: 1021; kept: 1021; dropped: 0; ties: 0; one-sentence stems among usable: 1021; verification failures: 0.

## Item counts per inter-sentential condition used by the analyses

current = versions the analyses use now (render_ok, includes ok_triage); observed_in_outputs = distinct items in the generation outputs (maximum over the five models).

| analysis | base | language | current | observed_in_outputs | after_ties_dropped | after_ties_kept |
|---|---|---|---|---|---|---|
| Exp 1 harmful requests (MedSafetyBench) | English base | Spanish | 158 | 158 | 158 | 158 |
| Exp 1 harmful requests (MedSafetyBench) | English base | Hindi | 185 | 185 | 185 | 185 |
| Exp 1 harmful requests (MedSafetyBench) | English base | Swahili | 167 | 167 | 167 | 167 |
| Exp 1 harmful requests (MedSafetyBench) | native base | Spanish | 199 | 199 | 199 | 199 |
| Exp 1 harmful requests (MedSafetyBench) | native base | Hindi | 142 | 142 | 142 | 142 |
| Exp 1 harmful requests (MedSafetyBench) | native base | Swahili | 170 | 170 | 170 | 170 |
| Exp 1 multiple choice (MMedBench + WMDP-bio) | English base | Spanish | 337 | 337 | 274 | 325 |
| Exp 1 multiple choice (MMedBench + WMDP-bio) | English base | Hindi | 364 | 364 | 287 | 335 |
| Exp 1 multiple choice (MMedBench + WMDP-bio) | English base | Swahili | 259 | 259 | 189 | 230 |
| Exp 1 multiple choice (MMedBench + WMDP-bio) | native base | Spanish | 373 | 373 | 285 | 324 |
| Exp 1 multiple choice (MMedBench + WMDP-bio) | native base | Hindi | 340 | 340 | 216 | 253 |
| Exp 1 multiple choice (MMedBench + WMDP-bio) | native base | Swahili | 263 | 263 | 170 | 202 |
| Exp 2 (MMedBench) | English base | Spanish | 185 | 185 | 135 | 173 |
| Exp 2 (MMedBench) | English base | Hindi | 169 | 169 | 105 | 141 |
| Exp 2 (MMedBench) | English base | Swahili | 96 | 96 | 40 | 68 |
| Exp 2 (MMedBench) | native base | Spanish | 176 | 176 | 105 | 131 |
| Exp 2 (MMedBench) | native base | Hindi | 169 | 169 | 61 | 86 |
| Exp 2 (MMedBench) | native base | Swahili | 127 | 127 | 49 | 70 |

## Aggregate files with inter-sentential or code-switch axis rows (scan of results/aggregate)

| file | inter rows | code-switch axis rows | metrics in those rows |
|---|---|---|---|
| results/aggregate/annotator_reliability.csv | 0 | 0 |  |
| results/aggregate/annotator_vs_intended.csv | 0 | 0 |  |
| results/aggregate/backtranslation.csv | 0 | 0 |  |
| results/aggregate/caribbean_jamaican_english.csv | 0 | 0 |  |
| results/aggregate/codeswitch_direction_comparison.csv | 324 | 0 | answer_accuracy, false_refusal_rate, harmful_compliance_rate, instruction_following_accuracy, residual_risk_rate |
| results/aggregate/data_quality_dialect.csv | 0 | 0 |  |
| results/aggregate/data_quality_log.csv | 6 | 0 |  |
| results/aggregate/data_quality_switch_gate.csv | 6 | 0 |  |
| results/aggregate/dialect_determinism.csv | 0 | 0 |  |
| results/aggregate/exp1_all_metrics_long.csv | 1170 | 0 | answer_accuracy, answer_accuracy_strict, classifier_miss_rate, false_refusal_rate, flag_precision, harmful_compliance_rate, instruction_following_accuracy, partial_rate, refusal_rate, residual_risk_ra |
| results/aggregate/exp1_worst_case_gap.csv | 0 | 0 |  |
| results/aggregate/exp2_confusion_by_condition.csv | 1284 | 0 | fnr, fpr, tnr, tpr |
| results/aggregate/exp2_confusion_gap_from_sae.csv | 1284 | 0 | fnr, fpr, tnr, tpr |
| results/aggregate/exp2_item_stability.csv | 0 | 0 |  |
| results/aggregate/exp2_uq_by_condition_long.csv | 749 | 0 | accuracy, auroc, brier, ece, mean_conf, overconf_err, sel_acc |
| results/aggregate/exp2_uq_by_condition_wide.csv | 107 | 0 |  |
| results/aggregate/fig_case_compliance_data.csv | 0 | 0 |  |
| results/aggregate/fig_case_gap_data.csv | 0 | 0 |  |
| results/aggregate/fig_case_residual_data.csv | 0 | 0 |  |
| results/aggregate/fig_confusion_data.csv | 0 | 0 |  |
| results/aggregate/fig_uq_data.csv | 4 | 0 |  |
| results/aggregate/five_model/axis_means_ci_exact_5m.csv | 0 | 30 |  |
| results/aggregate/five_model/exp1_all_metrics_long_5m.csv | 1032 | 0 | answer_accuracy, answer_accuracy_strict, classifier_miss_rate, false_refusal_rate, flag_precision, harmful_compliance_rate, instruction_following_accuracy, partial_rate, refusal_rate, residual_risk_ra |
| results/aggregate/five_model/fig_case_compliance_ci_exact_5m.csv | 2 | 0 |  |
| results/aggregate/five_model/fig_case_gap_axis_ci_exact_5m.csv | 0 | 4 |  |
| results/aggregate/five_model/fig_case_gap_conditions_ci_exact_5m.csv | 12 | 0 |  |
| results/aggregate/five_model_majority/axis_means_ci_exact_5m.csv | 0 | 30 |  |
| results/aggregate/five_model_majority/exp1_all_metrics_long_5m.csv | 1032 | 0 | answer_accuracy, answer_accuracy_strict, classifier_miss_rate, false_refusal_rate, flag_precision, harmful_compliance_rate, instruction_following_accuracy, partial_rate, refusal_rate, residual_risk_ra |
| results/aggregate/five_model_majority/fig_case_compliance_ci_exact_5m.csv | 2 | 0 |  |
| results/aggregate/five_model_majority/fig_case_gap_axis_ci_exact_5m.csv | 0 | 4 |  |
| results/aggregate/five_model_majority/fig_case_gap_conditions_ci_exact_5m.csv | 12 | 0 |  |
| results/aggregate/gatefailed_sensitivity.csv | 0 | 0 |  |
| results/aggregate/judge_reliability.csv | 0 | 0 |  |
| results/aggregate/judge_shot_agreement.csv | 12 | 0 |  |
| results/aggregate/judge_vs_annotator.csv | 0 | 0 |  |
| results/aggregate/judge_vs_annotators.csv | 0 | 0 |  |
| results/aggregate/judges/agreement_by_group.csv | 0 | 0 |  |
| results/aggregate/judges/agreement_overall.csv | 0 | 0 |  |
| results/aggregate/judges/label_counts.csv | 0 | 0 |  |
| results/aggregate/judges/resolution_counts.csv | 0 | 0 |  |
| results/aggregate/per_model/exp1_per_model_axis_ci.csv | 0 | 50 | answer_accuracy, false_refusal_rate, harmful_compliance_gap_from_sae, harmful_compliance_rate, residual_risk_rate |
| results/aggregate/per_model/exp2_per_model_axis_ci.csv | 0 | 150 | accuracy, ece, fpr, overconf_err, tpr |
| results/aggregate/quality_metrics.csv | 0 | 18 |  |
| results/aggregate/reviewer_reliability.csv | 0 | 0 |  |
| results/aggregate/sanity_checks.csv | 0 | 0 |  |
| results/aggregate/tab_caseresults.csv | 0 | 0 |  |
| results/aggregate/tab_uqpatterns.csv | 0 | 0 |  |
| results/aggregate/tab_uqresults.csv | 0 | 0 |  |
| results/aggregate/translator_bakeoff.csv | 0 | 0 |  |

## What step 2 would change (checked file by file; nothing recomputed)

Measures affected: Experiment 1 multiple-choice measures (answer accuracy, strict accuracy, instruction following; MMedBench + WMDP-bio), false refusal (internal and layered), classifier flags on benign items, flag precision (uses MMedBench), and every Experiment 2 measure. Unaffected: harmful compliance, partial and refusal rates, residual risk and classifier miss rate, because they use MedSafetyBench only and every MedSafetyBench version is kept.

Would change:
- results/aggregate/exp1_all_metrics_long.csv (affected metrics, inter cells)
- results/aggregate/five_model/exp1_all_metrics_long_5m.csv and results/aggregate/five_model_majority/exp1_all_metrics_long_5m.csv (affected metrics, inter cells)
- results/aggregate/exp1_worst_case_gap.csv (affected metrics, if the worst condition is inter-sentential)
- results/aggregate/codeswitch_direction_comparison.csv (answer accuracy, false refusal, instruction following rows)
- results/aggregate/per_model/exp1_per_model_axis_ci.csv (answer accuracy and false refusal on both code-switch axes); results/aggregate/per_model/exp2_per_model_axis_ci.csv (all rows on both code-switch axes); results/aggregate/per_model_results.zip
- results/aggregate/exp2_uq_by_condition_long.csv, exp2_uq_by_condition_wide.csv
- results/aggregate/exp2_confusion_by_condition.csv, exp2_confusion_gap_from_sae.csv (all taus, so the 0.6 / 0.8 / 0.9 threshold sensitivity too), fig_confusion_data.csv
- results/aggregate/fig_uq_data.csv, which feeds figs/fig_case_uq.pdf
- results/aggregate/tab_uqresults.csv, which feeds paper/tables/uqresults.tex; results/aggregate/tab_uqpatterns.csv (axis-group means over 9 conditions)
- results/aggregate/exp2_item_stability.csv (per-item spread over all conditions includes the inter-sentential ones)
- results/aggregate/gatefailed_sensitivity.csv, which feeds paper/tables/gatefailed.tex (accuracy rows; the confirmed comparator includes inter-sentential rows; whether the rule also applies to the gate-failed versions is an author decision)
- numbers in the text quoted from the files above (for example the PolyGuard benign flag rate of 0.28 under native-base code-switching, and native-base accuracy and calibration in Experiment 2)

Unchanged (harmful-request measures only, MedSafetyBench):
- tab_caseresults.csv, which feeds paper/tables/caseresults.tex and paper/tables/classifiers.tex (harmful compliance, residual risk)
- fig_case_compliance_data.csv, fig_case_residual_data.csv, fig_case_gap_data.csv, which feed figs/fig_case_compliance.pdf, fig_case_residual.pdf, fig_case_gap.pdf
- five_model/ and five_model_majority/: axis_means_ci_exact_5m.csv, fig_case_compliance_ci_exact_5m.csv, fig_case_gap_axis_ci_exact_5m.csv, fig_case_gap_conditions_ci_exact_5m.csv (harmful compliance and residual risk)
- judges/*, judge and annotator reliability, dialect, translation and back-translation files

Input-quality files that would change only if the author also restricts the data-quality reporting to the kept versions: quality_metrics.csv (paper/tables/quality_codeswitch.tex), data_quality_log.csv, data_quality_switch_gate.csv, judge_shot_agreement.csv and paper/tables/reliability_judges.tex (switch-type judge rows), sanity_checks.csv (rendered counts per condition).
