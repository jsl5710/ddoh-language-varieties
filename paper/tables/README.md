# Paper tables

These are the tables of the paper exactly as typeset in the submitted manuscript (copied from the manuscript source on 10 December 2026). They are the reference values for anyone checking or reproducing the results.

Several began as output of the scripts named below and were then merged or edited for the paper; the scripts recompute the underlying values from `results/aggregate/`, which the pipeline writes (see the main README).

| File | Table in the paper | Contents | Written by |
| --- | --- | --- | --- |
| `language_details.tex` | 2 | The nine language varieties of the input conditions | by hand |
| `model_details.tex` | 3 | The seven evaluated models (condensed) | by hand |
| `caseresults_merged.tex` | 4 | Harmful compliance, alone and with each classifier, by model group and group of conditions | `scripts/07b_paper_tables.py`, merged |
| `uqresults.tex` | 6 | Accuracy, confidence and calibration on the medical exam questions | `scripts/07b_paper_tables.py` |
| `judge_dependence.tex` | 7 | Gap from SAE with 95% intervals, primary judge and three-judge majority | from `results/aggregate` |
| `reliability_reviewers.tex` | A.1 | Agreement among the four language-model reviewers of the worked examples | `scripts/02l_reliability.py` |
| `reliability_judges.tex` | A.2 | Agreement of the switch-type judges | `scripts/02l_reliability.py` |
| `quality_codeswitch.tex` | A.3 | Quality of the code-switched versions | `scripts/02p_quality_metrics.py` |
| `quality_translation.tex` | A.4 | Quality of the translations | `scripts/02p_quality_metrics.py` |
| `quality_backtranslation.tex` | A.5 | Back-translation similarity | `scripts/02q_backtranslate.py` |
| `gatefailed.tex` | A.6 | Split and rejected code-switched versions against confirmed ones | `scripts/08_gatefailed.py` |
| `interrule_counts.tex` | A.7 | Inter-sentential versions kept under the matrix-language rule | from `results/aggregate` |
| `interrule_comparison.tex` | A.8 | Seven-model results without and with the matrix-language rule (95% joint item bootstrap) | `scripts/followups/interrule_compare.py` on the final seven-model code |
| `confusion.tex` | B.1 | Confidence as a trust flag at the 0.8 threshold | `scripts/06b_confusion.py` outputs |
| `confusion_thresholds.tex` | B.2 | The same at thresholds 0.6 and 0.9 | `scripts/06b_confusion.py` outputs |
| `model_details_full.tex` | C.1 | The seven evaluated models in full | by hand |
| `models.tex` | C.2 | Every model used in the study and its role | by hand |
| `datasets.tex` | C.3 | Datasets | by hand |
| `appendix_permodel.tex` | E.1, E.2 | Results by model, with intervals | from `results/aggregate` |
| `appendix_judges.tex` | F.1 | Agreement of the two further outcome judges with the primary judge | from `results/aggregate` |

Tables 1 and 5 are set in the main text of the paper and have no file here.
