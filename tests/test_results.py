"""The stored numbers are the numbers of this code, and the texts say what the numbers say."""
import copy
import hashlib
import importlib.util
import re
from itertools import combinations

import pytest

from same_mistakes import page
from same_mistakes.experiment import DATA, ODD, PARENTS, Experiment, differences, load, measure, odd_mistakes, read
from same_mistakes.kinship import Crowd

ROOT = DATA.parent
STORED = read("results.json")
COUNT = f"odd mistakes, number (at most {ODD})"


@pytest.fixture(scope="module")
def e():
    return Experiment()


def test_all_numbers_come_out_again(e):
    """Takes two to three minutes. The parts are listed in experiment.measure."""
    fresh = measure(e, everything=True, say=lambda line: None)
    assert fresh.keys() == STORED.keys()
    assert differences(STORED, fresh) == []


def test_the_comparison_sees_a_changed_number():
    changed = copy.deepcopy(STORED)
    changed["ties"]["name"]["own"] += 1
    changed["released"]["documented"][0][2]["share"] += 0.02
    assert differences(STORED, changed) == ["results.ties.name.own", "results.released.documented.0.2.share"]


def test_the_method_is_the_one_from_before_the_measurement():
    """The two files as in commit 9adca63, which was made before the first counted run."""
    before = {"kinship.py": "e057da0167048b0e8bd723e3d86f61a28c18b3760954667f05ee2a9378a617c7", "tree.py": "c69b8ec7adbf9e750f30d28f696266a72b2f23c89bd1c8af41fb1b124ffd5514"}
    for name, digest in before.items():
        text = (ROOT / "same_mistakes" / name).read_text("utf8")
        assert hashlib.sha256(text.encode("utf8")).hexdigest() == digest, name


def words(name):
    return re.sub(r"\s+", " ", (ROOT / name).read_text("utf8"))


def row(*cells):
    return "| " + " | ".join(str(c) for c in cells) + " |"


def test_the_first_table_and_its_example(e):
    t, readme = STORED["ties"], words("README.md")
    for task, hits in (("port", t["port"]["own"]), ("name", t["name"]["own"]), ("view", t["view"]["own"] + t["view"]["other"]),
                       ("spec", t["spec"]["other"])):
        assert row(*page.GOT[task], f"**{hits} of {t[task]['programs']}**") in readme
    assert "(Opus 5.6: {} of {}, Sonnet 5.6: {} of {}), the small one half of the time (Haiku 5.5: {} of {})".format(
        *(x for m in ("opus", "sonnet", "haiku") for x in t["name"]["by_model"][m])) in readme
    low = STORED["intervals"]
    assert low["view"] == low["spec"]
    assert f"{low['port'][0]:.0%} to 100%, {low['name'][0]:.0%} to {low['name'][1]:.0%}, and 0 to {low['spec'][1]:.0%}".replace(
        "88% to", "88 to").replace("65% to", "65 to") in readme
    surf = next(i for i, q in enumerate(e.questions) if q["word"] == "surf")
    says = {n for n, a in e.answers.items() if a[surf] == "surves"}
    assert "inflection.py" in says and len(e.unrelated) == 34 and not says & set(e.unrelated)
    assert {r for r, a in e.runs.items() if a["task"] in ("port", "name") and a["parent"] == "inflection.py"} <= says


def test_all_answers_of_the_rewrites_are_equal(e):
    """The simplest way of all, and the README says so on its first screen."""
    assert all(e.answers[r] == e.answers[a["parent"]] for r, a in e.runs.items() if a["task"] == "port")


def test_the_table_of_the_simpler_ways():
    r, readme, of = STORED, words("README.md"), STORED["detectors"]["related"]["pairs"]
    detector, pairs = r["detectors"]["simple_ways_in_hindsight"], r["strangers"]["pairs"]
    for name, way in (("same pieces of code, names ignored (method of MOSS) ²", "text, own MOSS"),
                      ("same pieces of code (`copydetect`) ²", "text, copydetect"), ("same words in names and strings", "words"),
                      ("same answers", "same answers"), ("same wrong answers", "same wrong answers"),
                      ("odd mistakes, simply counted", COUNT)):
        x = r["opponents"][way]["planned"]
        assert row(name, *(f"{x[t]} of 30" for t in ("port", "name", "view")), f"{x['false_alarms']} of {pairs}",
                   f"{detector[way]['related_found']} of {of}" if way in detector else "not tested") in readme
    ai, t = r["reader"], r["ties"]
    assert row("an AI reads both files (Claude Opus 5.6) ³", f"{ai['port']['said_made_from']} of 30", "not tested", "not tested",
               "{said_made_from} of {pairs}".format(**ai["two spec programs"]), "not tested") in readme
    assert ai["spec and old program"] == {"pairs": 15, "said_made_from": 0} and "about 15 pairs of an independent and an old program" in readme
    assert f"{ai['port with source']['pairs']} of the 30 rewrites name the old program in a comment" in readme
    assert f"It also found the other {ai['port without source']['said_made_from']}." in readme
    assert row("**odd mistakes with our rule**", *(f"**{t[k]['own']} of 30**" for k in ("port", "name", "view")),
               f"**{r['strangers']['tied']} of {pairs}**", f"**{r['detectors']['related']['tied']} of {of}**") in readme
    assert max(x["related_found"] for way, x in detector.items() if way.startswith("odd")) == 9 and "finds 9 of 21" in readme
    higher = [tuple(r["opponents"][way]["hindsight"][t] for t in ("port", "name")) for way in (COUNT, "same answers", "same wrong answers")]
    assert higher == [(30, 26), (30, 20), (0, 0)]
    assert r["opponents"][COUNT]["hindsight"]["view"] == 1
    assert "26 programs from the name (and reports one own design), equal answers 30 and 20, equal wrong answers none" in readme


def test_who_opened_the_old_file():
    """The task "own new design" left it open, and most runs did not look. The README must not say that they did."""
    o, readme = STORED["opened"], words("README.md")
    assert o["by_model"] == {"sonnet": 9, "opus": 0, "haiku": 1} and "Sonnet 9 of 10, Haiku 1 of 10" in words("PLAN.md")
    assert f"the old file ({o['opened']} of {o['programs']} opened it)" in readme
    assert f"it is {o['tied']} of {o['opened']}, so 0 to {o['interval'][1]:.0%}" in readme


def test_the_sentences_of_the_readme():
    r, readme = STORED, words("README.md")
    d, u, mixes, away = r["detectors"], r["uncounted"], r["mixes"], {part: x for part, x in r["taken_away"].items()}
    lost = [away[part]["independent programs"][0] for part in ("the excuse 'crowd'", "the excuse 'habit'", "the evidence rule")]
    crowd, partial = r["crowd_size"]["10"], [m for share, m in mixes.items() if share != "1.0"]
    limit = [x["same answers"]["hindsight"]["limit"] if "same answers" in x else None for x in [r["opponents"]]]
    for sentence in (
            f"if a quarter was taken over, it found {mixes['0.25']['tied']} of 60, if three quarters, {mixes['0.75']['tied']} of 60",
            f"even finds {mixes['0.25']['counted']} of 60 mixes of which only a quarter was taken over, where our rule finds none",
            f"built {sum(m['programs'] for m in partial)} programs of which only a part was taken over. Their true share was inside "
            f"the interval {sum(m['truth_in_interval'] for m in partial)} times",
            f"With only 10 of them, {crowd['tied'] / crowd['pairs']:.0%} of the independent pairs looked related",
            f"{r['strangers']['all_mistakes_identical']} of the 435 pairs of independent programs made exactly the same mistakes",
            f"The rule tied **{r['strangers']['tied']} of 435**",
            "Without the crowd it ties {}, without the habit {}, without the limit for the evidence {}.".format(*lost),
            "Without the limit for the share it ties {} of {} pairs of detectors".format(*away["the interval rule"]["different origin"]),
            f"It tied {d['different_origin']['tied']} of {d['different_origin']['pairs']} pairs with different origins, "
            f"but found only {d['related']['tied']} of {d['related']['pairs']} related pairs",
            f"({d['old_code_and_rewrite']['tied']} of {d['old_code_and_rewrite']['pairs']} pairs)",
            f"99.6% for plurals, {d['simple_ways_in_hindsight']['same answers']['limit']:.1%} for detectors",
            f"{u['port']['own']} of {u['port']['programs']}, {u['name']['own']} of {u['name']['programs']}, "
            f"{u['view']['own']} of {u['view']['programs']} and {u['spec']['other']} of {u['spec']['programs']} are tied",
            f"it found {r['released']['found']} of 5 documented pairs"):
        assert sentence in readme, sentence
    assert limit == [pytest.approx(0.996, abs=0.0005)]
    missed = [set(p) for p in d["related"]["missed"]]
    assert sum(any("cchardet" in p for p in pair) for pair in missed) == 8 and sum("chardet 6.0.0" in pair for pair in missed) == 5
    assert [r["other_words"]["practice words"][k] for k in page.TASKS] == [30, 25, 0, 0]


def test_two_strangers_with_one_habit(e):
    """The README's reason for the excuse 'habit': 20 shared odd mistakes, all made in the same way."""
    a, b = max(combinations(e.independent, 2), key=lambda pair: odd_mistakes(e.field, e.others, *pair, ODD)[0])
    shared = [i for i in e.field.wrong[a] & e.field.wrong[b] if e.answers[a][i] == e.answers[b][i]
              and e.others.votes((i, "says", e.answers[a][i]), a, b) <= ODD]
    assert len(shared) == 20 and all(e.answers[a][i] == e.questions[i]["word"] + "es" for i in shared)
    assert {"paralysises", "meiosises"} <= {e.answers[a][i] for i in shared}
    assert not e.field.kinship(a, b, e.crowd).related


def test_one_habit_fools_the_count_but_not_the_rule(e):
    """The example of the README, and the two own designs that only the count reports."""
    spec = importlib.util.spec_from_file_location("two_lines", ROOT / "examples" / "two_lines.py")
    spec.loader.exec_module(example := importlib.util.module_from_spec(spec))
    own = Experiment({"example": [example.pluralize(q["word"]) for q in e.questions]})
    assert odd_mistakes(own.field, own.others, "inflection.py", "example", ODD)[0] == 149
    odd = [i for i in own.field.wrong["inflection.py"] & own.field.wrong["example"] if own.answers["inflection.py"][i] == own.answers["example"][i]
           and own.others.votes((i, "says", own.answers["example"][i]), "inflection.py", "example") <= ODD]
    assert len(odd) == 149 and sum(own.questions[i]["word"].endswith("s") for i in odd) == 126
    assert "It shares 149 odd mistakes with `inflection`, 126 of them by this one habit" in words("README.md")
    assert "126 odd mistakes" in words("examples/two_lines.py") and "126 of them by this one habit" in words("same_mistakes/template.html")
    assert not any(k.related for k in own.paternity("example").values())
    fooled = {}
    for run, about in e.runs.items():
        old = about["parent"]
        if about["task"] == "view" and odd_mistakes(e.field, e.others, old, run, ODD)[0] > STORED["opponents"][COUNT]["planned"]["limit"][old]:
            shared = [i for i in e.field.wrong[old] & e.field.wrong[run] if e.answers[old][i] == e.answers[run][i]
                      and e.others.votes((i, "says", e.answers[old][i]), old, run) <= ODD]
            fooled[run] = {(e.questions[i]["word"][-1], e.answers[run][i].removeprefix(e.questions[i]["word"])) for i in shared}
            if run == "k085":
                assert len(shared) == 30 and all(e.questions[i]["word"].endswith("itis") for i in shared)
    assert fooled == {"k052": {("s", "")}, "k085": {("s", "")}}                                # each with one habit
    assert "reports two of the own designs" in words("README.md")


def test_the_real_source_in_the_crowd_keeps_the_other_old_program_away(e):
    """Line 2 of the plan is 0 for this reason only, and the page says so."""
    tied = 0
    for run, about in e.runs.items():
        if about["task"] == "port":
            crowd = Crowd(e.field, e.family, [p for p in [*e.released, *e.independent] if e.family[p] != e.family[about["parent"]]])
            tied += e.field.kinship(next(p for p in PARENTS if p != about["parent"]), run, crowd).related
    assert tied == 30 and "Without it all 30 are tied to the other old program too" in words("same_mistakes/template.html")


def test_the_closest_pair_of_strangers(e):
    top = max(e.field.kinship(a, b, e.crowd).evidence for a, b in combinations(e.independent, 2))
    assert round(10**top, -1) == 840 and "(the closest pair reached 840 : 1)" in words("README.md")


def test_the_unpublished_chardet_answers_like_the_next_version():
    answers = load("encodings", "versions.json")[1]
    assert answers["chardet main e9603fa"] == answers["chardet 7.7.0"]


def test_eleven_checks_and_four_that_failed():
    shown = page.plan(STORED)
    assert (shown.count(">passed<"), shown.count("<b>failed</b>")) == (7, 4)
    assert "eleven checks" in words("README.md") and "Seven passed, four failed" in words("README.md")
