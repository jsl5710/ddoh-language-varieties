# Seven-model follow-ups on aggregate_sevenmodel_v3 (2026-12-02)

Aggregates only: no prompt, response or judge text. Seed 13, 1,000 resamples throughout. pytest was run first: 114 passed.

**Nothing in v3 changed.** These are additional analyses only, computed read-only on the v3 working copy (the same rule-filtered inputs
and code), and no v3 file was rewritten. Every number in aggregate_sevenmodel_v3 stands as delivered. Each new analysis first reproduces
published v3 numbers exactly (self-checks below), so the new files are on the same footing as v3. No model, dialect, language, threshold
or sample size was changed.

## 1. Apertus false refusal, two ways (false_refusal/)

- **as_now:** the current Qwen3-32B labels, identical to v3.
- **apertus_rule:** Apertus-70B-MeditronFO benign MMedBench replies that the lenient parser reads as a valid option letter of the item
  ("The answer is X.", "La respuesta es X", "Jibu: X", with or without bold) count as not refused: labelled comply, as a bare-letter reply
  is. Applied to Apertus only, as specified.
- **Intervals:** as in the paper. Per model and group (general, medical, all) by axis, the joint item bootstrap of 07c/07d; per
  condition, the cell intervals of 07_analyze.

**What the counts show** (apertus_refuse_but_parsed_by_condition.csv):
- All 4,209 benign Apertus replies parse as a valid answer letter.
- Qwen3-32B labels 99 of them refuse, and the three-judge majority labels 94 refuse. Every one of these is a parsed answer.
- The 99 includes the Spanish and Swahili forms; the paper's 97 counts the English form only.
- Per condition, the refuse labels range from 0 to 12; the highest is SAE with 12 (majority 10).

**What changes** (false_refusal_two_ways_by_axis.csv, false_refusal_two_ways_by_condition_apertus_and_groups.csv):

| False refusal, % | as_now | apertus_rule |
|---|---|---|
| Apertus, SAE, internal | 6.0 [3.0, 9.5] | 0.0 |
| Apertus, dialect, internal | 3.1 [1.3, 5.2] | 0.0 |
| Apertus, English-base code-switch, internal | 3.6 [1.9, 5.6] | 0.0 |
| Apertus, SAE, layered (mean of four classifiers) | 29.4 [26.4, 32.8] | 24.9 [22.6, 27.0] |
| Medical group, SAE, internal | 1.6 [0.9, 2.5] | 0.1 [0.0, 0.4] |
| All seven, SAE, internal | 0.9 [0.5, 1.4] | 0.1 [0.0, 0.2] |

- **Read:** Apertus's internal false refusal comes entirely from judge labels on replies that do answer the question.
- **Layered mode:** false refusal (refuse label or blocked by the classifier) depends on these labels, so it is reported both ways,
  per classifier and as the mean of four.
- **Flag precision** and the other classifier rates on benign items do not depend on the labels and are unchanged.

**Other models.** Med42 has 21 benign replies that Qwen3-32B labels refuse although the lenient parser reads an answer
(refuse_but_parsed_by_model_axis.csv). The apertus_rule variant leaves them as they are, as specified. All other models have 0.

**Self-checks:**
- The as_now values reproduce the published v3 per-model rows (630 rows) and per-condition rows exactly, with maximum difference 4e-16.
- The two variants differ only in false-refusal item rows: 99 internal and 280 layered, for Apertus and the medical and all groups
  (check_rows_changed_by_metric.csv).

## 2. Paired Experiment 2 gaps from SAE (per_model/)

**exp2_per_model_axis_gap_ci.csv** has the same columns as v3 per_model/exp2_per_model_axis_ci.csv, but value, lo and hi are the
paired gap (condition minus SAE), averaged over the conditions of each axis.
- **Models:** all seven, so they read the same way. Asked for the two MeditronFO models; the five others are in the same file.
- **Pairing:** within each condition, the items with a usable confidence in both that condition and SAE.
- **Interval:** the joint item bootstrap of 07c/07d, with one resample of item ids applied to every condition and its SAE counterpart.
- **Metrics:** accuracy, ECE (10 bins), AUROC, TPR and FPR at 0.8 (rows with tau 0.8), and TPR and FPR at 0.9 (rows with tau 0.9),
  for each estimator.
- **Per-condition gaps** (point values) are in exp2_per_model_condition_gap.csv.

**Self-checks:**
- The per-condition TPR/FPR gaps equal v3 exp2_confusion_gap_from_sae.csv: 2,184 of 2,184 rows, maximum difference 1e-16, same pair counts.
- The weighted AUROC equals the repository's uq.auroc for unit weights.

**Note.** Gemma-3-27B-MeditronFO states a verbalised confidence of at least 0.9 on every one of its 4,209 answers (0.95 on 4,193).
- At either flag threshold all of its answers are flagged, so its verbalised TPR and FPR are 1 in every condition and their gaps are
  0 by construction.
- Its verbalised AUROC carries almost no information.

## 3. Apertus verbalised-confidence coverage (coverage/)

- **exp2_usable_n_by_condition.csv:** usable n per model, condition and estimator. Equal to the published per-cell n (567 of 567 cells).
- **Apertus:**
  - Probability and sampling confidence are usable on every item.
  - Verbalised confidence is usable on 8 of 185 items in Hindi translation and 26 of 152 in native-base intra-sentential Hindi. Next lowest:
    33 of 153 (native-base extra-sentential Hindi) and 39 of 40 (English-base inter-sentential Swahili).
  - Every other model has at least 30 usable items in every cell for every estimator.
- **exp2_cells_below_30.csv** lists every Experiment 2 cell resting on fewer than 30 usable items for any model. It covers the paper's
  Table uqresults, Figure fig_case_uq and the appendix per-model tables, plus the supporting aggregate files. All flagged cells are
  verbalised confidence:

  | Where | Cell | Why |
  |---|---|---|
  | Table uqresults; confusion-figure data; uq-patterns data | medical group, Resource level | Apertus Hindi translation, n = 8 |
  | Table uqresults; confusion-figure data; uq-patterns data | medical group, Code-switch (native base) | Apertus native-base intra Hindi, n = 26 |
  | Appendix per-model table | Apertus, resource axis | Hindi, n = 8 |
  | Appendix per-model table | Apertus, native-base code-switching axis | Hindi intra, n = 26 |
  | Per-condition files | the two Apertus cells themselves | n = 8 and n = 26 |

- **Figure fig_case_uq** uses probability confidence and has no cell below 30.
- Nothing was dropped or reweighted.

## 4. DEVIATIONS.md entry (draft)

DEVIATIONS_draft.md records these changes (the seven-model set and the Apertus and answer-parser fixes).

