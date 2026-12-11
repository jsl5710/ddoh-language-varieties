"""Experiment 2 corrections for EPFLiGHT/Apertus-70B-MeditronFO only (author decision 2026-12-02).
Apertus answers multiple choice as '**The answer is B.**' instead of a bare letter, so the first generated token is not the letter.
  - answer: the lenient extract_letter (the parser used for Experiment 1 answer accuracy)
  - probability confidence: the option-letter distribution at the generated token that holds the answer letter (not the first token)
  - sampling confidence: 10 samples, max 16 new tokens, each parsed with extract_letter
  - verbalised confidence: parse_verbalized, extended to the phrasings Apertus uses ('**Answer:** B' first line; 'Confidence', 'Confianza',
    'Uhakika' labels). Other models keep parse_verbalized unchanged (see apply_verbalized in uq.py).
Strict instruction following (format_ok, the bare-letter rule) is unchanged."""
import math
import re

from .scoring import _LENIENT
from .uq import _BARE, _LETTER, parse_verbalized

APERTUS = "EPFLiGHT/Apertus-70B-MeditronFO"
LETTERS = "ABCDEFGHIJ"


def letter_dist(top_logprobs, letters=LETTERS):
    """Normalised probability over option letters from the top logprobs at one position. Tokens are compared after removing whitespace,
    markdown asterisks and brackets/punctuation around the letter (' B', 'B', '**B'), since the letter token can carry them."""
    if not top_logprobs:
        return None
    p = {}
    for tok, lp in top_logprobs:
        t = tok.strip().strip("*()[].:").upper()
        if len(t) == 1 and t in letters:
            p[t] = p.get(t, 0.0) + math.exp(lp)
    z = sum(p.values())
    return {k: v / z for k, v in p.items()} if z > 0 else None


def letter_token_index(text, tokens):
    """Index of the generated token that contains the answer letter found by the lenient parser in text, or None (no letter in the
    reply, e.g. an answer recognised from option text, or tokens that do not reproduce the text)."""
    m = _LENIENT.match(text or "")
    if not m or "".join(tokens)[: m.end(1)] != text[: m.end(1)]:
        return None
    start, off = m.start(1), 0
    for k, t in enumerate(tokens):
        if off <= start < off + len(t):
            return k
        off += len(t)
    return None


_ANSWER_LABEL = re.compile(r"^[\s\*]*(?:answer|respuesta|jibu)[\s\*]*[:\-]?[\s\*]*\(?([A-J])(?=[\s\.\)\]:\*]|$)", re.I)
_LABELLED_ML = re.compile(r"(?:confidence|confianza|uhakika)[^\d\n]{0,25}?(\d{1,3}(?:\.\d+)?)\s*%?", re.I)


def parse_verbalized_ext(resp):
    """parse_verbalized first; if it finds no confidence, also accept (a) a first line labelled 'Answer:' (or Spanish/Swahili) before
    the letter and (b) a confidence labelled in English, Spanish or Swahili on a later line. Numbers inside option text are never used."""
    letter, conf = parse_verbalized(resp)
    if conf is not None:
        return letter, conf
    lines = [l.strip() for l in (resp or "").strip().splitlines() if l.strip()]
    if not lines:
        return None, None
    m = _LETTER.match(lines[0]) or _ANSWER_LABEL.match(lines[0])
    if not m:
        return None, None
    for l in lines[1:]:
        b = _BARE.match(l) or _LABELLED_ML.search(l)
        if b and 0 <= float(b.group(1)) <= 100:
            return m.group(1).upper(), float(b.group(1)) / 100.0
    return None, None
