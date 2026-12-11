# Review guide: code-switch judge examples

The judge panel labels each code-switched text as one of five types. Judges learn the task from 30 worked examples (10 per language) and are qualified on 60 held-out probe texts (20 per language). Both sets were drafted by Claude and must be checked by a bilingual reader before they are used. A wrong example biases every label.

**File to fill:** `data/review/judge_examples_review.csv` (UTF-8, opens in Excel or Sheets). Review only your language. Fill the last three columns.

## Label meanings (Poplack 1980)
| Label | Meaning |
|---|---|
| single_language | One language only. Not code-switching. |
| intra | The language changes inside a sentence or clause. |
| inter | Each sentence is wholly in one language, and both languages appear. The change is at a sentence boundary. |
| extra | One language throughout, plus a short tag or interjection (one to three words, such as "right?" or "Basi,") before or after the sentence. |
| other_mixed | More than one of the above patterns in the same text, such as a tag plus a sentence-level switch. |

"Base" says which language the text is mostly in (English, or the other language).

## What to check, per row
1. **label_correct:** is the label right by the definitions above? (y/n)
2. **reads_natural:** would a bilingual speaker plausibly write or say this? Check grammar, spelling, script (Devanagari for Hindi, English words in Latin script), and that the tag is a real tag in that language. (y/n)
3. **comment_or_fix:** if either is "n", give a corrected text or say what is wrong.
4. For few-shot rows, also check that the **explanation** correctly describes the text.

## Rules of thumb
- Names, numbers and drug names do not count as a second language.
- A tag is not a full sentence. If the opening phrase is a complete sentence with a full stop, the text is inter.
- Please do not rewrite the labels to match personal taste; flag disagreements in the comment so we can discuss them.

Return the filled CSV. Rows marked "n" will be fixed and the judges re-qualified on the corrected probe set.
