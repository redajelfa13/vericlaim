# Parsing test set v1 (52 synthetic examples)

Hand-written on 2026-12-22 for `improve/parsing`, before the new parser ran on them: 20 amounts, 16 dates and 16
negation cases, in French, English, Arabic and Darija (Latin and Arabic script). Every text is invented; no real
document, person or claim. `cases.json` gives the text, the field and the expected output (`null` when nothing should
be read). Dates without a year carry the reference `year` to use, or none.

Written by the same author as the parser (`src/vericlaim/textparse.py`), so it measures coverage of the listed
cases, not accuracy on real documents. The files are hashed in `MANIFEST.sha256` and must not change after results.
