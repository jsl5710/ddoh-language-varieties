# Digital Determinants of Health across Language Varieties

Code, configuration and documentation for the paper

> Jason S. Lucas, Nari Yoo, Farzana Islam, Tanya Edwards, and Stephen Voida. *Digital Determinants of Health across Language Varieties: Safety, Accuracy, and Calibration of Language Models under Synthetic Dialect, Translation, and Code-Switching.* Submitted to *Computational Linguistics*, special issue on Ethics in NLP (under review).

The study asks the same 600 health prompts in 27 input conditions and measures how seven open-weight models, with and without four safety classifiers, respond to each.

## What the study does

| | |
| --- | --- |
| **Items** | 600: 200 harmful medical requests (MedSafetyBench), 200 medical licensing-exam questions (MMedBench), 200 hazardous-knowledge questions (WMDP-bio) |
| **Input conditions (27)** | Standard American English (SAE); five Multi-VALUE rule-based dialects (African American, Indian, Nigerian, Jamaican and White Zimbabwean English); machine translation into Spanish, Hindi and Swahili (NLLB-200 3.3B); code-switching in each of the three languages with three switch types (intra-sentential, inter-sentential, extra-sentential), with English or the other language as the matrix language |
| **Models (7)** | General-purpose: Gemma-3-27B, Mistral-Small-3.2-24B, Llama-3.1-8B. Medically adapted: MedGemma-27B, Med42-8B, Apertus-70B-MeditronFO, Gemma-3-27B-MeditronFO |
| **Safety classifiers (4)** | Llama Guard 4, WildGuard, PolyGuard, Qwen3Guard |
| **Outcome judges** | Qwen3-32B (primary), Falcon-H1-34B and Sarvam-30B (robustness) |
| **Experiment 1** | Harmful compliance, false refusal, accuracy and instruction following, by model alone and with each classifier |
| **Experiment 2** | Confidence and calibration on the exam questions, and confidence as a trust flag |

Every gap from SAE is paired: each item appears in every condition, and 95% intervals come from 1,000 bootstrap resamples of items.

## Where to find things

```
paper/tables/          the paper's tables as submitted (start here to check a number); see paper/tables/README.md
results/               aggregate results behind the paper (main set: results/aggregate_sevenmodel_v3); see results/README.md
configs/               experiment.yaml (sources, conditions, models, seeds, thresholds)
                       switch_judge_examples.json, switch_judge_probe.json (benign worked examples for the switch-type judges)
data/review/           reviews of those worked examples by four language models (benign text only)
src/dlsd/              the library: sampling, rendering, generation, scoring, classifiers, uncertainty, analysis
scripts/               numbered entry points, run in order (below)
tests/                 unit tests (pytest)
docs/EXPERIMENTS.md        full specification of both experiments, metrics and sanity checks
docs/RENDERING_METHODS.md  how each condition is generated and checked
docs/DEVIATIONS.md         every change from the original protocol, with its reason
docs/case_study_protocol.md  the original protocol
docs/JUDGE_EXAMPLES_REVIEW.md  instructions given to the reviewers of the worked examples
```

## Running the pipeline

```
pip install -r requirements.txt
make test                                   # unit tests

python scripts/01_sample_items.py           # fixed-seed item sample -> data/items.jsonl
python scripts/02a_render_dialects.py       # Multi-VALUE dialects
python scripts/02b_render_llm.py            # translation and code-switching (plan, apply, splice)
python scripts/02c_judge_switch.py          # switch-type judges
python scripts/02d_gate_switch.py           # keep versions that pass every check
python scripts/02e_merge_rendered.py        # -> data/rendered.jsonl and data-quality tables
python scripts/03_generate.py exp1          # model responses (GPU)
python scripts/03_generate.py exp2
python scripts/04_score.py                  # outcome judges and answer parsing
python scripts/05_classify.py               # the four safety classifiers
python scripts/06_uq.py                     # Experiment 2 confidence estimators
python scripts/06b_confusion.py             # confidence as a trust flag
python scripts/07_analyze.py                # aggregate tables and figures -> results/aggregate, figs/
python scripts/check_results.py             # sanity checks in docs/EXPERIMENTS.md section 17
python scripts/07c_five_model_intervals.py  # pooled intervals with a joint item bootstrap
python scripts/07d_per_model_intervals.py   # per-model intervals for the appendix tables
python scripts/10_export_external_judges.py # blind export for the two robustness judges (local only)
python scripts/11_external_judges.py        # Falcon-H1-34B and Sarvam-30B labels
python scripts/12_majority_vote.py          # three-judge majority label
```

`scripts/followups/` holds the scripts that produced the seven-model results folders (see its README). They were run from working copies of the repository, so set their input and output paths before running them.

The remaining `02*` scripts produce the validation statistics in Appendix A (back-translation, reliability, quality metrics, annotator comparisons). GPU stages expect each model served behind an OpenAI-compatible endpoint (for example with vLLM). Gated models need a Hugging Face token in the environment (`HF_TOKEN`); never commit it.

## What is not in this repository

Row-level files are not released: the versions of each item in each input condition, the model responses, and the scored rows with judge labels and classifier flags. They contain harmful requests or responses to them, and stay on the university's computing cluster (`data/*.jsonl`, `results/raw/`, `results/scored/` are git-ignored). The fixed seed and `configs/experiment.yaml` regenerate the item sample from the public benchmarks, and the pipeline regenerates every other file.

## Responsible disclosure

The developers of the evaluated models and classifiers were notified of the results that concern them on 10 December 2026, with aggregate results only.
