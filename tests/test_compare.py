"""--compare: the measured rule for the files of visitors. It must find the same, and say clearly when it cannot work."""
import json
import random

import pytest

from same_mistakes.compare import compare, one_habit
from same_mistakes.experiment import DATA, load, odd_mistakes, read
from same_mistakes.kinship import Crowd, Field


def written(folder, **case):
    (folder / "case.json").write_text(json.dumps(case), "utf8")
    return folder / "case.json"


def tied(said):
    return {tuple(line[:50].split()) for line in said.splitlines() if "  tied" in line}


def test_the_example_finds_the_families(capsys):
    compare(DATA.parent / "examples" / "detectors.json")
    said = capsys.readouterr().out
    assert "chardet 3.0.4, chardet 5.2.0;" in said and "chardet 7.0.1, chardet 7.4.3, chardet 7.8.0, jschardet 4.1.0;" in said
    assert said.count("  tied") == 8 and "Warning" not in said
    marked = [line.split()[:4] for line in said.splitlines() if "mostly" in line]
    assert marked == [["chardet", "3.0.4", "chardet", "5.2.0"]]                # truly related: the mark is a hint, not a verdict
    assert "Control: 0 of 15 pairs of independent programs are tied. A good sign, but 6 programs prove little." in said
    assert "It finds 8 of the 21 related pairs, our full test 10" in (DATA.parent / "README.md").read_text("utf8")


@pytest.fixture(scope="module")
def plurals():
    """The released and the independent plural programs of our own measurement, in the form of the README."""
    questions, answers, _ = load("plurals", "answers.json", "rewrites.json")
    spec = [r["run"] for r in read("plurals", "runs.json") if r["task"] == "spec"]
    released = [p for p in answers if "." in p]
    return {"questions": [{"kind": q["kind"], "right": q["right"], "text": q["word"]} for q in questions],
            "answers": {p: answers[p] for p in [*released, *spec]}, "independent": spec}


def test_words_with_their_text_give_the_ties_of_the_measurement(tmp_path, capsys, plurals):
    compare(written(tmp_path, **plurals))
    said, stored = capsys.readouterr().out, read("results.json")["released"]
    assert "Control: 0 of 435 pairs of independent programs are tied. Good." in said and "Warning" not in said
    expected = {tuple(sorted(t[:2])) for t in stored["documented"] if t[2]["tied"]} | {tuple(t[:2]) for t in stored["other_ties"]}
    assert {tuple(sorted(t)) for t in tied(said)} == expected and len(expected) == 15


def test_without_the_text_it_warns(tmp_path, capsys, plurals):
    few = ["inflection.py", *plurals["independent"][:5]]
    compare(written(tmp_path, questions=[{k: v for k, v in q.items() if k != "text"} for q in plurals["questions"]],
                    answers={p: plurals["answers"][p] for p in few}))
    assert "Warning: Most mistakes never come back in another question of the same kind" in capsys.readouterr().out


def test_a_converter_gets_a_warning_also_with_a_text(tmp_path, capsys):
    """Two programs read 3.4.2020 as the 4th of March. That is one decision, but the tool sees many shared mistakes."""
    dates = [(d, m, 2000 + d) for d in range(1, 13) for m in range(1, 13) if d != m]
    right, wrong = ([f"{y}-{a:02}-{b:02}" for a, b, y in order] for order in ([(m, d, y) for d, m, y in dates], dates))
    compare(written(tmp_path, answers={"A": wrong, "B": wrong, "C": right},
                    questions=[{"kind": str(m), "right": [r], "text": f"{d}.{m}.{y}"} for (d, m, y), r in zip(dates, right)]))
    assert "Warning: Most mistakes never come back in another question of the same kind" in capsys.readouterr().out


def own_case(folder, **changes):
    """Two programs that always say the same, and everything in the file can be changed."""
    same = [f"x{i % 7}" if i % 3 else "r" for i in range(200)]
    return written(folder, **{"questions": [{"kind": str(i // 5), "right": ["r"]} for i in range(200)],
                              "answers": {"A": same, "B": same}} | changes)


def test_the_control_warns(tmp_path, capsys):
    compare(own_case(tmp_path, independent=["A", "B"]))
    assert "Control: 1 of 1 pairs of independent programs are tied. Do not trust the other ties" in capsys.readouterr().out


def test_one_habit_in_many_kinds_is_marked(tmp_path, capsys):
    """Two programs that say "unknown" whenever they are wrong, each in its own fifth of the questions."""
    draw = random.Random(3)
    said = {p: ["unknown" if draw.random() < 0.3 else "r" for _ in range(200)] for p in ("lazy 1", "lazy 2")}
    others = {f"other {k}": [f"y{draw.randrange(9)}" if draw.random() < 0.3 else "r" for _ in range(200)] for k in range(6)}
    compare(own_case(tmp_path, answers=said | others))
    lines = [line for line in capsys.readouterr().out.splitlines() if "  tied" in line]
    assert len(lines) == 1 and lines[0].startswith("lazy 1") and "mostly by one habit: 'unknown'" in lines[0]


def test_the_habit_is_marked_also_behind_many_traps(tmp_path, capsys):
    """12 kinds, each with 6 traps for everybody and 4 hard questions, where two of 22 programs say "unknown"."""
    draw = random.Random(5)
    said = {f"p{k}": [("r" if draw.random() < 0.1 else f"trap {i % 3}") if i % 20 < 6 else "r" if i % 20 > 9 or draw.random() < 0.2
                      else "unknown" if k < 2 else f"y{draw.randrange(9)}" for i in range(240)] for k in range(22)}
    compare(written(tmp_path, answers=said, questions=[{"kind": str(i // 20), "right": ["r"]} for i in range(240)]))
    lines = [line for line in capsys.readouterr().out.splitlines() if line.split()[:2] == ["p0", "p1"]]
    assert "  tied" in lines[0] and "mostly by one habit: 'unknown'" in lines[0]


def test_a_name_twice_in_the_control_counts_once(tmp_path, capsys):
    compare(own_case(tmp_path, independent=["A", "A"]))
    assert "Control: not possible" in capsys.readouterr().out


def test_answers_that_are_no_text(tmp_path, capsys):
    """Numbers, lists and objects are allowed, and `true` is not the same answer as `1`."""
    a, b = [1, [1, 2], {"a": 1, "b": 2}] * 60, [1.5, [1, 2], {"b": 2, "a": 1}] * 60
    compare(own_case(tmp_path, questions=[{"kind": str(i % 9), "right": [True]} for i in range(180)], answers={"A": a, "B": b}))
    assert "  120   180" in capsys.readouterr().out


def test_without_kinds_it_warns(tmp_path, capsys):
    compare(own_case(tmp_path, questions=[{"right": ["r"]}] * 200, independent=None))
    said = capsys.readouterr().out
    assert 'Warning: All questions have the same "kind"' in said and "Control: not possible" in said


@pytest.mark.parametrize("changes, message", [
    ({"answers": {"A": ["r"] * 199, "B": ["r"] * 200}}, "A has 199 answers for 200 questions"),
    ({"independent": ["A", "C"]}, "programs without answers: C"), ({"questions": [{"right": "r"}] * 200}, "must be a list"),
    ({"questions": [{}]}, "cannot be read (KeyError"), ({"independent": [1]}, "programs without answers: 1"),
    ({"independent": "AB"}, "must be a list of names"), ({"independent": True}, "must be a list of names"),
    ({"answers": {"A": "r" * 200}}, "answers of A must be a list")])
def test_a_wrong_file_gives_a_clear_message(tmp_path, changes, message):
    with pytest.raises(SystemExit) as stop:
        compare(own_case(tmp_path, **changes))
    assert message in str(stop.value)


@pytest.mark.parametrize("size", range(2, 13))
def test_the_votes_of_a_big_family_make_one_vote(size):
    """Six times 1/6 is a little more than 1 on some computers. A mistake of one other family must still count as odd."""
    names = ["a", "b", *(f"v{k}" for k in range(size))]
    field = Field(["k"], [{"r"}], {p: ["x"] for p in names}, habit=lambda i, a: a, apply=lambda h, i: h)
    crowd = Crowd(field, {p: "big" if p[0] == "v" else p for p in names})
    assert odd_mistakes(field, crowd, "a", "b", 1) == (1, 1, 1) and odd_mistakes(field, crowd, "a", "b", 0) == (0, 0, 0)


@pytest.mark.parametrize("size", range(2, 13))
def test_the_mark_allows_two_votes_also_in_fractions(size):
    """One single program and one family make the mistake too: exactly two votes, so it is still odd."""
    names = ["a", "b", *(f"v{k}" for k in range(size)), "single"]
    field = Field(["k"], [{"r"}], {p: ["x"] for p in names}, habit=lambda i, a: a, apply=lambda h, i: h)
    for order in (names, names[::-1]):
        assert one_habit(field, Crowd(field, {p: "big" if p[0] == "v" else p for p in names}, order), "a", "b") == "x"
