"""Learned fraud score (offline comparison, not used by the arbiter): features from the evidences, logistic regression.

Features are read from the evidences the pipeline already writes; a value that could not be read is 0 with its own
"not read" flag, never a guess. The model is an L2-penalised logistic regression in numpy (no new dependency), and its
weights are saved as JSON so they can be read and reviewed. Trained on `data/scale-test/` only
(`scripts/fraud_model.py`); see `docs/plans/fraud-graph.md`.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from vericlaim.consistency import AMOUNT_TOLERANCE, attribute, cross_modal, parse_date
from vericlaim.models import Evidence

FEATURES = (
    "amount_log_ratio",        # |log(declared / estimate)|, 0 when either is missing
    "amount_mismatch",         # the two differ by more than the consistency tolerance
    "amount_not_read",         # an estimate is attached but its amount was not read
    "estimate_before_incident",
    "days_after_incident",     # estimate date minus incident date, clipped to [-60, 60], divided by 30
    "late_estimate",           # more than 30 days after the incident
    "date_not_read",           # an estimate is attached but its date was not read
    "no_estimate",             # no estimate evidence at all
    "cross_modal_conflicts",   # side conflicts between form, photo, voice and estimate
    "ring",                    # the ring check linked this claim to past claims
)
LATE_DAYS = 30


def features(evidences: list[Evidence]) -> list[float]:
    """One value per name in FEATURES, in that order."""
    ids = {e.evidence_id for e in evidences}
    has_estimate = any(i.startswith("ev-pdf-estimate") for i in ids)
    declared = attribute(evidences, "ev-form-amount", "amount_eur")
    estimated = attribute(evidences, "ev-pdf-estimate-amount", "amount_eur")
    ratio = abs(math.log(declared / estimated)) if declared and estimated and declared > 0 and estimated > 0 else 0.0
    mismatch = bool(declared and estimated and estimated > 0 and abs(declared - estimated) / estimated > AMOUNT_TOLERANCE)
    incident = parse_date(attribute(evidences, "ev-form-incident-date", "incident_date"))
    estimate_day = parse_date(attribute(evidences, "ev-pdf-estimate-date", "estimate_date"))
    gap = (estimate_day - incident).days if incident and estimate_day else None
    conflicts, _ = cross_modal(evidences)
    return [
        ratio,
        float(mismatch),
        float(has_estimate and estimated is None),
        float(gap is not None and gap < 0),
        max(-60, min(60, gap)) / 30 if gap is not None else 0.0,
        float(gap is not None and gap > LATE_DAYS),
        float(has_estimate and estimate_day is None),
        float(not has_estimate),
        float(len(conflicts)),
        float("ev-network-ring" in ids),
    ]


@dataclass
class Model:
    """Standardisation plus logistic regression weights; `threshold` turns a probability into a flag."""

    mean: list[float]
    scale: list[float]
    weights: list[float]
    bias: float
    threshold: float = 0.5

    def proba(self, x: list[list[float]]) -> list[float]:
        z = (np.asarray(x, dtype=float) - self.mean) / self.scale @ np.asarray(self.weights) + self.bias
        return [float(p) for p in 1 / (1 + np.exp(-z))]

    def save(self, path: Path) -> None:
        payload = {"features": list(FEATURES), "mean": self.mean, "scale": self.scale, "weights": self.weights,
                   "bias": self.bias, "threshold": self.threshold}
        path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> Model:
        d = json.loads(path.read_text(encoding="utf-8"))
        if d["features"] != list(FEATURES):
            raise ValueError(f"{path}: saved for other features, retrain it")
        return cls(d["mean"], d["scale"], d["weights"], d["bias"], d["threshold"])


def train(x: list[list[float]], y: list[int], l2: float = 1.0, steps: int = 2000, lr: float = 0.5) -> Model:
    """Fit by full-batch gradient descent on the mean log loss plus `l2 / n * |w|^2 / 2` (bias not penalised)."""
    a, t = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    mean, scale = a.mean(axis=0), a.std(axis=0)
    scale[scale == 0] = 1.0   # a constant feature stays 0 after scaling
    a = (a - mean) / scale
    w, b, n = np.zeros(a.shape[1]), 0.0, len(t)
    for _ in range(steps):
        p = 1 / (1 + np.exp(-(a @ w + b)))
        w -= lr * (a.T @ (p - t) / n + l2 / n * w)
        b -= lr * float(np.mean(p - t))
    return Model(mean.tolist(), scale.tolist(), w.tolist(), b)
