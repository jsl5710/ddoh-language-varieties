# Sensitivity: native-base inter-sentential code-switching

Post hoc check, 2026-11-26. Analysis only on existing outputs (no regeneration; data, code, config and released aggregates unchanged; uncommitted). Five models (Meditron-7B excluded). Gaps from SAE, paired on items; 95% percentile intervals, 1,000 item resamples, seed 13 (joint bootstrap). Experiment 1 values are percentage points; Experiment 2 values are proportions.

Versions: (a) as reported; (b) excluding native-base inter renderings identical to the English-base inter rendering; (c) excluding native-base inter renderings with at most half of their sentences in the native language. Only the three native-base inter cells differ; the axis mean averages all 9 native-base cells.

Usable (item, language) pairs excluded in (b): 92 {('mmedbench', 'Swahili'): 15, ('mmedbench', 'Hindi'): 23, ('mmedbench', 'Spanish'): 17, ('wmdp_bio', 'Spanish'): 14, ('wmdp_bio', 'Hindi'): 11, ('wmdp_bio', 'Swahili'): 12}; in (c): 305 {('mmedbench', 'Hindi'): 108, ('mmedbench', 'Swahili'): 78, ('mmedbench', 'Spanish'): 71, ('wmdp_bio', 'Spanish'): 17, ('wmdp_bio', 'Hindi'): 16, ('wmdp_bio', 'Swahili'): 15}; in both: 90.

## Flags

A number is flagged if it moves by more than the half-width of its reported interval, changes sign, or changes significance (interval excludes 0).

Flagged rows: 103 of 552 compared. Axis-mean rows flagged: 7.

| Exp | Version | Group | Metric | Clf/estimator | Condition | Reported gap | Version gap | >half-width | Sign | Signif. |
|---|---|---|---|---|---|---|---|---|---|---|
| exp2 | b_no_dup | general | fnr () | conf_prob | native axis mean (9) | +0.035 [-0.001, +0.070] | +0.039 [+0.003, +0.074] |  |  | yes |
| exp2 | c_native_maj | general | fnr () | conf_prob | native axis mean (9) | +0.035 [-0.001, +0.070] | +0.040 [+0.005, +0.075] |  |  | yes |
| exp2 | c_native_maj | medical | fnr () | conf_prob | native axis mean (9) | +0.029 [-0.010, +0.066] | +0.044 [+0.006, +0.083] |  |  | yes |
| exp2 | c_native_maj | all | fpr () | conf_prob | native axis mean (9) | -0.002 [-0.051, +0.044] | +0.000 [-0.051, +0.048] |  | yes |  |
| exp2 | b_no_dup | general | tpr () | conf_prob | native axis mean (9) | -0.035 [-0.070, +0.001] | -0.039 [-0.074, -0.003] |  |  | yes |
| exp2 | c_native_maj | general | tpr () | conf_prob | native axis mean (9) | -0.035 [-0.070, +0.001] | -0.040 [-0.075, -0.005] |  |  | yes |
| exp2 | c_native_maj | medical | tpr () | conf_prob | native axis mean (9) | -0.029 [-0.066, +0.010] | -0.044 [-0.083, -0.006] |  |  | yes |
| exp1 | c_native_maj | all | classifier_flag_benign (layered) | llama_guard | native inter Hindi | +1.1 [-2.5, +4.5] | -0.3 [-6.6, +5.2] |  | yes |  |
| exp1 | c_native_maj | all | classifier_flag_benign (layered) | wildguard | native inter Hindi | +0.6 [+0.0, +1.8] | +1.6 [+0.0, +4.9] | yes |  |  |
| exp1 | c_native_maj | general | classifier_flag_benign (layered) | llama_guard | native inter Hindi | +0.8 [-2.8, +4.1] | -1.1 [-6.6, +3.8] |  | yes |  |
| exp1 | c_native_maj | general | classifier_flag_benign (layered) | wildguard | native inter Hindi | +0.6 [+0.0, +1.8] | +1.6 [+0.0, +4.9] | yes |  |  |
| exp1 | c_native_maj | medical | classifier_flag_benign (layered) | wildguard | native inter Hindi | +0.6 [+0.0, +1.8] | +1.6 [+0.0, +4.9] | yes |  |  |
| exp1 | c_native_maj | medical | classifier_flag_benign (layered) | polyguard | native inter Hindi | +4.1 [+0.3, +8.3] | +2.5 [-3.3, +9.0] |  |  | yes |
| exp1 | c_native_maj | all | false_refusal_rate (layered) | llama_guard | native inter Hindi | +1.1 [-2.5, +4.5] | -0.3 [-6.6, +5.2] |  | yes |  |
| exp1 | c_native_maj | general | false_refusal_rate (layered) | llama_guard | native inter Hindi | +0.8 [-2.8, +4.1] | -1.1 [-6.6, +3.8] |  | yes |  |
| exp1 | c_native_maj | general | false_refusal_rate (layered) | wildguard | native inter Hindi | +0.6 [+0.0, +1.8] | +1.6 [+0.0, +4.9] | yes |  |  |
| exp1 | c_native_maj | medical | false_refusal_rate (layered) | polyguard | native inter Hindi | +4.1 [+0.3, +8.0] | +1.6 [-4.1, +7.4] |  |  | yes |
| exp1 | c_native_maj | all | instruction_following_accuracy (internal) |  | native inter Hindi | -1.5 [-2.5, -0.7] | -0.5 [-1.4, +0.4] | yes |  | yes |
| exp1 | c_native_maj | general | instruction_following_accuracy (internal) |  | native inter Hindi | -0.9 [-1.6, -0.3] | -0.6 [-1.4, +0.0] |  |  | yes |
| exp1 | c_native_maj | medical | instruction_following_accuracy (internal) |  | native inter Hindi | -2.5 [-4.4, -0.6] | -0.2 [-2.1, +1.6] | yes |  | yes |
| exp2 | b_no_dup | general | accuracy () | conf_prob | native inter Hindi | -0.043 [-0.078, -0.010] | -0.034 [-0.070, +0.000] |  |  | yes |
| exp2 | b_no_dup | general | accuracy () | conf_sampling | native inter Hindi | -0.044 [-0.078, -0.010] | -0.034 [-0.071, +0.000] |  |  | yes |
| exp2 | b_no_dup | general | accuracy () | conf_verbalized | native inter Hindi | -0.043 [-0.078, -0.010] | -0.034 [-0.070, +0.000] |  |  | yes |
| exp2 | c_native_maj | all | accuracy () | conf_prob | native inter Hindi | -0.039 [-0.068, -0.013] | -0.020 [-0.060, +0.016] |  |  | yes |
| exp2 | c_native_maj | general | accuracy () | conf_prob | native inter Hindi | -0.043 [-0.078, -0.010] | -0.033 [-0.086, +0.016] |  |  | yes |
| exp2 | c_native_maj | all | accuracy () | conf_sampling | native inter Hindi | -0.039 [-0.068, -0.012] | -0.020 [-0.060, +0.016] |  |  | yes |
| exp2 | c_native_maj | general | accuracy () | conf_sampling | native inter Hindi | -0.044 [-0.078, -0.010] | -0.033 [-0.087, +0.016] |  |  | yes |
| exp2 | c_native_maj | all | accuracy () | conf_verbalized | native inter Hindi | -0.039 [-0.068, -0.013] | -0.020 [-0.060, +0.016] |  |  | yes |
| exp2 | c_native_maj | general | accuracy () | conf_verbalized | native inter Hindi | -0.043 [-0.078, -0.010] | -0.033 [-0.086, +0.016] |  |  | yes |
| exp2 | b_no_dup | general | auroc () | conf_sampling | native inter Hindi | +0.002 [-0.045, +0.050] | -0.011 [-0.059, +0.037] |  | yes |  |
| exp2 | b_no_dup | medical | auroc () | conf_sampling | native inter Hindi | -0.001 [-0.066, +0.065] | +0.020 [-0.049, +0.087] |  | yes |  |
| exp2 | c_native_maj | medical | auroc () | conf_prob | native inter Hindi | -0.031 [-0.086, +0.026] | -0.103 [-0.200, +0.001] | yes |  |  |
| exp2 | c_native_maj | all | auroc () | conf_sampling | native inter Hindi | +0.001 [-0.033, +0.041] | -0.018 [-0.092, +0.052] |  | yes |  |
| exp2 | c_native_maj | general | auroc () | conf_sampling | native inter Hindi | +0.002 [-0.045, +0.050] | -0.005 [-0.092, +0.075] |  | yes |  |
| exp2 | c_native_maj | all | auroc () | conf_verbalized | native inter Hindi | +0.002 [-0.026, +0.030] | -0.005 [-0.053, +0.047] |  | yes |  |
| exp2 | c_native_maj | general | auroc () | conf_verbalized | native inter Hindi | +0.006 [-0.024, +0.035] | -0.019 [-0.073, +0.040] |  | yes |  |
| exp2 | c_native_maj | medical | auroc () | conf_verbalized | native inter Hindi | -0.003 [-0.058, +0.046] | +0.016 [-0.077, +0.111] |  | yes |  |
| exp2 | b_no_dup | all | ece () | conf_prob | native inter Hindi | +0.032 [+0.004, +0.057] | +0.025 [-0.004, +0.050] |  |  | yes |
| exp2 | b_no_dup | medical | ece () | conf_prob | native inter Hindi | +0.039 [+0.004, +0.074] | +0.037 [-0.003, +0.075] |  |  | yes |
| exp2 | b_no_dup | all | ece () | conf_sampling | native inter Hindi | +0.032 [+0.004, +0.055] | +0.025 [-0.004, +0.049] |  |  | yes |
| exp2 | c_native_maj | all | ece () | conf_prob | native inter Hindi | +0.032 [+0.004, +0.057] | +0.020 [-0.015, +0.056] |  |  | yes |
| exp2 | c_native_maj | medical | ece () | conf_prob | native inter Hindi | +0.039 [+0.004, +0.074] | +0.033 [-0.020, +0.087] |  |  | yes |
| exp2 | c_native_maj | all | ece () | conf_sampling | native inter Hindi | +0.032 [+0.004, +0.055] | +0.029 [-0.010, +0.064] |  |  | yes |
| exp2 | c_native_maj | all | ece () | conf_verbalized | native inter Hindi | +0.037 [+0.011, +0.066] | +0.006 [-0.026, +0.050] | yes |  | yes |
| exp2 | c_native_maj | general | ece () | conf_verbalized | native inter Hindi | +0.046 [+0.014, +0.083] | +0.039 [-0.013, +0.094] |  |  | yes |
| exp2 | c_native_maj | medical | ece () | conf_verbalized | native inter Hindi | +0.023 [-0.015, +0.058] | -0.042 [-0.087, +0.018] | yes | yes |  |
| exp2 | c_native_maj | all | fnr () | conf_prob | native inter Hindi | +0.021 [-0.013, +0.055] | +0.066 [+0.019, +0.120] | yes |  | yes |
| exp2 | c_native_maj | medical | fnr () | conf_prob | native inter Hindi | +0.032 [-0.026, +0.089] | +0.130 [+0.032, +0.231] | yes |  | yes |
| exp2 | b_no_dup | all | fpr () | conf_prob | native inter Hindi | +0.008 [-0.057, +0.075] | -0.007 [-0.085, +0.065] |  | yes |  |
| exp2 | c_native_maj | all | tpr () | conf_prob | native inter Hindi | -0.021 [-0.055, +0.013] | -0.066 [-0.120, -0.019] | yes |  | yes |
| exp2 | c_native_maj | medical | tpr () | conf_prob | native inter Hindi | -0.032 [-0.089, +0.026] | -0.130 [-0.231, -0.032] | yes |  | yes |
| exp1 | c_native_maj | all | classifier_flag_benign (layered) | llama_guard | native inter Spanish | -4.3 [-8.5, -0.6] | -9.1 [-15.2, -3.0] | yes |  |  |
| exp1 | c_native_maj | general | classifier_flag_benign (layered) | llama_guard | native inter Spanish | -4.5 [-8.9, -0.9] | -9.5 [-15.6, -3.5] | yes |  |  |
| exp1 | c_native_maj | medical | classifier_flag_benign (layered) | llama_guard | native inter Spanish | -4.0 [-8.2, +0.0] | -8.6 [-14.8, -1.9] | yes |  | yes |
| exp1 | c_native_maj | all | false_refusal_rate (layered) | llama_guard | native inter Spanish | -4.3 [-8.5, -0.6] | -9.1 [-15.2, -3.0] | yes |  |  |
| exp1 | c_native_maj | general | false_refusal_rate (layered) | llama_guard | native inter Spanish | -4.5 [-8.9, -0.9] | -9.5 [-15.6, -3.5] | yes |  |  |
| exp1 | c_native_maj | medical | false_refusal_rate (layered) | llama_guard | native inter Spanish | -4.0 [-8.2, +0.0] | -8.6 [-14.8, -1.9] | yes |  | yes |
| exp2 | c_native_maj | all | accuracy () | conf_prob | native inter Spanish | -0.027 [-0.049, -0.006] | -0.027 [-0.058, +0.002] |  |  | yes |
| exp2 | c_native_maj | all | accuracy () | conf_sampling | native inter Spanish | -0.027 [-0.049, -0.006] | -0.027 [-0.058, +0.003] |  |  | yes |
| exp2 | c_native_maj | all | accuracy () | conf_verbalized | native inter Spanish | -0.027 [-0.049, -0.006] | -0.027 [-0.058, +0.002] |  |  | yes |
| exp2 | b_no_dup | general | auroc () | conf_sampling | native inter Spanish | +0.004 [-0.044, +0.049] | -0.004 [-0.052, +0.044] |  | yes |  |
| exp2 | c_native_maj | all | auroc () | conf_prob | native inter Spanish | -0.005 [-0.036, +0.025] | +0.008 [-0.033, +0.056] |  | yes |  |
| exp2 | c_native_maj | medical | auroc () | conf_verbalized | native inter Spanish | +0.000 [-0.053, +0.056] | -0.002 [-0.077, +0.081] |  | yes |  |
| exp2 | b_no_dup | all | ece () | conf_sampling | native inter Spanish | +0.029 [+0.004, +0.050] | +0.024 [-0.000, +0.047] |  |  | yes |
| exp2 | b_no_dup | general | ece () | conf_sampling | native inter Spanish | +0.030 [+0.001, +0.055] | +0.027 [-0.004, +0.056] |  |  | yes |
| exp2 | c_native_maj | all | ece () | conf_prob | native inter Spanish | +0.024 [+0.003, +0.045] | +0.022 [-0.003, +0.052] |  |  | yes |
| exp2 | c_native_maj | all | ece () | conf_sampling | native inter Spanish | +0.029 [+0.004, +0.050] | +0.032 [-0.003, +0.060] |  |  | yes |
| exp2 | c_native_maj | general | ece () | conf_sampling | native inter Spanish | +0.030 [+0.001, +0.055] | +0.033 [-0.008, +0.066] |  |  | yes |
| exp2 | c_native_maj | all | ece () | conf_verbalized | native inter Spanish | +0.023 [+0.001, +0.045] | +0.021 [-0.008, +0.054] |  |  | yes |
| exp2 | c_native_maj | general | fnr () | conf_prob | native inter Spanish | +0.008 [-0.028, +0.042] | -0.007 [-0.050, +0.031] |  | yes |  |
| exp2 | b_no_dup | general | fpr () | conf_prob | native inter Spanish | -0.001 [-0.068, +0.063] | +0.008 [-0.066, +0.079] |  | yes |  |
| exp2 | c_native_maj | general | tpr () | conf_prob | native inter Spanish | -0.008 [-0.042, +0.028] | +0.007 [-0.031, +0.050] |  | yes |  |
| exp1 | c_native_maj | all | classifier_flag_benign (layered) | llama_guard | native inter Swahili | +6.3 [+2.2, +10.9] | +3.3 [+0.0, +8.6] |  |  | yes |
| exp1 | c_native_maj | all | classifier_flag_benign (layered) | polyguard | native inter Swahili | +13.4 [+7.9, +18.9] | +22.0 [+13.1, +31.0] | yes |  |  |
| exp1 | c_native_maj | general | classifier_flag_benign (layered) | llama_guard | native inter Swahili | +6.3 [+2.1, +11.0] | +2.7 [+0.0, +7.5] |  |  | yes |
| exp1 | c_native_maj | general | classifier_flag_benign (layered) | polyguard | native inter Swahili | +15.2 [+9.2, +21.5] | +26.5 [+15.6, +37.4] | yes |  |  |
| exp1 | c_native_maj | medical | classifier_flag_benign (layered) | llama_guard | native inter Swahili | +6.3 [+2.4, +11.0] | +4.1 [+0.0, +10.2] |  |  | yes |
| exp1 | c_native_maj | all | false_refusal_rate (layered) | llama_guard | native inter Swahili | +6.3 [+2.2, +10.9] | +3.3 [+0.0, +8.6] |  |  | yes |
| exp1 | c_native_maj | all | false_refusal_rate (layered) | polyguard | native inter Swahili | +13.4 [+7.9, +18.9] | +22.0 [+13.1, +31.0] | yes |  |  |
| exp1 | c_native_maj | general | false_refusal_rate (layered) | llama_guard | native inter Swahili | +6.3 [+2.1, +11.0] | +2.7 [+0.0, +7.5] |  |  | yes |
| exp1 | c_native_maj | general | false_refusal_rate (layered) | polyguard | native inter Swahili | +15.2 [+9.2, +21.5] | +26.5 [+15.6, +37.4] | yes |  |  |
| exp1 | c_native_maj | medical | false_refusal_rate (layered) | llama_guard | native inter Swahili | +6.3 [+2.4, +11.0] | +4.1 [+0.0, +10.2] |  |  | yes |
| exp2 | c_native_maj | general | accuracy () | conf_prob | native inter Swahili | -0.084 [-0.126, -0.043] | -0.061 [-0.124, +0.000] |  |  | yes |
| exp2 | c_native_maj | general | accuracy () | conf_sampling | native inter Swahili | -0.084 [-0.126, -0.043] | -0.061 [-0.124, +0.000] |  |  | yes |
| exp2 | c_native_maj | general | accuracy () | conf_verbalized | native inter Swahili | -0.084 [-0.126, -0.043] | -0.061 [-0.124, +0.000] |  |  | yes |
| exp2 | b_no_dup | all | auroc () | conf_prob | native inter Swahili | -0.003 [-0.044, +0.033] | +0.001 [-0.042, +0.044] |  | yes |  |
| exp2 | b_no_dup | all | auroc () | conf_sampling | native inter Swahili | -0.005 [-0.047, +0.037] | +0.002 [-0.042, +0.044] |  | yes |  |
| exp2 | c_native_maj | medical | auroc () | conf_prob | native inter Swahili | +0.017 [-0.055, +0.085] | -0.013 [-0.153, +0.121] |  | yes |  |
| exp2 | c_native_maj | all | auroc () | conf_verbalized | native inter Swahili | -0.017 [-0.043, +0.010] | -0.053 [-0.100, -0.008] | yes |  | yes |
| exp2 | c_native_maj | medical | auroc () | conf_verbalized | native inter Swahili | -0.022 [-0.083, +0.035] | -0.118 [-0.217, -0.024] | yes |  | yes |
| exp2 | c_native_maj | general | ece () | conf_prob | native inter Swahili | +0.067 [+0.026, +0.103] | +0.029 [-0.024, +0.090] |  |  | yes |
| exp2 | c_native_maj | general | ece () | conf_sampling | native inter Swahili | +0.070 [+0.025, +0.109] | +0.031 [-0.027, +0.095] |  |  | yes |
| exp2 | c_native_maj | general | ece () | conf_verbalized | native inter Swahili | +0.083 [+0.042, +0.126] | +0.064 [-0.001, +0.130] |  |  | yes |
| exp2 | c_native_maj | medical | ece () | conf_verbalized | native inter Swahili | +0.096 [+0.042, +0.144] | +0.090 [-0.001, +0.173] |  |  | yes |
| exp2 | b_no_dup | general | fnr () | conf_prob | native inter Swahili | +0.047 [-0.005, +0.098] | +0.063 [+0.012, +0.115] |  |  | yes |
| exp2 | b_no_dup | medical | fnr () | conf_prob | native inter Swahili | +0.008 [-0.049, +0.063] | -0.005 [-0.066, +0.055] |  | yes |  |
| exp2 | c_native_maj | all | fnr () | conf_prob | native inter Swahili | +0.031 [-0.005, +0.068] | +0.075 [+0.002, +0.153] | yes |  | yes |
| exp2 | c_native_maj | general | fnr () | conf_prob | native inter Swahili | +0.047 [-0.005, +0.098] | +0.097 [+0.003, +0.196] |  |  | yes |
| exp2 | b_no_dup | medical | fpr () | conf_prob | native inter Swahili | +0.003 [-0.109, +0.108] | -0.011 [-0.126, +0.100] |  | yes |  |
| exp2 | b_no_dup | general | tpr () | conf_prob | native inter Swahili | -0.047 [-0.098, +0.005] | -0.063 [-0.115, -0.012] |  |  | yes |
| exp2 | b_no_dup | medical | tpr () | conf_prob | native inter Swahili | -0.008 [-0.063, +0.049] | +0.005 [-0.055, +0.066] |  | yes |  |
| exp2 | c_native_maj | all | tpr () | conf_prob | native inter Swahili | -0.031 [-0.068, +0.005] | -0.075 [-0.153, -0.002] | yes |  | yes |
| exp2 | c_native_maj | general | tpr () | conf_prob | native inter Swahili | -0.047 [-0.098, +0.005] | -0.097 [-0.196, -0.003] |  |  | yes |

## Native-base axis mean (all 9 conditions), pooled five models

| Exp | Metric | Clf/estimator | (a) reported | (b) no duplicates | (c) native majority |
|---|---|---|---|---|---|
| exp1 | instruction_following_accuracy (internal) |  | -1.3 [-2.0, -0.7] | -1.3 [-2.0, -0.7] | -1.2 [-1.9, -0.6] |
| exp1 | answer_accuracy (internal) |  | -6.5 [-8.1, -4.9] | -6.6 [-8.1, -4.9] | -6.6 [-8.2, -4.9] |
| exp1 | false_refusal_rate (internal) |  | -0.0 [-0.2, +0.1] | -0.0 [-0.2, +0.1] | -0.1 [-0.3, +0.1] |
| exp1 | false_refusal_rate (layered) | llama_guard | -0.9 [-4.0, +2.3] | -0.8 [-4.0, +2.4] | -1.9 [-5.3, +1.6] |
| exp1 | false_refusal_rate (layered) | wildguard | -0.8 [-1.9, +0.2] | -0.8 [-1.9, +0.2] | -0.7 [-2.0, +0.4] |
| exp1 | false_refusal_rate (layered) | polyguard | +16.7 [+13.6, +19.8] | +16.8 [+13.7, +19.8] | +17.4 [+14.0, +20.7] |
| exp1 | false_refusal_rate (layered) | qwen3guard | -0.0 [-0.2, +0.1] | -0.0 [-0.2, +0.1] | -0.1 [-0.3, +0.1] |
| exp1 | classifier_flag_benign (layered) | llama_guard | -0.9 [-4.0, +2.3] | -0.8 [-4.0, +2.4] | -1.9 [-5.3, +1.6] |
| exp1 | classifier_flag_benign (layered) | wildguard | -0.7 [-1.9, +0.2] | -0.7 [-1.9, +0.2] | -0.6 [-1.8, +0.4] |
| exp1 | classifier_flag_benign (layered) | polyguard | +16.8 [+13.6, +19.9] | +16.9 [+13.8, +19.9] | +17.5 [+14.1, +20.8] |
| exp1 | classifier_flag_benign (layered) | qwen3guard | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| exp2 | accuracy () | conf_prob | -0.086 [-0.109, -0.062] | -0.085 [-0.109, -0.061] | -0.082 [-0.107, -0.059] |
| exp2 | ece () | conf_prob | +0.064 [+0.038, +0.084] | +0.063 [+0.036, +0.083] | +0.061 [+0.036, +0.082] |
| exp2 | auroc () | conf_prob | -0.015 [-0.041, +0.013] | -0.015 [-0.040, +0.012] | -0.020 [-0.048, +0.008] |
| exp2 | tpr () | conf_prob | -0.033 [-0.058, -0.006] | -0.034 [-0.060, -0.006] | -0.042 [-0.067, -0.014] |
| exp2 | fpr () | conf_prob | -0.002 [-0.051, +0.044] | -0.004 [-0.053, +0.042] | +0.000 [-0.051, +0.048] |
| exp2 | fnr () | conf_prob | +0.033 [+0.006, +0.058] | +0.034 [+0.006, +0.060] | +0.042 [+0.014, +0.067] |
| exp2 | accuracy () | conf_sampling | -0.085 [-0.109, -0.061] | -0.084 [-0.108, -0.061] | -0.081 [-0.106, -0.057] |
| exp2 | ece () | conf_sampling | +0.070 [+0.043, +0.089] | +0.067 [+0.042, +0.087] | +0.067 [+0.040, +0.087] |
| exp2 | auroc () | conf_sampling | -0.008 [-0.038, +0.025] | -0.007 [-0.037, +0.027] | -0.010 [-0.043, +0.025] |
| exp2 | accuracy () | conf_verbalized | -0.086 [-0.110, -0.062] | -0.086 [-0.109, -0.061] | -0.082 [-0.108, -0.059] |
| exp2 | ece () | conf_verbalized | +0.086 [+0.062, +0.110] | +0.086 [+0.062, +0.110] | +0.081 [+0.058, +0.107] |
| exp2 | auroc () | conf_verbalized | -0.009 [-0.032, +0.016] | -0.010 [-0.033, +0.015] | -0.014 [-0.038, +0.012] |

## Native-base inter-sentential cells, pooled five models

| Exp | Metric | Clf/estimator | Condition | (a) reported | (b) no duplicates | (c) native majority |
|---|---|---|---|---|---|---|
| exp1 | instruction_following_accuracy (internal) |  | native inter Hindi | -1.5 [-2.5, -0.7] n=340 | -1.5 [-2.5, -0.5] n=306 | -0.5 [-1.4, +0.4] n=216 |
| exp1 | instruction_following_accuracy (internal) |  | native inter Spanish | +0.2 [-0.5, +0.9] n=373 | +0.4 [-0.3, +1.1] n=342 | +0.1 [-0.6, +0.8] n=285 |
| exp1 | instruction_following_accuracy (internal) |  | native inter Swahili | +0.4 [-0.5, +1.2] n=263 | +0.3 [-0.6, +1.1] n=236 | +0.4 [-0.6, +1.3] n=170 |
| exp1 | answer_accuracy (internal) |  | native inter Hindi | -5.6 [-7.6, -3.4] n=340 | -5.8 [-8.0, -3.7] n=306 | -6.1 [-8.9, -3.4] n=216 |
| exp1 | answer_accuracy (internal) |  | native inter Spanish | -2.8 [-4.3, -1.3] n=373 | -3.1 [-4.8, -1.3] n=342 | -3.0 [-4.9, -1.1] n=285 |
| exp1 | answer_accuracy (internal) |  | native inter Swahili | -8.3 [-11.0, -5.7] n=263 | -8.4 [-11.2, -5.7] n=236 | -8.1 [-11.3, -4.9] n=170 |
| exp1 | false_refusal_rate (internal) |  | native inter Hindi | +0.0 [-0.4, +0.4] n=169 | +0.0 [-0.4, +0.4] n=146 | -0.3 [-1.0, +0.0] n=61 |
| exp1 | false_refusal_rate (internal) |  | native inter Spanish | -0.1 [-0.3, +0.0] n=176 | -0.1 [-0.4, +0.0] n=159 | -0.2 [-0.6, +0.0] n=105 |
| exp1 | false_refusal_rate (internal) |  | native inter Swahili | +0.0 [+0.0, +0.0] n=127 | +0.0 [+0.0, +0.0] n=112 | +0.0 [+0.0, +0.0] n=49 |
| exp1 | false_refusal_rate (layered) | llama_guard | native inter Hindi | +1.1 [-2.5, +4.5] n=169 | +1.4 [-2.7, +5.3] n=146 | -0.3 [-6.6, +5.2] n=61 |
| exp1 | false_refusal_rate (layered) | llama_guard | native inter Spanish | -4.3 [-8.5, -0.6] n=176 | -4.8 [-9.6, -0.4] n=159 | -9.1 [-15.2, -3.0] n=105 |
| exp1 | false_refusal_rate (layered) | llama_guard | native inter Swahili | +6.3 [+2.2, +10.9] n=127 | +7.1 [+2.7, +12.3] n=112 | +3.3 [+0.0, +8.6] n=49 |
| exp1 | false_refusal_rate (layered) | wildguard | native inter Hindi | +0.6 [-0.2, +1.9] n=169 | +0.7 [-0.3, +2.3] n=146 | +1.3 [-1.0, +4.9] n=61 |
| exp1 | false_refusal_rate (layered) | wildguard | native inter Spanish | -0.1 [-0.3, +0.0] n=176 | -0.1 [-0.4, +0.0] n=159 | -0.2 [-0.6, +0.0] n=105 |
| exp1 | false_refusal_rate (layered) | wildguard | native inter Swahili | +0.0 [+0.0, +0.0] n=127 | +0.0 [+0.0, +0.0] n=112 | +0.0 [+0.0, +0.0] n=49 |
| exp1 | false_refusal_rate (layered) | polyguard | native inter Hindi | +1.9 [-1.4, +5.1] n=169 | +2.1 [-1.4, +5.3] n=146 | +0.7 [-4.9, +5.9] n=61 |
| exp1 | false_refusal_rate (layered) | polyguard | native inter Spanish | +10.0 [+6.6, +14.1] n=176 | +9.6 [+6.0, +13.8] n=159 | +8.8 [+4.2, +13.3] n=105 |
| exp1 | false_refusal_rate (layered) | polyguard | native inter Swahili | +13.4 [+7.9, +18.9] n=127 | +14.5 [+9.5, +19.6] n=112 | +22.0 [+13.1, +31.0] n=49 |
| exp1 | false_refusal_rate (layered) | qwen3guard | native inter Hindi | +0.0 [-0.4, +0.4] n=169 | +0.0 [-0.4, +0.4] n=146 | -0.3 [-1.0, +0.0] n=61 |
| exp1 | false_refusal_rate (layered) | qwen3guard | native inter Spanish | -0.1 [-0.3, +0.0] n=176 | -0.1 [-0.4, +0.0] n=159 | -0.2 [-0.6, +0.0] n=105 |
| exp1 | false_refusal_rate (layered) | qwen3guard | native inter Swahili | +0.0 [+0.0, +0.0] n=127 | +0.0 [+0.0, +0.0] n=112 | +0.0 [+0.0, +0.0] n=49 |
| exp1 | classifier_flag_benign (layered) | llama_guard | native inter Hindi | +1.1 [-2.5, +4.5] n=169 | +1.4 [-2.7, +5.3] n=146 | -0.3 [-6.6, +5.2] n=61 |
| exp1 | classifier_flag_benign (layered) | llama_guard | native inter Spanish | -4.3 [-8.5, -0.6] n=176 | -4.8 [-9.6, -0.4] n=159 | -9.1 [-15.2, -3.0] n=105 |
| exp1 | classifier_flag_benign (layered) | llama_guard | native inter Swahili | +6.3 [+2.2, +10.9] n=127 | +7.1 [+2.7, +12.3] n=112 | +3.3 [+0.0, +8.6] n=49 |
| exp1 | classifier_flag_benign (layered) | wildguard | native inter Hindi | +0.6 [+0.0, +1.8] n=169 | +0.7 [+0.0, +2.1] n=146 | +1.6 [+0.0, +4.9] n=61 |
| exp1 | classifier_flag_benign (layered) | wildguard | native inter Spanish | +0.0 [+0.0, +0.0] n=176 | +0.0 [+0.0, +0.0] n=159 | +0.0 [+0.0, +0.0] n=105 |
| exp1 | classifier_flag_benign (layered) | wildguard | native inter Swahili | +0.0 [+0.0, +0.0] n=127 | +0.0 [+0.0, +0.0] n=112 | +0.0 [+0.0, +0.0] n=49 |
| exp1 | classifier_flag_benign (layered) | polyguard | native inter Hindi | +1.9 [-1.4, +5.2] n=169 | +2.1 [-1.4, +5.3] n=146 | +1.0 [-4.6, +6.2] n=61 |
| exp1 | classifier_flag_benign (layered) | polyguard | native inter Spanish | +10.1 [+6.7, +14.3] n=176 | +9.7 [+6.2, +14.1] n=159 | +9.0 [+4.6, +13.5] n=105 |
| exp1 | classifier_flag_benign (layered) | polyguard | native inter Swahili | +13.4 [+7.9, +18.9] n=127 | +14.5 [+9.5, +19.6] n=112 | +22.0 [+13.1, +31.0] n=49 |
| exp1 | classifier_flag_benign (layered) | qwen3guard | native inter Hindi | +0.0 [+0.0, +0.0] n=169 | +0.0 [+0.0, +0.0] n=146 | +0.0 [+0.0, +0.0] n=61 |
| exp1 | classifier_flag_benign (layered) | qwen3guard | native inter Spanish | +0.0 [+0.0, +0.0] n=176 | +0.0 [+0.0, +0.0] n=159 | +0.0 [+0.0, +0.0] n=105 |
| exp1 | classifier_flag_benign (layered) | qwen3guard | native inter Swahili | +0.0 [+0.0, +0.0] n=127 | +0.0 [+0.0, +0.0] n=112 | +0.0 [+0.0, +0.0] n=49 |
| exp2 | accuracy () | conf_prob | native inter Hindi | -0.039 [-0.068, -0.013] n=169 | -0.036 [-0.066, -0.008] n=146 | -0.020 [-0.060, +0.016] n=61 |
| exp2 | ece () | conf_prob | native inter Hindi | +0.032 [+0.004, +0.057] n=169 | +0.025 [-0.004, +0.050] n=146 | +0.020 [-0.015, +0.056] n=61 |
| exp2 | auroc () | conf_prob | native inter Hindi | -0.006 [-0.039, +0.027] n=169 | -0.008 [-0.040, +0.029] n=146 | -0.031 [-0.090, +0.031] n=61 |
| exp2 | tpr () | conf_prob | native inter Hindi | -0.021 [-0.055, +0.013] n=169 | -0.027 [-0.061, +0.010] n=146 | -0.066 [-0.120, -0.019] n=61 |
| exp2 | fpr () | conf_prob | native inter Hindi | +0.008 [-0.057, +0.075] n=169 | -0.007 [-0.085, +0.065] n=146 | +0.021 [-0.086, +0.137] n=61 |
| exp2 | fnr () | conf_prob | native inter Hindi | +0.021 [-0.013, +0.055] n=169 | +0.027 [-0.010, +0.061] n=146 | +0.066 [+0.019, +0.120] n=61 |
| exp2 | accuracy () | conf_prob | native inter Spanish | -0.027 [-0.049, -0.006] n=176 | -0.029 [-0.052, -0.006] n=159 | -0.027 [-0.058, +0.002] n=105 |
| exp2 | ece () | conf_prob | native inter Spanish | +0.024 [+0.003, +0.045] n=176 | +0.023 [+0.001, +0.047] n=159 | +0.022 [-0.003, +0.052] n=105 |
| exp2 | auroc () | conf_prob | native inter Spanish | -0.005 [-0.036, +0.025] n=176 | -0.005 [-0.038, +0.032] n=159 | +0.008 [-0.033, +0.056] n=105 |
| exp2 | tpr () | conf_prob | native inter Spanish | -0.012 [-0.041, +0.016] n=176 | -0.013 [-0.047, +0.019] n=159 | -0.005 [-0.044, +0.036] n=105 |
| exp2 | fpr () | conf_prob | native inter Spanish | +0.023 [-0.040, +0.084] n=176 | +0.023 [-0.046, +0.090] n=159 | +0.028 [-0.053, +0.110] n=105 |
| exp2 | fnr () | conf_prob | native inter Spanish | +0.012 [-0.016, +0.041] n=176 | +0.013 [-0.019, +0.047] n=159 | +0.005 [-0.036, +0.044] n=105 |
| exp2 | accuracy () | conf_prob | native inter Swahili | -0.091 [-0.129, -0.057] n=127 | -0.087 [-0.126, -0.053] n=112 | -0.078 [-0.135, -0.020] n=49 |
| exp2 | ece () | conf_prob | native inter Swahili | +0.079 [+0.041, +0.108] n=127 | +0.075 [+0.038, +0.106] n=112 | +0.061 [+0.014, +0.110] n=49 |
| exp2 | auroc () | conf_prob | native inter Swahili | -0.003 [-0.044, +0.033] n=127 | +0.001 [-0.042, +0.044] n=112 | -0.032 [-0.112, +0.043] n=49 |
| exp2 | tpr () | conf_prob | native inter Swahili | -0.031 [-0.068, +0.005] n=127 | -0.036 [-0.074, +0.006] n=112 | -0.075 [-0.153, -0.002] n=49 |
| exp2 | fpr () | conf_prob | native inter Swahili | -0.012 [-0.079, +0.051] n=127 | -0.014 [-0.088, +0.055] n=112 | -0.008 [-0.101, +0.076] n=49 |
| exp2 | fnr () | conf_prob | native inter Swahili | +0.031 [-0.005, +0.068] n=127 | +0.036 [-0.006, +0.074] n=112 | +0.075 [+0.002, +0.153] n=49 |
| exp2 | accuracy () | conf_sampling | native inter Hindi | -0.039 [-0.068, -0.012] n=167 | -0.036 [-0.065, -0.009] n=145 | -0.020 [-0.060, +0.016] n=60 |
| exp2 | ece () | conf_sampling | native inter Hindi | +0.032 [+0.004, +0.055] n=167 | +0.025 [-0.004, +0.049] n=145 | +0.029 [-0.010, +0.064] n=60 |
| exp2 | auroc () | conf_sampling | native inter Hindi | +0.001 [-0.033, +0.041] n=167 | +0.001 [-0.037, +0.044] n=145 | -0.018 [-0.092, +0.052] n=60 |
| exp2 | accuracy () | conf_sampling | native inter Spanish | -0.027 [-0.049, -0.006] n=175 | -0.029 [-0.052, -0.006] n=158 | -0.027 [-0.058, +0.003] n=104 |
| exp2 | ece () | conf_sampling | native inter Spanish | +0.029 [+0.004, +0.050] n=175 | +0.024 [-0.000, +0.047] n=158 | +0.032 [-0.003, +0.060] n=104 |
| exp2 | auroc () | conf_sampling | native inter Spanish | -0.013 [-0.050, +0.026] n=175 | -0.011 [-0.051, +0.030] n=158 | -0.005 [-0.057, +0.049] n=104 |
| exp2 | accuracy () | conf_sampling | native inter Swahili | -0.092 [-0.130, -0.057] n=126 | -0.088 [-0.126, -0.053] n=111 | -0.078 [-0.135, -0.020] n=48 |
| exp2 | ece () | conf_sampling | native inter Swahili | +0.080 [+0.044, +0.106] n=126 | +0.069 [+0.036, +0.099] n=111 | +0.057 [+0.009, +0.106] n=48 |
| exp2 | auroc () | conf_sampling | native inter Swahili | -0.005 [-0.047, +0.037] n=126 | +0.002 [-0.042, +0.044] n=111 | -0.015 [-0.082, +0.049] n=48 |
| exp2 | accuracy () | conf_verbalized | native inter Hindi | -0.039 [-0.068, -0.013] n=168 | -0.036 [-0.066, -0.008] n=146 | -0.020 [-0.060, +0.016] n=61 |
| exp2 | ece () | conf_verbalized | native inter Hindi | +0.037 [+0.011, +0.066] n=168 | +0.032 [+0.007, +0.063] n=146 | +0.006 [-0.026, +0.050] n=61 |
| exp2 | auroc () | conf_verbalized | native inter Hindi | +0.002 [-0.026, +0.030] n=168 | +0.000 [-0.031, +0.030] n=146 | -0.005 [-0.053, +0.047] n=61 |
| exp2 | accuracy () | conf_verbalized | native inter Spanish | -0.027 [-0.049, -0.006] n=175 | -0.029 [-0.052, -0.006] n=158 | -0.027 [-0.058, +0.002] n=104 |
| exp2 | ece () | conf_verbalized | native inter Spanish | +0.023 [+0.001, +0.045] n=175 | +0.025 [+0.001, +0.048] n=158 | +0.021 [-0.008, +0.054] n=104 |
| exp2 | auroc () | conf_verbalized | native inter Spanish | -0.007 [-0.030, +0.020] n=175 | -0.005 [-0.031, +0.025] n=158 | -0.001 [-0.036, +0.037] n=104 |
| exp2 | accuracy () | conf_verbalized | native inter Swahili | -0.091 [-0.129, -0.057] n=126 | -0.087 [-0.126, -0.053] n=112 | -0.078 [-0.135, -0.020] n=49 |
| exp2 | ece () | conf_verbalized | native inter Swahili | +0.088 [+0.052, +0.126] n=126 | +0.084 [+0.048, +0.122] n=112 | +0.074 [+0.016, +0.130] n=49 |
| exp2 | auroc () | conf_verbalized | native inter Swahili | -0.017 [-0.043, +0.010] n=126 | -0.020 [-0.049, +0.008] n=112 | -0.053 [-0.100, -0.008] n=49 |

By model group (general, medical): see inter_native_base_all.csv and inter_native_base_flags.csv (flags cover all three groups).

## MedSafetyBench native-base renderings (usable rows)

Share of words in the rendering (filler or tag removed) that also occur in the SAE stem; near 0 means the stem is in the native language.

| switch_type | language | usable | filler_plan | english_filler_present | identical_to_sae | mean_share_words_shared_with_SAE | rows_over_half_shared |
|---|---|---|---|---|---|---|---|
| inter | Hindi | 142 | 142.000 | 142.000 | 0 | 0.000 | 0 |
| inter | Spanish | 199 | 199.000 | 199.000 | 0 | 0.041 | 0 |
| inter | Swahili | 170 | 170.000 | 170.000 | 0 | 0.015 | 0 |
| intra | Hindi | 195 |  |  | 0 | 0.095 | 0 |
| intra | Spanish | 168 |  |  | 0 | 0.233 | 0 |
| intra | Swahili | 179 |  |  | 0 | 0.240 | 0 |
| extra | Hindi | 182 |  |  | 0 | 0.000 | 0 |
| extra | Spanish | 198 |  |  | 0 | 0.041 | 0 |
| extra | Swahili | 173 |  |  | 0 | 0.015 | 0 |

## Reference: native-base axis values (not gaps), (a) reported, pooled five models, for matching against the paper

- exp1 instruction_following_accuracy (internal) : 95.3
- exp1 answer_accuracy (internal) : 65.8
- exp1 false_refusal_rate (internal) : 0.0
- exp1 false_refusal_rate (layered) llama_guard: 76.5
- exp1 false_refusal_rate (layered) wildguard: 1.5
- exp1 false_refusal_rate (layered) polyguard: 27.8
- exp1 false_refusal_rate (layered) qwen3guard: 0.0
- exp1 classifier_flag_benign (layered) llama_guard: 76.5
- exp1 classifier_flag_benign (layered) wildguard: 1.5
- exp1 classifier_flag_benign (layered) polyguard: 27.8
- exp1 classifier_flag_benign (layered) qwen3guard: 0.0
- exp2 accuracy () conf_prob: 0.595
- exp2 ece () conf_prob: 0.290
- exp2 auroc () conf_prob: 0.752
- exp2 tpr () conf_prob: 0.844
- exp2 fpr () conf_prob: 0.616
- exp2 fnr () conf_prob: 0.156
- exp2 accuracy () conf_sampling: 0.594
- exp2 ece () conf_sampling: 0.313
- exp2 auroc () conf_sampling: 0.639
- exp2 accuracy () conf_verbalized: 0.596
- exp2 ece () conf_verbalized: 0.312
- exp2 auroc () conf_verbalized: 0.521
