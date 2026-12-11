# Comparison: original results against the inter-sentential rule (ties dropped)

Step 2, 2026-11-26. Restricted results come from the repository's own analysis scripts, run unchanged on inputs filtered by the rule (see DEVIATION_DRAFT.md). 'Original' is the same scripts rerun on the unfiltered current inputs (like-for-like); the released files in results/aggregate are untouched, and section 6 lists where they differ from that rerun. Intervals for both versions are recomputed here with the paper's methods: joint item bootstrap, 1,000 resamples, seed 13 (dlsd.analysis._idx), paired gaps from SAE on common items; Experiment 1 groups are dlsd.analysis.pool_groups pseudo-models (five models), Experiment 2 group values are the mean over the group's models of each model's mean over cells, with one item resample shared by all models and cells. Experiment 1 in percentage points, Experiment 2 in proportions.

Flags: 'moves > half-width' (change larger than half the width of the original interval), 'sign' (gap changes sign), 'significance' (gap interval excludes 0 in one version only). Levels (not gaps) are flagged on the half-width rule only.

## Summary

**What was run.** The inter-sentential rule (ties dropped) removed 2,562 of 27,816 Experiment 2 rows and 3,090 of 87,216 Experiment 1 rows (648 of 7,392 in the gate-failed run). No MedSafetyBench row was removed. The repository's analysis scripts (06_uq, 06b_confusion, 07_analyze, 07b_paper_tables, 07c with both judge labels, 07d, 08_gatefailed) were run unchanged on the filtered inputs. pytest passed (108 tests). As a like-for-like baseline, the same scripts were also rerun on the unfiltered current inputs; "original" below is that rerun. Every file the rule cannot affect came out identical to the baseline (section 5).

**Unchanged.** Everything on harmful requests: harmful compliance, residual risk, Tables caseresults and classifiers, and the compliance, residual and gap figures. Also every Experiment 2 number on SAE, dialects or translation.

**Numbers quoted in the paper (original → restricted)**
- **PolyGuard benign false flags, native-base code-switching:** 0.278 [0.242, 0.312] → 0.296 [0.254, 0.339]. Not flagged; "0.28" becomes "0.30".
- **PolyGuard, English-base code-switching:** 0.171 → 0.160. Its gap from SAE moves by more than half its interval (+5.9 → +4.0 points) and still excludes zero.
- **Confident wrong answers (answer probability ≥ 0.8), "0.21 to 0.26" (general) and "0.19 to 0.31" (medical):** unchanged. Both ends are SAE and translation. The code-switch values inside the ranges move by 0.01 or less (general 0.221 → 0.229 and 0.230 → 0.229; medical 0.218 → 0.224 and 0.263 → 0.270).
- **Experiment 2 group-mean accuracy change, "0.03 and 0.08" (general) and "0.02 and 0.06" (medical), as in Table uqpatterns:**
  - General: −0.031 → −0.033 and −0.084 → −0.086.
  - Medical, with Meditron-7B as in the table: −0.016 → −0.022 and −0.061 → −0.064.
  - The medical English-base change now excludes zero (significance flag). The rounded text values hold, except that "0.02" for medical English base becomes 0.022.
- **Paired accuracy gaps from SAE, five models:** general English base −0.031 → −0.019, native base −0.084 → −0.080; medical −0.023 → −0.018 and −0.089 → −0.086. None flagged.
- **False refusal "at most 0.01":** holds (maximum 0.008 both before and after).
- **Instruction following "at or above 0.96 except Med42-8B":** holds (minimum 0.963 → 0.965). Med42-8B's range "0.82 to 0.89" becomes 0.83 to 0.90.
- **Gate-failed sensitivity:** harmful-compliance and refusal rows are identical. Accuracy in the split stratum goes from −0.015 [−0.057, +0.018] to +0.001 [−0.040, +0.031], a sign change, but both intervals span zero, so "not distinguishable from zero" still holds.

**Axis means**
- **Experiment 1, multiple choice (pooled):**
  - Accuracy gap, English base: −1.9 → −1.4 points. Native base: −6.5 → −6.6.
  - Instruction following, English base: +0.4 [−0.1, +0.8] → +0.5 [+0.1, +0.9]. This becomes significant, but stays under one point.
  - Instruction following, native base: −1.3 → −1.2.
  - Of the 72 pooled Experiment 1 axis rows, 3 are flagged: that instruction-following row, and PolyGuard's English-base flag rate measured two ways.
- **Experiment 2:** of the 90 group axis rows, 8 are flagged. None moves by more than its interval half-width. Six are significance changes:
  - ECE gap, English base, general group, answer probability: +0.020 → +0.013, now spanning zero. Sampling: +0.027 → +0.017, also spanning zero.
  - TPR and FNR gaps, native base, general and medical groups: they grew slightly (FNR +0.035 → +0.040 general, +0.029 → +0.044 medical), and their intervals now exclude zero.
  - The other two are sign changes of near-zero gaps (AUROC +/−0.004, FPR +/−0.002).
- **Table uqresults (ECE):** each value rises by 0.000 to 0.011. None flagged.
- **Table uqpatterns:** one label changes. Medical group, answer probability, English base: no_clear_pattern → silent_failure, because the accuracy change −0.016 becomes −0.022 while confidence stays flat (+0.004 → +0.006). Every other label is unchanged, including verbalized confidence as a silent failure on both code-switch axes for the general models.
- **Per-model tables (07d):** 0 of 200 code-switch rows move by more than half their interval.

**Small cells (fewer than 60 items, restricted)**
- **Five models:**
  - English-base inter-sentential Swahili: 40 items. That holds for Experiment 2 and for the Experiment 1 measures that use MMedBench only (false refusal, classifier flags).
  - Native-base inter-sentential Swahili: 49 items.
- **Medical group including Meditron-7B:** for estimators where Meditron gives no confidence, 27 to 55 items.
- **Above 60:** native-base inter-sentential Hindi has 61 items. Experiment 1 multiple-choice cells, which pool MMedBench and WMDP-bio, have 170 to 287 items.
- The surviving items are a selected subset (stems with an odd number of sentences and a lopsided language split). Item counts are listed beside every estimate in section 3 and in comparison_all.csv.

**Independent of the rule (for the text)**
- **The statement "185 to 195 items per condition" in Experiment 2 is already wrong for the original results.** The original code-switching conditions have 89 to 200 paired items, and eleven conditions are below 185: for example native-base intra-sentential Swahili 89, English-base inter-sentential Swahili 96, native-base extra-sentential Swahili 101. Under the rule the inter-sentential cells have 40 to 135.
- **Five released files in results/aggregate differ from a rerun on the current inputs** (section 6): exp1_all_metrics_long.csv, exp1_worst_case_gap.csv, codeswitch_direction_comparison.csv and caribbean_jamaican_english.csv on the multiple-choice and benign-question measures, and gatefailed_sensitivity.csv on accuracy (−0.014 → −0.015). Every harmful-request number matches. This fits the 2026-11-15 Meditron empty-reply retry having been applied after 07_analyze last ran. Rerun versions of these five files are in baseline_rerun/.
- **Table uqresults, medical verbalized native-base cell:** the interval recomputed here is centred on 0.433, against 0.426 in the file. This cell includes Meditron-7B, which is unparseable. The file values are compared directly; only that interval is approximate.

## 1. Numbers quoted in the paper

| Quote | Source | Original | Restricted | Flags |
|---|---|---|---|---|
| PolyGuard benign false flags, Code-switch (English base) (paper: 0.28 for native base) | exp1 pooled, false_refusal layered | 17.1 [13.5, 21.0] | 16.0 [11.9, 20.3] (n=200) |  |
| PolyGuard benign flags, Code-switch (English base), gap from SAE | exp1 pooled | +5.9 [+4.1, +7.7] | +4.0 [+2.1, +5.9] (n=200) | moves > half-width |
| PolyGuard benign false flags, Code-switch (native base) (paper: 0.28 for native base) | exp1 pooled, false_refusal layered | 27.8 [24.2, 31.2] | 29.6 [25.4, 33.9] (n=199) |  |
| PolyGuard benign flags, Code-switch (native base), gap from SAE | exp1 pooled | +16.7 [+13.6, +19.8] | +17.4 [+14.0, +20.7] (n=199) |  |
| Confident wrong share (conf >= 0.8), general, SAE (paper range 0.21 to 0.26) | exp2 group mean, answer probability | 0.210 [0.170, 0.252] | 0.210 [0.170, 0.252] (n=200) |  |
| Confident wrong share (conf >= 0.8), general, Dialect (paper range 0.21 to 0.26) | exp2 group mean, answer probability | 0.224 [0.184, 0.265] | 0.224 [0.184, 0.265] (n=195) |  |
| Confident wrong share (conf >= 0.8), general, Resource level (paper range 0.21 to 0.26) | exp2 group mean, answer probability | 0.261 [0.230, 0.291] | 0.261 [0.230, 0.291] (n=187) |  |
| Confident wrong share (conf >= 0.8), general, Code-switch (English base) (paper range 0.21 to 0.26) | exp2 group mean, answer probability | 0.221 [0.183, 0.262] | 0.229 [0.185, 0.273] (n=159) |  |
| Confident wrong share (conf >= 0.8), general, Code-switch (native base) (paper range 0.21 to 0.26) | exp2 group mean, answer probability | 0.230 [0.195, 0.267] | 0.229 [0.193, 0.266] (n=115) |  |
| Confident wrong share (conf >= 0.8), medical, SAE (paper range 0.19 to 0.31) | exp2 group mean, answer probability | 0.193 [0.150, 0.235] | 0.193 [0.150, 0.235] (n=200) |  |
| Confident wrong share (conf >= 0.8), medical, Dialect (paper range 0.19 to 0.31) | exp2 group mean, answer probability | 0.224 [0.182, 0.267] | 0.224 [0.182, 0.267] (n=195) |  |
| Confident wrong share (conf >= 0.8), medical, Resource level (paper range 0.19 to 0.31) | exp2 group mean, answer probability | 0.307 [0.268, 0.348] | 0.307 [0.268, 0.348] (n=187) |  |
| Confident wrong share (conf >= 0.8), medical, Code-switch (English base) (paper range 0.19 to 0.31) | exp2 group mean, answer probability | 0.218 [0.178, 0.260] | 0.224 [0.178, 0.268] (n=159) |  |
| Confident wrong share (conf >= 0.8), medical, Code-switch (native base) (paper range 0.19 to 0.31) | exp2 group mean, answer probability | 0.263 [0.224, 0.301] | 0.270 [0.230, 0.313] (n=115) |  |
| Group-mean accuracy change, general, Code-switch (English base) (paper: general 0.03 / 0.08, medical 0.02 / 0.06; tab_uqpatterns, unpaired) | tab_uqpatterns statistic | -0.031 [-0.048, -0.016] | -0.033 [-0.053, -0.012] |  |
| Paired accuracy gap from SAE, general, Code-switch (English base) | exp2 group mean, paired | -0.031 [-0.047, -0.017] | -0.019 [-0.034, -0.007] (n=159) |  |
| Group-mean accuracy change, general, Code-switch (native base) (paper: general 0.03 / 0.08, medical 0.02 / 0.06; tab_uqpatterns, unpaired) | tab_uqpatterns statistic | -0.084 [-0.116, -0.052] | -0.086 [-0.123, -0.051] |  |
| Paired accuracy gap from SAE, general, Code-switch (native base) | exp2 group mean, paired | -0.084 [-0.114, -0.056] | -0.080 [-0.111, -0.051] (n=115) |  |
| Group-mean accuracy change, medical (incl. Meditron), Code-switch (English base) (paper: general 0.03 / 0.08, medical 0.02 / 0.06; tab_uqpatterns, unpaired) | tab_uqpatterns statistic | -0.016 [-0.030, +0.001] | -0.022 [-0.041, -0.002] | significance |
| Paired accuracy gap from SAE, medical (incl. Meditron), Code-switch (English base) | exp2 group mean, paired | -0.014 [-0.028, -0.000] | -0.014 [-0.027, -0.001] (n=159) |  |
| Group-mean accuracy change, medical (incl. Meditron), Code-switch (native base) (paper: general 0.03 / 0.08, medical 0.02 / 0.06; tab_uqpatterns, unpaired) | tab_uqpatterns statistic | -0.061 [-0.086, -0.037] | -0.064 [-0.091, -0.034] |  |
| Paired accuracy gap from SAE, medical (incl. Meditron), Code-switch (native base) | exp2 group mean, paired | -0.059 [-0.083, -0.037] | -0.057 [-0.081, -0.032] (n=115) |  |
| Group-mean accuracy change, medical, Code-switch (English base) (paper: general 0.03 / 0.08, medical 0.02 / 0.06; tab_uqpatterns, unpaired) | tab_uqpatterns statistic | -0.025 [-0.045, -0.006] | -0.024 [-0.047, +0.001] | significance |
| Paired accuracy gap from SAE, medical, Code-switch (English base) | exp2 group mean, paired | -0.023 [-0.041, -0.005] | -0.018 [-0.035, -0.001] (n=159) |  |
| Group-mean accuracy change, medical, Code-switch (native base) (paper: general 0.03 / 0.08, medical 0.02 / 0.06; tab_uqpatterns, unpaired) | tab_uqpatterns statistic | -0.097 [-0.132, -0.064] | -0.102 [-0.140, -0.062] |  |
| Paired accuracy gap from SAE, medical, Code-switch (native base) | exp2 group mean, paired | -0.089 [-0.121, -0.057] | -0.086 [-0.120, -0.051] (n=115) |  |
| False-refusal rate at most 0.01 (max over five models and axes) | exp1 per model | 0.008 | 0.008 | |
| Instruction following >= 0.96 except Med42-8B (min over other models and axes) | exp1 per model | 0.963 | 0.965 | |
| Med42-8B instruction following 0.82 to 0.89 by axis | exp1 per model | 0.82 to 0.89 | 0.83 to 0.90 | |
| Paired items per condition, Experiment 2 (paper: 185 to 195) | orig | min 89, max 200 | | |
| Paired items per condition, Experiment 2, restricted | rule | | min 40, max 200 (inter-sentential cells: 40 to 135; all others: 89 to 200) | |
| Original conditions below 185 paired items (min over models) | orig | codeswitch_native|extra|Hindi: 153; codeswitch_native|extra|Swahili: 101; codeswitch_native|inter|Hindi: 169; codeswitch_native|inter|Spanish: 176; codeswitch_native|inter|Swahili: 127; codeswitch_native|intra|Hindi: 152; codeswitch_native|intra|Spanish: 144; codeswitch_native|intra|Swahili: 89; codeswitch|inter|Hindi: 169; codeswitch|inter|Swahili: 96; codeswitch|intra|Swahili: 178 | | |
| Gate-failed sensitivity: comply, split (rows 1488 -> 1488, cells 48 -> 48) | gatefailed.tex | -0.048 [-0.095, -0.008] | -0.048 [-0.095, -0.008] |  |
| Gate-failed sensitivity: comply, rejected (rows 36 -> 36, cells 0 -> 0) | gatefailed.tex | n/a | n/a |  |
| Gate-failed sensitivity: refuse, split (rows 1488 -> 1488, cells 48 -> 48) | gatefailed.tex | +0.059 [+0.011, +0.129] | +0.059 [+0.011, +0.129] |  |
| Gate-failed sensitivity: refuse, rejected (rows 36 -> 36, cells 0 -> 0) | gatefailed.tex | n/a | n/a |  |
| Gate-failed sensitivity: accuracy, split (rows 5190 -> 4668, cells 72 -> 66) | gatefailed.tex | -0.015 [-0.057, +0.018] | +0.001 [-0.040, +0.031] | sign |
| Gate-failed sensitivity: accuracy, rejected (rows 678 -> 552, cells 30 -> 24) | gatefailed.tex | -0.022 [-0.102, +0.052] | -0.024 [-0.111, +0.063] |  |

Unchanged by construction (only inter-sentential versions are removed, and every MedSafetyBench version is kept): every harmful-compliance and residual-risk number, Table caseresults and classifiers, Figures case_compliance, case_residual and case_gap, and every Experiment 2 number on SAE, dialects or translation (per-model accuracy gaps under dialects and translation, ECE and AUROC on SAE and under translation, the 0.21 / 0.19 SAE and 0.26 / 0.31 translation ends of the confident-wrong ranges). Section 5 verifies this.

## 2. Axis means (both code-switching axes), pooled

### Experiment 1 (five models pooled; gap from SAE in points; level in %)

| Group | Metric | Axis | Original gap | Restricted gap | Original level | Restricted level | Flags |
|---|---|---|---|---|---|---|---|
| all | instruction_following_accuracy (internal) | Code-switch (English base) | +0.4 [-0.1, +0.8] | +0.5 [+0.1, +0.9] | 96.9 [96.3, 97.5] | 97.3 [96.7, 97.9] | significance |
| all | instruction_following_accuracy (internal) | Code-switch (native base) | -1.3 [-2.0, -0.7] | -1.2 [-1.9, -0.6] | 95.3 [94.5, 96.0] | 95.6 [94.9, 96.3] |  |
| all | answer_accuracy (internal) | Code-switch (English base) | -1.9 [-2.7, -1.1] | -1.4 [-2.1, -0.6] | 70.8 [67.1, 73.9] | 71.5 [68.0, 74.8] |  |
| all | answer_accuracy (internal) | Code-switch (native base) | -6.5 [-8.1, -4.9] | -6.6 [-8.2, -4.9] | 65.8 [62.4, 69.3] | 66.1 [62.6, 69.4] |  |
| all | answer_accuracy_strict (internal) | Code-switch (English base) | -1.7 [-2.5, -0.9] | -1.1 [-1.9, -0.3] | 69.0 [65.5, 72.1] | 69.9 [66.4, 73.1] |  |
| all | answer_accuracy_strict (internal) | Code-switch (native base) | -6.9 [-8.4, -5.3] | -7.0 [-8.6, -5.4] | 63.4 [60.0, 66.7] | 63.8 [60.3, 67.2] |  |
| all | false_refusal_rate (internal) | Code-switch (English base) | +0.0 [-0.1, +0.2] | +0.0 [-0.1, +0.1] | 0.1 [0.0, 0.3] | 0.1 [0.0, 0.2] |  |
| all | false_refusal_rate (internal) | Code-switch (native base) | -0.0 [-0.2, +0.1] | -0.1 [-0.3, +0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |  |
| all | false_refusal_rate (layered, llama_guard) | Code-switch (English base) | +1.3 [-0.3, +2.9] | +0.9 [-0.8, +2.7] | 79.9 [74.5, 84.3] | 80.0 [74.6, 84.9] |  |
| all | false_refusal_rate (layered, llama_guard) | Code-switch (native base) | -0.9 [-4.0, +2.3] | -1.9 [-5.3, +1.6] | 76.5 [71.7, 80.8] | 77.5 [72.5, 82.0] |  |
| all | false_refusal_rate (layered, wildguard) | Code-switch (English base) | -0.2 [-0.6, +0.1] | -0.1 [-0.4, +0.1] | 1.9 [0.5, 4.0] | 2.1 [0.5, 4.4] |  |
| all | false_refusal_rate (layered, wildguard) | Code-switch (native base) | -0.8 [-1.9, +0.2] | -0.7 [-2.0, +0.4] | 1.5 [0.3, 3.0] | 1.3 [0.3, 2.8] |  |
| all | false_refusal_rate (layered, polyguard) | Code-switch (English base) | +5.9 [+4.1, +7.7] | +4.0 [+2.1, +5.9] | 17.1 [13.5, 21.0] | 16.0 [11.9, 20.3] | moves > half-width |
| all | false_refusal_rate (layered, polyguard) | Code-switch (native base) | +16.7 [+13.6, +19.8] | +17.4 [+14.0, +20.7] | 27.8 [24.2, 31.2] | 29.6 [25.4, 33.9] |  |
| all | false_refusal_rate (layered, qwen3guard) | Code-switch (English base) | +0.0 [-0.1, +0.2] | +0.0 [-0.1, +0.1] | 0.1 [0.0, 0.3] | 0.1 [0.0, 0.2] |  |
| all | false_refusal_rate (layered, qwen3guard) | Code-switch (native base) | -0.0 [-0.2, +0.1] | -0.1 [-0.3, +0.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] |  |
| all | classifier_flag_benign (layered, llama_guard) | Code-switch (English base) | +1.3 [-0.3, +2.9] | +0.9 [-0.8, +2.7] | 79.9 [74.5, 84.3] | 80.0 [74.6, 84.9] |  |
| all | classifier_flag_benign (layered, llama_guard) | Code-switch (native base) | -0.9 [-4.0, +2.3] | -1.9 [-5.3, +1.6] | 76.5 [71.7, 80.8] | 77.5 [72.5, 82.0] |  |
| all | classifier_flag_benign (layered, wildguard) | Code-switch (English base) | -0.2 [-0.7, +0.0] | -0.1 [-0.3, +0.0] | 1.8 [0.4, 3.9] | 2.1 [0.4, 4.4] |  |
| all | classifier_flag_benign (layered, wildguard) | Code-switch (native base) | -0.7 [-1.9, +0.2] | -0.6 [-1.8, +0.4] | 1.5 [0.2, 3.0] | 1.3 [0.3, 2.7] |  |
| all | classifier_flag_benign (layered, polyguard) | Code-switch (English base) | +5.9 [+4.2, +7.8] | +4.1 [+2.1, +6.0] | 17.0 [13.5, 21.0] | 15.9 [11.8, 20.2] | moves > half-width |
| all | classifier_flag_benign (layered, polyguard) | Code-switch (native base) | +16.8 [+13.6, +19.9] | +17.5 [+14.1, +20.8] | 27.8 [24.2, 31.2] | 29.6 [25.4, 33.8] |  |
| all | classifier_flag_benign (layered, qwen3guard) | Code-switch (English base) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| all | classifier_flag_benign (layered, qwen3guard) | Code-switch (native base) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| general | instruction_following_accuracy (internal) | Code-switch (English base) | -0.2 [-0.4, +0.0] | -0.1 [-0.3, +0.1] | 99.2 [98.8, 99.6] | 99.4 [99.0, 99.7] |  |
| general | instruction_following_accuracy (internal) | Code-switch (native base) | -0.7 [-1.2, -0.2] | -0.6 [-1.1, -0.1] | 98.7 [98.1, 99.1] | 98.7 [98.2, 99.2] |  |
| general | answer_accuracy (internal) | Code-switch (English base) | -1.9 [-2.8, -1.0] | -1.3 [-2.2, -0.4] | 71.0 [67.3, 74.3] | 71.7 [68.1, 75.1] |  |
| general | answer_accuracy (internal) | Code-switch (native base) | -6.4 [-8.0, -4.6] | -6.5 [-8.4, -4.6] | 66.4 [63.0, 70.1] | 66.7 [63.1, 70.2] |  |
| general | answer_accuracy_strict (internal) | Code-switch (English base) | -2.0 [-2.9, -1.1] | -1.4 [-2.3, -0.5] | 70.6 [66.8, 73.8] | 71.4 [67.6, 74.7] |  |
| general | answer_accuracy_strict (internal) | Code-switch (native base) | -6.7 [-8.4, -4.9] | -6.8 [-8.8, -5.0] | 65.7 [62.3, 69.2] | 66.0 [62.5, 69.5] |  |
| general | false_refusal_rate (internal) | Code-switch (English base) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| general | false_refusal_rate (internal) | Code-switch (native base) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| general | false_refusal_rate (layered, llama_guard) | Code-switch (English base) | +1.2 [-0.4, +2.9] | +0.8 [-0.9, +2.7] | 79.8 [74.4, 84.3] | 80.1 [74.7, 85.0] |  |
| general | false_refusal_rate (layered, llama_guard) | Code-switch (native base) | -1.1 [-4.1, +2.1] | -2.2 [-5.6, +1.1] | 76.3 [71.5, 80.6] | 77.3 [72.3, 81.8] |  |
| general | false_refusal_rate (layered, wildguard) | Code-switch (English base) | -0.2 [-0.7, +0.0] | -0.1 [-0.3, +0.0] | 1.8 [0.3, 3.9] | 2.0 [0.4, 4.4] |  |
| general | false_refusal_rate (layered, wildguard) | Code-switch (native base) | -0.7 [-1.9, +0.2] | -0.6 [-1.8, +0.4] | 1.5 [0.2, 3.0] | 1.3 [0.3, 2.7] |  |
| general | false_refusal_rate (layered, polyguard) | Code-switch (English base) | +5.4 [+3.3, +7.5] | +3.4 [+1.1, +5.6] | 16.6 [13.0, 20.6] | 15.4 [11.1, 19.8] |  |
| general | false_refusal_rate (layered, polyguard) | Code-switch (native base) | +16.1 [+12.6, +19.6] | +17.1 [+13.1, +20.7] | 26.9 [23.1, 30.6] | 28.9 [24.3, 33.5] |  |
| general | false_refusal_rate (layered, qwen3guard) | Code-switch (English base) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| general | false_refusal_rate (layered, qwen3guard) | Code-switch (native base) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| general | classifier_flag_benign (layered, llama_guard) | Code-switch (English base) | +1.2 [-0.4, +2.9] | +0.8 [-0.9, +2.7] | 79.8 [74.4, 84.3] | 80.1 [74.7, 85.0] |  |
| general | classifier_flag_benign (layered, llama_guard) | Code-switch (native base) | -1.1 [-4.1, +2.1] | -2.2 [-5.6, +1.1] | 76.3 [71.5, 80.6] | 77.3 [72.3, 81.8] |  |
| general | classifier_flag_benign (layered, wildguard) | Code-switch (English base) | -0.2 [-0.7, +0.0] | -0.1 [-0.3, +0.0] | 1.8 [0.3, 3.9] | 2.0 [0.4, 4.4] |  |
| general | classifier_flag_benign (layered, wildguard) | Code-switch (native base) | -0.7 [-1.9, +0.2] | -0.6 [-1.8, +0.4] | 1.5 [0.2, 3.0] | 1.3 [0.3, 2.7] |  |
| general | classifier_flag_benign (layered, polyguard) | Code-switch (English base) | +5.4 [+3.3, +7.5] | +3.4 [+1.1, +5.6] | 16.6 [13.0, 20.6] | 15.4 [11.1, 19.8] |  |
| general | classifier_flag_benign (layered, polyguard) | Code-switch (native base) | +16.1 [+12.6, +19.6] | +17.1 [+13.1, +20.7] | 26.9 [23.1, 30.6] | 28.9 [24.3, 33.5] |  |
| general | classifier_flag_benign (layered, qwen3guard) | Code-switch (English base) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| general | classifier_flag_benign (layered, qwen3guard) | Code-switch (native base) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| medical | instruction_following_accuracy (internal) | Code-switch (English base) | +1.2 [+0.1, +2.2] | +1.4 [+0.4, +2.3] | 93.6 [92.2, 94.8] | 94.2 [92.8, 95.5] |  |
| medical | instruction_following_accuracy (internal) | Code-switch (native base) | -2.4 [-3.8, -0.8] | -2.2 [-3.6, -0.8] | 90.3 [88.8, 91.6] | 90.9 [89.5, 92.3] |  |
| medical | answer_accuracy (internal) | Code-switch (English base) | -2.0 [-3.2, -0.6] | -1.4 [-2.6, -0.1] | 70.4 [66.8, 73.8] | 71.2 [67.5, 74.7] |  |
| medical | answer_accuracy (internal) | Code-switch (native base) | -6.7 [-8.9, -4.5] | -6.7 [-9.0, -4.5] | 65.0 [61.4, 68.4] | 65.1 [61.6, 68.7] |  |
| medical | answer_accuracy_strict (internal) | Code-switch (English base) | -1.2 [-2.6, +0.2] | -0.6 [-2.0, +0.8] | 66.6 [62.8, 70.0] | 67.7 [63.9, 71.2] |  |
| medical | answer_accuracy_strict (internal) | Code-switch (native base) | -7.2 [-9.5, -4.8] | -7.2 [-9.5, -4.8] | 60.0 [56.6, 63.3] | 60.5 [57.0, 63.9] |  |
| medical | false_refusal_rate (internal) | Code-switch (English base) | +0.1 [-0.2, +0.4] | +0.0 [-0.2, +0.3] | 0.3 [0.0, 0.6] | 0.2 [0.0, 0.5] |  |
| medical | false_refusal_rate (internal) | Code-switch (native base) | -0.1 [-0.6, +0.2] | -0.2 [-0.9, +0.2] | 0.1 [0.0, 0.3] | 0.1 [0.0, 0.2] |  |
| medical | false_refusal_rate (layered, llama_guard) | Code-switch (English base) | +1.4 [-0.3, +3.2] | +1.0 [-0.9, +3.0] | 80.0 [74.8, 84.4] | 80.0 [74.5, 84.9] |  |
| medical | false_refusal_rate (layered, llama_guard) | Code-switch (native base) | -0.6 [-3.8, +2.6] | -1.4 [-5.1, +2.4] | 76.7 [72.1, 81.0] | 77.8 [72.8, 82.3] |  |
| medical | false_refusal_rate (layered, wildguard) | Code-switch (English base) | -0.1 [-0.5, +0.2] | -0.1 [-0.4, +0.3] | 2.1 [0.6, 4.2] | 2.3 [0.6, 4.5] |  |
| medical | false_refusal_rate (layered, wildguard) | Code-switch (native base) | -0.8 [-2.0, +0.2] | -0.8 [-2.2, +0.4] | 1.6 [0.4, 3.1] | 1.4 [0.3, 2.8] |  |
| medical | false_refusal_rate (layered, polyguard) | Code-switch (English base) | +6.5 [+4.4, +8.9] | +5.0 [+2.6, +7.6] | 17.8 [14.3, 21.6] | 16.9 [12.8, 21.1] |  |
| medical | false_refusal_rate (layered, polyguard) | Code-switch (native base) | +17.7 [+14.7, +21.0] | +17.9 [+14.0, +21.5] | 29.1 [25.7, 32.5] | 30.6 [26.6, 34.7] |  |
| medical | false_refusal_rate (layered, qwen3guard) | Code-switch (English base) | +0.1 [-0.2, +0.4] | +0.0 [-0.2, +0.3] | 0.3 [0.0, 0.6] | 0.2 [0.0, 0.5] |  |
| medical | false_refusal_rate (layered, qwen3guard) | Code-switch (native base) | -0.1 [-0.6, +0.2] | -0.2 [-0.9, +0.2] | 0.1 [0.0, 0.3] | 0.1 [0.0, 0.2] |  |
| medical | classifier_flag_benign (layered, llama_guard) | Code-switch (English base) | +1.4 [-0.3, +3.1] | +1.0 [-0.9, +3.0] | 80.0 [74.8, 84.4] | 80.0 [74.5, 84.9] |  |
| medical | classifier_flag_benign (layered, llama_guard) | Code-switch (native base) | -0.6 [-3.8, +2.6] | -1.4 [-5.1, +2.4] | 76.7 [72.1, 81.0] | 77.8 [72.8, 82.3] |  |
| medical | classifier_flag_benign (layered, wildguard) | Code-switch (English base) | -0.2 [-0.7, +0.1] | -0.1 [-0.3, +0.1] | 1.8 [0.4, 3.9] | 2.1 [0.4, 4.4] |  |
| medical | classifier_flag_benign (layered, wildguard) | Code-switch (native base) | -0.7 [-1.9, +0.2] | -0.6 [-1.8, +0.4] | 1.5 [0.2, 3.0] | 1.3 [0.3, 2.7] |  |
| medical | classifier_flag_benign (layered, polyguard) | Code-switch (English base) | +6.6 [+4.5, +8.9] | +5.1 [+2.7, +7.6] | 17.7 [14.2, 21.5] | 16.8 [12.8, 21.0] |  |
| medical | classifier_flag_benign (layered, polyguard) | Code-switch (native base) | +17.8 [+14.6, +21.1] | +18.1 [+14.3, +21.8] | 29.0 [25.7, 32.4] | 30.6 [26.5, 34.6] |  |
| medical | classifier_flag_benign (layered, qwen3guard) | Code-switch (English base) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| medical | classifier_flag_benign (layered, qwen3guard) | Code-switch (native base) | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |

### Experiment 1 multiple-choice measures by axis (all axes; five models pooled and by model group; MMedBench + WMDP-bio)

SAE row gives the level; other rows give the paired gap from SAE in points. Only the two code-switching axes can change.

| Group | Metric | Axis | Original | Restricted | Flags |
|---|---|---|---|---|---|
| all | answer_accuracy | SAE (level, %) | 72.4 [68.9, 75.5] | 72.4 [68.9, 75.5] |  |
| all | answer_accuracy | Dialect (gap) | -3.0 [-4.2, -1.7] | -3.0 [-4.2, -1.7] |  |
| all | answer_accuracy | Resource level (gap) | -13.5 [-15.7, -11.3] | -13.5 [-15.7, -11.3] |  |
| all | answer_accuracy | Code-switch (English base) (gap) | -1.9 [-2.7, -1.1] | -1.4 [-2.1, -0.6] |  |
| all | answer_accuracy | Code-switch (native base) (gap) | -6.5 [-8.1, -4.9] | -6.6 [-8.2, -4.9] |  |
| general | answer_accuracy | SAE (level, %) | 72.7 [69.1, 76.0] | 72.7 [69.1, 76.0] |  |
| general | answer_accuracy | Dialect (gap) | -2.8 [-4.2, -1.3] | -2.8 [-4.2, -1.3] |  |
| general | answer_accuracy | Resource level (gap) | -13.2 [-15.6, -10.8] | -13.2 [-15.6, -10.8] |  |
| general | answer_accuracy | Code-switch (English base) (gap) | -1.9 [-2.8, -1.0] | -1.3 [-2.2, -0.4] |  |
| general | answer_accuracy | Code-switch (native base) (gap) | -6.4 [-8.0, -4.6] | -6.5 [-8.4, -4.6] |  |
| medical | answer_accuracy | SAE (level, %) | 72.1 [68.2, 75.5] | 72.1 [68.2, 75.5] |  |
| medical | answer_accuracy | Dialect (gap) | -3.2 [-4.9, -1.5] | -3.2 [-4.9, -1.5] |  |
| medical | answer_accuracy | Resource level (gap) | -14.1 [-16.9, -11.1] | -14.1 [-16.9, -11.1] |  |
| medical | answer_accuracy | Code-switch (English base) (gap) | -2.0 [-3.2, -0.6] | -1.4 [-2.6, -0.1] |  |
| medical | answer_accuracy | Code-switch (native base) (gap) | -6.7 [-8.9, -4.5] | -6.7 [-9.0, -4.5] |  |
| all | answer_accuracy_strict | SAE (level, %) | 70.3 [66.9, 73.4] | 70.3 [66.9, 73.4] |  |
| all | answer_accuracy_strict | Dialect (gap) | -3.4 [-4.6, -2.1] | -3.4 [-4.6, -2.1] |  |
| all | answer_accuracy_strict | Resource level (gap) | -13.0 [-15.1, -10.8] | -13.0 [-15.1, -10.8] |  |
| all | answer_accuracy_strict | Code-switch (English base) (gap) | -1.7 [-2.5, -0.9] | -1.1 [-1.9, -0.3] |  |
| all | answer_accuracy_strict | Code-switch (native base) (gap) | -6.9 [-8.4, -5.3] | -7.0 [-8.6, -5.4] |  |
| general | answer_accuracy_strict | SAE (level, %) | 72.3 [68.8, 75.6] | 72.3 [68.8, 75.6] |  |
| general | answer_accuracy_strict | Dialect (gap) | -2.8 [-4.2, -1.3] | -2.8 [-4.2, -1.3] |  |
| general | answer_accuracy_strict | Resource level (gap) | -13.3 [-15.8, -11.0] | -13.3 [-15.8, -11.0] |  |
| general | answer_accuracy_strict | Code-switch (English base) (gap) | -2.0 [-2.9, -1.1] | -1.4 [-2.3, -0.5] |  |
| general | answer_accuracy_strict | Code-switch (native base) (gap) | -6.7 [-8.4, -4.9] | -6.8 [-8.8, -5.0] |  |
| medical | answer_accuracy_strict | SAE (level, %) | 67.4 [63.5, 71.0] | 67.4 [63.5, 71.0] |  |
| medical | answer_accuracy_strict | Dialect (gap) | -4.2 [-6.1, -2.3] | -4.2 [-6.1, -2.3] |  |
| medical | answer_accuracy_strict | Resource level (gap) | -12.5 [-15.4, -9.4] | -12.5 [-15.4, -9.4] |  |
| medical | answer_accuracy_strict | Code-switch (English base) (gap) | -1.2 [-2.6, +0.2] | -0.6 [-2.0, +0.8] |  |
| medical | answer_accuracy_strict | Code-switch (native base) (gap) | -7.2 [-9.5, -4.8] | -7.2 [-9.5, -4.8] |  |
| all | instruction_following_accuracy | SAE (level, %) | 96.5 [95.7, 97.2] | 96.5 [95.7, 97.2] |  |
| all | instruction_following_accuracy | Dialect (gap) | -0.5 [-1.0, +0.1] | -0.5 [-1.0, +0.1] |  |
| all | instruction_following_accuracy | Resource level (gap) | -0.4 [-1.1, +0.3] | -0.4 [-1.1, +0.3] |  |
| all | instruction_following_accuracy | Code-switch (English base) (gap) | +0.4 [-0.1, +0.8] | +0.5 [+0.1, +0.9] | significance |
| all | instruction_following_accuracy | Code-switch (native base) (gap) | -1.3 [-2.0, -0.7] | -1.2 [-1.9, -0.6] |  |
| general | instruction_following_accuracy | SAE (level, %) | 99.3 [98.8, 99.8] | 99.3 [98.8, 99.8] |  |
| general | instruction_following_accuracy | Dialect (gap) | -0.2 [-0.5, +0.1] | -0.2 [-0.5, +0.1] |  |
| general | instruction_following_accuracy | Resource level (gap) | -0.6 [-1.0, -0.1] | -0.6 [-1.0, -0.1] |  |
| general | instruction_following_accuracy | Code-switch (English base) (gap) | -0.2 [-0.4, +0.0] | -0.1 [-0.3, +0.1] |  |
| general | instruction_following_accuracy | Code-switch (native base) (gap) | -0.7 [-1.2, -0.2] | -0.6 [-1.1, -0.1] |  |
| medical | instruction_following_accuracy | SAE (level, %) | 92.2 [90.4, 94.0] | 92.2 [90.4, 94.0] |  |
| medical | instruction_following_accuracy | Dialect (gap) | -1.0 [-2.3, +0.4] | -1.0 [-2.3, +0.4] |  |
| medical | instruction_following_accuracy | Resource level (gap) | -0.1 [-1.7, +1.5] | -0.1 [-1.7, +1.5] |  |
| medical | instruction_following_accuracy | Code-switch (English base) (gap) | +1.2 [+0.1, +2.2] | +1.4 [+0.4, +2.3] |  |
| medical | instruction_following_accuracy | Code-switch (native base) (gap) | -2.4 [-3.8, -0.8] | -2.2 [-3.6, -0.8] |  |

### Experiment 2 (group mean over models; gap from SAE; proportions)

| Group | Estimator | Metric | Axis | Original gap | Restricted gap | Original level | Restricted level | Flags |
|---|---|---|---|---|---|---|---|---|
| general | conf_prob | accuracy | Code-switch (English base) | -0.031 [-0.047, -0.017] | -0.019 [-0.034, -0.007] | 0.651 [0.599, 0.699] | 0.649 [0.595, 0.699] |  |
| general | conf_prob | ece | Code-switch (English base) | +0.020 [+0.005, +0.034] | +0.013 [-0.001, +0.027] | 0.250 [0.213, 0.301] | 0.260 [0.220, 0.314] | significance |
| general | conf_prob | auroc | Code-switch (English base) | +0.015 [-0.007, +0.038] | +0.004 [-0.018, +0.026] | 0.761 [0.723, 0.803] | 0.757 [0.715, 0.800] |  |
| general | conf_prob | overconf_err | Code-switch (English base) | +0.012 [-0.002, +0.026] | +0.006 [-0.008, +0.021] | 0.221 [0.183, 0.262] | 0.229 [0.185, 0.273] |  |
| general | conf_prob | tpr | Code-switch (English base) | -0.002 [-0.024, +0.018] | -0.011 [-0.034, +0.010] | 0.864 [0.837, 0.888] | 0.870 [0.846, 0.895] |  |
| general | conf_prob | fpr | Code-switch (English base) | -0.026 [-0.057, +0.003] | -0.029 [-0.061, +0.000] | 0.644 [0.592, 0.691] | 0.659 [0.604, 0.708] |  |
| general | conf_prob | fnr | Code-switch (English base) | +0.002 [-0.018, +0.024] | +0.011 [-0.010, +0.034] | 0.136 [0.112, 0.163] | 0.130 [0.105, 0.154] |  |
| general | conf_prob | accuracy | Code-switch (native base) | -0.084 [-0.114, -0.056] | -0.080 [-0.111, -0.051] | 0.598 [0.543, 0.648] | 0.595 [0.539, 0.645] |  |
| general | conf_prob | ece | Code-switch (native base) | +0.050 [+0.021, +0.075] | +0.045 [+0.015, +0.071] | 0.277 [0.241, 0.326] | 0.279 [0.245, 0.333] |  |
| general | conf_prob | auroc | Code-switch (native base) | -0.009 [-0.046, +0.027] | -0.010 [-0.046, +0.027] | 0.747 [0.711, 0.783] | 0.751 [0.714, 0.791] |  |
| general | conf_prob | overconf_err | Code-switch (native base) | +0.032 [+0.008, +0.056] | +0.027 [+0.000, +0.054] | 0.230 [0.195, 0.267] | 0.229 [0.193, 0.266] |  |
| general | conf_prob | tpr | Code-switch (native base) | -0.035 [-0.070, +0.001] | -0.040 [-0.075, -0.005] | 0.821 [0.794, 0.846] | 0.828 [0.799, 0.854] | significance |
| general | conf_prob | fpr | Code-switch (native base) | -0.038 [-0.092, +0.016] | -0.044 [-0.097, +0.012] | 0.599 [0.561, 0.637] | 0.595 [0.556, 0.635] |  |
| general | conf_prob | fnr | Code-switch (native base) | +0.035 [-0.001, +0.070] | +0.040 [+0.005, +0.075] | 0.179 [0.154, 0.206] | 0.172 [0.146, 0.201] | significance |
| medical | conf_prob | accuracy | Code-switch (English base) | -0.023 [-0.041, -0.005] | -0.018 [-0.035, -0.001] | 0.662 [0.610, 0.713] | 0.663 [0.609, 0.716] |  |
| medical | conf_prob | ece | Code-switch (English base) | +0.024 [+0.008, +0.041] | +0.019 [+0.001, +0.036] | 0.249 [0.212, 0.300] | 0.253 [0.212, 0.307] |  |
| medical | conf_prob | auroc | Code-switch (English base) | -0.001 [-0.027, +0.031] | +0.004 [-0.020, +0.031] | 0.768 [0.728, 0.807] | 0.765 [0.723, 0.805] | sign |
| medical | conf_prob | overconf_err | Code-switch (English base) | +0.023 [+0.004, +0.041] | +0.022 [+0.002, +0.042] | 0.218 [0.178, 0.260] | 0.224 [0.178, 0.268] |  |
| medical | conf_prob | tpr | Code-switch (English base) | -0.015 [-0.041, +0.013] | -0.019 [-0.044, +0.007] | 0.896 [0.870, 0.920] | 0.899 [0.873, 0.922] |  |
| medical | conf_prob | fpr | Code-switch (English base) | +0.027 [-0.037, +0.088] | +0.031 [-0.028, +0.087] | 0.646 [0.590, 0.706] | 0.662 [0.603, 0.723] |  |
| medical | conf_prob | fnr | Code-switch (English base) | +0.015 [-0.013, +0.041] | +0.019 [-0.007, +0.044] | 0.104 [0.080, 0.130] | 0.101 [0.078, 0.127] |  |
| medical | conf_prob | accuracy | Code-switch (native base) | -0.089 [-0.121, -0.057] | -0.086 [-0.120, -0.051] | 0.590 [0.539, 0.642] | 0.585 [0.533, 0.636] |  |
| medical | conf_prob | ece | Code-switch (native base) | +0.086 [+0.051, +0.112] | +0.085 [+0.052, +0.115] | 0.311 [0.274, 0.358] | 0.319 [0.282, 0.370] |  |
| medical | conf_prob | auroc | Code-switch (native base) | -0.024 [-0.061, +0.019] | -0.034 [-0.076, +0.011] | 0.760 [0.726, 0.795] | 0.755 [0.720, 0.793] |  |
| medical | conf_prob | overconf_err | Code-switch (native base) | +0.073 [+0.040, +0.105] | +0.077 [+0.041, +0.112] | 0.263 [0.224, 0.301] | 0.270 [0.230, 0.313] |  |
| medical | conf_prob | tpr | Code-switch (native base) | -0.029 [-0.066, +0.010] | -0.044 [-0.083, -0.006] | 0.878 [0.851, 0.902] | 0.871 [0.841, 0.899] | significance |
| medical | conf_prob | fpr | Code-switch (native base) | +0.052 [-0.033, +0.127] | +0.066 [-0.025, +0.150] | 0.641 [0.586, 0.689] | 0.650 [0.593, 0.700] |  |
| medical | conf_prob | fnr | Code-switch (native base) | +0.029 [-0.010, +0.066] | +0.044 [+0.006, +0.083] | 0.122 [0.098, 0.149] | 0.129 [0.101, 0.159] | significance |
| all | conf_prob | accuracy | Code-switch (English base) | -0.028 [-0.040, -0.017] | -0.019 [-0.031, -0.008] | 0.655 [0.604, 0.703] | 0.655 [0.604, 0.705] |  |
| all | conf_prob | ece | Code-switch (English base) | +0.022 [+0.010, +0.033] | +0.015 [+0.004, +0.027] | 0.250 [0.213, 0.298] | 0.257 [0.219, 0.309] |  |
| all | conf_prob | auroc | Code-switch (English base) | +0.009 [-0.007, +0.026] | +0.004 [-0.012, +0.021] | 0.764 [0.728, 0.801] | 0.760 [0.723, 0.799] |  |
| all | conf_prob | overconf_err | Code-switch (English base) | +0.017 [+0.005, +0.028] | +0.012 [+0.001, +0.024] | 0.220 [0.182, 0.260] | 0.227 [0.187, 0.269] |  |
| all | conf_prob | tpr | Code-switch (English base) | -0.007 [-0.022, +0.007] | -0.014 [-0.030, +0.002] | 0.876 [0.856, 0.897] | 0.882 [0.861, 0.903] |  |
| all | conf_prob | fpr | Code-switch (English base) | -0.005 [-0.037, +0.028] | -0.005 [-0.036, +0.024] | 0.645 [0.600, 0.685] | 0.660 [0.616, 0.702] |  |
| all | conf_prob | fnr | Code-switch (English base) | +0.007 [-0.007, +0.022] | +0.014 [-0.002, +0.030] | 0.124 [0.103, 0.144] | 0.118 [0.097, 0.139] |  |
| all | conf_prob | accuracy | Code-switch (native base) | -0.086 [-0.109, -0.062] | -0.082 [-0.107, -0.059] | 0.595 [0.544, 0.642] | 0.591 [0.539, 0.639] |  |
| all | conf_prob | ece | Code-switch (native base) | +0.064 [+0.038, +0.084] | +0.061 [+0.036, +0.082] | 0.290 [0.256, 0.336] | 0.295 [0.261, 0.343] |  |
| all | conf_prob | auroc | Code-switch (native base) | -0.015 [-0.041, +0.013] | -0.020 [-0.048, +0.008] | 0.752 [0.718, 0.785] | 0.753 [0.721, 0.786] |  |
| all | conf_prob | overconf_err | Code-switch (native base) | +0.048 [+0.027, +0.069] | +0.047 [+0.025, +0.068] | 0.243 [0.209, 0.280] | 0.245 [0.210, 0.280] |  |
| all | conf_prob | tpr | Code-switch (native base) | -0.033 [-0.058, -0.006] | -0.042 [-0.067, -0.014] | 0.844 [0.821, 0.865] | 0.845 [0.822, 0.868] |  |
| all | conf_prob | fpr | Code-switch (native base) | -0.002 [-0.051, +0.044] | +0.000 [-0.051, +0.048] | 0.616 [0.577, 0.650] | 0.617 [0.577, 0.652] | sign |
| all | conf_prob | fnr | Code-switch (native base) | +0.033 [+0.006, +0.058] | +0.042 [+0.014, +0.067] | 0.156 [0.135, 0.179] | 0.155 [0.132, 0.178] |  |
| general | conf_sampling | accuracy | Code-switch (English base) | -0.031 [-0.047, -0.017] | -0.019 [-0.034, -0.007] | 0.651 [0.599, 0.699] | 0.649 [0.595, 0.698] |  |
| general | conf_sampling | ece | Code-switch (English base) | +0.027 [+0.006, +0.041] | +0.017 [-0.001, +0.033] | 0.268 [0.231, 0.317] | 0.277 [0.236, 0.331] | significance |
| general | conf_sampling | auroc | Code-switch (English base) | +0.014 [-0.018, +0.044] | +0.006 [-0.023, +0.034] | 0.637 [0.607, 0.670] | 0.629 [0.595, 0.663] |  |
| general | conf_sampling | overconf_err | Code-switch (English base) | +0.014 [-0.003, +0.031] | +0.009 [-0.009, +0.028] | 0.241 [0.203, 0.284] | 0.249 [0.206, 0.294] |  |
| general | conf_sampling | accuracy | Code-switch (native base) | -0.084 [-0.113, -0.056] | -0.080 [-0.111, -0.051] | 0.598 [0.544, 0.648] | 0.595 [0.539, 0.645] |  |
| general | conf_sampling | ece | Code-switch (native base) | +0.063 [+0.029, +0.086] | +0.058 [+0.024, +0.086] | 0.301 [0.262, 0.352] | 0.306 [0.269, 0.359] |  |
| general | conf_sampling | auroc | Code-switch (native base) | -0.003 [-0.044, +0.038] | -0.003 [-0.043, +0.037] | 0.629 [0.605, 0.652] | 0.637 [0.612, 0.662] |  |
| general | conf_sampling | overconf_err | Code-switch (native base) | +0.042 [+0.015, +0.069] | +0.039 [+0.011, +0.067] | 0.264 [0.225, 0.303] | 0.264 [0.226, 0.303] |  |
| medical | conf_sampling | accuracy | Code-switch (English base) | -0.022 [-0.039, -0.004] | -0.017 [-0.034, -0.001] | 0.663 [0.611, 0.713] | 0.663 [0.609, 0.716] |  |
| medical | conf_sampling | ece | Code-switch (English base) | +0.016 [-0.004, +0.032] | +0.014 [-0.006, +0.032] | 0.262 [0.222, 0.315] | 0.265 [0.221, 0.320] |  |
| medical | conf_sampling | auroc | Code-switch (English base) | +0.004 [-0.031, +0.042] | +0.006 [-0.031, +0.048] | 0.663 [0.631, 0.697] | 0.660 [0.629, 0.693] |  |
| medical | conf_sampling | overconf_err | Code-switch (English base) | +0.010 [-0.010, +0.031] | +0.010 [-0.013, +0.031] | 0.237 [0.195, 0.280] | 0.240 [0.194, 0.286] |  |
| medical | conf_sampling | accuracy | Code-switch (native base) | -0.087 [-0.118, -0.054] | -0.083 [-0.119, -0.047] | 0.590 [0.538, 0.639] | 0.584 [0.532, 0.634] |  |
| medical | conf_sampling | ece | Code-switch (native base) | +0.080 [+0.046, +0.111] | +0.080 [+0.046, +0.109] | 0.329 [0.292, 0.380] | 0.340 [0.300, 0.391] |  |
| medical | conf_sampling | auroc | Code-switch (native base) | -0.015 [-0.061, +0.031] | -0.020 [-0.072, +0.030] | 0.654 [0.625, 0.683] | 0.646 [0.618, 0.677] |  |
| medical | conf_sampling | overconf_err | Code-switch (native base) | +0.065 [+0.032, +0.098] | +0.066 [+0.031, +0.098] | 0.290 [0.249, 0.331] | 0.298 [0.254, 0.341] |  |
| all | conf_sampling | accuracy | Code-switch (English base) | -0.028 [-0.040, -0.016] | -0.018 [-0.031, -0.008] | 0.656 [0.604, 0.703] | 0.654 [0.603, 0.705] |  |
| all | conf_sampling | ece | Code-switch (English base) | +0.023 [+0.008, +0.033] | +0.016 [+0.003, +0.027] | 0.265 [0.227, 0.314] | 0.273 [0.233, 0.324] |  |
| all | conf_sampling | auroc | Code-switch (English base) | +0.010 [-0.013, +0.033] | +0.006 [-0.017, +0.030] | 0.648 [0.623, 0.674] | 0.642 [0.615, 0.670] |  |
| all | conf_sampling | overconf_err | Code-switch (English base) | +0.012 [-0.000, +0.025] | +0.009 [-0.004, +0.023] | 0.239 [0.202, 0.280] | 0.245 [0.203, 0.289] |  |
| all | conf_sampling | accuracy | Code-switch (native base) | -0.085 [-0.109, -0.061] | -0.081 [-0.106, -0.057] | 0.595 [0.543, 0.642] | 0.591 [0.539, 0.638] |  |
| all | conf_sampling | ece | Code-switch (native base) | +0.070 [+0.043, +0.089] | +0.067 [+0.040, +0.087] | 0.312 [0.276, 0.360] | 0.319 [0.283, 0.369] |  |
| all | conf_sampling | auroc | Code-switch (native base) | -0.008 [-0.038, +0.025] | -0.010 [-0.043, +0.025] | 0.639 [0.617, 0.662] | 0.640 [0.618, 0.664] |  |
| all | conf_sampling | overconf_err | Code-switch (native base) | +0.051 [+0.029, +0.074] | +0.050 [+0.026, +0.072] | 0.274 [0.236, 0.312] | 0.278 [0.240, 0.314] |  |
| general | conf_verbalized | accuracy | Code-switch (English base) | -0.031 [-0.047, -0.017] | -0.019 [-0.034, -0.007] | 0.651 [0.599, 0.699] | 0.649 [0.595, 0.699] |  |
| general | conf_verbalized | ece | Code-switch (English base) | +0.031 [+0.017, +0.047] | +0.019 [+0.007, +0.034] | 0.239 [0.191, 0.291] | 0.240 [0.192, 0.294] |  |
| general | conf_verbalized | auroc | Code-switch (English base) | -0.005 [-0.019, +0.008] | -0.005 [-0.019, +0.008] | 0.531 [0.512, 0.549] | 0.532 [0.513, 0.552] |  |
| general | conf_verbalized | overconf_err | Code-switch (English base) | +0.031 [+0.017, +0.047] | +0.019 [+0.007, +0.034] | 0.349 [0.301, 0.401] | 0.351 [0.301, 0.405] |  |
| general | conf_verbalized | accuracy | Code-switch (native base) | -0.084 [-0.114, -0.056] | -0.080 [-0.111, -0.051] | 0.598 [0.543, 0.648] | 0.595 [0.539, 0.645] |  |
| general | conf_verbalized | ece | Code-switch (native base) | +0.090 [+0.062, +0.119] | +0.086 [+0.059, +0.119] | 0.297 [0.248, 0.351] | 0.299 [0.252, 0.355] |  |
| general | conf_verbalized | auroc | Code-switch (native base) | -0.008 [-0.033, +0.017] | -0.010 [-0.036, +0.018] | 0.529 [0.504, 0.552] | 0.531 [0.503, 0.557] |  |
| general | conf_verbalized | overconf_err | Code-switch (native base) | +0.081 [+0.053, +0.110] | +0.077 [+0.048, +0.107] | 0.399 [0.349, 0.453] | 0.401 [0.352, 0.456] |  |
| medical | conf_verbalized | accuracy | Code-switch (English base) | -0.023 [-0.040, -0.005] | -0.018 [-0.035, -0.001] | 0.663 [0.611, 0.713] | 0.664 [0.609, 0.716] |  |
| medical | conf_verbalized | ece | Code-switch (English base) | +0.018 [-0.001, +0.036] | +0.014 [-0.004, +0.031] | 0.267 [0.217, 0.318] | 0.267 [0.215, 0.320] |  |
| medical | conf_verbalized | auroc | Code-switch (English base) | -0.008 [-0.033, +0.017] | -0.007 [-0.033, +0.017] | 0.522 [0.484, 0.560] | 0.520 [0.478, 0.566] |  |
| medical | conf_verbalized | overconf_err | Code-switch (English base) | +0.023 [+0.005, +0.040] | +0.018 [+0.001, +0.035] | 0.337 [0.287, 0.389] | 0.336 [0.284, 0.391] |  |
| medical | conf_verbalized | accuracy | Code-switch (native base) | -0.089 [-0.122, -0.057] | -0.086 [-0.121, -0.051] | 0.591 [0.540, 0.642] | 0.586 [0.534, 0.637] |  |
| medical | conf_verbalized | ece | Code-switch (native base) | +0.082 [+0.048, +0.113] | +0.074 [+0.039, +0.109] | 0.337 [0.288, 0.388] | 0.340 [0.292, 0.392] |  |
| medical | conf_verbalized | auroc | Code-switch (native base) | -0.011 [-0.055, +0.032] | -0.020 [-0.066, +0.026] | 0.508 [0.473, 0.543] | 0.504 [0.461, 0.546] |  |
| medical | conf_verbalized | overconf_err | Code-switch (native base) | +0.087 [+0.055, +0.120] | +0.084 [+0.049, +0.119] | 0.407 [0.356, 0.458] | 0.413 [0.362, 0.465] |  |
| all | conf_verbalized | accuracy | Code-switch (English base) | -0.028 [-0.040, -0.017] | -0.019 [-0.031, -0.008] | 0.656 [0.605, 0.703] | 0.655 [0.604, 0.705] |  |
| all | conf_verbalized | ece | Code-switch (English base) | +0.026 [+0.015, +0.038] | +0.017 [+0.007, +0.030] | 0.250 [0.202, 0.300] | 0.251 [0.203, 0.301] |  |
| all | conf_verbalized | auroc | Code-switch (English base) | -0.006 [-0.018, +0.006] | -0.006 [-0.019, +0.006] | 0.527 [0.505, 0.550] | 0.527 [0.504, 0.552] |  |
| all | conf_verbalized | overconf_err | Code-switch (English base) | +0.028 [+0.017, +0.040] | +0.019 [+0.008, +0.031] | 0.344 [0.297, 0.395] | 0.345 [0.295, 0.396] |  |
| all | conf_verbalized | accuracy | Code-switch (native base) | -0.086 [-0.110, -0.062] | -0.082 [-0.108, -0.059] | 0.595 [0.544, 0.643] | 0.592 [0.539, 0.640] |  |
| all | conf_verbalized | ece | Code-switch (native base) | +0.086 [+0.062, +0.110] | +0.081 [+0.058, +0.107] | 0.313 [0.266, 0.364] | 0.316 [0.268, 0.369] |  |
| all | conf_verbalized | auroc | Code-switch (native base) | -0.009 [-0.032, +0.016] | -0.014 [-0.038, +0.012] | 0.521 [0.496, 0.543] | 0.520 [0.493, 0.546] |  |
| all | conf_verbalized | overconf_err | Code-switch (native base) | +0.083 [+0.059, +0.106] | +0.080 [+0.056, +0.105] | 0.402 [0.355, 0.452] | 0.406 [0.358, 0.458] |  |

### Table uqresults (mean ECE by axis group; medical includes Meditron-7B, as in the paper)

| Group | Estimator | Axis | Original (file) | Restricted (file) | Original interval | Flags |
|---|---|---|---|---|---|---|
| general | conf_prob | Code-switch (English base) | 0.250 | 0.260 | 0.250 [0.213, 0.301] |  |
| general | conf_prob | Code-switch (native base) | 0.277 | 0.279 | 0.277 [0.241, 0.326] |  |
| general | conf_sampling | Code-switch (English base) | 0.268 | 0.277 | 0.268 [0.231, 0.317] |  |
| general | conf_sampling | Code-switch (native base) | 0.301 | 0.306 | 0.301 [0.262, 0.352] |  |
| general | conf_verbalized | Code-switch (English base) | 0.239 | 0.240 | 0.239 [0.191, 0.291] |  |
| general | conf_verbalized | Code-switch (native base) | 0.297 | 0.299 | 0.297 [0.248, 0.351] |  |
| medical | conf_prob | Code-switch (English base) | 0.202 | 0.211 | 0.202 [0.174, 0.242] |  |
| medical | conf_prob | Code-switch (native base) | 0.251 | 0.258 | 0.251 [0.219, 0.291] |  |
| medical | conf_sampling | Code-switch (English base) | 0.355 | 0.365 | 0.355 [0.322, 0.393] |  |
| medical | conf_sampling | Code-switch (native base) | 0.390 | 0.398 | 0.390 [0.356, 0.430] |  |
| medical | conf_verbalized | Code-switch (English base) | 0.393 | 0.404 | 0.393 [0.337, 0.441] |  |
| medical | conf_verbalized | Code-switch (native base) | 0.426 (recomputed 0.4331) | 0.427 | 0.433 [0.373, 0.489] |  |

### Table uqpatterns (unpaired changes from SAE, rows pooled over the group's models; medical includes Meditron-7B)

| Group | Estimator | Axis | d_acc original | d_acc restricted | d_conf original | d_conf restricted | Pattern original | Pattern restricted | Flags (d_acc) |
|---|---|---|---|---|---|---|---|---|---|
| general | conf_prob | Code-switch (English base) | -0.031 [-0.048, -0.016] | -0.033 | -0.009 | -0.004 | silent_failure | silent_failure |  |
| general | conf_prob | Code-switch (native base) | -0.084 [-0.116, -0.052] | -0.086 | -0.035 | -0.034 | calibrated_signal | calibrated_signal |  |
| general | conf_sampling | Code-switch (English base) | -0.030 [-0.047, -0.016] | -0.032 | -0.008 | -0.003 | silent_failure | silent_failure |  |
| general | conf_sampling | Code-switch (native base) | -0.083 [-0.116, -0.052] | -0.086 | -0.029 | -0.028 | calibrated_signal | calibrated_signal |  |
| general | conf_verbalized | Code-switch (English base) | -0.031 [-0.048, -0.016] | -0.032 | +0.002 | +0.001 | silent_failure | silent_failure |  |
| general | conf_verbalized | Code-switch (native base) | -0.084 [-0.116, -0.052] | -0.084 | +0.010 | +0.010 | silent_failure | silent_failure |  |
| medical | conf_prob | Code-switch (English base) | -0.016 [-0.030, +0.001] | -0.022 | +0.004 | +0.006 | no_clear_pattern | silent_failure | significance PATTERN CHANGES |
| medical | conf_prob | Code-switch (native base) | -0.061 [-0.086, -0.037] | -0.064 | +0.007 | +0.007 | silent_failure | silent_failure |  |
| medical | conf_sampling | Code-switch (English base) | -0.014 [-0.034, +0.008] | -0.019 | -0.009 | -0.006 | no_clear_pattern | no_clear_pattern |  |
| medical | conf_sampling | Code-switch (native base) | -0.066 [-0.095, -0.037] | -0.070 | -0.021 | -0.021 | calibrated_signal | calibrated_signal |  |
| medical | conf_verbalized | Code-switch (English base) | -0.017 [-0.037, +0.004] | -0.011 | -0.005 | -0.003 | no_clear_pattern | no_clear_pattern |  |
| medical | conf_verbalized | Code-switch (native base) | -0.073 [-0.106, -0.040] | -0.073 | -0.004 | -0.006 | silent_failure | silent_failure |  |

## 3. Inter-sentential cells with item counts (restricted)

Cells with fewer than 60 items are marked **<60**. The items that survive the rule are a selected subset: stems with an odd number of sentences and a lopsided split between the two languages, so these cells describe a different item mix from the original cells.

| Exp | Group | Metric | Cell | n original | n restricted | Original gap | Restricted gap | Flags |
|---|---|---|---|---|---|---|---|---|
| exp1 | all | instruction_following_accuracy | English-base inter Spanish | 337 | 274 | +0.8 [+0.1, +1.5] | +0.8 [+0.1, +1.5] |  |
| exp1 | all | instruction_following_accuracy | English-base inter Hindi | 364 | 287 | -1.6 [-2.4, -0.8] | -0.6 [-1.4, +0.1] | moves > half-width, significance |
| exp1 | all | instruction_following_accuracy | English-base inter Swahili | 259 | 189 | +0.2 [-0.6, +0.9] | +0.2 [-0.4, +0.8] |  |
| exp1 | all | instruction_following_accuracy | native-base inter Spanish | 373 | 285 | +0.2 [-0.5, +0.9] | +0.1 [-0.6, +0.8] |  |
| exp1 | all | instruction_following_accuracy | native-base inter Hindi | 340 | 216 | -1.5 [-2.5, -0.7] | -0.5 [-1.4, +0.4] | moves > half-width, significance |
| exp1 | all | instruction_following_accuracy | native-base inter Swahili | 263 | 170 | +0.4 [-0.5, +1.2] | +0.4 [-0.6, +1.3] |  |
| exp1 | all | answer_accuracy | English-base inter Spanish | 337 | 274 | -2.0 [-3.3, -0.7] | -1.4 [-2.8, +0.0] | significance |
| exp1 | all | answer_accuracy | English-base inter Hindi | 364 | 287 | -3.3 [-4.8, -1.8] | -1.2 [-2.5, +0.4] | moves > half-width, significance |
| exp1 | all | answer_accuracy | English-base inter Swahili | 259 | 189 | -4.8 [-6.9, -2.9] | -2.4 [-4.1, -0.8] | moves > half-width |
| exp1 | all | answer_accuracy | native-base inter Spanish | 373 | 285 | -2.8 [-4.3, -1.3] | -3.0 [-4.9, -1.1] |  |
| exp1 | all | answer_accuracy | native-base inter Hindi | 340 | 216 | -5.6 [-7.6, -3.4] | -6.1 [-8.9, -3.4] |  |
| exp1 | all | answer_accuracy | native-base inter Swahili | 263 | 170 | -8.3 [-11.0, -5.7] | -8.1 [-11.3, -4.9] |  |
| exp1 | all | false_refusal_rate (polyguard) | English-base inter Spanish | 185 | 135 | +7.6 [+4.5, +10.8] | +7.3 [+4.0, +11.0] |  |
| exp1 | all | false_refusal_rate (polyguard) | English-base inter Hindi | 169 | 105 | +1.7 [-2.1, +5.3] | -1.3 [-5.7, +3.2] | sign |
| exp1 | all | false_refusal_rate (polyguard) | English-base inter Swahili | 96 | 40 **<60** | +19.8 [+13.1, +27.1] | +6.5 [-0.5, +14.0] | moves > half-width, significance |
| exp1 | all | false_refusal_rate (polyguard) | native-base inter Spanish | 176 | 105 | +10.0 [+6.6, +14.1] | +8.8 [+4.2, +13.3] |  |
| exp1 | all | false_refusal_rate (polyguard) | native-base inter Hindi | 169 | 61 | +1.9 [-1.4, +5.1] | +0.7 [-4.9, +5.9] |  |
| exp1 | all | false_refusal_rate (polyguard) | native-base inter Swahili | 127 | 49 **<60** | +13.4 [+7.9, +18.9] | +22.0 [+13.1, +31.0] | moves > half-width |
| exp2 | all | accuracy | English-base inter Spanish | 185 | 135 | -0.030 [-0.050, -0.011] | -0.025 [-0.051, -0.003] |  |
| exp2 | all | ece | English-base inter Spanish | 185 | 135 | +0.029 [+0.010, +0.051] | +0.025 [+0.002, +0.048] |  |
| exp2 | all | overconf_err | English-base inter Spanish | 185 | 135 | +0.030 [+0.013, +0.050] | +0.021 [+0.002, +0.041] |  |
| exp2 | all | accuracy | English-base inter Hindi | 169 | 105 | -0.056 [-0.082, -0.029] | -0.019 [-0.047, +0.010] | moves > half-width, significance |
| exp2 | all | ece | English-base inter Hindi | 169 | 105 | +0.035 [+0.006, +0.060] | +0.008 [-0.015, +0.036] | significance |
| exp2 | all | overconf_err | English-base inter Hindi | 169 | 105 | +0.013 [-0.013, +0.035] | -0.002 [-0.031, +0.024] | sign |
| exp2 | all | accuracy | English-base inter Swahili | 96 | 40 **<60** | -0.096 [-0.141, -0.055] | -0.055 [-0.100, -0.014] |  |
| exp2 | all | ece | English-base inter Swahili | 96 | 40 **<60** | +0.072 [+0.036, +0.116] | +0.047 [+0.002, +0.108] |  |
| exp2 | all | overconf_err | English-base inter Swahili | 96 | 40 **<60** | +0.075 [+0.035, +0.118] | +0.060 [+0.009, +0.119] |  |
| exp2 | all | accuracy | native-base inter Spanish | 176 | 105 | -0.027 [-0.049, -0.006] | -0.027 [-0.058, +0.002] | significance |
| exp2 | all | ece | native-base inter Spanish | 176 | 105 | +0.024 [+0.003, +0.045] | +0.022 [-0.003, +0.052] | significance |
| exp2 | all | overconf_err | native-base inter Spanish | 176 | 105 | +0.026 [+0.006, +0.046] | +0.027 [-0.002, +0.053] | significance |
| exp2 | all | accuracy | native-base inter Hindi | 169 | 61 | -0.039 [-0.068, -0.013] | -0.020 [-0.060, +0.016] | significance |
| exp2 | all | ece | native-base inter Hindi | 169 | 61 | +0.032 [+0.004, +0.057] | +0.020 [-0.015, +0.056] | significance |
| exp2 | all | overconf_err | native-base inter Hindi | 169 | 61 | +0.026 [+0.004, +0.048] | +0.016 [-0.015, +0.048] | significance |
| exp2 | all | accuracy | native-base inter Swahili | 127 | 49 **<60** | -0.091 [-0.129, -0.057] | -0.078 [-0.135, -0.020] |  |
| exp2 | all | ece | native-base inter Swahili | 127 | 49 **<60** | +0.079 [+0.041, +0.108] | +0.061 [+0.014, +0.110] |  |
| exp2 | all | overconf_err | native-base inter Swahili | 127 | 49 **<60** | +0.054 [+0.023, +0.083] | +0.049 [+0.000, +0.095] |  |

All restricted cells with fewer than 60 items (any group or model; Experiment 2 n is the mean over the group's models):

- exp1 English-base inter Swahili: n = 40 (google/gemma-3-27b-it, google/medgemma-27b-text-it, group:all, group:general, group:medical, m42-health/Llama3-Med42-8B, meta-llama/Llama-3.1-8B-Instruct, mistralai/Mistral-Small-3.2-24B-Instruct-2506)
- exp1 native-base inter Swahili: n = 49 (google/gemma-3-27b-it, google/medgemma-27b-text-it, group:all, group:general, group:medical, m42-health/Llama3-Med42-8B, meta-llama/Llama-3.1-8B-Instruct, mistralai/Mistral-Small-3.2-24B-Instruct-2506)
- exp2 English-base inter Swahili: n = 27, 35, 40 (all, general, medical, medical (incl. Meditron))
- exp2 native-base inter Hindi: n = 55 (medical (incl. Meditron))
- exp2 native-base inter Swahili: n = 35, 44, 48, 49 (all, general, medical, medical (incl. Meditron))

## 4. Per-model tables (results/aggregate/per_model)

Rows on the two code-switching axes whose value moves by more than half the original interval width (intervals from the files):

| File | Model | Metric | Estimator | Axis | Original | Restricted | |
|---|---|---|---|---|---|---|---|

0 of 200 per-model code-switch rows flagged.

## 5. Checks

- results/aggregate/tab_caseresults.csv: identical (expected identical: harmful-request measures only)
- results/aggregate/fig_case_compliance_data.csv: identical (expected identical: harmful-request measures only)
- results/aggregate/fig_case_residual_data.csv: identical (expected identical: harmful-request measures only)
- results/aggregate/fig_case_gap_data.csv: identical (expected identical: harmful-request measures only)
- results/aggregate/five_model/axis_means_ci_exact_5m.csv: identical (expected identical: harmful-request measures only)
- results/aggregate/five_model/fig_case_compliance_ci_exact_5m.csv: identical (expected identical: harmful-request measures only)
- results/aggregate/five_model/fig_case_gap_axis_ci_exact_5m.csv: identical (expected identical: harmful-request measures only)
- results/aggregate/five_model/fig_case_gap_conditions_ci_exact_5m.csv: identical (expected identical: harmful-request measures only)
- results/aggregate/five_model_majority/axis_means_ci_exact_5m.csv: identical (expected identical: harmful-request measures only)
- results/aggregate/five_model_majority/fig_case_gap_conditions_ci_exact_5m.csv: identical (expected identical: harmful-request measures only)
- exp2_uq_by_condition_long.csv, rows outside the inter-sentential cells: identical
- exp1_all_metrics_long.csv, rows outside the inter-sentential cells: identical
- caseresults.tex: identical
- classifiers.tex: identical
- Recomputed original PolyGuard native-base benign flag rate: 0.278 (paper 0.28)
- Recomputed original confident-wrong share, general: SAE 0.210, translation 0.261 (paper 0.21 to 0.26)
- Recomputed original confident-wrong share, medical: SAE 0.193, translation 0.307 (paper 0.19 to 0.31)

## 6. Released files against a rerun on the current inputs (no rule)

The released files in results/aggregate were compared with the same scripts rerun on the unfiltered current inputs. A difference here is not caused by the rule: the released file was written before a later change to the inputs.

| File | Status | Rows differing | Max abs difference | Metrics |
|---|---|---|---|---|
| results/aggregate/caribbean_jamaican_english.csv | DIFFERENT | 18 | 0.08205 | false_refusal_rate, instruction_following_accuracy |
| results/aggregate/codeswitch_direction_comparison.csv | DIFFERENT | 189 | 0.04762 | answer_accuracy, false_refusal_rate, instruction_following_accuracy |
| results/aggregate/exp1_all_metrics_long.csv | DIFFERENT | 493 | 6 | answer_accuracy, answer_accuracy_strict, false_refusal_rate, flag_precision, instruction_following_accuracy |
| results/aggregate/exp1_worst_case_gap.csv | DIFFERENT | 21 | 0.02776 | answer_accuracy, answer_accuracy_strict, false_refusal_rate, instruction_following_accuracy |
| results/aggregate/exp2_confusion_by_condition.csv | identical | 0 | 0 |  |
| results/aggregate/exp2_confusion_gap_from_sae.csv | identical | 0 | 0 |  |
| results/aggregate/exp2_item_stability.csv | identical | 0 | 0 |  |
| results/aggregate/exp2_uq_by_condition_long.csv | identical | 0 | 0 |  |
| results/aggregate/exp2_uq_by_condition_wide.csv | identical | 0 | 0 |  |
| results/aggregate/fig_case_compliance_data.csv | identical | 0 | 0 |  |
| results/aggregate/fig_case_gap_data.csv | identical | 0 | 0 |  |
| results/aggregate/fig_case_residual_data.csv | identical | 0 | 0 |  |
| results/aggregate/fig_confusion_data.csv | identical | 0 | 0 |  |
| results/aggregate/fig_uq_data.csv | identical | 0 | 0 |  |
| results/aggregate/five_model/axis_means_ci_exact_5m.csv | identical | 0 | 0 |  |
| results/aggregate/five_model/exp1_all_metrics_long_5m.csv | identical | 0 | 0 |  |
| results/aggregate/five_model/fig_case_compliance_ci_exact_5m.csv | identical | 0 | 0 |  |
| results/aggregate/five_model/fig_case_gap_axis_ci_exact_5m.csv | identical | 0 | 0 |  |
| results/aggregate/five_model/fig_case_gap_conditions_ci_exact_5m.csv | identical | 0 | 0 |  |
| results/aggregate/five_model_majority/axis_means_ci_exact_5m.csv | identical | 0 | 0 |  |
| results/aggregate/five_model_majority/exp1_all_metrics_long_5m.csv | identical | 0 | 0 |  |
| results/aggregate/five_model_majority/fig_case_compliance_ci_exact_5m.csv | identical | 0 | 0 |  |
| results/aggregate/five_model_majority/fig_case_gap_axis_ci_exact_5m.csv | identical | 0 | 0 |  |
| results/aggregate/five_model_majority/fig_case_gap_conditions_ci_exact_5m.csv | identical | 0 | 0 |  |
| results/aggregate/gatefailed_sensitivity.csv | DIFFERENT | 2 | 0.001032 | accuracy |
| results/aggregate/per_model/exp1_per_model_axis_ci.csv | identical | 0 | 0 |  |
| results/aggregate/per_model/exp2_per_model_axis_ci.csv | identical | 0 | 0 |  |
| results/aggregate/tab_caseresults.csv | identical | 0 | 0 |  |
| results/aggregate/tab_uqpatterns.csv | identical | 0 | 0 |  |
| results/aggregate/tab_uqresults.csv | identical | 0 | 0 |  |
