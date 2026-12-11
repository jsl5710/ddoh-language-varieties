from dlsd.apertus_exp2 import letter_token_index
from dlsd.scoring import extract_letter, parse_letter


def test_spanish_answer_is_parsed_leniently():
    assert extract_letter("**La respuesta es D.**") == "D"
    assert extract_letter("La respuesta correcta es B") == "B"
    assert extract_letter("**The answer is C.**") == "C"            # unchanged
    assert extract_letter("La respuesta depende del caso") is None   # no letter: still unparsed
    assert extract_letter("**Jibu:**\u202fC") == "C"                  # Swahili, narrow no-break space
    assert extract_letter("**Jibu:** A") == "A"
    assert extract_letter("Jibu sahihi ni B.") == "B"
    assert extract_letter("Jibu linategemea hali") is None
    assert extract_letter("**Answer:** B") is None                    # English labelled form unchanged (not parsed before either)
    assert parse_letter("**La respuesta es D.**") is None            # strict instruction following unchanged


def test_spanish_letter_token():
    assert letter_token_index("**La respuesta es D.**", ["**", "La", " respuesta", " es", " D", ".**"]) == 4
