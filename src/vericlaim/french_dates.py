"""Month names shared by the estimate and the voice extractors (D58, D62).

English and French full names plus the usual French abbreviations ("17 nov. 2026", "3 fevr. 2026"), compared
on lower-case text without accents. `MONTH_RE` lists the longest names first, so "novembre" is never read as
"nov" followed by "embre"; the patterns that use it accept an optional dot after an abbreviation.
"""
from __future__ import annotations

import unicodedata

MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6, "july": 7, "august": 8,
    "september": 9, "october": 10, "november": 11, "december": 12,
    "janvier": 1, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7, "aout": 8,
    "septembre": 9, "octobre": 10, "novembre": 11, "decembre": 12,
    # French abbreviations (written with or without a final dot)
    "janv": 1, "fev": 2, "fevr": 2, "avr": 4, "juil": 7, "sept": 9, "oct": 10, "nov": 11, "dec": 12,
}
MONTH_RE = "|".join(sorted(MONTHS, key=len, reverse=True))


def plain(text: str) -> str:
    """Lower case without accents ("Fevrier" for "Fevrier" with an acute e)."""
    return "".join(c for c in unicodedata.normalize("NFKD", text.lower()) if not unicodedata.combining(c))


def month_number(word: str) -> int:
    """1..12 for a month name or abbreviation; raises KeyError for anything else."""
    return MONTHS[plain(word).strip().rstrip(".")]
