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


STARTER_FILES = (
    "BRIEF.md", "COLLABORATION.md", "EVALUATOR_GUIDE.md", "EVALUATION.md", "RESULTS_EXPECTATIONS.md",
    "SUBMISSION.md", "DATASETS.md", "Sinistres_Fraude_VeriClaim_Fiche_Projet_Hackathon 1 1.docx",
)


def test_hackathon_starter_files_live_in_docs_hackathon():
    for name in STARTER_FILES:
        assert (ROOT / "docs" / "hackathon" / name).is_file(), name
        assert not (ROOT / name).exists(), name
    # the starter contract and dataset stay where the code reads them
    assert (ROOT / "contracts" / "evidence-store.schema.json").is_file()
    assert (ROOT / "data" / "synthetic-dataset" / "expected-results.json").is_file()


def test_license_is_mit_for_both_authors():
    text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert text.startswith("MIT License")
    assert "Copyright (c) 2026 Reda Jelfa and Marwa Hanini" in text
    assert "THE SOFTWARE IS PROVIDED \"AS IS\"" in text


def test_notice_credits_the_axa_starter_kit():
    text = (ROOT / "NOTICE").read_text(encoding="utf-8")
    assert ("contracts/ and data/synthetic-dataset/ come from the AXA HackShield Graduate Hackathon 2026 "
            "starter kit (templates and synthetic data) and remain the property of the organizers. "
            "They are included only so the project runs as it was submitted.") in text
    assert "These files are not covered by the MIT licence in LICENSE; their terms are those set by the organizers." in text


def test_relative_markdown_links_point_to_existing_files():
    import re
    import shutil
    import subprocess
    from urllib.parse import unquote

    import pytest
    if shutil.which("git") is None or not (ROOT / ".git").exists():
        pytest.skip("needs a git checkout to list the tracked Markdown files")
    tracked = subprocess.run(["git", "ls-files", "-z", "*.md"], cwd=ROOT, capture_output=True, check=True)
    broken = []
    for rel in filter(None, tracked.stdout.decode("utf-8").split("\0")):
        if rel.startswith("web/vendor/"):
            continue
        path = ROOT / rel
        text = re.sub(r"```.*?```|`[^`\n]*`", "", path.read_text(encoding="utf-8"), flags=re.S)  # code is not a link
        for target in re.findall(r"\]\(<?([^)>\s]+)>?(?:\s+\"[^\"]*\")?\)", text):
            if re.match(r"^[a-z]+:|^#", target):
                continue
            target = unquote(target.split("#")[0])
            if target and not (path.parent / target).exists():
                broken.append(f"{rel} -> {target}")
    assert not broken, broken


def test_only_one_ci_workflow_and_it_runs_on_main():
    assert not (ROOT / "ci" / "github-actions-ci.yml").exists()
    assert "branches: [main]" in (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")


def test_web_data_known_limits_match_decisions_md():
    """The static site shows the known limits of docs/decisions.md word for word."""
    import json
    from vericlaim.cases import known_limits
    data = json.loads((ROOT / "web" / "data" / "vericlaim.json").read_text(encoding="utf-8"))
    assert data["known_limits"] == known_limits()
    js = (ROOT / "web" / "data" / "data.js").read_text(encoding="utf-8")
    assert json.loads(js[js.index("{"):js.rindex("}") + 1])["known_limits"] == known_limits()


def test_no_known_limit_still_says_ci_runs_only_locally():
    from vericlaim.cases import known_limits
    ci = [limit for limit in known_limits() if limit.startswith("CI (D51)")]
    assert ci and "github-actions-ci.yml" not in ci[0] and "pull request" in ci[0]


def test_current_docs_name_the_starter_files_by_their_new_path():
    """README, the top-level docs and the code point to docs/hackathon/. The change log (history) and the
    hackathon report (docs/report/, as submitted at tag v1.0-hackathon) keep the old names."""
    import re
    names = "|".join(re.escape(n) for n in STARTER_FILES if n.endswith(".md"))
    pattern = re.compile(rf"(?<![\w/.-])({names})")
    files = [ROOT / "README.md", *(p for p in (ROOT / "docs").glob("*.md") if p.name != "MODIFICATIONS.md"),
             *(ROOT / "src" / "vericlaim").rglob("*.py"), *(ROOT / "scripts").rglob("*.py"), *(ROOT / "app").rglob("*.py")]
    stale = [f"{p.relative_to(ROOT)}: {m}" for p in files for m in pattern.findall(p.read_text(encoding="utf-8"))]
    assert not stale, stale
