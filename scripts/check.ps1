# Lint + types + tests with coverage, the same as the CI (Windows PowerShell). Run: scripts\check.ps1
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
python -m ruff check .
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -m mypy
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -m pytest -q -m 'slow or not slow' --cov --cov-report=term --cov-fail-under=90
exit $LASTEXITCODE
