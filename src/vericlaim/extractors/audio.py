"""Voice statement extractor (D42): a transcript of the statement -> `ev-audio-*` evidences.

Two stages, one interface. A *transcriber* turns the audio file into text; plain rules then read the text:
- `ev-audio-transcript`: the full text and the engine that produced it;
- `ev-audio-date`: (year flagged unreliable when the text comes from speech recognition) a date written as 2026-11-17, 17/11/2026, "17th of November 2026", "November 17, 2026" or, in French, "le 17 novembre 2026", "1er décembre 2026".
  With no year ("17 novembre", "le 17/11", "on 17/11") the evidence holds the day and month only; consistency then compares day and month (D58);
- `ev-audio-amount`: a number followed (or preceded) by a euro word or sign, or by a dirham word (DH, MAD, dirham, the
  Arabic word; D62), with its currency; amounts in two currencies give no amount evidence;
- `ev-audio-side`: the sides named (left, right, front, rear; gauche, droite, avant, arrière, avant-gauche...), read with `vericlaim.zones`.
English and French share one vocabulary (the month, side and euro words do not collide), so the language needs no setting here;
the speech engine has its own (`VERICLAIM_ASR_LANGUAGE`, D48).
Nothing is guessed: two different dates (or amounts) in the same statement give no date (or amount) evidence;
relative dates ("last Tuesday") and numbers written in words are not parsed (known limits).
Spoken instructions are plain text: they can only produce these facts, never a decision (D23).

Engines (`VERICLAIM_ASR`): `transcript` reads `<audio stem>.txt` next to the audio file; `whisper` runs
faster-whisper (stage B). The confidence of every audio evidence is a documented heuristic (0.8), not measured.

Errors (recorded, never fatal): extraction_failed (file or transcript not found, engine crashed),
low_quality (empty or unreadable audio, nothing recognised).
"""
from __future__ import annotations

import datetime as dt
import os
import re
import wave
from pathlib import Path
from typing import Callable, Optional

from vericlaim.extractors.estimate import parse_amount
from vericlaim.french_dates import MONTH_RE
from vericlaim.french_dates import MONTHS as _MONTHS
from vericlaim.models import ErrorRecord, ErrorState, Evidence
from vericlaim.zones import sides_in

STEP = "audio"
CONFIDENCE = 0.8
MAX_BYTES = 50_000_000
Transcriber = Callable[[Path], str]

_MONTH = MONTH_RE  # full names and French abbreviations, longest first (D62); an abbreviation may end with a dot
_DATE_PATTERNS = (
    (re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b"), lambda m: (m[1], m[2], m[3])),
    (re.compile(r"\b(\d{1,2})[/.](\d{1,2})[/.](\d{4})\b"), lambda m: (m[3], m[2], m[1])),  # day first, like the form
    (re.compile(rf"\b(\d{{1,2}})(?:st|nd|rd|th|er)?\s+(?:of\s+|de\s+)?({_MONTH})\.?\s*,?\s+(\d{{4}})\b"),
     lambda m: (m[3], _MONTHS[m[2]], m[1])),
    (re.compile(rf"\b({_MONTH})\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?\s*,?\s+(\d{{4}})\b"),
     lambda m: (m[3], _MONTHS[m[1]], m[2])),
)
# no year: "17 novembre", "le 17 nov.", "17th of November", "November 17", or a day/month with a slash only after "le", "on", "the" or "du" ("le 17/11")
_PARTIAL_PATTERNS = (
    (re.compile(rf"\b(\d{{1,2}})(?:st|nd|rd|th|er)?\s+(?:of\s+|de\s+)?({_MONTH})(?![a-z])(?!\.?\s*,?\s+\d{{4}})"),
     lambda m: (m[2], m[1])),
    (re.compile(rf"\b({_MONTH})\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?\b(?!\s*,?\s*\d)"), lambda m: (m[1], m[2])),
    (re.compile(r"\b(?:le|on|the|du)\s+(\d{1,2})/(\d{1,2})\b(?![/.]\d)"), lambda m: (m[2], m[1])),
)
_AMOUNT = re.compile(r"(?:€\s*(?P<a>\d[\d\s.,]*\d|\d)|(?P<b>\d[\d\s.,]*\d|\d)\s*(?:€|eur\b|euros?\b))", re.IGNORECASE)
# dirhams (D62): a number then DH / MAD / dirham(s) / the Arabic word, or the Arabic word then a number; "mad" alone is a word
_MAD_AMOUNT = re.compile(r"(?P<b>\d[\d\s.,]*\d|\d)\s*(?:dh|mad|dirhams?|\u062f\u0631\u0647\u0645)(?![^\W\d])"
                         r"|(?<![^\W\d])\u062f\u0631\u0647\u0645\s*(?P<a>\d[\d\s.,]*\d|\d)", re.IGNORECASE)


def _plain(text: str) -> str:
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", text.lower()) if not unicodedata.combining(c))


def parse_spoken_dates(text: str) -> list[dt.date]:
    """Every valid date written in the text, in order of appearance, without duplicates."""
    plain = _plain(text)
    found: list[tuple[int, dt.date]] = []
    for pattern, parts in _DATE_PATTERNS:
        for m in pattern.finditer(plain):
            try:
                year, month, day = (int(x) for x in parts(m))
                found.append((m.start(), dt.date(year, month, day)))
            except ValueError:
                continue
    return list(dict.fromkeys(day for _, day in sorted(found)))


def parse_spoken_day_months(text: str) -> list[tuple[int, int]]:
    """Every `(month, day)` written without a year, in order of appearance, without duplicates."""
    plain = _plain(text)
    found: list[tuple[int, tuple[int, int]]] = []
    for pattern, parts in _PARTIAL_PATTERNS:
        for m in pattern.finditer(plain):
            month, day = parts(m)
            month = _MONTHS.get(month) or int(month)
            try:
                dt.date(2000, month, int(day))  # 2000 is a leap year: 29 February is accepted
            except ValueError:
                continue
            found.append((m.start(), (month, int(day))))
    return list(dict.fromkeys(item for _, item in sorted(found)))


def parse_spoken_amounts(text: str) -> list[float]:
    """Every amount written next to a euro word or sign, in order of appearance, without duplicates."""
    values = []
    for m in _AMOUNT.finditer(text):
        value = parse_amount(m.group("a") or m.group("b"))
        if value is not None:
            values.append(value)
    return list(dict.fromkeys(values))


def parse_spoken_money(text: str) -> list[tuple[float | int, str]]:
    """Every `(amount, currency)` said next to a euro or dirham word, in order, without duplicates (D62)."""
    found = []
    for pattern, currency in ((_AMOUNT, "EUR"), (_MAD_AMOUNT, "MAD")):
        for m in pattern.finditer(text):
            value = parse_amount(m.group("a") or m.group("b"))
            if value is not None:
                found.append((m.start(), (value, currency)))
    return list(dict.fromkeys(item for _, item in sorted(found)))


def transcript_file_transcriber(path: Path) -> str:
    """Stage A engine: the transcript is the text file with the same name next to the audio file."""
    return Path(path).with_suffix(".txt").read_text(encoding="utf-8-sig")


transcript_file_transcriber.engine = "transcript"  # type: ignore[attr-defined]


def default_transcriber() -> Transcriber:
    """The engine chosen by `VERICLAIM_ASR` (default: `transcript`)."""
    name = os.environ.get("VERICLAIM_ASR", "transcript").strip().lower()
    if name == "whisper":
        from vericlaim.extractors.whisper_asr import whisper_transcriber  # stage B
        return whisper_transcriber
    return transcript_file_transcriber


def _fail(state: ErrorState, detail: str) -> tuple[list[Evidence], list[ErrorRecord]]:
    return [], [ErrorRecord(state=state, step=STEP, detail=detail)]


def _check_audio(path: Path) -> Optional[tuple[ErrorState, str]]:
    """None when the file is a readable, non-empty WAV (other formats are left to the engine)."""
    if not path.is_file():
        return ErrorState.EXTRACTION_FAILED, f"audio not found: {path.name}"
    size = path.stat().st_size
    if size == 0:
        return ErrorState.LOW_QUALITY, f"empty audio file: {path.name}"
    if size > MAX_BYTES:
        return ErrorState.LOW_QUALITY, f"audio too large: {path.name}"
    if path.suffix.lower() == ".wav":
        try:
            with wave.open(str(path), "rb") as f:
                # count the frames really present: a header alone can declare frames that are not in the file
                if f.getnframes() == 0 or not f.readframes(1):
                    return ErrorState.LOW_QUALITY, f"audio has no samples: {path.name}"
        except (wave.Error, EOFError, OSError):
            return ErrorState.LOW_QUALITY, f"unreadable audio: {path.name}"
    return None


def extract_audio(path: Path, transcriber: Optional[Transcriber] = None,
                  ref: Optional[str] = None) -> tuple[list[Evidence], list[ErrorRecord]]:
    """Evidences of one voice statement, or an error record. Never raises. `ref` is the path shown as source."""
    path = Path(path)
    name = ref or path.name
    try:
        problem = _check_audio(path)
        if problem:
            return _fail(*problem)
        transcribe = transcriber or default_transcriber()
        engine = getattr(transcribe, "engine", "custom")
        try:
            text = transcribe(path)
        except FileNotFoundError:
            return _fail(ErrorState.EXTRACTION_FAILED, f"no transcript for {path.name} (engine {engine})")
        except Exception as exc:  # a failing engine must not stop the claim
            return _fail(ErrorState.EXTRACTION_FAILED, f"transcription failed ({engine}): {type(exc).__name__}")
        text = " ".join(str(text).split())
        if not text:
            return _fail(ErrorState.LOW_QUALITY, f"no speech recognised in {path.name}")
    except OSError:
        return _fail(ErrorState.LOW_QUALITY, f"unreadable audio: {path.name}")

    def make(evidence_id: str, claim: str, **attributes) -> Evidence:
        return Evidence(evidence_id=evidence_id, source_type="audio", source_ref=f"{name}#transcript", claim=claim,
                        confidence=CONFIDENCE, attributes=attributes)

    evidences = [make("ev-audio-transcript", f'The voice statement says: "{text}"', transcript=text, engine=engine)]
    dates, amounts, sides = parse_spoken_dates(text), parse_spoken_money(text), sorted(sides_in(text))
    full = {(d.month, d.day) for d in dates}
    extra = [dm for dm in parse_spoken_day_months(text) if dm not in full]  # a day and month already given with a year is not another date
    if not dates and len(extra) == 1:
        month, day = extra[0]
        evidences.append(make("ev-audio-date", f"The voice statement gives the day and month {day:02d}/{month:02d} (no year stated).",
                              statement_day=day, statement_month=month, year_reliable=False))
    elif extra:
        dates = dates + [dt.date(1, month, day) for month, day in extra]  # a second, different date: ambiguous, no evidence
    if len(dates) == 1:
        exact = engine == "transcript"  # recognised speech often gets the year wrong (D42): day and month are compared
        note = "" if exact else " (year not reliable: speech recognition)"
        evidences.append(make("ev-audio-date", f"The voice statement gives the date {dates[0].isoformat()}{note}.",
                              statement_date=dates[0].isoformat(), year_reliable=exact))
    if len(amounts) == 1:  # two values or two currencies: no amount, never a guess
        value, currency = amounts[0]
        money = {"amount_eur": value} if currency == "EUR" else {"amount": value, "currency": currency}
        evidences.append(make("ev-audio-amount", f"The voice statement gives the amount {value:g} {currency}.", **money))
    if sides:
        evidences.append(make("ev-audio-side", f"The voice statement names the side: {', '.join(sides)}.", sides=sides))
    return evidences, []
