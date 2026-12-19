"""The web front-end (web/index.html, web/js, web/css): static rules, and real-browser runs when Playwright is installed."""
import importlib.util
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
SOURCES = sorted([*(WEB / "js").glob("*.js"), *(WEB / "css").glob("*.css"), WEB / "index.html"])
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐⬆↔-↪⌀-⏿]")


def test_no_emoji_and_no_html_injection_in_the_front_end():
    assert SOURCES
    for path in SOURCES:
        text = path.read_text(encoding="utf-8")
        assert not EMOJI.search(text), f"emoji or pictograph in {path.name}"
        if path.suffix == ".js":
            assert "innerHTML" not in text and "insertAdjacentHTML" not in text and "eval(" not in text, path.name


def test_every_file_the_page_loads_exists_and_nothing_comes_from_the_network():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    for ref in re.findall(r'(?:src|href)="([^"#:]+)"', html):
        assert (WEB / ref).is_file(), ref
    for path in SOURCES:
        assert not re.search(r"https?://(?!www\.w3\.org|localhost)", path.read_text(encoding="utf-8")), f"remote URL in {path.name}"
    for path in (WEB / "js").glob("*.js"):
        for ref in re.findall(r'(?:from|import\()\s*"(\./[^"]+)"', path.read_text(encoding="utf-8")):
            assert (path.parent / ref).is_file(), f"{path.name} imports {ref}"
    css = "".join(p.read_text(encoding="utf-8") for p in (WEB / "css").glob("*.css"))
    for font in re.findall(r'url\("\.\./([^"]+)"\)', css):
        assert (WEB / font).is_file(), font
    assert (WEB / "fonts" / "geist" / "OFL.txt").is_file()


def test_three_js_is_vendored_and_mapped_for_offline_use():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    mapping = json.loads(re.search(r'<script type="importmap">(.*?)</script>', html, re.S).group(1))["imports"]
    assert (WEB / mapping["three"]).is_file() and (WEB / mapping["three/addons/"] / "OrbitControls.js").is_file()
    assert (WEB / mapping["three/addons/"] / "RoomEnvironment.js").is_file() and (WEB / "vendor" / "three" / "LICENSE").is_file()


def test_opening_from_disk_shows_a_clear_banner_with_the_command():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    assert 'location.protocol === "file:"' in html and "python scripts/serve_web.py" in html and 'role="alert"' in html


def test_the_first_demo_stays_reachable_and_untouched():
    legacy = (WEB / "legacy.html").read_text(encoding="utf-8")
    assert "app.js" in legacy and "styles.css" in legacy and (WEB / "app.js").is_file() and (WEB / "styles.css").is_file()


def test_source_colours_are_the_same_in_css_and_in_the_3d_car():
    css = (WEB / "css" / "tokens.css").read_text(encoding="utf-8")
    car = (WEB / "js" / "car.js").read_text(encoding="utf-8")
    for token, key in (("--src-form", "declared"), ("--src-photo", "photo"), ("--src-voice", "voice"), ("--src-estimate", "estimate")):
        color = re.search(rf"{token}:\s*(#[0-9a-fA-F]{{6}})", css).group(1).lower()
        assert re.search(rf'{key}: "{color}"', car.lower()), f"{key} differs between tokens.css and car.js"


def test_the_network_export_holds_no_pseudonym_or_identifier():
    text = (WEB / "data" / "network.js").read_text(encoding="utf-8")
    assert "pid:" not in text and not re.search(r"\b\d{9,}\b", text)
    data = json.loads(text[text.index("{"):text.rindex("}") + 1])
    assert {e["kind"] for e in data["edges"]} <= {"ring", "household", "single"} and all(set(e) == {"a", "b", "kind", "types"} for e in data["edges"])


def _shots():
    spec = importlib.util.spec_from_file_location("ui_screenshots", ROOT / "scripts" / "ui_screenshots.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _browser_session():
    """(playwright context manager pieces, server, base url) or a skip when Playwright or Chromium is missing."""
    pytest.importorskip("playwright.sync_api")
    from playwright.sync_api import sync_playwright
    shots = _shots()
    server = shots._server()
    return sync_playwright, server, f"http://127.0.0.1:{server.server_address[1]}"


def _run(check, reduced=True):
    sync_playwright, server, base = _browser_session()
    try:
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--autoplay-policy=no-user-gesture-required"])
            except Exception:
                pytest.skip("Chromium for Playwright is not installed")
            page = browser.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="reduce" if reduced else "no-preference")
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            external = []
            page.on("request", lambda r: external.append(r.url) if not r.url.startswith((base, "data:", "blob:")) else None)
            check(page, base)
            assert not external, external
            browser.close()
            assert not errors, errors
    finally:
        server.shutdown()
        server.server_close()


def test_claim_file_in_a_browser_selects_evidence_traces_it_and_plays_the_voice():
    def check(page, base):
        page.goto(f"{base}/index.html#/claim/CLM-DEMO-RING")
        page.wait_for_selector(".stage-canvas canvas", timeout=20000)
        assert "Rule 4 · C-01 + C-04" in page.locator(".rule-line").inner_text()
        assert not re.search(r"fraud_review|human_review|not_covered", page.inner_text("#screen"))
        page.get_by_role("button", name=re.compile("ev-audio-side")).first.click()
        assert "statement.wav" in page.locator(".path li").nth(3).inner_text() and "line 1" in page.locator(".path li").nth(3).inner_text()
        assert page.locator(".trail-row[data-open] .ln.hit").count() == 1
        audio = page.locator(".trail-row[data-open] audio")
        page.wait_for_function("document.querySelector('.trail-row[data-open] audio').duration > 1", timeout=10000)
        audio.evaluate("a => a.play()")
        page.wait_for_function("document.querySelector('.trail-row[data-open] audio').currentTime > 0.2", timeout=10000)
        assert "<svg" not in page.inner_text("#screen")
    _run(check)


def test_every_page_renders_and_the_threshold_slider_is_only_a_reading_aid():
    def check(page, base):
        page.goto(f"{base}/index.html#/claims")
        assert page.locator(".ledger tbody tr").count() == 6
        page.goto(f"{base}/index.html#/results")
        page.wait_for_selector(".strip, .chart, .kpis")
        before = page.locator(".readout").inner_text()
        page.locator("#thr").fill("0.3")
        assert page.locator(".readout").inner_text() != before and "official threshold 0.5" in page.inner_text("#thr-note").lower()
        page.get_by_role("button", name="Dev").click()
        assert "not independent" in page.inner_text(".set-note").lower()
        page.goto(f"{base}/index.html#/rings")
        page.wait_for_selector(".ring-stage canvas", timeout=20000)
        page.get_by_role("button", name=re.compile("Ring A")).click()
        page.get_by_label("Show decoys").check()
        assert page.locator(".decoy-list").is_visible() and "not independent" in page.inner_text("#screen").lower()
        page.goto(f"{base}/index.html#/attack")
        page.get_by_role("button", name="Run attack").click()
        page.wait_for_selector(".attack-result .ledger", timeout=60000)
        assert "Live" in page.inner_text(".mode")   # the test server is scripts/serve_web.py's handler
    _run(check)


def test_ledger_tables_stack_into_labelled_cards_on_a_phone_and_never_scroll_sideways():
    def check(page, base):
        page.set_viewport_size({"width": 375, "height": 812})
        page.goto(f"{base}/index.html#/claims")
        page.wait_for_selector(".ledger tbody tr")
        first = page.locator(".ledger tbody tr").first.locator("td")
        assert first.nth(1).get_attribute("data-label") == "Decision" and first.nth(7).get_attribute("data-label") == "Time"
        assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
        assert page.evaluate("document.querySelector('.table-wrap').scrollWidth <= document.querySelector('.table-wrap').clientWidth")
        page.goto(f"{base}/index.html#/claim/CLM-DEMO-RING")
        page.wait_for_selector(".stage-bar p")
        assert page.locator(".stage-bar p").bounding_box()["width"] > 250   # the car hint is not squeezed beside the buttons
        page.goto(f"{base}/index.html#/attack")
        page.get_by_role("button", name="Run attack").click()
        page.wait_for_selector(".attack-result .ledger", timeout=60000)
        assert page.evaluate("document.querySelector('.attack-result').scrollWidth <= document.querySelector('.attack-result').clientWidth")
    _run(check)


HEADLINES = {
    "CLM-SYN-001": ("Covered: 1,550 EUR after the 300 EUR deductible.", "side not stated"),
    "CLM-SYN-002": ("Needs a person: a required document is missing or unusable.", None),
    "CLM-SYN-003": ("Held for fraud review", None),
    "CLM-SYN-004": ("Not covered:", None),
    "CLM-DEMO-001": ("Needs a person: a required document is missing or unusable.", None),
    "CLM-DEMO-RING": ("Held for fraud review: the form says right, the photo shows front-left, and the claimant is linked to 3 past claims.", None),
}


def test_the_headline_matches_the_outcome_of_each_of_the_six_claims():
    def check(page, base):
        for claim_id, (headline, chip) in HEADLINES.items():
            page.goto(f"{base}/index.html#/claim/{claim_id}")
            page.wait_for_selector(".verdict")
            text = page.inner_text(".verdict")
            assert text.startswith(headline), (claim_id, text)
            if claim_id == "CLM-SYN-001":
                assert "All sources agree" in text and "Held" not in text
                chips = " ".join(page.inner_text(".disagree").split())
                assert "Form: side not stated" in chips and "Form: a " not in chips
        page.goto(f"{base}/index.html#/claims")
        assert "Not set" not in page.inner_text(".ledger") and "—" in page.inner_text(".ledger")
    _run(check)


def test_the_attack_lab_never_shows_an_empty_result_and_every_attack_shows_its_count():
    def check(page, base):
        page.goto(f"{base}/index.html#/attack")
        page.wait_for_selector(".attack-result .ledger", timeout=60000)
        assert page.locator(".attack-item[aria-checked='true']").inner_text().startswith("Hidden instruction in the estimate")
        assert page.locator("#claim").input_value() == "CLM-SYN-001"
        counts = page.locator(".attack-item .count").all_inner_texts()
        assert len(counts) == 12 and all(re.fullmatch(r"\d+/\d+ handled", c) for c in counts)
    _run(check)


def test_picking_a_ring_flies_there_and_names_its_members():
    def check(page, base):
        page.goto(f"{base}/index.html#/rings")
        page.wait_for_selector(".ring-stage canvas", timeout=20000)
        page.get_by_role("button", name=re.compile("Ring A")).click()
        panel = page.inner_text(".ring-panel")
        assert "Every pair of them shares bank account + phone" in panel and "CLM-DEMO-RING" in panel
    _run(check)


def test_every_impact_number_names_its_origin_and_the_public_figure_has_a_source():
    text = (WEB / "data" / "impact.js").read_text(encoding="utf-8")
    assert 'kind: "assumption"' in text and 'url: "https://' in text and "caveat:" in text
    js = (WEB / "js" / "impact.js").read_text(encoding="utf-8")
    assert js.count("tag(") >= 7 and "held_out_all" in js   # each figure carries Measured / Assumption / Vendor claim


def test_impact_page_shows_measured_numbers_and_the_switch_changes_the_hours():
    def check(page, base):
        page.goto(f"{base}/index.html#/impact")
        page.wait_for_selector(".impact-out .kpi")
        assert page.locator(".origin").count() >= 7 and "232 hours" in page.inner_text(".impact-out")
        page.get_by_role("button", name="10 min").click()
        assert "77 hours" in page.inner_text(".impact-out")
        assert page.locator("a[href^='https://gennexa.ai']").count() == 1
    _run(check)


def test_polish_results_rows_wording_and_thumbnails():
    def check(page, base):
        page.goto(f"{base}/index.html#/results")
        page.wait_for_selector(".kpis")
        text = page.inner_text("#screen")
        for label in ("Decision accuracy", "Route accuracy", "Fraud F1 @0.3", "Fraud recall @0.5", "Required clauses cited", "Multimodal checks and safety", "Photo contradictions caught", "Voice contradictions caught", "Attacks handled"):
            assert label in text, label
        page.goto(f"{base}/index.html#/claim/CLM-DEMO-RING")
        page.wait_for_selector(".trail-list")
        body = page.inner_text("#screen")
        assert "names the left side" in body and "side: left, side" not in body and "(front/left/side)" not in body
        page.get_by_role("button", name=re.compile("ev-photo-left-side")).first.click()
        assert page.locator(".trail-row[data-open] img.thumb").evaluate("i => i.getBoundingClientRect().width") >= 200
        page.goto(f"{base}/index.html#/attack")
        page.wait_for_selector(".attack-result .ledger", timeout=60000)
        head = page.inner_text(".attack-result thead")
        assert "What the pipeline did" in head and "Why" not in head
    _run(check)


def test_results_page_shows_the_second_ring_set_next_to_the_dev_one():
    def check(page, base):
        page.goto(f"{base}/index.html#/results")
        page.wait_for_selector(".kpis")
        cards = [" ".join(t.split()) for t in page.locator(".kpi").all_inner_texts()]
        dev = next(c for c in cards if "Dev set (rule author's history)" in c)
        second = next(c for c in cards if "Second ring set (42 claims, by the team: Reda, Marwa)" in c)
        assert "3 of 3 rings" in dev and "precision 100.0%, recall 100.0%" in dev
        assert "2 of 3 rings" in second and "precision 57.1%, recall 66.7%" in second
        assert "until a separate set is tested" not in page.inner_text("#screen")
    _run(check)


def test_letter_can_be_switched_to_french():
    def check(page, base):
        page.goto(f"{base}/index.html#/claim/CLM-SYN-001")
        page.wait_for_selector("details.fold")
        page.locator("details.fold summary", has_text="Letter draft").click()
        assert "Dear policyholder" in page.inner_text("pre.letter")
        page.get_by_role("button", name="Français").click()
        french = page.inner_text("pre.letter")
        assert "Madame, Monsieur" in french and "Dear" not in french
        assert page.locator("pre.letter").get_attribute("lang") == "fr"
        page.get_by_role("button", name="English").click()
        assert "Dear policyholder" in page.inner_text("pre.letter")
    _run(check)


def test_story_facts_come_from_the_exported_data_and_state_the_contradiction():
    """The landing story reads the sides from the data: form right, photo and estimate front-left, voice left."""
    assert "read from its transcript file by default" in (WEB.parent / "scripts" / "export_web_data.py").read_text(encoding="utf-8")
    data = json.loads((WEB / "data" / "vericlaim.json").read_text(encoding="utf-8"))
    zones = next(c for c in data["claims"] if c["claim_id"] == "CLM-DEMO-RING")["zones"]
    named = lambda sides: sorted(set(sides) - {"side"})
    assert named(zones["declared"]["sides"]) == ["right"] and named(zones["voice"]["sides"]) == ["left"]
    assert named(zones["estimate"]["sides"]) == ["front", "left"] and named(zones["photos"][0]["sides"]) == ["front", "left"]
    story = (WEB / "js" / "story" / "story.js").read_text(encoding="utf-8")
    assert "0.90" not in story and "CLM-HIS" not in story and "1850" not in story  # no value typed in the code


def test_story_car_model_is_small_enough_and_credited():
    credits = (WEB.parent / "docs" / "THIRD_PARTY.md").read_text(encoding="utf-8")
    assert [p.name for p in (WEB / "assets" / "car").iterdir()] == ["CarConcept.glb"]   # one car on every page (landing and claim file)
    assert (WEB / "assets" / "car" / "CarConcept.glb").stat().st_size <= 2 * 1024 * 1024   # it was 11.8 MB before the meshopt/WebP pass
    assert "CarConcept.glb" in credits
    assert "CC BY 4.0" in credits and "Eric Chadwick" in credits and "CC0" in credits and "GSAP" in credits
    # the landing car is meshopt-compressed: it must keep the wheel nodes the page rigs the car from, and the loader needs the decoder
    import struct
    blob = (WEB / "assets" / "car" / "CarConcept.glb").read_bytes()
    gltf = json.loads(blob[20:20 + struct.unpack("<I", blob[12:16])[0]])
    assert {"WheelFrontL", "WheelFrontR", "WheelRearL", "WheelRearR"} <= {n.get("name") for n in gltf["nodes"]}
    assert "EXT_meshopt_compression" in gltf["extensionsRequired"] and (WEB / "vendor" / "three" / "libs" / "meshopt_decoder.module.js").is_file()
    assert "setMeshoptDecoder(MeshoptDecoder)" in (WEB / "js" / "story" / "hero.js").read_text(encoding="utf-8")
    assert "setMeshoptDecoder(MeshoptDecoder)" in (WEB / "js" / "car.js").read_text(encoding="utf-8")   # the claim page loads the same file


def test_landing_story_reduced_motion_is_a_static_page_that_opens_the_app():
    def check(page, base):
        page.goto(f"{base}/index.html#/")
        page.wait_for_function("window.__story && window.__story.ready")
        text = page.inner_text("#landing")
        for expected in ("Every decision, traced to its proof.", "Hit on the right side", "Says the left side", "0.90", "64.0%", "46.4%", "50.4%", "64.8%", "0%", "22.2%", "0.471", "0.168", "Rules engine evaluated on 125 new synthetic claims"):
            assert expected in text, expected
        assert "fraud review" in text.lower() and page.locator(".app").is_hidden()
        page.get_by_role("link", name="Open the claims desk").last.click()
        page.wait_for_selector(".app")
        assert page.locator("#landing").is_hidden() and "Claims" in page.inner_text(".nav")
        page.go_back()
        page.wait_for_function("window.__story && window.__story.ready")
    _run(check)


@pytest.mark.slow
def test_landing_story_animates_on_scroll_without_errors():
    def check(page, base):
        page.goto(f"{base}/index.html#/")
        page.wait_for_function("window.__story && window.__story.ready && !window.__story.reduced", timeout=60000)
        height = page.evaluate("document.documentElement.scrollHeight - innerHeight")
        assert height > 4 * 900
        page.evaluate(f"window.scrollTo(0, {height * 0.62})")
        page.wait_for_timeout(1500)
        assert page.locator(".s-cap h2", has_text="A score, not a verdict").evaluate("e => getComputedStyle(e.parentElement).opacity") != "0"
        page.evaluate(f"window.scrollTo(0, {height})")
        page.wait_for_timeout(1500)
        assert "22.2%" in page.inner_text(".s-vs") and "Fraud review" not in page.inner_text(".s-end")
        assert page.locator(".s-vs td.best").all_inner_texts() == ["64.0%\nbetter", "64.8%\nbetter", "22.2%\nbetter"]   # the LLM's wins are marked too
    _run(check, reduced=False)


def test_claim_file_shows_the_audit_trail():
    def check(page, base):
        page.goto(f"{base}/index.html#/claim/CLM-SYN-001")
        page.wait_for_selector("details.fold", timeout=30000)
        page.locator("details.fold summary", has_text="Audit trail").click()
        page.wait_for_function("document.querySelector('.audit-dl')?.innerText.includes('Intact')", timeout=30000)   # the chain is checked after the page is drawn
        text = page.inner_text(".audit-dl")
        assert "Entry hash" in text and "start of the log" in text
        assert "Intact" in page.inner_text(".audit-dl") and "audit_log verify" in page.inner_text("#screen")
    _run(check)


def test_results_page_shows_reviewer_activity_from_the_review_store():
    def check(page, base):
        page.goto(f"{base}/index.html#/results")
        page.wait_for_selector(".kpis")
        text = page.inner_text("#screen")
        assert "What the human reviewers did" in text
        assert "Reviews saved" in text or "No review has been saved yet" in text
        if "Reviews saved" in text:
            assert "Outcomes changed by a person" in text and "Median review time" in text
    _run(check)


def test_three_js_shadow_maps_use_a_type_that_does_not_warn():
    """B7: PCFSoftShadowMap is deprecated in the vendored three.js (console warning)."""
    for name in ("js/car.js", "js/story/hero.js"):
        text = (WEB / name).read_text(encoding="utf-8")
        assert "PCFSoftShadowMap" not in text and "PCFShadowMap" in text, name


def test_scroll_cue_is_outside_the_animated_hero():
    """The fixed cue sat inside the transformed hero, so it was placed relative to the hero, between headline and subtitle."""
    story = (WEB / "js" / "story" / "story.js").read_text(encoding="utf-8")
    hero_line = next(line for line in story.splitlines() if 'class: "s-hero"' in line)
    assert "s-hint" not in hero_line and 'class: "s-hint"' in story
    css = (WEB / "css" / "story.css").read_text(encoding="utf-8")
    assert re.search(r"\.s-hint \{[^}]*position: fixed[^}]*bottom:", css)


def test_a_slow_page_never_draws_over_a_newer_navigation():
    """B1: a page still loading (claim.js delayed) must not draw or set the breadcrumb after the user went to another page."""
    def check(page, base):
        page.route("**/js/claim.js", lambda route: (page.wait_for_timeout(1500), route.continue_()))
        page.goto(f"{base}/index.html#/claims")
        page.wait_for_selector("#screen *")
        page.evaluate("() => { location.hash = '#/claim/CLM-SYN-002'; }")   # slow: its module is delayed
        page.evaluate("() => { location.hash = '#/impact'; }")              # fast: the last click
        page.wait_for_timeout(3000)
        assert page.locator(".verdict").count() == 0
        assert "CLM-SYN-002" not in page.inner_text("#crumbs")
    _run(check)


def test_results_page_shows_the_optional_ocr_measurement():
    def check(page, base):
        page.goto(f"{base}/index.html#/results")
        page.wait_for_selector(".kpis")
        text = page.inner_text("#screen")
        assert "Scanned estimates (OCR, optional)" in text and "Off by default" in text and "Tiny synthetic sample" in text
    _run(check)


def test_results_page_shows_the_real_photo_metrics_and_no_photo():
    def check(page, base):
        page.goto(f"{base}/index.html#/results")
        page.wait_for_selector(".kpis")
        text = page.inner_text("#screen")
        assert "Real photos (experimental detector, off by default)" in text and "never changes a decision" in text
        assert "now a YOLOv8s" in text and "mAP50 0.47" in text
        assert page.locator("#screen img[src*='vehide']").count() == 0
    _run(check)


def _filled(page, claim_id):
    """The claim page for `claim_id` is drawn: title, a 3D canvas with pixels, and the evidence trail."""
    page.wait_for_selector(".stage-canvas canvas", timeout=90000)
    page.wait_for_function("document.getElementById('screen').innerText.length > 800", timeout=60000)
    assert claim_id in page.locator("#screen h1").first.inner_text()
    assert page.locator("#landing").is_hidden() and page.locator("#screen").bounding_box()["height"] > 400
    assert page.locator(".stage-canvas canvas").bounding_box()["height"] > 200


def _from_landing(page, base, claim_id, scroll=0.42):
    """The jury path: open the landing, scroll into the story, click "Open the claims desk", then open a claim."""
    page.goto(f"{base}/index.html#/")
    page.wait_for_selector("#landing .s-hero", timeout=40000)
    page.wait_for_function("window.__story && window.__story.ready", timeout=40000)
    height = page.evaluate("document.documentElement.scrollHeight - innerHeight")
    page.evaluate(f"window.scrollTo(0, {int(height * scroll)})")
    page.wait_for_timeout(800)
    # a DOM click on the real link (same hashchange as a user click): Playwright's own click waits for the page to paint stable
    # frames, which a slow software-GL runner (CI) starves while the landing's WebGL scene is rendering
    page.evaluate("document.querySelector('.s-open').click()")
    page.wait_for_selector("#screen table, #screen .queue, #screen h1", timeout=60000)
    page.evaluate(f"location.hash = '#/claim/{claim_id}'")
    _filled(page, claim_id)


@pytest.mark.slow
@pytest.mark.parametrize("claim_id", ["CLM-DEMO-RING", "CLM-SYN-001"])
def test_claim_page_is_drawn_when_reached_from_the_animated_landing_through_the_desk(claim_id):
    _run(lambda page, base: _from_landing(page, base, claim_id), reduced=False)


@pytest.mark.slow
def test_landing_then_desk_then_claim_then_back_then_claim_again():
    def check(page, base):
        _from_landing(page, base, "CLM-DEMO-RING")
        page.go_back()
        page.wait_for_selector("#screen h1", timeout=20000)
        assert page.locator("#screen .stage-canvas").count() == 0
        page.evaluate("location.hash = '#/claim/CLM-SYN-001'")
        _filled(page, "CLM-SYN-001")
        page.evaluate("location.hash = '#/'")                      # and all the way back to the landing, then in again
        page.wait_for_selector("#landing .s-hero", timeout=40000)
        page.evaluate("location.hash = '#/claim/CLM-DEMO-RING'")
        _filled(page, "CLM-DEMO-RING")
    _run(check, reduced=False)


def test_a_page_module_that_fails_to_load_shows_a_message_not_a_blank_screen():
    def check(page, base):
        page.route("**/js/car.js", lambda route: route.fulfill(status=404, body="missing"))
        page.goto(f"{base}/index.html#/claim/CLM-DEMO-RING")
        page.wait_for_function("document.getElementById('screen').innerText.includes('could not be loaded')", timeout=15000)
        page.evaluate("location.hash = '#/results'")                # the app still works afterwards
        page.wait_for_selector("#screen h1", timeout=15000)
    sync_playwright, server, base = _browser_session()
    try:
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
            except Exception:
                pytest.skip("Chromium for Playwright is not installed")
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            check(page, base)
            browser.close()
    finally:
        server.shutdown()
        server.server_close()


def test_photo_evidence_is_labelled_honestly_everywhere():
    """The photo is a synthetic drawing (shapes + caption); real photos need the optional detector. Never "read from the photo"."""
    label = "Synthetic drawing: damage measured from the shapes, side read from the drawing's caption. Real photos: optional experimental YOLO detector (mAP50 0.47 on test photos), off by default"
    for rel in ("web/js/story/story.js", "web/js/claim.js", "README.md"):
        text = (WEB.parent / rel).read_text(encoding="utf-8")
        assert label.lower() in text.lower() and "read from the photo" not in text.lower(), rel
    card = (WEB.parent / "docs" / "MODEL_CARD.md").read_text(encoding="utf-8")
    assert "Real photos: optional experimental YOLO detector (mAP50 0.47 on test photos), off by default" in card


def test_voice_evidence_is_labelled_honestly_everywhere():
    """By default the voice text comes from statement.txt, not from the audio: the UI and the docs must say so."""
    label = "Voice note: read from its transcript file by default. Whisper speech-to-text is optional (tested on 2 synthetic French clips, WER 0.29)"
    for rel in ("web/js/claim.js", "docs/MODEL_CARD.md"):
        assert label in (WEB.parent / rel).read_text(encoding="utf-8"), rel
    readme = " ".join((WEB.parent / "README.md").read_text(encoding="utf-8").replace("**", "").split())
    assert label in readme
    assert "read from its transcript file by default" in (WEB.parent / "scripts" / "export_web_data.py").read_text(encoding="utf-8")
    data = json.loads((WEB / "data" / "vericlaim.json").read_text(encoding="utf-8"))
    voices = [c["media"]["voice"] for c in data["claims"] if c["media"].get("voice")]
    assert voices and all(v["note"].startswith(label) for v in voices if v["engine"] == "transcript")
    assert "S.voice.note" in (WEB / "js" / "story" / "story.js").read_text(encoding="utf-8")


def test_metrics_lead_with_honest_numbers_and_the_second_ring_set():
    """README leads with v2; v1 (56 frozen claims) keeps its four numbers side by side; rings: second set before dev."""
    reports = WEB.parent / "reports"
    group = json.loads((reports / "metrics.json").read_text(encoding="utf-8"))["groups"]["held_out_all"]
    ring = json.loads((reports / "ring_metrics_independent.json").read_text(encoding="utf-8"))["claim_level"]
    pct = lambda v: f"{v * 100:.1f}"  # noqa: E731
    headline = [pct(group["route_accuracy"]), pct(group["fraud"]["thresholds"]["0.3"]["f1"]), pct(group["fraud"]["thresholds"]["0.5"]["recall"])]
    rings = [pct(ring["precision"]), pct(ring["recall"])]
    for rel in ("README.md", "docs/MODEL_CARD.md"):
        text = (WEB.parent / rel).read_text(encoding="utf-8")
        assert "Rules engine evaluated on 56 frozen synthetic claims" in text, rel
        assert all(n in text for n in headline + rings), rel
        assert text.index("Second ring set") < text.index("Dev set") if rel == "README.md" else text.index("second ring set first") < text.index("Dev set"), rel
    readme = (WEB.parent / "README.md").read_text(encoding="utf-8")
    assert readme.index("125 new synthetic claims") < readme.index("56 frozen synthetic claims")
    story = (WEB / "js" / "story" / "story.js").read_text(encoding="utf-8")
    assert "Rules engine evaluated on" in story and "fraud recall @0.5" in story and "D.eval_v2" in story   # the landing shows the v2 comparison
    results = (WEB / "js" / "results.js").read_text(encoding="utf-8")
    assert "Rules engine evaluated on" in results and results.index("Second ring set") < results.index("Dev set")

