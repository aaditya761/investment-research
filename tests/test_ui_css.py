import collections
import re
from pathlib import Path

HTML = Path(__file__).resolve().parents[1] / "themescan" / "ui.html"
# Base classes that are deliberately defined in two places (a base rule plus a media-query or state override).
INTENTIONAL = {"hbar", "drawer"}


def _css():
    s = HTML.read_text()
    return re.sub(r"/\*.*?\*/", "", s[s.index("<style>"):s.index("</style>")], flags=re.S)


def test_no_accidental_class_collisions():
    """A second rule for an existing class silently restyles every element using it (a Money-flow bar once squashed the page header)."""
    names = re.findall(r"(?:^|\})\s*\.([a-zA-Z][\w-]*)\s*\{", _css())
    dup = {k for k, v in collections.Counter(names).items() if v > 1} - INTENTIONAL
    assert not dup, f"class(es) defined more than once, rename one: {sorted(dup)}"


def test_header_container_has_its_own_class():
    css, html = _css(), HTML.read_text()
    assert ".hbar{" in css and '<div class="hbar">' in html
    assert not re.search(r"(?:^|\})\s*\.bar\s*\{", css), ".bar is too generic: it collided with the header before"
