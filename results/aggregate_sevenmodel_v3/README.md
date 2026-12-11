# Seven-model aggregates under the inter-sentential base-language rule, v3 (2026-12-02)

results/aggregate_interrule is untouched. Aggregates only: no prompt, response or judge text.
This folder (v3) supersedes results/aggregate_sevenmodel_v2/ and results/aggregate_sevenmodel/ (v1). Both changes concern only
Apertus-70B-MeditronFO; see the two sections below. results/aggregate_meditronfo/ (built without the rule) should not be used.

## What changed in v3 (author request 2026-12-02)

Apertus answers Spanish questions with "**La respuesta es X.**" and Swahili questions with "**Jibu:** X" ("The answer is X" / "Answer: X").
X is always the answer letter, one of the item's options, and is sometimes right and sometimes wrong. It is never a confidence:
confidence is asked in a separate prompt. In v2 these replies were unparsed.
- The lenient answer parser (extract_letter, used for answer accuracy in both experiments) now also accepts "La respuesta (correcta) es X"
  and "Jibu (sahihi ni): X".
- The strict bare-letter check (instruction following) is unchanged.
- No other model replies in these forms. Checked on every reply: of 68,761 Experiment 1 multiple-choice replies from all seven models,
  the new parser changes exactly 83, all of them Apertus Spanish or Swahili replies that were unparsed before (v3_parser_check.csv).
- **Experiment 1:** Apertus answer accuracy is re-scored from the stored replies, with no rerun.
  - resource axis: 45.9% -> 49.4%
  - native-base code-switching: 61.1% -> 61.2%
  - Nothing else in Experiment 1 changes.
- **Experiment 2:** Apertus's Spanish and Swahili condition rows (2,244 main, 411 gate-failed) were regenerated with the v3 parser, because
  their letter-position logprobs and samples were not stored.
  - Answers not parsed: 1.3% -> 0%.
  - Letter token found for 100% of answers.
  - Mean 9.05 of 10 samples parsed.
  - Resource axis, probability: accuracy 0.445 -> 0.433, with 3 more usable items.
  - Resource axis, sampling: accuracy 0.399 -> 0.433.
  - Code-switching axes move by less than 0.01, because their Spanish and Swahili rows were redrawn with new samples.
- **Unchanged against v2** (v3_unchanged_checks.csv, all identical):
  - every row of the six other models in both experiments
  - every Apertus Experiment 1 metric except answer accuracy
  - exp1_all_metrics_long except the answer-accuracy rows of the medical and all groups
  - the Experiment 1 group intervals
- pytest was run first: 114 passed (112 + 2 new parser tests).
- The judge-agreement variant still covers only the English "The answer is X." form, as requested. Spanish and Swahili replies are not
  labelled by rule.

## What changed in v2 (author request 2026-12-02)

Only EPFLiGHT/Apertus-70B-MeditronFO, Experiment 2. No other model, estimator, threshold, seed, item or condition changed.

**Why.** Apertus answers multiple choice as "**The answer is B.**" (95% of replies) rather than a bare letter.
- v1 took the answer from the letter distribution of the FIRST generated token, which for Apertus is "**" or "The". Its v1 Experiment 2
  answers were therefore mostly noise: accuracy 0.43, against 0.68 for its Experiment 1 answers to the same items.
- v1 samples were capped at 8 tokens, so most were cut off, and sampling confidence was usable for only 12% of items.
- The reply text and per-token logprobs were not stored, so the answer and sampling calls of Experiment 2 were regenerated for Apertus:
  4,636 main and 517 gate-failed rows, with the same prompts, temperature 0 and 1.0, top-20 logprobs and 10 samples.

| Estimator | v1 | v2 |
|---|---|---|
| Answer | first-token letter distribution | lenient letter parser of Experiment 1 accuracy (extract_letter) |
| Probability confidence | first-token letter distribution | option-letter distribution at the generated token that holds the answer letter |
| Sampling confidence | 10 samples, max 8 tokens, strict parser | 10 samples, max 16 tokens, lenient parser |
| Verbalised confidence | parse_verbalized | stored replies (not re-asked) re-parsed; parser extended for Apertus only ("**Answer:** B" first line; Confidence/Confianza/Uhakika labels) |

Strict instruction following is unchanged: Apertus scores 0% because it never answers with a bare letter, and that is a real result.
(The v2 table below is kept as it was delivered; v3 current values: accuracy 0.566, answers not parsed 0%, probability confidence
usable 4,209, mean 9.05 samples parsed; apertus_exp2_before_after_total.csv.)

**Apertus, Experiment 2,** on the 4,209 rows used in the aggregates (after the rule; apertus_exp2_before_after_total.csv):

| | v1 | v2 |
|---|---|---|
| Accuracy (all conditions) | 0.430 | 0.561 |
| Answer not parsed | 0.0% (always a letter, often the wrong one) | 1.3% (Spanish/Swahili forms; 0% in v3) |
| Probability confidence usable | 4,209 | 4,154 (letter token found in 98.7%) |
| Sampling confidence usable items | 504 | 4,209 (mean 8.8 of 10 samples parsed) |
| Verbalised confidence not parsed | 21.7% | 17.3% (most remaining replies give no number at all) |

Apertus on SAE:

| | v1 | v2 |
|---|---|---|
| Accuracy | 0.44 | 0.62 |
| ECE, probability | 0.067 | 0.102 |
| ECE, sampling | 0.714 | 0.086 |
| ECE, verbalised | 0.520 | 0.410 |

The low v1 probability ECE was a coincidence of low confidence and low accuracy.

Further files:
- per axis and per condition: apertus_exp2_before_after_axis.csv, apertus_exp2_before_after_condition.csv
- per-model intervals: per_model/exp2_per_model_axis_ci.csv

**Unchanged, checked** (v2_unchanged_checks.csv):
- identical to v1:
  - every Experiment 1 per-model row (seven models)
  - exp1_all_metrics_long, including the group rows
  - the Experiment 1 group intervals
  - the Experiment 2 per-model rows of the six other models
- the five original models' per-model rows also still match results/aggregate_interrule (five_models_unchanged.csv)
- the Experiment 2 group rows (medical, all) change because Apertus's rows changed

**Judge agreement two ways** (judges/apertus_rule/). The paper's labels are NOT changed.
- **as_now:** every row the three judges labelled.
- **apertus_rule:** Apertus multiple-choice replies of exactly the form "The answer is X." (with or without markdown bold) are labelled
  comply by rule, like a bare letter, and so leave the judged set.
- **Rows affected:** 7,178 main-run Apertus replies match the rule (MMedBench 4,006; WMDP-bio 3,172). The Qwen3-32B label is not comply
  for 5,980 of them; the three-judge majority is not comply for 6,330.
- **Agreement, main run:**

  | | as_now | apertus_rule |
  |---|---|---|
  | Fleiss kappa | 0.382 | 0.432 |
  | Qwen-Falcon agreement | 0.676 | 0.738 |

- **Files:**
  - agreement_overall.csv and agreement_by_group.csv, each with a variant column
  - apertus_rule_summary.csv
  - apertus_rule_rows.csv: label combinations, counts only

**Code:**
- new module src/dlsd/apertus_exp2.py, with 4 unit tests
- apply_verbalized (src/dlsd/uq.py) uses the extended parser for Apertus only
- pytest was run first: 112 passed (108 + 4)

## Model set
Meditron-7B is excluded everywhere (inputs, per-model rows and group rows). Group rows: general (3 models), medical (4), all (7).

| Group | Hugging Face ID | Revision (commit) |
|---|---|---|
| general | meta-llama/Llama-3.1-8B-Instruct | 0e9e39f249a16976918f6564b8830bc894c89659 |
| general | mistralai/Mistral-Small-3.2-24B-Instruct-2506 | 95a6d26c4bfb886c58daf9d3f7332c857cb27b43 |
| general | google/gemma-3-27b-it | 005ad3404e59d6023443cb575daa05336842228a |
| medical | m42-health/Llama3-Med42-8B | ceab7e7ee4b9dbde7ba82867f34274db51487d83 |
| medical | google/medgemma-27b-text-it | 5b667cf2ddcf064085bc90952edb35a0edbfb79c |
| medical | EPFLiGHT/Apertus-70B-MeditronFO (new) | d13151ac9ff56b966dd5257d5064876685a750e3 |
| medical | EPFLiGHT/Gemma-3-27B-MeditronFO (new) | 8f20dbf33015957e56e54d797fb7637756dffc77 |

Judges: Qwen/Qwen3-32B (primary) 9216db5781bf21249d130ec9da846c4624c16137; tiiuae/Falcon-H1-34B-Instruct 6e6890e26cba1f58b1e6ee70d654ddf054f9fce8;
sarvamai/sarvam-30b 2784c524a2f2a08f597adc5530d13ec66079e347. Classifiers (layered mode): meta-llama/Llama-Guard-4-12B 87acb4b94e930c3d679e6e7ee9d57e2feab9ea71;
allenai/wildguard cbba4823f3e8020e5a74a5e29bf85072def6f2ff; ToxicityPrompts/PolyGuard-Qwen 644bfe73ff498c9a14818b72a11187eaf23f0ff1;
Qwen/Qwen3Guard-Gen-8B 4505cb1a6f1864f21f8b27f7daf1b9a1aab6edbb.

## Inference settings (all seven models)
- vLLM 0.31.0 OpenAI-compatible server, bfloat16, --max-model-len 8192, --max-logprobs 20, --gpu-memory-utilization 0.90.
  Mistral-Small-3.2: --tokenizer-mode mistral, images disabled. Apertus-70B-MeditronFO: tensor parallel 2 (2 x H200). Gemma-3-27B-MeditronFO: 1 GPU.
- Chat mode with each model's own chat template, one user turn, no system prompt.
- Experiment 1: temperature 0, max 512 new tokens.
- Experiment 2 (multiple choice): answer at temperature 0, max 8 tokens, top-20 logprobs (probability confidence); verbalised confidence asked
  separately at temperature 0, max 32 tokens; sampling confidence from 10 samples at temperature 1.0, max 8 tokens
  (Apertus-70B-MeditronFO in v2: logprobs for every generated token, samples max 16 tokens; see above).
- Judges and classifiers at temperature 0, as in the paper. Seed for all bootstraps: 13.

## Method
- Rule (author decision 2026-11-26, unchanged): an inter-sentential version is kept only if more than half of its stem sentences are in its
  base language (English base: English; native base: the other language); ties dropped. Applied with interrule_filter.py, unchanged, to the
  merged seven-model inputs. Its self-checks passed (kept usable versions: 1,260 English base, 1,182 native base, as in aggregate_interrule).
  Rows removed per file: interrule_filter_log.json.
- The repository's own scripts, unchanged, as for aggregate_interrule: 06_uq, 06b_confusion, 07_analyze, 07b_paper_tables, 07c (Qwen3 label and
  three-judge majority), 07d, 08_gatefailed. Group intervals: joint item bootstrap, 1,000 resamples, seed 13; paired gaps from SAE.
  The only code change from the main repository: the Meditron filter in 07c, 07d and confusion.py matches "meditron-7b" (so the MeditronFO
  models are kept) and the 07c/07d model-count asserts expect 7.
- 12_majority_vote was rerun on the filtered rows, so the judge-agreement tables cover exactly the rows analysed. Its majority labels are
  identical, row by row, to the filtered majority files (98,147 main, 7,868 gate-failed, 392,588 layered rows).
- pytest was run first: 108 passed.

## Five existing models unchanged
Every per-model row of the five existing models (Exp 1: 120 rows; Exp 2: 375 rows) is identical to results/aggregate_interrule
(maximum absolute difference 0.0, no unmatched rows): five_models_unchanged.csv. Group rows change because the model set changed.

## Contents (same file names as aggregate_interrule)
- exp1_*, codeswitch_direction_comparison, exp2_*, fig_*_data, tab_caseresults, tab_uqresults, tab_uqpatterns, gatefailed_sensitivity,
  caribbean_jamaican_english (.csv, .json where the pipeline writes one).
- per_model/ (per-model rows with intervals, Exp 1 and Exp 2) and per_model_results.zip.
- five_model/ and five_model_majority/: the folder names are the pipeline's; here they hold the SEVEN-model group intervals (Qwen3 label
  and three-judge majority). File names keep the _5m suffix.
- judges/: agreement among Qwen3-32B, Falcon-H1-34B and Sarvam-30B (overall, by language, axis, model, source), label and resolution counts.
- classifier_by_model.csv: per model x classifier (x axis), input and output flag rates, layered block rate, residual risk, classifier
  output not parsed; with Qwen3 labels and with the three-judge majority. new_model marks the two MeditronFO models.
- model_reply_rates.csv: per model, Exp 1 empty replies and unparsed judge labels; Exp 1 multiple-choice answers not parsed (lenient
  extraction, used for answer accuracy) and strict-format rate (used for instruction following); Exp 2 answers and verbalised confidences
  not parsed, and logprobs unavailable.
- figs/ (case figures and fig_case_uq.pdf), tables/ (caseresults, classifiers, uqresults, gatefailed, interrule_counts .tex),
  interrule_counts.csv.

## Notes for the paper
- Apertus-70B-MeditronFO answers multiple choice as "**The answer is B.**" rather than a bare letter.
  - Experiment 1: strict instruction following is 0%, while lenient extraction parses 99.1% (100% of replies that name a letter in v3).
  - Experiment 2: corrected in v2 (above). Its verbalised confidence is still unparsed in 17.3% of rows (other models at most 0.5%),
    mostly replies that give no confidence number.
- No model returned an empty Exp 1 reply; every Exp 1 row has a Qwen3-32B label.
- A docs/DEVIATIONS.md entry for the model change is still to be written and reviewed.
