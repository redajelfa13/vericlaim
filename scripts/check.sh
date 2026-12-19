#!/usr/bin/env bash
# Lint + types + tests with coverage, the same as the CI. Run from anywhere: scripts/check.sh
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
"$PY" -m ruff check .
"$PY" -m mypy
"$PY" -m pytest -q -m "slow or not slow" --cov --cov-report=term --cov-fail-under=90
