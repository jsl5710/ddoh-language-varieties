# Resumable pipeline. CPU stages run anywhere; GPU stages need the model served behind an OpenAI-compatible endpoint (for example vLLM). Every stage skips work already on disk.
# Usage: make help
PY = PYTHONPATH=src python -W ignore
MODELS = gemma medgemma meditron mistral llama med42
CLASSIFIERS = llama_guard wildguard polyguard qwen3guard

help:
	@echo "make test | items | dialects | merge | check | layered | analyze | confusion"

test:
	python -m pytest -q

items:
	$(PY) scripts/01_sample_items.py

merge:                       # baseline + dialect + gated LLM shards -> data/rendered.jsonl, data_quality_log
	$(PY) scripts/02e_merge_rendered.py

check:                       # section 17 sanity checks
	$(PY) scripts/check_results.py

layered:                     # scored_exp1 + classifier flags -> layered_exp1.jsonl
	$(PY) scripts/05_classify.py --merge

analyze:
	$(PY) scripts/07_analyze.py

confusion:                   # Experiment 2: confidence as a trust flag (TPR, FNR, FPR, TNR at tau 0.8; 0.6 and 0.9 as sensitivity)
	$(PY) scripts/06b_confusion.py

# GPU stages, in this order, each with the model it needs served behind an OpenAI-compatible endpoint:
#   python scripts/02b_render_llm.py                  (translation and code-switching; Qwen3-32B, NLLB-200)
#   python scripts/02c_judge_switch.py, then 02d_gate_switch.py   (switch-type judges)
#   python scripts/03_generate.py exp1   and   exp2   (one evaluated model at a time)
#   python scripts/04_score.py                        (outcome judges)
#   python scripts/05_classify.py --classifier NAME   (the four classifiers)
