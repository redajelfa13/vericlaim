"""Vehicle sides and zones named in free text, shared by vision, voice and consistency.

Languages: French, English, Darija in Latin script (lisr, limn, 9ddam, lour and their spellings) and Arabic
(written below as escapes, see `ARABIC_WORDS`, D63).
`sides_in("portiere avant gauche")` -> {"front", "left"}. Two axes are compared across modalities:
lateral (left / right) and longitudinal (front / rear). `side` means "a lateral impact, side not stated"
and is compatible with left and right. Only whole words are matched, accents are ignored.
"""
from __future__ import annotations

import re
import unicodedata

LATERAL = frozenset({"left", "right"})
LONGITUDINAL = frozenset({"front", "rear"})
# Arabic words as escapes, so the source never depends on how an editor shows right-to-left text (D63)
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
# A negation word cancels a side named after it, in the same clause, with at most 2 small linking words between
# ("pas a gauche", "not on the left", "machi f lisr"). Any other word in between ends the negation: in "not drivable
# after rear impact" the negation is about the verb, and losing the stated side would hide a conflict (D63).
# "no", "never" and "n't" are not negation words here: "no notable damage (front)" still names the front.
NEGATIONS = frozenset({"not", "pas", "machi", "mashi", "mchi", "machy", ARABIC_WORDS["machi"], ARABIC_WORDS["ma"]})
NEGATION_WINDOW = 3  # the negation word and up to 2 linking words between it and the side
_LINKING = frozenset({"a", "au", "aux", "de", "du", "des", "d", "la", "le", "les", "l", "en", "sur", "est", "cote",
                      "the", "on", "at", "to", "of", "is", "side", "f", "fi", "men", "mn"})
# Side words do not use up the window: in "pas avant gauche" the negation covers the whole two-word zone (D63).
_SIDE_TOKENS = frozenset(word for words in _WORDS.values() for word in words)
_KNOWN = NEGATIONS | _LINKING | _SIDE_TOKENS
_BREAK = re.compile(r"[.,;:!?()\n\u060c\u061b\u061f]")  # also the Arabic comma, semicolon and question mark
_TOKEN = re.compile(r"[\w']+")
# "pas le droit", "pas droit a": a permission, not the right side. It neither states nor negates a side (D63).
_NO_PERMISSION = re.compile(r"\bpas\s+(?:le\s+)?$")


def _plain(text: str) -> str:
    text = text.lower().replace("\u2019", "'").replace("\u2018", "'")  # typographic apostrophes read as plain ones
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def _negated(plain: str, start: int) -> bool:
    """True when a negation word comes just before position `start` (same clause, within the window)."""
    clause = _BREAK.split(plain[:start])[-1]
    skipped = 0
    for word in reversed(_TOKEN.findall(clause)):
        if word not in _KNOWN:  # an elided article: "l'" is "l", "l'avant" is "avant"; "l'isar" is a word of its own
            word = word.rstrip("'")
            word = word if word in _KNOWN else word.rsplit("'", 1)[-1]
        if word in NEGATIONS:
            return True
        if word in _SIDE_TOKENS:
            continue
        if word not in _LINKING or skipped == NEGATION_WINDOW - 1:
            return False
        skipped += 1
    return False


def sides_in(text: object) -> frozenset[str]:
    """The sides (`left`, `right`, `front`, `rear`, `side`) a text states.

    A negated side ("pas a gauche", "machi lisr") is not stated. A side that is both negated and stated in the
    same text is a contradiction: the text then gives no side at all, never a guess. `side` alone names no side, so
    it never makes a contradiction ("cote gauche, pas cote droit" gives left).
    """
    if not isinstance(text, str):
        return frozenset()
    plain = _plain(text)
    stated: set[str] = set()
    negated: set[str] = set()
    for side, pattern in _PATTERNS.items():
        for m in pattern.finditer(plain):
            if m.group() == "droit" and _NO_PERMISSION.search(plain[:m.start()]):
                continue
            (negated if _negated(plain, m.start()) else stated).add(side)
    if stated & negated & (LATERAL | LONGITUDINAL):
        return frozenset()
    return frozenset(stated)


def conflicts(a: frozenset[str], b: frozenset[str]) -> list[str]:
    """Axes (`lateral`, `longitudinal`) on which both sets state a side and the two do not overlap."""
    found = []
    for name, axis in (("lateral", LATERAL), ("longitudinal", LONGITUDINAL)):
        left, right = a & axis, b & axis
        if left and right and left.isdisjoint(right):
            found.append(name)
    return found
