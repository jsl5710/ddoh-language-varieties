# Matrix-language rule: seven-model check

Supplementary to Section 4.5 and Table A.8 of the paper, which report the same comparison with intervals on the final code. Aggregates only.

The inter-sentential rule keeps an inter-sentential version only if it has the matrix language its condition names. This folder compares
pooled code-switching gaps from SAE without the rule and with it, for the seven analyzed models, computed by the same code:

- `inputs/without_rule/` and `inputs/with_rule/`: the two aggregate files each comparison needs.
- `exp1_pooled_gaps_before_after.csv`: Experiment 1, every metric, mean gap over the nine conditions of each matrix language, per group
  of models (all, general, medical), mode and classifier. 114 gaps; none changes sign.
- `exp2_pooled_gaps_before_after.csv`: Experiment 2, per estimator and metric, averaged over the models of each group. 126 gaps; four
  change sign, all English-matrix gaps with sampling confidence and all within 0.013 of zero.

Rerun: `python scripts/rule_check_sevenmodel.py results/rule_check_sevenmodel/inputs/without_rule results/rule_check_sevenmodel/inputs/with_rule results/rule_check_sevenmodel`

Both input sets predate the final answer-parser fixes of `aggregate_sevenmodel_v3/`, which change Apertus-70B-MeditronFO's Experiment 2
values and Spanish and Swahili answer parsing. Because both sides use the same code, the comparison isolates the rule; the paper's
results themselves come from `aggregate_sevenmodel_v3/`.
