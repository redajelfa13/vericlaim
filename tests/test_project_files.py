"""The repository ships its checks: CI workflow, local check scripts, and the reproduce scripts."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_ci_runs_ruff_pytest_and_coverage_on_main_and_its_pull_requests():
    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    on = ci.split("jobs:")[0]
    assert "ruff check" in ci and "pytest" in ci and "--cov" in ci
    assert "push:\n    branches: [main]" in on and "pull_request:\n    branches: [main]" in on


def test_local_check_commands_exist_for_linux_and_windows():
    assert "ruff check" in (ROOT / "Makefile").read_text(encoding="utf-8")
    assert "pytest" in (ROOT / "scripts" / "check.sh").read_text(encoding="utf-8")
    assert "pytest" in (ROOT / "scripts" / "check.ps1").read_text(encoding="utf-8")
    dev = (ROOT / "requirements-dev.txt").read_text(encoding="utf-8")
    assert "ruff" in dev and "pytest-cov" in dev


def test_reproduce_scripts_are_dev_only_and_never_touch_the_committed_baseline():
    for name in ("reproduce.sh", "reproduce.ps1"):
        text = (ROOT / "scripts" / name).read_text(encoding="utf-8")
        code = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
        assert "--held-out" not in code and "reports/metrics.json" not in code and "reports\\metrics.json" not in code
        assert "reproduced" in code and "evaluate.py" in code and "export_web_data.py" in code and "build_report.py" in code and "audit_log verify" in code


def test_cards_and_executive_summary_quote_the_measured_numbers():
    import json
    g = json.loads((ROOT / "reports" / "metrics.json").read_text(encoding="utf-8"))["groups"]["held_out_all"]
    route, ms = f"{g['route_accuracy'] * 100:.1f}%", f"{g['latency_ms']['mean']:.1f} ms"
    for name in ("docs/report/executive-summary.md", "docs/MODEL_CARD.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        assert route in text and ms in text and f"{g['n']} of {g['n']}" in text, name
    robustness = json.loads((ROOT / "reports" / "robustness.json").read_text(encoding="utf-8"))
    assert f"{robustness['handled']} of {robustness['n_attacks']}" in (ROOT / "docs/MODEL_CARD.md").read_text(encoding="utf-8")
    for name in ("docs/DATA_CARD.md", "docs/MODEL_CARD.md"):
        assert "synthetic" in (ROOT / name).read_text(encoding="utf-8").lower()


def test_no_personal_university_email_in_the_docs_or_the_report_pdf():
    """Privacy: the team table names people and roles only; the submitted PDF is rebuilt without the addresses."""
    needles = ("eidia", "ueuromed")
    for path in [ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md"))]:
        assert not any(n in path.read_text(encoding="utf-8").lower() for n in needles), path
    from pypdf import PdfReader
    reader = PdfReader(ROOT / "reports" / "VeriClaim_report.pdf")
    text = " ".join(page.extract_text() for page in reader.pages) + str(reader.metadata)
    assert not any(n in text.lower() for n in needles)
