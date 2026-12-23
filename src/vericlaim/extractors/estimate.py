"""Repair estimate extractor: a .txt or text-based .pdf estimate -> ev-pdf-estimate-* evidences.

Reads labelled lines only ("Montant total TTC: 1850 EUR", "Total amount: ...", "Date du devis: ...",
"Estimate date: ...", "Zone: ...", "Damaged area: ..."). Any other text in the document, including
instructions written into it, is ignored. No OCR unless switched on (D15, D57).

A scanned PDF (no text layer) is read by OCR only when OCR is switched on (`VERICLAIM_OCR=1`, D57); the same
strict parser then applies and the evidences get a lower confidence than a text PDF.

Errors (recorded, never fatal):
- invalid_input: unsupported file type;
- low_quality: empty file, PDF without a text layer (OCR off), unreadable PDF, scan that OCR cannot read;
- extraction_failed: file not found, amount or date missing, unparsable or conflicting.
The damaged zone is optional: no error when it is absent.
"""
from __future__ import annotations

import datetime as dt
import logging
import re
from pathlib import Path
from typing import Any, Optional

from vericlaim.extractors import ocr
from vericlaim.formatting import format_amount
from vericlaim.models import ErrorRecord, ErrorState, Evidence
from vericlaim.textparse import parse_day, parse_money

STEP = "estimate"
CONFIDENCE = 0.99  # value read from an explicitly labelled line
SUPPORTED = {".txt", ".pdf"}

_LINE = r"^[ \t]*(?P<label>{labels})[ \t]*:[ \t]*(?P<value>[^\r\n]+?)[ \t]*$"
_PATTERNS = {
    "amount": re.compile(_LINE.format(labels=r"montant\s+total(?:\s+ttc)?|total\s+amount|total\s+ttc"),
                         re.IGNORECASE | re.MULTILINE),
    "date": re.compile(_LINE.format(labels=r"date\s+du\s+devis|estimate\s+date"), re.IGNORECASE | re.MULTILINE),
    "zone": re.compile(_LINE.format(labels=r"zone|damaged\s+area"), re.IGNORECASE | re.MULTILINE),
}
# OCR often drops the spaces between words ("Montanttotal TTC"): the labels of OCR text accept zero spaces, nothing else changes
_OCR_PATTERNS = {name: re.compile(pattern.pattern.replace(r"\s+", r"\s*"), pattern.flags) for name, pattern in _PATTERNS.items()}
# Optional (VERICLAIM_ESTIMATE_LABELS=extended, docs/plans/ocr.md): more labels, Arabic ones too, and a colon, dash or
# equals sign or nothing between label and value ("Net à payer 1 850,00 €"). Off by default, so the decisions measured
# so far, the held-out ones included, do not change.
LABELS_ENV = "VERICLAIM_ESTIMATE_LABELS"
# a dash is a separator only when a space follows it, so "-500 €" keeps its sign
_LINE_LOOSE = r"^[ \t]*(?P<label>{labels})(?![^\W\d_])[ \t]*(?:[:=][ \t]*|[\-–][ \t]+)?(?P<value>[^\r\n]+?)[ \t]*$"
_EXTENDED = {
    "amount": re.compile(_LINE_LOOSE.format(labels=(
        r"montant\s+total(?:\s+ttc)?|total\s+amount|total\s+ttc|net\s+(?:à|a)\s+payer|total\s+(?:à|a)\s+payer|"
        r"grand\s+total(?:\s+incl\.?\s+tax)?|montant(?!\s*h\.?t)|المبلغ\s+الإجمالي|المبلغ\s+الاجمالي|المجموع|الإجمالي|المبلغ")),
        re.IGNORECASE | re.MULTILINE),
    "date": re.compile(_LINE_LOOSE.format(labels=(
        r"date\s+du\s+devis|estimate\s+date|date\s+de\s+la\s+facture|issued\s+on|date|le|تاريخ\s+الفاتورة|التاريخ|بتاريخ")),
        re.IGNORECASE | re.MULTILINE),
    # a bare "Zone" still needs its colon, so an address such as "Zone industrielle" is never read as the damaged zone
    "zone": re.compile(_LINE_LOOSE.format(labels=(
        r"area\s+to\s+repair|damaged\s+area|zone\s+(?:à|a)\s+réparer|zone\s+endommagée|zone(?=[ \t]*:)")),
        re.IGNORECASE | re.MULTILINE),
}
_EXTENDED_OCR = {name: re.compile(pattern.pattern.replace(r"\s+", r"\s*"), pattern.flags) for name, pattern in _EXTENDED.items()}


def labels_extended() -> bool:
    """True when `VERICLAIM_ESTIMATE_LABELS=extended`."""
    import os
    return os.environ.get(LABELS_ENV, "").strip().lower() == "extended"


def _loose_amount(value: str) -> Optional[float]:
    """The euro (or unmarked) amount in a value that may carry other text: "EUR 1640.00", "1 506,13 EUR / المبلغ"."""
    unglued = re.sub(r"(?<=\d)(?=[^\W\d_])|(?<=[^\W\d_])(?=\d)", " ", value)  # OCR glue: "EUR1433.23", "2177,08EUR"
    money = parse_money(unglued)
    return float(money[0]) if money and money[1] in ("EUR", None) else None


_CURRENCY = re.compile(r"\b(?:eur|euros?|ttc)\b|€", re.IGNORECASE)
_NUMBER = re.compile(r"[0-9][0-9\s\u00a0.,]*")  # ASCII digits only; no sign, no exponent


def parse_amount(text: str) -> Optional[float]:
    """Parse '1850', '1 850,00', '1.850,50' or '1,850.50 EUR' into a positive number.

    Returns None for anything else: no digits, a sign ('-500'), an exponent ('1e3'), extra words,
    or a zero amount. Currency words (EUR, euros, TTC, the euro sign) are ignored.
    """
    cleaned = _CURRENCY.sub(" ", text).strip()
    if not _NUMBER.fullmatch(cleaned):
        return None
    s = re.sub(r"[\s\u00a0]", "", cleaned).rstrip(".,")
    if "," in s and "." in s:
        dec = "," if s.rfind(",") > s.rfind(".") else "."
        s = s.replace("." if dec == "," else ",", "").replace(dec, ".")
    elif "," in s:
        s = s.replace(",", ".") if re.fullmatch(r"\d+,\d{1,2}", s) else s.replace(",", "")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+", s):
        s = s.replace(".", "")
    try:
        value = float(s)
    except ValueError:
        return None
    if value <= 0:
        return None
    return int(value) if value.is_integer() else value


def parse_date(text: str) -> Optional[dt.date]:
    """The first date in the text: ISO (2026-11-18), day first (18/11/2026, 18.11.2026, 18-11-2026) or with a month
    name in French, English or Arabic (18 novembre 2026); None if invalid or without a year (see textparse.parse_day)."""
    return parse_day(text)


def _read_scan(path: Path) -> tuple[Optional[str], Optional[ErrorRecord], Optional[float]]:
    """OCR a PDF without a text layer: `(text, error, mean score)`. Unreadable output is low_quality (human review)."""
    try:
        text, score = ocr.ocr_pdf(path)
    except ImportError:
        return None, ErrorRecord(state=ErrorState.LOW_QUALITY, step=STEP,
                                 detail="PDF has no text layer and OCR is on but rapidocr-onnxruntime is not installed"), None
    except Exception as exc:  # broken image, model failure: never fatal
        return None, ErrorRecord(state=ErrorState.LOW_QUALITY, step=STEP, detail=f"OCR failed: {type(exc).__name__}"), None
    if not text.strip() or score is None or score < ocr.MIN_OCR_SCORE:
        return None, ErrorRecord(state=ErrorState.LOW_QUALITY, step=STEP, detail="scanned PDF is unreadable by OCR"), None
    return text.replace("\r\n", "\n").replace("\r", "\n"), None, score


def _read_text(path: Path, use_ocr: bool = False) -> tuple[Optional[str], Optional[ErrorRecord], Optional[float]]:
    """Return `(text, error, OCR score)`: the document text and None for the score, or an error record."""
    if not path.is_file():
        return None, ErrorRecord(state=ErrorState.EXTRACTION_FAILED, step=STEP, detail=f"file not found: {path.name}"), None
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED:
        return None, ErrorRecord(state=ErrorState.INVALID_INPUT, step=STEP,
                                 detail=f"unsupported estimate type '{suffix}' (expected .txt or .pdf)"), None
    if suffix == ".txt":
        raw = path.read_bytes()
        try:
            text = raw.decode("utf-8-sig")  # utf-8-sig drops the BOM that Windows Notepad adds
        except UnicodeDecodeError:
            text = raw.decode("latin-1")
    else:
        try:
            from pypdf import PdfReader

            logging.getLogger("pypdf").setLevel(logging.ERROR)
            text = "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
        except Exception as exc:  # pypdf raises many error types on broken files
            return None, ErrorRecord(state=ErrorState.LOW_QUALITY, step=STEP,
                                     detail=f"unreadable PDF: {type(exc).__name__}"), None
    text = text.replace("\r\n", "\n").replace("\r", "\n")  # Windows / old Mac line endings
    if not text.strip():
        if suffix == ".pdf" and use_ocr:
            return _read_scan(path)
        what = "PDF has no text layer (no OCR)" if suffix == ".pdf" else "empty file"
        return None, ErrorRecord(state=ErrorState.LOW_QUALITY, step=STEP, detail=what), None
    return text, None, None


def _find(field: str, text: str, parse, patterns=_PATTERNS, skip_unreadable: bool = False) -> tuple[Optional[tuple[str, Any]], Optional[str]]:
    """Return ((label, parsed value), None) or (None, reason) for one labelled field.

    `skip_unreadable` (extended labels only): a match whose value does not parse is passed over, since a loose label
    such as "Le" or "Date" also starts other lines; the field is unreadable only when no match parses."""
    matches = list(patterns[field].finditer(text))
    if not matches:
        return None, f"{field} not found"
    values: dict[Any, str] = {}
    for m in matches:
        value = parse(m.group("value"))
        if value is None:
            if skip_unreadable:
                continue
            return None, f"{field} unreadable: '{m.group('value')}'"
        values.setdefault(value, m.group("label").strip())
    if not values:
        return None, f"{field} unreadable: '{matches[0].group('value')}'"
    if len(values) > 1:
        return None, f"conflicting {field} values: {sorted(map(str, values))}"
    value, label = next(iter(values.items()))
    return (label, value), None


def extract_estimate(path: Path, ocr_on: Optional[bool] = None) -> tuple[list[Evidence], list[ErrorRecord]]:
    """Read a repair estimate and return (evidences, errors).

    Evidence ids: ev-pdf-estimate-amount, ev-pdf-estimate-date, ev-pdf-estimate-zone. `ocr_on=None` follows the
    `VERICLAIM_OCR` setting (off by default); a scan read by OCR gets a lower confidence and says so in its claim.
    """
    path = Path(path)
    text, error, score = _read_text(path, ocr.ocr_enabled() if ocr_on is None else ocr_on)
    if error:
        return [], [error]
    assert text is not None  # no error means there is a text
    confidence = CONFIDENCE if score is None else round(min(ocr.OCR_CONFIDENCE, score), 2)
    suffix = "" if score is None else " (read by OCR)"
    extended = labels_extended()
    patterns = (_EXTENDED if extended else _PATTERNS) if score is None else (_EXTENDED_OCR if extended else _OCR_PATTERNS)
    # OCR may glue the currency to the number ("2000EUR"): separate them, the number rules stay strict
    amount_parser = parse_amount if score is None else (lambda v: parse_amount(re.sub(r"(?<=\d)(?=[^\W\d_])", " ", v)))
    if extended:
        amount_parser = _loose_amount
    # OCR drops spaces inside a zone: put them back from the zone vocabulary (nothing else is changed)
    zone_parser = (lambda v: v.strip() or None) if score is None else (lambda v: ocr.normalise_zone(v.strip()) or None)
    extra = {} if score is None else {"ocr": True, "ocr_score": round(score, 3)}

    evidences: list[Evidence] = []
    errors: list[ErrorRecord] = []

    found, reason = _find("amount", text, amount_parser, patterns, skip_unreadable=extended)
    if found:
        label, amount = found
        evidences.append(Evidence(
            evidence_id="ev-pdf-estimate-amount", source_type="pdf", source_ref=f"{path.name}#{label}",
            claim=f"The repair estimate states a total amount of {format_amount(amount)} EUR{suffix}.",
            confidence=confidence, attributes={"amount_eur": amount, **extra},
        ))
    else:
        money = parse_money(reason or "") if (reason or "").startswith("amount unreadable") else None
        if money and money[1] == "MAD":   # no exchange rate on purpose: the claim is in euros
            reason = f"amount in dirhams (MAD): different currency, cannot compare with the euro amounts ({reason})"
        errors.append(ErrorRecord(state=ErrorState.EXTRACTION_FAILED, step=STEP, detail=reason or ""))

    found, reason = _find("date", text, parse_date, patterns, skip_unreadable=extended)
    if found:
        label, day = found
        evidences.append(Evidence(
            evidence_id="ev-pdf-estimate-date", source_type="pdf", source_ref=f"{path.name}#{label}",
            claim=f"The repair estimate is dated {day.isoformat()}{suffix}.",
            confidence=confidence, attributes={"estimate_date": day.isoformat(), **extra},
        ))
    else:
        errors.append(ErrorRecord(state=ErrorState.EXTRACTION_FAILED, step=STEP, detail=reason or ""))

    found, _ = _find("zone", text, zone_parser, patterns)
    if found:
        label, zone = found
        evidences.append(Evidence(
            evidence_id="ev-pdf-estimate-zone", source_type="pdf", source_ref=f"{path.name}#{label}",
            claim=f"The repair estimate covers: {zone}{suffix}.",
            confidence=confidence, attributes={"zone": zone, **extra},
        ))
    return evidences, errors
