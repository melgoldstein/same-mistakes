"""The command and its page."""
import json
import re
import subprocess
import sys

import pytest

from same_mistakes.experiment import DATA, PARENTS, Experiment
from same_mistakes.page import gel

ROOT = DATA.parent


def command(*args):
    done = subprocess.run([sys.executable, "-m", "same_mistakes", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf8", timeout=300)
    return done.returncode, done.stdout + done.stderr


@pytest.fixture(scope="module")
def shown(tmp_path_factory):
    """The page with a program of our own in it: the rewrite k001 of pluralize."""
    out = tmp_path_factory.mktemp("page") / "page.html"
    code, said = command("--no-open", "--out", str(out), "--add", "data/plurals/rewrites/k001.py:pluralize")
    assert code == 0, said
    return said, out.read_text("utf8")


def test_an_own_program_is_judged(shown):
    said, page = shown
    assert "The same numbers as in data/results.json." in said
    assert re.search(r"your program and inflection .* not tied\n", said) and re.search(r"your program and pluralize .* TIED\n", said)
    assert "your program" in page


def test_the_page_is_complete_and_needs_no_internet(shown):
    page = shown[1]
    assert "[[" not in page and page.rstrip().endswith("</html>")
    assert not re.search(r"""(src|href)=["']?http|@import|url\(http""", page)
    assert page.count("class=gel ") == len(PARENTS)


def test_the_picture_has_every_program_and_every_mistake(shown):
    data = json.loads(re.search(r"const DATA = (.*);\n", shown[1])[1].replace("<\\/", "</"))
    stored = json.loads((DATA / "results.json").read_text("utf8"))
    for old, d in data.items():
        assert len(d["mistakes"]) == stored["mistakes"][old]
        assert len(d["about"]) == 1 + 1 + 3 * 15 + 30                # the old one, yours, three tasks, the independent ones


@pytest.mark.parametrize("text", [None, "def pluralize(word):\n    return 1 / 0\n", "def pluralize(word):\n    raise SystemExit\n", "def ("])
def test_a_program_that_cannot_be_asked_gives_a_clear_message(tmp_path, text):
    if text:
        (tmp_path / "own.py").write_text(text, "utf8")
    code, said = command("--no-open", "--out", str(tmp_path / "new" / "p.html"), "--add", f"{tmp_path / 'own.py'}:pluralize")
    assert code != 0 and "gives no answers" in said and "Traceback" not in said


def test_the_headings_and_the_colours_of_the_picture():
    e = Experiment()
    picture, data = gel(e, "inflection.py")
    assert [g[2] for g in picture.groups[1:]] == ["15 of 15 tied", "14 of 15 tied", "0 of 15 tied", "0 of 30 tied"]
    assert picture.odd == sum(m["others"] <= 2 for m in data["mistakes"]) == 226 and data["strangers"] == 34
