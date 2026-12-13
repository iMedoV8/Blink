"""Offline presentation contract for spec 031."""

import json
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

DECK = Path(__file__).resolve().parents[2] / "presentation"


def slides():
    source = (DECK / "content/slides.js").read_text(encoding="utf-8")
    return json.loads(source.strip().removeprefix("window.BLINK_SLIDES = ").removesuffix(";"))


def test_slide_ids_are_unique_and_registered_once():
    ids = [slide["id"] for slide in slides()]
    assert len(ids) == len(set(ids))
    registrations = []
    for path in (DECK / "slides").glob("*.js"):
        registrations.extend(
            re.findall(r"""BLINK\.def\(\s*['"]([^'"]+)['"]""", path.read_text(encoding="utf-8"))
        )
    assert Counter(registrations) == Counter(ids)


def test_slide_list_has_22_main_and_8_backup_slides():
    assert Counter(s.get("backup", False) for s in slides()) == {False: 22, True: 8}


def test_four_speaker_budgets_total_14_to_20_minutes():
    budgets = Counter()
    for slide in slides():
        if not slide.get("backup"):
            budgets[slide["speaker"]] += slide["minutes"]
    assert set(budgets) == {"Ahmed", "Ammar", "Yasmine", "Omar"}
    assert 14 <= sum(budgets.values()) <= 20  # spec 031, decision 15: up to about 20 minutes


def test_index_has_no_network_urls():
    html = (DECK / "index.html").read_text(encoding="utf-8")
    assert not re.search(r"https?://", html, re.I)


class References(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in {"src", "href", "poster"}:
                url = urlsplit(value)
                assert not url.netloc and not url.scheme
                assert (DECK / url.path).is_file(), value


def test_every_index_reference_exists_locally():
    References().feed((DECK / "index.html").read_text(encoding="utf-8"))
