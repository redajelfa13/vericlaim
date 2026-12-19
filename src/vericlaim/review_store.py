"""Reviewer decisions of the review portal (D28), kept in a local SQLite file (no server, no key).

A reviewer either approves the system's outcome or overrides it; an override needs a reason and must
change the decision or the route. Nothing here changes the arbiter: the original decision is stored
next to the human one so both stay traceable. The file lives outside Git (see .gitignore).
"""
from __future__ import annotations

import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, get_args

from vericlaim.models import Decision, DecisionLabel, Route

DEFAULT_DB = Path("local") / "reviews.sqlite"
DB_ENV = "VERICLAIM_REVIEW_DB"
ACTIONS = ("approve", "override")
DEFAULT_REVIEWER = "reviewer"
MAX_REVIEWER = 60
MAX_REASON = 1000
_SCHEMA = """
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    claim_id TEXT NOT NULL,
    action TEXT NOT NULL,
    reviewer TEXT NOT NULL,
    original_decision TEXT NOT NULL,
    original_route TEXT NOT NULL,
    final_decision TEXT NOT NULL,
    final_route TEXT NOT NULL,
    reason TEXT NOT NULL,
    created_at TEXT NOT NULL,
    review_seconds REAL
)"""
_COLUMNS = ("id", "claim_id", "action", "reviewer", "original_decision", "original_route", "final_decision",
            "final_route", "reason", "created_at", "review_seconds")


@dataclass(frozen=True)
class Review:
    """One human review of one claim."""

    id: int
    claim_id: str
    action: str
    reviewer: str
    original_decision: str
    original_route: str
    final_decision: str
    final_route: str
    reason: str
    created_at: str
    review_seconds: Optional[float] = None  # seconds between opening the claim and saving the review, when the portal measured it


def _write_connection(db_path: Path) -> sqlite3.Connection:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute(_SCHEMA)
    if "review_seconds" not in {row[1] for row in conn.execute("PRAGMA table_info(reviews)")}:  # file made before D53
        conn.execute("ALTER TABLE reviews ADD COLUMN review_seconds REAL")
    return conn


def save_review(db_path: Path, original: Decision, action: str, reviewer: str = DEFAULT_REVIEWER,
                final_decision: Optional[str] = None, final_route: Optional[str] = None, reason: str = "",
                review_seconds: Optional[float] = None) -> Review:
    """Record a review and return it. Raises ValueError for anything that is not a valid review."""
    reason = (reason or "").strip()[:MAX_REASON]
    reviewer = (reviewer or "").strip()
    if "@" in reviewer:  # an e-mail address is personal data: refuse it rather than store it
        raise ValueError("the reviewer id must not contain '@': use a pseudonym, not an e-mail address")
    reviewer = reviewer[:MAX_REVIEWER] or DEFAULT_REVIEWER
    if action not in ACTIONS:
        raise ValueError(f"unknown action '{action}' (expected one of {ACTIONS})")
    if action == "approve":
        final_decision, final_route = original.decision, original.route
    else:
        if final_decision not in get_args(DecisionLabel) or final_route not in get_args(Route):
            raise ValueError("an override needs a valid final decision and route")
        if final_decision == "undetermined" and final_route == "automatic":
            raise ValueError("an 'undetermined' decision cannot be routed 'automatic'")
        if (final_decision, final_route) == (original.decision, original.route):
            raise ValueError("an override must differ from the system's decision or route")
        if not reason:
            raise ValueError("an override needs a reason")
    assert final_decision is not None and final_route is not None  # both branches above set them
    created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    seconds = round(float(review_seconds), 1) if review_seconds is not None and review_seconds >= 0 else None
    with closing(_write_connection(db_path)) as conn, conn:
        cursor = conn.execute(
            "INSERT INTO reviews (claim_id, action, reviewer, original_decision, original_route, final_decision,"
            " final_route, reason, created_at, review_seconds) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (original.claim_id, action, reviewer, original.decision, original.route, final_decision, final_route,
             reason, created, seconds))
        review_id = cursor.lastrowid
    assert review_id is not None  # an INSERT always gives a row id
    return Review(review_id, original.claim_id, action, reviewer, original.decision, original.route,
                  final_decision, final_route, reason, created, seconds)


def _select(db_path: Path, where: str = "", params: tuple = ()) -> list[Review]:
    """Read reviews, newest first; a database that does not exist yet reads as empty (never created by a read)."""
    if not Path(db_path).is_file():
        return []
    with closing(sqlite3.connect(db_path)) as conn:
        have = {row[1] for row in conn.execute("PRAGMA table_info(reviews)")}
        if not have:  # file exists but has no table yet
            return []
        columns = ", ".join(c if c in have else "NULL" for c in _COLUMNS)  # an older file has no review_seconds
        rows = conn.execute(f"SELECT {columns} FROM reviews {where} ORDER BY id DESC", params).fetchall()
    return [Review(*row) for row in rows]


def reviews_for(db_path: Path, claim_id: str) -> list[Review]:
    """All reviews of one claim, newest first."""
    return _select(db_path, "WHERE claim_id = ?", (claim_id,))


def latest_review(db_path: Path, claim_id: str) -> Optional[Review]:
    """The newest review of a claim, or None."""
    reviews = reviews_for(db_path, claim_id)
    return reviews[0] if reviews else None


def latest_reviews(db_path: Path) -> dict[str, Review]:
    """The newest review of every reviewed claim (used by the queue)."""
    latest: dict[str, Review] = {}
    for review in _select(db_path):
        latest.setdefault(review.claim_id, review)
    return latest


def review_metrics(db_path: Path) -> dict:
    """What the reviewers did, for the results page: counts, override rate, and the time they took when measured.

    The override rate is overrides / reviews: it is the share of system outcomes a human changed (a high rate means
    the system is not trusted or not right). Review time is only counted for reviews saved with a measured duration."""
    reviews = _select(db_path)
    n, overrides = len(reviews), sum(1 for r in reviews if r.action == "override")
    seconds = sorted(r.review_seconds for r in reviews if r.review_seconds is not None)
    by_route: dict[str, dict[str, int]] = {}
    for r in reviews:
        slot = by_route.setdefault(r.original_route, {"reviews": 0, "overrides": 0})
        slot["reviews"] += 1
        slot["overrides"] += r.action == "override"
    median = None if not seconds else (seconds[len(seconds) // 2] if len(seconds) % 2 else (seconds[len(seconds) // 2 - 1] + seconds[len(seconds) // 2]) / 2)
    return {"reviews": n, "claims_reviewed": len({r.claim_id for r in reviews}), "approved": n - overrides, "overridden": overrides,
            "override_rate": round(overrides / n, 4) if n else None, "timed_reviews": len(seconds),
            "median_review_seconds": None if median is None else round(median, 1),
            "mean_review_seconds": round(sum(seconds) / len(seconds), 1) if seconds else None, "by_route": by_route}
