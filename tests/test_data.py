"""The recordings are what the README says they are."""
import json
import random
import re
import sys
from collections import Counter

import pytest

from same_mistakes.experiment import DATA, load, programs, read, runs

sys.path.insert(0, str(DATA.parent / "collect"))
from ask_rewrites import ask  # noqa: E402

RECORDS = DATA / "plurals" / "records"
TASKS = json.loads((DATA.parent / "collect" / "tasks.json").read_text("utf8"))


def test_the_plan_of_the_runs():
    assert Counter((a["task"], a["parent"], a["model"]) for a in runs().values()) == Counter(
        {(t, p, m): 5 for t in ("port", "name", "view") for p in ("inflection.py", "pluralize.js") for m in ("opus", "sonnet", "haiku")}
        | {("spec", None, m): 10 for m in ("opus", "sonnet", "haiku")})


def test_every_counted_run_has_its_record_and_its_task():
    models = {"opus": "claude-opus-5-6", "sonnet": "claude-sonnet-5-6", "haiku": "claude-haiku-5-5"}
    for r in read("plurals", "runs.json"):
        record = json.loads((RECORDS / f"{r['run']}.json").read_text("utf8"))
        text = record["task"].replace("Temporary files also belong in your folder. ", "")
        pattern = re.escape(TASKS[r["task"]]).replace(r"\{folder\}", ".+?").replace(r"\{python\}", ".+?").replace(r"\{node\}", ".+?")
        assert re.fullmatch(pattern, text), r["run"]
        assert [m.startswith(models[r["model"]]) for m in record["model"]] == [True], r["run"]
        assert (DATA / "plurals" / "rewrites" / f"{r['run']}.py").exists()


OUTSIDE = re.compile(r"""<scratch>(?!\\+\w+\.output)|<temp>|<work>/(?!python|bin)|scratchpad|/tmp\b|\$\{?TE?MP|%TE?MP|LOCALAPPDATA|
    USERPROFILE|OLDPWD|\$HOME|expanduser|Path\.home|environ[^\n]{0,12}TE?MP|tempfile|mktemp|gettempdir|cd\ \.\.(?!/)|
    (?<![\w.])(?:\.\./)+(?!\.\./|python/cpython|bin/node)|(?<![\w/~])~/""", re.X)


def places_outside(record):
    """What a run touched outside its folder. Allowed: the given Python and Node, and output files of Claude Code itself."""
    inputs = [s["input"] for s in json.loads(record.read_text("utf8"))["steps"] if "input" in s]
    files = [i[k] for i in inputs if isinstance(i, dict) for k in ("file_path", "path") if i.get(k)]
    return [m[0] for i in inputs for m in OUTSIDE.finditer(json.dumps(i))] + [f for f in files if not f.startswith("<folder>")]


def test_a_run_counts_only_if_it_stayed_in_its_folder():
    assert {r.stem: places_outside(r) for r in RECORDS.glob("*.json") if places_outside(r)} == {}
    uncounted = list(RECORDS.glob("uncounted/*.json"))
    assert len(uncounted) == 55 and [r.stem for r in uncounted if not places_outside(r)] == ["k019b"]     # we stopped its helper
    assert "54 of the first 120 runs worked outside their folder" in (DATA.parent / "README.md").read_text("utf8")


def test_no_file_holds_a_private_path_or_address():
    for path in DATA.rglob("*.*"):
        text = path.read_text("utf8")
        assert not re.search(r"[A-Za-z]:[\\/]+Users[\\/]|/c/Users/|/home/\w|AppData", text), path.name
        assert set(re.findall(r"[\w.+-]+@[\w-]+\.\w+", text)) <= {"hello@blakeembrey.com"}, path.name        # part of his licence


def test_what_counts_as_an_answer(tmp_path):
    (tmp_path / "p.py").write_text("print('.', end='')\ndef f(x):\n    return {'a': None, 'b': 5, 'c': 'cs', 'd': ''}[x]\n", "utf8")
    assert ask(tmp_path / "p.py", "f", list("abcde")) == [None, None, "cs", None, None]


@pytest.mark.parametrize("run", random.Random(7).sample(sorted(runs()), 5))
def test_the_stored_answers_come_from_the_programs(run):
    questions, answers, _ = load("plurals", "rewrites.json")
    given = ask(DATA / "plurals" / "rewrites" / f"{run}.py", "pluralize", [q["word"] for q in questions])
    assert given == answers[run]


def test_the_encoding_questions_have_a_right_answer():
    for q in read("encodings", "questions.json"):
        assert bytes.fromhex(q["bytes"]).decode(q["kind"].split()[1]) == q["text"]


def test_the_plural_questions():
    questions = read("plurals", "questions.json")
    assert len({q["word"] for q in questions}) == len(questions) and max(Counter(q["kind"] for q in questions).values()) == 25
    assert all(q["right"] for q in questions)


def test_all_programs_answered_all_questions():
    for subject, files in (("plurals", ["answers.json", "rewrites.json", "uncounted.json"]), ("encodings", ["answers.json", "versions.json"])):
        questions, answers, _ = load(subject, *files)
        assert all(len(given) == len(questions) for given in answers.values())
    assert {p for p, a in programs("plurals").items()} == set(load("plurals")[1])
