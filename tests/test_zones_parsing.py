"""Sides in Darija, Arabic and French, with negation (audit #16, D62). Arabic words are written as escapes."""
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
