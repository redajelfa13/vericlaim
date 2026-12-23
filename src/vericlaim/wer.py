"""Word error rate: the share of words a transcript gets wrong against its label (D42)."""
from __future__ import annotations

import re
import unicodedata
from collections.abc import Sequence

from vericlaim.textparse import plain


def words(text: str) -> list[str]:
    """Lower-case words without accents or punctuation; `1,850` and `2026-11-17` stay one word."""
    plain = "".join(c for c in unicodedata.normalize("NFKD", text.lower()) if not unicodedata.combining(c))
    plain = re.sub(r"(?<=\d)[,.](?=\d)", "", plain)  # 1,850 == 1850
    return re.findall(r"[a-z0-9]+(?:-[0-9]+)*", plain)


def edits(reference: Sequence[str], hypothesis: Sequence[str]) -> int:
    """Substitutions + deletions + insertions turning `hypothesis` into `reference` (Levenshtein distance)."""
    previous = list(range(len(hypothesis) + 1))
    for i, r in enumerate(reference, start=1):
        current = [i]
        for j, h in enumerate(hypothesis, start=1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (r != h)))
        previous = current
    return previous[-1]


def word_error_rate(reference: str, hypothesis: str) -> float:
    """(substitutions + deletions + insertions) / number of reference words, by edit distance on words."""
    ref, hyp = words(reference), words(hypothesis)
    if not ref:
        return 0.0 if not hyp else 1.0
    return edits(ref, hyp) / len(ref)


_ARABIC_MARKS = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]")
_ARABIC_LETTERS = str.maketrans({"ى": "ي", "ة": "ه", "ٱ": "ا"})


def darija_words(text: str) -> list[str]:
    """Words of a Darija transcript (Arabic and Latin script) after one normalisation for every system.

    Diacritics and tatweel removed, alef forms unified (أ إ آ -> ا), ى -> ي, ة -> ه, Arabic-Indic digits -> ASCII,
    punctuation removed, Latin lower-cased without accents."""
    t = _ARABIC_MARKS.sub("", plain(text)).translate(_ARABIC_LETTERS)
    return re.findall(r"[^\W_]+", t)


def darija_error_counts(reference: str, hypothesis: str) -> dict[str, int]:
    """Word and character edits and reference lengths, to add up over a corpus (corpus WER = sum edits / sum words)."""
    ref, hyp = darija_words(reference), darija_words(hypothesis)
    ref_c, hyp_c = " ".join(ref), " ".join(hyp)
    return {"word_edits": edits(ref, hyp), "words": len(ref), "char_edits": edits(list(ref_c), list(hyp_c)),
            "chars": len(ref_c)}
