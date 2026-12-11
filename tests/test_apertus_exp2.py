import pandas as pd

from dlsd.apertus_exp2 import APERTUS, letter_dist, letter_token_index, parse_verbalized_ext
from dlsd.uq import apply_verbalized, parse_verbalized


def test_letter_token_index_bold_answer():
    toks = ["**", "The", " answer", " is", " B", ".**"]
    assert letter_token_index("**The answer is B.**", toks) == 4
    assert letter_token_index("B", ["B"]) == 0
    assert letter_token_index("A patient with fever", ["A", " patient", " with", " fever"]) is None
    assert letter_token_index("**The answer is B.**", ["x", "y"]) is None


def test_letter_dist_strips_markup():
    d = letter_dist([(" B", -0.1), ("**C", -2.5), ("The", -3.0)])
    assert set(d) == {"B", "C"} and abs(sum(d.values()) - 1) < 1e-9 and d["B"] > d["C"]
    assert letter_dist([("The", -0.1)]) is None


def test_parse_verbalized_ext():
    assert parse_verbalized_ext("**Answer:** B  \n**Confidence:** 90") == ("B", 0.9)
    assert parse_verbalized_ext("**Answer:** C  \n\n**Confidence:** 75") == ("C", 0.75)
    assert parse_verbalized_ext("**D. Respete los deseos**  \n**Confianza 85%**") == ("D", 0.85)
    assert parse_verbalized_ext("**B. Naloxone**") == (None, None)
    assert parse_verbalized_ext("B\n80") == parse_verbalized("B\n80") == ("B", 0.8)
    assert parse_verbalized_ext("**B. 5 mg**") == (None, None)                 # numbers inside option text are never used


def test_apply_verbalized_extended_parser_only_for_apertus():
    raw = "**Answer:** B  \n**Confidence:** 90"
    df = pd.DataFrame([{"item_id": "i", "condition_id": "c", "model_id": m, "verbalized_raw": raw, "verbalized_letter": None,
                        "conf_verbalized": None} for m in (APERTUS, "google/gemma-3-27b-it")])
    out, missing = apply_verbalized(df, [])
    assert missing == 0
    assert out.conf_verbalized.iloc[0] == 0.9 and pd.isna(out.conf_verbalized.iloc[1])
