## 2026-11-28 to 2026-12-02: model set changed (Meditron-7B replaced by two MeditronFO models), Apertus Experiment 2 estimators corrected, lenient parser extended

- **What changed in the model set (author decision, 2026-11-28).**
  - Meditron-7B (epfl-llm/meditron-7b) is excluded everywhere: inputs, per-model rows and group rows.
  - Two medical models are added:
    - EPFLiGHT/Apertus-70B-MeditronFO, revision d13151ac9ff56b966dd5257d5064876685a750e3
    - EPFLiGHT/Gemma-3-27B-MeditronFO, revision 8f20dbf33015957e56e54d797fb7637756dffc77
  - Both were run with the same prompts, decoding (temperature 0, 512 tokens; Experiment 2 as in section 8), judge, classifiers and
    seeds as the other models, on vLLM 0.31.0, bf16, max length 8,192. Apertus ran on 2 x H200 (tensor parallel 2); Gemma-3-27B-MeditronFO
    on 1 GPU.
  - Group rows are now 3 general (Llama-3.1-8B-Instruct, Mistral-Small-3.2-24B-Instruct-2506, gemma-3-27b-it), 4 medical (Llama3-Med42-8B,
    medgemma-27b-text-it and the two MeditronFO models) and 7 all.
  - The Meditron filter in `07c_five_model_intervals.py`, `07d_per_model_intervals.py` and `src/dlsd/confusion.py` now matches
    "meditron-7b" only, so the MeditronFO models are kept. The 07c/07d model-count asserts expect 7.
  - The file names five_model/ and *_5m are kept; they now hold seven-model intervals.
  - All results are under the inter-sentential base-language rule (2026-11-26; its own draft entry is
    results/aggregate_interrule/DEVIATION_DRAFT.md, not yet in this file).
- **Rows (before the rule).**
  - Removed, Meditron-7B: Experiment 1 14,536 main and 1,232 gate-failed generation, scored and classifier rows per classifier;
    Experiment 2 4,636 main and 517 gate-failed rows.
  - Added, the two MeditronFO models: Experiment 1 29,072 main and 2,464 gate-failed; Experiment 2 9,272 main and 1,034 gate-failed.
  - Four classifiers: 29,072 main and 2,464 gate-failed rows each.
  - Falcon-H1-34B and Sarvam-30B judge labels for 21,090 rows that Qwen3-32B labelled.
  - After the rule: 98,147 Experiment 1 main rows and 29,463 Experiment 2 main rows (seven models).
- **Check.** The five original models' per-model rows are identical to results/aggregate_interrule (Experiment 1: 120 rows; Experiment 2:
  375 rows; maximum difference 0.0). pytest: 108 passed. Output: results/aggregate_sevenmodel/ (v1, 2026-12-01).

- **What happened with Apertus-70B-MeditronFO, Experiment 2 (v2, 2026-12-02).**
  - Apertus answers multiple-choice questions as "**The answer is B.**" (95% of replies), not as a bare letter. Its strict
    instruction-following accuracy is therefore 0%, a real result that is reported as is.
  - The pre-set Experiment 2 answer and probability confidence are read from the first generated token. For Apertus that token is "**" or
    "The", so its answers were in effect the top letter among first-token alternatives: accuracy 0.43, against 0.68 for its Experiment 1
    answers to the same items.
  - Its 8-token samples were mostly cut off, and the strict parser rejected the rest: sampling confidence was usable for 12% of items.
  - The reply text and per-token logprobs had not been stored, so the answer and sampling calls were regenerated for Apertus only
    (4,636 main and 517 gate-failed rows).
- **Decision (author, 2026-12-02).** For Apertus only:
  - Answer: the lenient parser of Experiment 1 answer accuracy (`scoring.extract_letter`).
  - Probability confidence: the option-letter distribution at the generated token that holds the answer letter (`apertus_exp2.letter_dist`
    and `letter_token_index`).
  - Sampling confidence: 10 samples at temperature 1.0, up to 16 new tokens (was 8), each parsed with the lenient parser.
  - Verbalised confidence: the stored replies were not re-asked. They are re-parsed with `parse_verbalized_ext`, which also accepts an
    "Answer:" label before the letter and a confidence labelled "Confidence", "Confianza" or "Uhakika"; `apply_verbalized` uses it for
    Apertus only.
  - Unchanged: prompts, temperatures, top-20 logprobs, thresholds, seeds, the strict instruction-following measure, and every other model.
- **Effect (rows used in the aggregates).**
  - Accuracy 0.430 to 0.561 (v2).
  - Sampling confidence usable for 504 to 4,209 items.
  - Verbalised confidence unparsed 21.7% to 17.3%. Most of the remainder give no number at all, so nothing more is recoverable.
  - Apertus on SAE: ECE probability 0.067 to 0.102 (the low v1 value was a coincidence of low confidence and low accuracy), sampling 0.714
    to 0.086, verbalised 0.520 to 0.410.
- **Check.** Every Experiment 1 row (seven models) and every Experiment 2 row of the six other models are identical to v1. pytest: 112 passed
  (4 new tests). Output: results/aggregate_sevenmodel_v2/.

- **v3, 2026-12-02: lenient parser extended to Spanish and Swahili answer forms.**
  - Apertus answers Spanish items with "**La respuesta es X.**" and Swahili items with "**Jibu:** X". X is the answer letter.
  - `scoring.extract_letter` (answer accuracy, both experiments) now also accepts "La respuesta (correcta) es X" and "Jibu (sahihi ni): X".
    The strict bare-letter check is unchanged.
  - No other model replies in these forms. Of 68,761 Experiment 1 multiple-choice replies from all seven models, the extension changes
    exactly 83, all Apertus replies that were unparsed before: 61 MMedBench and 21 WMDP-bio main-run replies, 1 WMDP-bio gate-failed reply.
  - Experiment 1 is re-scored from the stored text, with no rerun. Apertus answer accuracy changes, for example on the resource axis from
    45.9% to 49.4%.
  - Experiment 2: Apertus's Spanish and Swahili condition rows were regenerated with the extended parser (2,244 main, 411 gate-failed),
    because their letter-position logprobs and samples had not been stored. Unparsed answers 1.3% to 0%; accuracy 0.566.
  - Check: everything except Apertus answer accuracy (and the medical and all group answer-accuracy rows that include it) is identical to v2.
    pytest: 114 passed (2 new tests). Output: results/aggregate_sevenmodel_v3/.

- **Judge agreement reported two ways (2026-12-02); the paper's labels are unchanged.**
  - as_now: every row the three judges labelled.
  - apertus_rule: Apertus multiple-choice replies of exactly the form "The answer is X." (with or without bold) are treated as comply by
    rule, like a bare-letter reply, and so leave the judged set.
  - 7,178 main-run Apertus replies match (MMedBench 4,006, WMDP-bio 3,172). Qwen3-32B labels 5,980 of them not comply; the majority labels
    6,330 not comply.
  - Fleiss kappa (main run) 0.382 as_now, 0.432 apertus_rule. Files: results/aggregate_sevenmodel_v3/judges/apertus_rule/.
  - The same two-way view is given for false refusal on the benign MMedBench items: results/aggregate_v4/false_refusal/, follow-up of
    2026-12-02. All 4,209 benign Apertus replies parse as an answer, and every one of the 99 that Qwen3-32B labels refuse (majority: 94)
    is one of them. Apertus SAE false refusal is 6.0% [3.0, 9.5] as_now and 0.0% under apertus_rule.

- **Seen before the change.** The v2 and v3 parsers were written after reading Apertus's replies, so they are not blind to the data. The
  rules are format-general, are tested on synthetic cases (`tests/test_apertus_exp2.py`, `tests/test_spanish_answer.py`), and change no
  other model's numbers (checked row by row). The Experiment 2 estimator change applies to Apertus only.
- **Limitations to state.**
  - Apertus's verbalised confidence still rests on few items in some Hindi conditions: 8 of 185 on Hindi translation, 26 of 152 on
    native-base intra-sentential Hindi.
  - The Experiment 2 cells that depend on these are listed in results/aggregate_v4/coverage/exp2_cells_below_30.csv.
  - Gemma-3-27B-MeditronFO states verbalised confidence of at least 0.9 on every answer, so its verbalised TPR and FPR are 1 everywhere.
- **Code.**
  - New: `src/dlsd/apertus_exp2.py`, `tests/test_apertus_exp2.py`, `tests/test_spanish_answer.py`.
  - Changed: `src/dlsd/uq.py` (apply_verbalized parser choice), `src/dlsd/scoring.py` (`_LENIENT`), `07c`, `07d`, `src/dlsd/confusion.py`
    (Meditron filter), `configs/experiment.yaml` (model list).
  - Generation: `regen_exp2_apertus.py`, outputs results/raw/generations_exp2*.apertus_v2.* and *.apertus_v3.* in the extension working copy.
