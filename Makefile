# Local checks, the same as the CI:  make check   (Linux and macOS; on Windows use scripts\check.ps1)
PYTHON ?= python3
.PHONY: check lint types test
check: lint types test
lint:
	$(PYTHON) -m ruff check .
types:
	$(PYTHON) -m mypy
test:
	$(PYTHON) -m pytest -q -m 'slow or not slow' --cov --cov-report=term --cov-fail-under=90
