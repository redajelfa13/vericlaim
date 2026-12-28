"""Sides in Darija, Arabic and French, with negation (audit #16, D63). Arabic words are written as escapes."""
import pytest

from vericlaim import zones
from vericlaim.zones import sides_in

ARABIC = {"left": "\u0627\u0644\u064a\u0633\u0627\u0631", "right": "\u0627\u0644\u064a\u0645\u064a\u0646",
          "front": "\u0627\u0644\u0642\u062f\u0627\u0645", "rear": "\u0627\u0644\u0644\u0648\u0631"}
HIT_ME_FROM = "\u0636\u0631\u0628\u0648\u0646\u064a \u0645\u0646 "  # "they hit me from "


@pytest.mark.parametrize("name,code_points", [
    ("left", [0x627, 0x644, 0x64A, 0x633, 0x627, 0x631]),
    ("right", [0x627, 0x644, 0x64A, 0x645, 0x64A, 0x646]),
    ("front", [0x627, 0x644, 0x642, 0x62F, 0x627, 0x645]),
    ("rear", [0x627, 0x644, 0x644, 0x648, 0x631]),
    ("dirham", [0x62F, 0x631, 0x647, 0x645]),
    ("machi", [0x645, 0x627, 0x634, 0x64A]),
    ("ma", [0x645, 0x627]),
])
def test_arabic_words_have_the_exact_code_points(name, code_points):
    assert [ord(c) for c in zones.ARABIC_WORDS[name]] == code_points


@pytest.mark.parametrize("side", ["left", "right", "front", "rear"])
def test_arabic_side_word(side):
    assert sides_in(HIT_ME_FROM + ARABIC[side]) == {side}


def test_real_arabic_sentence_gives_left():
    assert sides_in(HIT_ME_FROM + ARABIC["left"]) == {"left"}


@pytest.mark.parametrize("word", ["lisr", "lisser", "l'isar", "lysar"])
def test_darija_left_family(word):
    assert sides_in(f"drbni men {word}") == {"left"}


@pytest.mark.parametrize("word", ["limn", "limen", "l'imin"])
def test_darija_right_family(word):
    assert sides_in(f"drbni men {word}") == {"right"}


@pytest.mark.parametrize("word", ["9ddam", "qddam", "gddam"])
def test_darija_front_family(word):
    assert sides_in(f"drbni men {word}") == {"front"}


@pytest.mark.parametrize("word", ["lour", "lor", "l'lour"])
def test_darija_rear_family(word):
    assert sides_in(f"drbni men {word}") == {"rear"}


def test_typographic_apostrophe_reads_like_a_plain_one():
    assert sides_in("men l\u2019isar") == {"left"} and sides_in("l\u2019lour") == {"rear"}


def test_side_words_inside_other_words_are_ignored():
    assert sides_in("color lors lisrine limnade") == frozenset()


def test_darija_in_capitals():
    assert sides_in("LISR") == {"left"}


def test_source_files_hold_arabic_only_as_escapes():
    """Right-to-left text shows reversed in some editors and terminals: the code keeps it as \\u escapes."""
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    for path in (root / "src" / "vericlaim" / "zones.py", Path(__file__)):
        assert path.read_bytes().isascii(), path


MACHI = "\u0645\u0627\u0634\u064a"
MA = "\u0645\u0627"


@pytest.mark.parametrize("text", [
    "not the left side", "pas \u00e0 gauche", "pas du c\u00f4t\u00e9 gauche",
    "machi lisr", "mashi lisr", "mchi lisr", "machy lisr",
])
def test_negated_side_gives_no_side(text):
    assert "left" not in sides_in(text)


def test_arabic_machi_negation_gives_no_side():
    assert sides_in(MACHI + " " + ARABIC["left"]) == frozenset()


def test_arabic_ma_negation_gives_no_side():
    assert sides_in(MA + " " + ARABIC["left"]) == frozenset()


def test_only_the_negated_side_is_removed():
    assert sides_in("machi lisr, limn") == {"right"}
    assert sides_in("pas \u00e0 gauche mais \u00e0 droite") == {"right"}


def test_side_both_negated_and_affirmed_gives_no_side_at_all():
    assert sides_in("pas \u00e0 gauche ... choc \u00e0 gauche, avant") == frozenset()


def test_negation_stops_at_punctuation_including_the_arabic_question_mark():
    what_happened = MA + " \u0648\u0642\u0639\u061f "  # "what happened?"
    assert sides_in(what_happened + HIT_ME_FROM + ARABIC["left"]) == {"left"}


def test_negation_stops_at_the_arabic_comma():
    assert sides_in(MACHI + " " + ARABIC["left"] + "\u060c " + ARABIC["right"]) == {"right"}


def test_negation_more_than_two_words_away_does_not_apply():
    assert sides_in("pas de souci le choc est a gauche") == {"left"}


def test_no_is_not_a_negation_word():
    assert sides_in("no notable damage (front)") == {"front"}


@pytest.mark.parametrize("text,expected", [
    ("Car not drivable after rear impact", {"rear"}),
    ("airbag did not deploy left door dented", {"left"}),
    ("Il ne m'a pas vu \u00e0 droite", {"right"}),
    ("not left but right", {"right"}),
    ("pas gauche mais droite", {"right"}),
])
def test_a_negated_verb_does_not_cancel_the_side_after_it(text, expected):
    """Only small linking words may stand between the negation and the side: losing a stated side would hide a conflict."""
    assert sides_in(text) == expected


@pytest.mark.parametrize("text", ["pas de gauche", "n'est pas \u00e0 gauche", "machi f lisr", "is not on the left"])
def test_negation_reaches_over_linking_words(text):
    assert "left" not in sides_in(text)


@pytest.mark.parametrize("text", ["pas avant gauche", "not the front left", "pas l'avant gauche", "machi 9ddam lisr"])
def test_negation_covers_every_side_word_of_a_two_word_zone(text):
    """Side words between the negation and the side do not use up the window: the whole zone is negated (review fix)."""
    assert sides_in(text) == frozenset()


def test_negated_side_then_side_word_gives_no_side():
    assert sides_in("not on the left side") == frozenset()


def test_stated_two_word_zone_is_unchanged():
    assert sides_in("aile avant gauche") == {"front", "left"}


@pytest.mark.parametrize("text,side", [
    ("choc c\u00f4t\u00e9 gauche, pas c\u00f4t\u00e9 droit", "left"),
    ("pas du c\u00f4t\u00e9 droit mais du c\u00f4t\u00e9 gauche", "left"),
    ("hit on the left side, not the right side", "left"),
    ("not on the right side, on the left side", "left"),
])
def test_the_word_side_is_never_a_contradiction_by_itself(text, side):
    """"cote" / "side" names no side: negated once and stated once, it must not erase the side that is stated."""
    assert sides_in(text) == {side, "side"}


@pytest.mark.parametrize("text,expected", [
    ("Il n'avait pas le droit de passer, choc \u00e0 droite.", {"right"}),
    ("Il n'a pas le droit de tourner, choc \u00e0 gauche.", {"left"}),
    ("Il n'avait pas droit \u00e0 la priorit\u00e9, choc \u00e0 droite.", {"right"}),
    ("Il n'avait pas le droit de passer.", set()),
])
def test_pas_le_droit_is_a_permission_not_a_side(text, expected):
    assert sides_in(text) == expected


@pytest.mark.parametrize("text", ["pas le c\u00f4t\u00e9 droit", "pas l'avant droit", "pas \u00e0 droite"])
def test_a_negated_right_side_is_still_negated(text):
    assert sides_in(text) == frozenset()


def test_pas_le_droit_does_not_hide_a_photo_conflict():
    """CLM-SYN-001 (left damage in the photo) declared on the right must not be accepted automatically."""
    import copy
    import json
    from pathlib import Path

    from vericlaim.models import Policy
    from vericlaim.pipeline import process_claim
    base = Path(__file__).resolve().parents[1] / "data" / "synthetic-dataset"
    claims = json.loads((base / "claims.json").read_text(encoding="utf-8"))
    policies = json.loads((base / "policies.json").read_text(encoding="utf-8"))
    claims = claims["claims"] if isinstance(claims, dict) else claims
    policies = policies["policies"] if isinstance(policies, dict) else policies
    claim = copy.deepcopy(next(c for c in claims if c["claim_id"] == "CLM-SYN-001"))
    claim["incident"]["description"] = "Il n'avait pas le droit de passer, choc \u00e0 droite."
    decision = process_claim(claim, [Policy.model_validate(p) for p in policies], base).to_json_dict()["decision"]
    assert (decision["decision"], decision["route"]) == ("undetermined", "fraud_review")
