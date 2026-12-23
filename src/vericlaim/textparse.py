"""Read amounts, dates and negated mentions from free text in French, English, Arabic and Darija (D-plan: parsing).

- `parse_money`: an amount and its currency (EUR or MAD); digits with spaces, dots or commas, Arabic-Indic digits,
  French, Darija and Arabic number words, "mille" / "alf" / "آلاف" and "million" as multipliers.
- `parse_day`: a date; ISO, day-first with / . or -, month names in French, English and Arabic (Moroccan forms too).
- `polarity`: whether injuries or damage are mentioned (True), mentioned as absent (False) or not mentioned (None).

Pure functions, no state. A value that cannot be read gives None, never a guess. Scope and test set:
docs/plans/parsing.md, data/parsing_v1/.
"""
from __future__ import annotations

import datetime as dt
import re
import unicodedata
from typing import Optional

_DIGITS = str.maketrans({**{chr(0x0660 + i): str(i) for i in range(10)}, **{chr(0x06F0 + i): str(i) for i in range(10)},
                         "\u066c": " ", "\u066b": ",", "\u0640": ""})   # Arabic thousands and decimal signs, tatweel


def plain(text: str) -> str:
    """Lower case, ASCII digits, Latin accents and Arabic hamza or madda marks removed (é -> e, أ -> ا)."""
    t = unicodedata.normalize("NFKD", text.translate(_DIGITS).lower())
    return "".join(c for c in t if not unicodedata.combining(c))


# ------------------------------------------------------------------ amounts
_MAD = re.compile(r"(?<!\w)(?:dh|dhs|mad|dirhams?|درهم|دراهم)(?!\w)")
_EUR = re.compile(r"€|(?<!\w)(?:eur|euros?)(?!\w)")
_NUMBER = re.compile(r"(?<![\w.,])(-\s*)?(\d{1,3}(?:[ \u00a0]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)*)(?![\w]|[.,]\d)")  # never half a number
_MULTIPLIER = re.compile(r"\s*(?:de\s+)?(mille|alf|alaf|الف|الاف|millions?|مليون)(?!\w)")
_WORDS = {
    "zero": 0, "un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8,
    "neuf": 9, "dix": 10, "onze": 11, "douze": 12, "treize": 13, "quatorze": 14, "quinze": 15, "seize": 16,
    "vingt": 20, "vingts": 20, "trente": 30, "quarante": 40, "cinquante": 50, "soixante": 60,
    "مائة": 100, "مئة": 100, "مائتين": 200, "مئتين": 200, "مائتان": 200, "ثلاثمائة": 300, "اربعمائة": 400,
    "خمسمائة": 500, "ستمائة": 600, "سبعمائة": 700, "ثمانمائة": 800, "تسعمائة": 900,
}
_SCALE = {"cent": 100, "cents": 100, "mille": 1000, "alf": 1000, "الف": 1000, "الاف": 1000,
          "million": 1_000_000, "millions": 1_000_000, "مليون": 1_000_000}
_PAIRS = {"alfayn": 2000, "alfin": 2000, "الفين": 2000, "الفان": 2000}
_JOINERS = {"et", "و"}
# the text goes through plain() (ئ -> ي, أ -> ا), so the word lists must too
_WORDS, _SCALE, _PAIRS = ({plain(k): v for k, v in d.items()} for d in (_WORDS, _SCALE, _PAIRS))


def _number(raw: str) -> Optional[float]:
    """A digit string with thousands spaces or separators: '1 200 000', '12.300,50', '2,400.75', '1,5'."""
    s = re.sub(r"[\s\u00a0]", "", raw)
    if "," in s and "." in s:
        dec = "," if s.rfind(",") > s.rfind(".") else "."
        s = s.replace("." if dec == "," else ",", "").replace(dec, ".")
    elif "," in s:
        s = s.replace(",", ".") if re.fullmatch(r"\d+,\d{1,2}", s) else s.replace(",", "")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+", s):
        s = s.replace(".", "")
    try:
        return float(s)
    except ValueError:
        return None


def _words_value(tokens: list[str]) -> Optional[float]:
    """The longest run of number words, read as one number ('deux mille cinq cents' = 2500), or None."""
    best: Optional[float] = None
    total = current = 0.0
    seen = False
    for tok in tokens + [""]:
        word = tok[1:] if tok.startswith("و") and tok[1:] in {**_WORDS, **_SCALE, **_PAIRS} else tok
        if word in _WORDS:
            if word in ("vingt", "vingts") and current % 100 == 4:   # quatre-vingt = 80
                current += 76
            else:
                current += _WORDS[word]
            seen = True
        elif word in _PAIRS:
            total += _PAIRS[word]
            seen = True
        elif word in _SCALE:
            scale = _SCALE[word]
            if scale == 100:
                current = (current or 1) * 100
            else:
                total += (current or 1) * scale
                current = 0
            seen = True
        elif word in _JOINERS and seen:
            continue
        else:
            if seen and (total + current) > 0:
                best = max(best or 0, total + current)
            total = current = 0
            seen = False
    return best


def parse_money(text: str) -> Optional[tuple[float, Optional[str]]]:
    """`(amount, currency)` with currency "EUR", "MAD" or None when none is written; None when no amount is read.

    A negative amount gives None. Number words are only read next to a currency, so "un devis" is not 1."""
    t = plain(text)
    marks = sorted([(m.start(), "MAD") for m in _MAD.finditer(t)] + [(m.start(), "EUR") for m in _EUR.finditer(t)])
    currency = marks[0][1] if marks else None
    numbers = list(_NUMBER.finditer(t))
    if numbers:
        anchor = marks[0][0] if marks else numbers[0].start()
        # the gap between the number and the currency word, on whichever side it is ("1 850 EUR" or "EUR 1850")
        m = min(numbers, key=lambda n: anchor - n.end() if n.end() <= anchor else n.start() - anchor)
        if m.group(1):
            return None
        value = _number(m.group(2))
        mult = _MULTIPLIER.match(t, m.end())
        if value is not None and mult:
            value *= 1_000_000 if mult.group(1).startswith(("million", "مليون")) else 1000
    elif currency:
        value = _words_value(re.findall(r"[\w']+", t.replace("-", " ")))
    else:
        return None
    if value is None or value <= 0:
        return None
    return (int(value) if float(value).is_integer() else round(value, 2)), currency


# ------------------------------------------------------------------ dates
_MONTHS = {
    "janvier": 1, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7, "aout": 8, "septembre": 9,
    "octobre": 10, "novembre": 11, "decembre": 12,
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6, "july": 7, "august": 8, "september": 9,
    "october": 10, "november": 11, "december": 12,
    "يناير": 1, "فبراير": 2, "مارس": 3, "ابريل": 4, "ماي": 5, "مايو": 5, "يونيو": 6, "يوليوز": 7, "يوليو": 7,
    "غشت": 8, "اغسطس": 8, "شتنبر": 9, "سبتمبر": 9, "اكتوبر": 10, "نونبر": 11, "نوفمبر": 11, "دجنبر": 12, "ديسمبر": 12,
}
_MONTHS = {plain(k): v for k, v in _MONTHS.items()}
_MONTH = "|".join(sorted(_MONTHS, key=len, reverse=True))
_DAY_FIRST = re.compile(rf"(?<!\d)(\d{{1,2}})(?:er|st|nd|rd|th)?\s+(?:of\s+|de\s+|dyal\s+|d'\s*)?({_MONTH})(?!\w)(?:\s*,?\s+(\d{{4}}))?")
_MONTH_FIRST = re.compile(rf"(?<!\w)({_MONTH})\s+(\d{{1,2}})(?:st|nd|rd|th)?(?!\d)(?:\s*,?\s+(\d{{4}}))?")
_ISO = re.compile(r"(?<!\d)(\d{4})-(\d{1,2})-(\d{1,2})(?!\d)")
_NUMERIC = re.compile(r"(?<!\d)(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})(?!\d)")


def parse_day(text: str, year: Optional[int] = None) -> Optional[dt.date]:
    """The first date written in the text; `year` fills a date written without one. None if absent or impossible."""
    t = plain(text)
    found: list[tuple[int, Optional[int], int, int]] = []   # (position, year or None, month, day)
    for m in _ISO.finditer(t):
        found.append((m.start(), int(m[1]), int(m[2]), int(m[3])))
    for m in _NUMERIC.finditer(t):
        found.append((m.start(), int(m[3]), int(m[2]), int(m[1])))
    for m in _DAY_FIRST.finditer(t):
        found.append((m.start(), int(m[3]) if m[3] else year, _MONTHS[m[2]], int(m[1])))
    for m in _MONTH_FIRST.finditer(t):
        found.append((m.start(), int(m[3]) if m[3] else year, _MONTHS[m[1]], int(m[2])))
    if not found:
        return None
    _, y, month, day = min(found, key=lambda f: f[0])
    if y is None:
        return None
    try:
        return dt.date(y, month, day)
    except ValueError:
        return None


# ------------------------------------------------------------------ negation
_TOPICS = {
    "injuries": re.compile(r"bless|injur|hurt|جرح|جريح|مصاب|اصاب"),
    "damage": re.compile(r"degat|dommage|damag|endommag|scratch|rayure|ضرر|اضرار|خسار"),
}
_NEGATION = re.compile(
    r"(?<!\w)(?:pas|aucune?|sans|ni|jamais|personne|rien|no|not|without|none|never|nobody|makaynch|makayn|ماكاين|"
    r"لا|بدون|بلا|ليس|لم|ليست)(?!\w)|n't|ma\s+kayn|ما\s+كاين")
_CLAUSE = re.compile(r"[,.;!?]|\s(?:mais|but|however|cependant|لكن|walakin)\s")


def polarity(text: str, topic: str) -> Optional[bool]:
    """True when the topic is mentioned, False when every mention is negated in its clause, None when absent."""
    pattern = _TOPICS[topic]
    seen = negated = 0
    for clause in _CLAUSE.split(plain(text)):
        for m in pattern.finditer(clause):
            seen += 1
            negated += bool(_NEGATION.search(clause[:m.start()]))
    if not seen:
        return None
    return negated < seen
