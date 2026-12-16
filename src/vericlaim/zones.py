"""Vehicle sides and zones named in free text, shared by vision, voice and consistency.

Languages: French, English, Darija in Latin script (lisr, limn, 9ddam, lour and their spellings) and Arabic
(written below as escapes, see `ARABIC_WORDS`, D62).
`sides_in("portiere avant gauche")` -> {"front", "left"}. Two axes are compared across modalities:
lateral (left / right) and longitudinal (front / rear). `side` means "a lateral impact, side not stated"
and is compatible with left and right. Only whole words are matched, accents are ignored.
"""
from __future__ import annotations

import re
import unicodedata

LATERAL = frozenset({"left", "right"})
LONGITUDINAL = frozenset({"front", "rear"})
# Arabic words as escapes, so the source never depends on how an editor shows right-to-left text (D62)
ARABIC_WORDS = {
    "left": "\u0627\u0644\u064a\u0633\u0627\u0631",   # alif lam ya sin alif ra
    "right": "\u0627\u0644\u064a\u0645\u064a\u0646",  # alif lam ya mim ya nun
    "front": "\u0627\u0644\u0642\u062f\u0627\u0645",  # alif lam qaf dal alif mim
    "rear": "\u0627\u0644\u0644\u0648\u0631",         # alif lam lam waw ra
    "dirham": "\u062f\u0631\u0647\u0645",             # dal ra ha mim
    "machi": "\u0645\u0627\u0634\u064a",              # mim alif shin ya ("not", Darija)
    "ma": "\u0645\u0627",                             # mim alif ("not")
}
_WORDS = {
    "left": ("gauche", "left", "lisr", "lisser", "l'isar", "lysar", ARABIC_WORDS["left"]),
    "right": ("droite", "droit", "right", "limn", "limen", "l'imin", ARABIC_WORDS["right"]),
    "front": ("avant", "front", "9ddam", "qddam", "gddam", ARABIC_WORDS["front"]),
    "rear": ("arriere", "rear", "lour", "lor", "l'lour", ARABIC_WORDS["rear"]),
    "side": ("lateral", "laterale", "cote", "side"),
}
_PATTERNS = {side: re.compile(r"\b(?:" + "|".join(map(re.escape, words)) + r")\b") for side, words in _WORDS.items()}


def _plain(text: str) -> str:
    text = text.lower().replace("\u2019", "'").replace("\u2018", "'")  # typographic apostrophes read as plain ones
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def sides_in(text: object) -> frozenset[str]:
    """The sides (`left`, `right`, `front`, `rear`, `side`) a text mentions."""
    if not isinstance(text, str):
        return frozenset()
    plain = _plain(text)
    return frozenset(side for side, pattern in _PATTERNS.items() if pattern.search(plain))


def conflicts(a: frozenset[str], b: frozenset[str]) -> list[str]:
    """Axes (`lateral`, `longitudinal`) on which both sets state a side and the two do not overlap."""
    found = []
    for name, axis in (("lateral", LATERAL), ("longitudinal", LONGITUDINAL)):
        left, right = a & axis, b & axis
        if left and right and left.isdisjoint(right):
            found.append(name)
    return found
