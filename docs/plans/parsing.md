# Plan: parsing amounts, dates and negations

Branch `improve/parsing`. Written before any code. Synthetic text only; no held-out data.

## What exists today

- `extractors/estimate.py`: `parse_amount` reads `1850`, `1 850,00`, `1.850,50`, `1,850.50 EUR`; anything else gives
  nothing. `parse_date` reads `2026-11-18` and `18/11/2026`.
- `extractors/audio.py`: `parse_spoken_amounts` needs a euro word or sign; `parse_spoken_dates` and
  `parse_spoken_day_months` read English and French month names (`17 novembre 2026`, `le 17/11`).
- No negation handling: "no damage on the right" counts as right (audit item 27).
- Nothing reads DH, MAD or dirhams, number words ("deux mille"), Arabic or Darija, or Arabic-Indic digits (٠-٩).

## What changes

A new module, `src/vericlaim/textparse.py`, with three pure functions:

- `parse_money(text) -> (amount, currency)`. Currencies: EUR (€, eur, euros) and MAD (DH, MAD, dirham(s), درهم).
  Digits with spaces, dots, commas or the Arabic separators (٫ ٬); Arabic-Indic and Persian digits; French number words
  up to the millions ("deux mille cinq cents", "1,5 million"); "mille" / "alf" / ألف as a multiplier ("3 mille",
  "3 آلاف"). An amount whose currency is not written gets currency `None`.
- `parse_day(text, year=None) -> date`. ISO, `dd/mm/yyyy`, `dd-mm-yyyy`, `dd.mm.yyyy`; French, English and Arabic month
  names, including the Moroccan forms (ماي, يوليوز, غشت, شتنبر, نونبر, دجنبر); Darija phrasing ("f 10 dyal décembre");
  Arabic-Indic digits. A date without a year uses `year` when given, else nothing.
- `polarity(text, topic) -> True / False / None`. Topics: injuries and damage. `False` when the mention is negated
  ("pas de blessés", "aucun dégât", "sans dommage", "no injuries", "ma kayn ta blessé", "لا توجد أضرار"), `True` when
  mentioned plainly, `None` when not mentioned.

The pipeline keeps comparing euros only: `parse_amount` in the estimate reader gains Arabic-Indic digits and number
words, but an amount in dirhams is still not read as euros, so it still goes to a person rather than being compared
with a euro amount. Dates gain the new formats in both readers. Wiring `polarity` into the consistency checks (for
example, a form saying "aucun dégât" with an estimate) is left for later: this branch measures it first.

## How it is evaluated

- A test set of at least 40 hand-written synthetic examples, `data/parsing_v1/cases.json`: the text, the field
  (amount, date or polarity) and the expected output. Written before the new code runs on it, and hashed.
- **Before:** what the current code gives for each example (amounts: `parse_spoken_amounts` then `parse_amount`, read
  as euros since that is what the pipeline assumes; dates: `parse_spoken_dates`, then `parse_spoken_day_months` with
  the example's reference year; polarity: the keyword is present, since nothing handles negation).
- **After:** the new functions. An example is correct only if the whole output matches (an amount's currency too).
- Accuracy before and after, overall and per category, in `reports/parsing.json`. The same author wrote the examples
  and the parser, so this measures coverage of the listed cases, not accuracy on real documents.

## Tests

Unit tests for each function (including what must give nothing: a negative amount, an impossible date, a sentence
with no amount), a test that the committed report matches a fresh run, and the existing 705 tests stay green.

## Results (2026-12-23)

On the 52 hand-written examples (`reports/parsing.json`):

| | Amounts | Dates | Negations | All |
| --- | --- | --- | --- | --- |
| Before (existing code) | 4 / 20 | 11 / 16 | 6 / 16 | 21 / 52 (40.4 %) |
| After (`textparse`) | 20 / 20 | 16 / 16 | 16 / 16 | 52 / 52 (100 %) |

- The 52/52 is not a blind score. The first run gave 51/52; the miss ("ألف و خمسمائة درهم" read as 1,000) was a
  normalisation bug, fixed after seeing it. The same author also wrote the examples and the parser.
- A fairer check: 32 further sentences written for the unit tests (`tests/test_textparse.py`), not in the set, all
  passed on their first run.
- Before, amounts failed on every dirham amount, number word and Arabic-Indic digit; dates failed on `18-11-2026`,
  Arabic months and Arabic-Indic digits; negations were always read as "mentioned".

What reached the pipeline:

- The estimate reader now reads dates through `parse_day` (`18-11-2026`, `18 novembre 2026`, `November 18, 2026`).
- Amounts in the pipeline are unchanged. An existing test requires the estimate reader to refuse Arabic-Indic digits,
  and dirham amounts must not be compared as euros, so `parse_money` is not wired in yet.
- `polarity` is not wired into the consistency checks yet.
- The voice reader (`parse_spoken_*`) is unchanged.
- Effect on the 125-claim validation set (`scripts/eval_v2.py` rerun on this branch, 2026-12-23): no decision,
  fraud score or metric changes, only timings. The new estimate layouts there fail on labels ("Net à payer", lines
  without a colon), not on date formats, and this branch does not change labels. The held-out set was not run.
