"""The static site for GitHub Pages (scripts/build_pages.py, D59): relative URLs only, Attack lab in replay mode."""
import functools
import http.server
import importlib.util
import json
import threading
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    return _load("build_pages").build(tmp_path_factory.mktemp("pages") / "site")


def test_the_site_is_built_static_and_clean(site):
    html = (site / "index.html").read_text(encoding="utf-8")
    assert 'name="vericlaim-mode" content="static"' in html and "localhost" not in html and "file:" not in html
    assert (site / ".nojekyll").is_file() and (site / "data" / "attack_replay.json").is_file()
    assert _load("build_pages").check(site) == []


def test_the_check_refuses_root_relative_and_local_urls(tmp_path):
    module = _load("build_pages")
    site = module.build(tmp_path / "s")
    (site / "js" / "bad.js").write_text('fetch("/api/attack"); const u = "http://localhost:8000";', encoding="utf-8")
    (site / "css" / "bad.css").write_text('a { background: url(/img/x.png) }', encoding="utf-8")
    problems = module.check(site)
    assert any("bad.js" in p and "fetch" in p for p in problems) and any("localhost" in p for p in problems)
    assert any("bad.css" in p for p in problems)


def test_the_replay_holds_all_48_runs_of_the_real_attack_lab():
    replay = json.loads((ROOT / "web" / "data" / "attack_replay.json").read_text(encoding="utf-8"))
    assert len(replay) == 48 and sum(r["n"] for r in replay.values()) == 230
    assert all(r["before"] and r["n"] == len(r["rows"]) for r in replay.values())  # a run with 0 variants is what the live lab answers too
    assert not any("/home/" in json.dumps(r) or "/tmp" in json.dumps(r) for r in replay.values())  # no path of this machine


def test_the_replay_is_what_the_live_lab_answers(tmp_path):
    module = _load("export_attack_replay")
    live = _load("attack").run_attack("shift_incident_date", "CLM-SYN-001", tmp_path)
    stored = json.loads((ROOT / "web" / "data" / "attack_replay.json").read_text(encoding="utf-8"))
    assert stored["shift_incident_date|CLM-SYN-001"] == json.loads(json.dumps(live)) and module.OUT.is_file()


IDENTITY = {"user.name": "Test Author", "user.email": "author@example.com"}


def _fake_git(monkeypatch, module, push_urls, identity=IDENTITY):
    """Answer `git remote get-url --push R` and `git config KEY` from the given dicts; every other git call runs for real.

    Returns the remotes asked for. CI has no git identity, so the tests supply one.
    """
    real, asked = module.git, []

    def git(*args, cwd):
        if args[:3] == ("remote", "get-url", "--push"):
            asked.append(args[3])
            return push_urls[args[3]]
        if args[0] == "config":
            return identity.get(args[1], "")
        return real(*args, cwd=cwd)

    monkeypatch.setattr(module, "git", git)
    return asked


def test_publish_dry_run_commits_only_the_site(capsys, monkeypatch):
    module = _load("publish_pages")
    _fake_git(monkeypatch, module, {"team": "https://github.com/redajelfa13/vericlaim.git"})
    assert module.main(["--dry-run"]) == 0
    assert "nothing pushed" in capsys.readouterr().out


def test_publish_defaults_to_the_team_remote_and_reads_its_push_url(monkeypatch):
    module = _load("publish_pages")
    asked = _fake_git(monkeypatch, module, {"team": "https://github.com/redajelfa13/vericlaim.git"})
    module.main(["--dry-run"])
    assert asked == ["team"]


def test_publish_commits_with_the_local_git_identity(monkeypatch):
    module = _load("publish_pages")
    _fake_git(monkeypatch, module, {"team": "https://github.com/redajelfa13/vericlaim.git"})
    fake, authors = module.git, []

    def spy(*args, cwd):
        out = fake(*args, cwd=cwd)
        if "commit" in args:
            authors.append(fake("log", "-1", "--format=%an <%ae>", cwd=cwd))
        return out

    monkeypatch.setattr(module, "git", spy)
    assert module.main(["--dry-run"]) == 0
    assert authors == ["Test Author <author@example.com>"]


@pytest.mark.parametrize("missing", ["user.name", "user.email"])
def test_publish_fails_clearly_without_a_git_identity(monkeypatch, missing):
    module = _load("publish_pages")
    _fake_git(monkeypatch, module, {}, {k: v for k, v in IDENTITY.items() if k != missing})
    with pytest.raises(SystemExit, match=f"No git identity: {missing}"):
        module.main(["--dry-run"])


@pytest.mark.parametrize("url", [
    "https://github.com/HANINIMarwa/HackShield-Graduate-Hackathon-2026-Data-AI-Challenge.git",
    "NO_PUSH_TO_AXA_FORK",
])
def test_publish_refuses_the_axa_fork_even_in_dry_run(monkeypatch, url):
    module = _load("publish_pages")
    _fake_git(monkeypatch, module, {"origin": url})
    with pytest.raises(SystemExit, match="REFUSED"):
        module.main(["--remote", "origin", "--dry-run"])


def test_attack_lab_replays_from_a_sub_path_without_any_request_to_a_server(site, tmp_path):
    """Served at /repo-name/ like GitHub Pages: the Attack lab shows the stored result, no /api call, nothing external."""
    pytest.importorskip("playwright.sync_api")
    from playwright.sync_api import sync_playwright
    parent = site.parent / "root"
    parent.mkdir(exist_ok=True)
    link = parent / "repo-name"
    if not link.exists():
        import shutil
        shutil.copytree(site, link)
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(parent))
    handler.func.extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".json": "application/json", ".woff2": "font/woff2", ".mjs": "text/javascript"}
    handler.func.log_message = lambda *a, **k: None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}/repo-name"
    try:
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
            except Exception:
                pytest.skip("Chromium for Playwright is not installed")
            page = browser.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
            requests, errors = [], []
            page.on("request", lambda r: requests.append((r.method, r.url)))
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(f"{base}/index.html#/attack")
            page.wait_for_selector(".attack-result table")
            assert "Replay: stored results of the real pipeline" in page.inner_text(".mode")
            assert "variants handled on CLM-SYN-001" in page.inner_text(".attack-result")
            page.select_option("#claim", "CLM-SYN-003")
            page.wait_for_function("document.querySelector('.attack-result .lead').textContent.includes('CLM-SYN-003')")
            browser.close()
        assert all(m == "GET" for m, _ in requests) and not any("/api/" in u for _, u in requests), requests
        assert all(u.startswith(base) for _, u in requests if not u.startswith(("data:", "blob:"))), [u for _, u in requests if not u.startswith(base)]
        assert not errors, errors
    finally:
        server.shutdown()
        server.server_close()
