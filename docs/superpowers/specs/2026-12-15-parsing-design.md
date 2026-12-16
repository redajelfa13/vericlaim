# Parsing: dirhams, French dates, Darija and Arabic sides (audit #16, issue #10)

Status: approved approach (option 1, extend the existing modules), 2026-12-15.

## Why

VeriClaim is meant for Moroccan claims. Today it reads only euro amounts, numeric dates in the estimate,
and sides in French or English; "1 850,00 DH" fails, "17 novembre 2026" in an estimate fails, "machi lisr"
gives nothing and "pas à gauche" gives *left*. The parser must read these forms and, where text is unclear,
give no evidence instead of a guess.

## Goals

1. **Amounts** in EUR (as today) and in dirhams: `DH`, `dh`, `MAD`, `dirham`, `dirhams`, `درهم`; formats
   "1 850,00 DH", "1.850 dh", "1850 MAD", "درهم 1850". Each amount evidence keeps its currency.
2. **Currencies differ** (the form is always EUR, field `estimated_amount_eur`): amounts in different
   currencies are never compared and never converted. A soft consistency issue says the currencies differ,
   so the claim goes to `human_review` (rule 4, ambiguous). The fraud score is not touched.
   One text holding amounts in two currencies gives no amount evidence.
3. **French dates**: "17 novembre 2026", "17 nov. 2026", "17/11/2026" in the estimate and the voice;
   "le 17 nov." (no year) in the voice gives day and month only (as D58). An estimate date without a year
   gives no date evidence.
4. **Sides** in `zones.sides_in` (shared by photo, voice, estimate zone and description):
   - Darija (Latin script), one family per side:
     left `lisr`, `lisser`, `l'isar`, `lysar`; right `limn`, `limen`, `l'imin`;
     front `9ddam`, `qddam`, `gddam`; rear `lour`, `lor`, `l'lour`.
   - Arabic: left `اليسار`, right `اليمين`, front `القدام`, rear `اللور`.
   - French and English: as today.
5. **Negation**: a negation word followed by a side, with at most 2 words between and no punctuation
   between, removes that side. (Review, 2026-12-16: the words between must be small linking words such as
   a, de, du, the, on, f, men; otherwise "not drivable after rear impact" would lose rear.) Negation words: `not`, `pas`, `machi`, `mashi`, `mchi`, `machy`, `ماشي`, `ما`.
   "not the left side", "pas à gauche", "machi lisr", "ماشي اليسار" give no side.
   Only the negated side is removed: "machi lisr, limn" gives right. A side both negated and affirmed in
   the same text is a contradiction: the text gives **no side at all**.
6. Arabic words live in the code as `\uXXXX` escapes; a test checks the code points of `اليسار`, `اليمين`,
   `القدام`, `اللور`, `درهم`, `ماشي`, `ما`, and that "ضربوني من اليسار" gives left and "ماشي اليسار" none.

## Non-goals

- No conversion between currencies, no exchange rate.
- No new form field: the claim form stays in EUR.
- No relative dates ("hier", "lbare7"), no numbers in words, no Arabic-Indic digits, no Arabic prefixes
  glued to the word ("باليسار"), no English month abbreviations, no other negations ("no", "never",
  "n't"): listed as known limits.

## Anti-goals (a failure even if the tests pass)

- Any decision, route or amount of the 4 dev claims or the demo claims changes.
- A guess: an ambiguous amount, date or side produces evidence.
- The frozen held-out sets (`data/eval/`, `data/eval-mm/`, `data/eval-rings/`) are run or modified.

## Constraints

- Test first, one test per pattern; every change logged in `docs/MODIFICATIONS.md`.
- Existing EUR evidences keep exactly their current attributes (`amount_eur`) and sentences.
- The blind arbiter is not changed: the currency rule lives in `consistency.py`.

## Approaches considered

1. **Extend the existing modules** (chosen): side words and negation in `zones.py`; `parse_money` next to
   `parse_amount` in `estimate.py`; French month table moved to a small shared module used by the estimate
   and the voice; currency rule in `consistency.py`. Smallest change, existing tests stay valid.
2. One new `parsing.py` module for everything, old functions as wrappers: cleaner on paper, touches far more
   files, more risk of changing a decision.
3. Word lists per language in a JSON file: easy to extend, too heavy for ~30 words, a JSON typo fails silently.

## Left to the builder

Exact regex shapes, the name of the shared date module, sentence wording of the new evidence and issue.
