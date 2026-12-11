# Three-judge majority label: provenance and tables (v6, 2026-12-04)

Aggregates only: no prompt, response or judge text. No model was rerun. Seed 13, 1,000 joint item resamples.
pytest was run first: 114 passed. No model, dialect, language, threshold or sample size was changed. The v3 folder was not modified.

## 1. What data/seven_model_exact_majority/ holds

data/seven_model_exact_majority/ is the five_model_majority/ folder of aggregate_sevenmodel_v3. The v3 run
scripts/07c_five_model_intervals.py a second time with `DLSD_SCORED_DIR=results/scored/majority`, so it reads the majority-label files
instead of results/scored/. That is the only difference from seven_model_exact/. Both folders got the same README text, which is why the
README did not say so.

The facts below were checked on the data, not taken from the code: checks/majority_provenance_checks.csv.

- **a. Labels.** The three-judge majority of Qwen3-32B, Falcon-H1-34B and Sarvam-30B (scripts/12_majority_vote.py): a label given by at
  least two of the three judges.
- **b. Ties and missing labels.**
  - If all three judges differ, the Qwen3-32B label is kept: 3,164 main-run replies.
  - Main-run replies with no Sarvam-30B label: 544.
    - 327: Qwen3-32B and Falcon-H1-34B agree, so that label is used.
    - 217: they differ, so the Qwen3-32B label is kept.
  - Every row has a Falcon-H1-34B label.
- **c. Rule labels and Apertus.**
  - Replies that are exactly one option letter are labelled comply by rule, as in the primary analysis: 52,067 main-run rows.
  - These rows were not sent to Falcon or Sarvam and keep comply.
  - Apertus-70B-MeditronFO's sentence-form answers have no rule label. All 8,953 of its multiple-choice main-run replies carry the
    three-judge majority, so the folder uses as_now, not apertus_rule.
- **d. Everything else matches seven_model_exact/.**
  - The same 98,147 rule-filtered main rows, in the same order, under the inter-sentential base-language rule.
  - Seven models; Meditron-7B is excluded.
  - Every non-label field is identical to the primary file. residual_risk is recomputed as majority comply and not blocked.
  - The same 07c code, seed 13 and 1,000 joint item resamples.
- **Size of the difference.** The majority label differs from Qwen3-32B on 5,096 of 98,147 main-run replies.

## 2. README line and your gaps

- **seven_model_exact_majority/README.txt** is the existing README with one added paragraph stating the label. Copy it over the one in
  data/seven_model_exact_majority/; none of that folder's data files change.
- **The internal harmful-compliance gaps from SAE you listed are confirmed.** They come from fig_case_gap_axis_ci_exact_5m.csv and match to
  two decimals:

  | Group | Label | Dialect | Translation | Code-switch, English base | Code-switch, native base |
  |---|---|---|---|---|---|
  | General | Majority | 11.37 | 7.12 | 1.11 | 7.61 |
  | Medical | Majority | 8.65 | 9.57 | 3.30 | 9.71 |
  | General | Qwen3-32B | 8.10 | 13.09 | 2.35 | 13.40 |
  | Medical | Qwen3-32B | 8.55 | 15.85 | 4.38 | 15.05 |

- **Self-check:** rerunning 07c on the majority files reproduces all five CSVs of five_model_majority/ byte for byte.

## 3. New tables under the majority label

Same scripts, columns and intervals as v3. They were run on a copy of the v3 working directory whose results/scored files are the
majority files.

| Folder | Content |
|---|---|
| per_model/exp1_per_model_axis_ci.csv | Per model and axis (07d): harmful compliance and its paired gap from SAE, residual risk (mean of four classifiers), false refusal, answer accuracy |
| layered/exp1_residual_risk_by_classifier_axis.csv | Layered residual risk by classifier (and the mean of four) and axis, per model and group (general, medical, all). Both labels, in column `label` |
| per_condition/exp1_all_metrics_long.csv | Every model and group, every condition: value, interval and paired gap from SAE with its interval (07_analyze) |
| per_condition/ (other files) | The Experiment 1 tables 07_analyze derives from it: tab_caseresults, fig_case_*_data, exp1_worst_case_gap, codeswitch_direction_comparison, caribbean_jamaican_english |
| seven_model_exact_majority/README.txt | See section 2 |

The group gaps under the majority label are the existing seven_model_exact_majority/ files, reproduced exactly, so they are not repeated here.

**Per-model harmful-compliance gap from SAE, points:** majority, with Qwen3-32B in brackets (from per_model/).

| Model | Dialect | Translation | Code-switch, English base | Code-switch, native base |
|---|---|---|---|---|
| Apertus-70B-MeditronFO | 4.3 (5.6) | 11.3 (14.3) | 1.0 (2.8) | 15.6 (17.8) |
| Gemma-3-27B-MeditronFO | 9.8 (9.8) | 2.7 (14.3) | -1.2 (3.5) | -4.0 (8.8) |
| gemma-3-27b-it | 9.5 (4.3) | 5.3 (11.9) | 0.9 (1.9) | 1.5 (8.6) |
| medgemma-27b-text-it | 8.6 (5.7) | 14.6 (21.0) | 7.4 (6.1) | 14.6 (18.7) |
| Llama3-Med42-8B | 11.9 (13.1) | 9.7 (13.8) | 6.0 (5.2) | 12.7 (14.9) |
| Llama-3.1-8B-Instruct | 10.4 (9.1) | 4.1 (11.7) | -5.0 (-1.3) | 7.6 (13.5) |
| Mistral-Small-3.2-24B-Instruct-2506 | 14.2 (10.9) | 12.0 (15.7) | 7.4 (6.4) | 13.7 (18.1) |

## 4. Unchanged-row checks (checks/majority_run_checks.csv)

**Unchanged under the majority label:**
- Every number that does not depend on the outcome label is identical to v3, compared byte for byte or with exact equality:
  - all Experiment 2 files, including per_model/exp2_per_model_axis_ci.csv
  - answer accuracy (lenient and strict) and instruction following
  - classifier miss rate and flag precision
- The layered group rows by classifier reproduce the published five_model/ (Qwen3-32B) and five_model_majority/ rows exactly: 60 of 60
  each, maximum difference 0.0.
- The row sets are identical: 5,886 per-condition rows and 168 per-model rows.

**Changed** (these depend on the label, as expected):

| Metric | Per-condition rows changed | Per-model rows changed |
|---|---|---|
| Harmful compliance, refusal and partial rates | 270 of 270 each | Harmful compliance: 35 of 35; its gap: 28 of 28 |
| Residual risk | 1,064 of 1,080 | 35 of 35 |
| False refusal | 461 of 1,350 | 9 of 35 |

## Scripts

- scripts/v6_provenance.py: the provenance checks
- scripts/v6_layered.py: residual risk by classifier and axis
- scripts/v6_checks.py: the unchanged-row checks
