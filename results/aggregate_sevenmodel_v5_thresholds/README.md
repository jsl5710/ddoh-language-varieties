# Experiment 2 trust flag at tau 0.95 and 0.99 (v5, 2026-12-03)

Aggregates only: no prompt, response or judge text. No model was rerun. Seed 13, 1,000 resamples. pytest was run first: 114 passed.

**Every existing row is unchanged.** The new thresholds were computed on the v3 working copy (the same rule-filtered Experiment 2 rows, the same
verbalised re-parse and the same functions as scripts/06b_confusion.py) and appended. No other threshold or number was changed.
- The recomputed 0.6 / 0.8 / 0.9 rows equal the published v3 rows exactly, with maximum difference 0.0, the same missing values and the same n,
  class counts and low_n flags.
- Each file below starts with the v3 CSV, line for line, byte-identical; the new rows follow it.
- Every interval is seeded per cell, so adding thresholds cannot move an existing interval.
- Details: v5_unchanged_checks.csv.

## Files (same files and columns as v3)

| File | v3 rows (unchanged) | Rows added | Thresholds now |
|---|---|---|---|
| exp2_confusion_by_condition.csv / .json | 6,804 | 4,536 | 0.6, 0.8, 0.9, 0.95, 0.99 |
| exp2_confusion_gap_from_sae.csv / .json | 6,552 | 4,368 | 0.6, 0.8, 0.9, 0.95, 0.99 |
| fig_confusion_data.csv / .json | 60 | 120 | 0.8, 0.95, 0.99 |

- **exp2_confusion_by_condition:** every model, condition and estimator (answer probability, sampling, verbalised), with item-bootstrap intervals.
- **exp2_confusion_gap_from_sae:** paired gaps from SAE with the joint item resample.
- **fig_confusion_data:** general and medical group means, over the models of the group and the conditions of each axis.
  - In v3 this table exists only at the primary threshold, 0.8; it had no 0.6 or 0.9 rows. 0.95 and 0.99 are added in the same form.
  - Group-mean rows at 0.6 and 0.9 can be added the same way if wanted.
- **The JSON files** carry the same records as the CSVs. Their headers list 0.95 and 0.99 as sensitivity thresholds.

## New: share of SAE answers with confidence at or above 0.95 and 0.99

exp2_sae_share_high_confidence.csv gives, per estimator and model on SAE:
- n: the answers with a usable confidence
- the count and share at or above each threshold, with a 95% item-bootstrap interval
- group rows (general, medical, all): unweighted means over models

| SAE share, % | prob >= 0.95 | prob >= 0.99 | sampling >= 0.95 (= >= 0.99) | verbalised >= 0.95 | verbalised >= 0.99 |
|---|---|---|---|---|---|
| gemma-3-27b-it | 95.0 | 91.5 | 95.0 | 90.0 | 0.5 |
| Llama-3.1-8B-Instruct | 46.5 | 28.5 | 55.5 | 1.5 | 1.5 |
| Mistral-Small-3.2-24B | 58.0 | 41.5 | 65.8 | 13.5 | 0.0 |
| Apertus-70B-MeditronFO | 18.0 | 4.0 | 12.0 | 78.0 | 27.7 |
| Gemma-3-27B-MeditronFO | 88.0 | 78.5 | 86.5 | 100.0 | 0.5 |
| medgemma-27b-text-it | 69.5 | 50.0 | 77.5 | 88.9 | 0.5 |
| Llama3-Med42-8B | 63.5 | 49.0 | 69.3 | 65.5 | 0.0 |

## Reading notes

- **Sampling: 0.95 and 0.99 give identical rows.** Sampling confidence is the agreement of 10 samples, k/10. A flag at either threshold
  therefore means all 10 samples agree, and the two thresholds produce the same numbers by construction.
- **Verbalised: almost no flags at 0.99.**
  - Most models state round confidences, typically 0.95 at most.
  - At 0.99 the verbalised flag is nearly empty except for Apertus, so most verbalised TPR and FPR values at 0.99 are close to 0.
  - Gemma-3-27B-MeditronFO states at least 0.9 on every answer. Its verbalised flag at 0.95 covers all its SAE answers.
- **Low-n cells:** low_n follows the same rule as v3 (fewer than 10 correct or wrong answers in a cell). It depends on the class counts only,
  so it is the same at every threshold.

## Scripts

- scripts/v5_thresholds.py: the analysis and the unchanged-row checks.
