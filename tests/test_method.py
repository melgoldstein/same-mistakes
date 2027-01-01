"""The method on made-up programs, where we know the truth. Each rule is also taken away once, to show that it is needed."""
import random
from itertools import combinations
from unittest import mock

import numpy as np
import pytest

from same_mistakes import ablation, kinship, tree
from same_mistakes.kinship import Crowd, Field

KINDS, PER_KIND, MISTAKES = 40, 25, 30
QUESTIONS = KINDS * PER_KIND


def field(answers):
    """The right answer is always 'ok'. A mistake is a word such as 'm7', and it is its own habit."""
    return Field([i // PER_KIND for i in range(QUESTIONS)], [{"ok"}] * QUESTIONS, answers, lambda i, a: a, lambda h, i: h)


def alone(name, wrong=0.3):
    """An independent program: wrong in 30% of the questions, with a random one of 30 possible mistakes."""
    rnd = random.Random(name)
    return [f"m{rnd.randrange(MISTAKES)}" if rnd.random() < wrong else "ok" for _ in range(QUESTIONS)]


def child(name, parent, share):
    """Takes over `share` of the parent's answers, question by question, the rest is its own work."""
    rnd, own = random.Random(f"child {name}"), alone(name)
    return [a if rnd.random() < share else b for a, b in zip(parent, own)]


def pair(a, b, others):
    answers = {"a": a, "b": b, **others}
    f = field(answers)
    return f.kinship("a", "b", Crowd(f, {p: p for p in answers}))


CROWD = {f"other {k}": alone(f"other {k}") for k in range(12)}


@pytest.mark.parametrize("share", [0.0, 0.25, 0.5, 1.0])
def test_the_share_of_inherited_mistakes_is_found(share):
    parent = alone("parent")
    k = pair(parent, child("child", parent, share), CROWD)
    # b's own work also hits questions that a got wrong; of the common mistakes a larger part is inherited than `share`
    inherited = share / (share + (1 - share) * 0.3) if share else 0.0
    assert k.low - 0.03 <= inherited <= k.high + 0.03
    assert abs(k.share - inherited) < 0.1
    assert k.related == (share > 0)


def test_the_order_of_the_two_programs_does_not_matter():
    parent = alone("parent")
    answers = {"a": parent, "b": child("child", parent, 0.4), **CROWD}
    f = field(answers)
    crowd = Crowd(f, {p: p for p in answers})
    one, two = f.kinship("a", "b", crowd), f.kinship("b", "a", crowd)
    assert (one.share, one.low, one.high) == (two.share, two.low, two.high)
    assert one.evidence == pytest.approx(two.evidence)


def test_a_shared_habit_is_no_descent():
    """Both programs always give the same wrong answer, nobody else does. That is one decision, not 600 copied mistakes."""
    lazy = [["m1" if a != "ok" else "ok" for a in alone(name, 0.8)] for name in ("lazy 1", "lazy 2")]
    k = pair(*lazy, CROWD)
    assert k.same == k.both_wrong > 600
    assert not k.related
    with mock.patch.object(Field, "innocent", ablation.without_habit):
        assert pair(*lazy, CROWD).related


def trapped(names, wrong):
    """In question i everybody who is wrong gives the same wrong answer."""
    traps = [f"m{random.Random(i).randrange(MISTAKES)}" for i in range(QUESTIONS)]
    return {p: [t if a != "ok" else "ok" for t, a in zip(traps, alone(p, wrong))] for p in names}


def test_a_trap_for_everybody_is_no_descent():
    two, others = trapped(["a", "b"], 0.2), trapped([f"other {k}" for k in range(30)], 0.8)
    k = pair(two["a"], two["b"], others)
    assert k.same == k.both_wrong > 30
    assert not k.related
    with mock.patch.object(Crowd, "votes", lambda self, key, a, b: 0.0):
        assert pair(two["a"], two["b"], others).related


def test_known_limit_a_small_crowd_cannot_excuse_many_traps():
    """The weak spot: with few other programs even traps add up. The control must show it: the others look related too."""
    world = trapped([f"program {k}" for k in range(12)], 0.8)
    f = field(world)
    crowd = Crowd(f, {p: p for p in world})
    assert any(f.kinship(a, b, crowd).related for a, b in combinations(world, 2))


def test_a_few_common_mistakes_are_no_evidence():
    """Three times the same wrong answer, which a quarter of the others give too: a perfect match, but it proves nothing."""
    three = ["m1" if i % 100 == 0 and i < 300 else "ok" for i in range(QUESTIONS)]
    others = {p: ["m1" if i % 100 == 0 and k % 4 == 0 else "m2" if i % 100 == 0 else "ok" for i in range(QUESTIONS)]
              for k, p in enumerate(CROWD)}
    k = pair(three, three, others)
    assert k.same == k.both_wrong == 3 and k.low > kinship.TIE
    assert not k.related
    with mock.patch.object(kinship, "EVIDENCE", 0.0):
        assert k.related


def test_one_shared_rule_is_not_a_shared_program():
    """The same odd mistakes in one kind of question, nothing in common in the other 39: the interval must not be fooled."""
    a, b = alone("a"), alone("b")
    b[:PER_KIND] = a[:PER_KIND] = [f"m{i}" for i in range(PER_KIND)]
    k = pair(a, b, CROWD)
    assert k.evidence > 10
    assert not k.related
    with mock.patch.object(kinship, "TIE", -1.0):
        assert k.related


def test_a_family_has_one_vote():
    """Ten versions of one program do not make its mistake common, and the two programs in question have no vote."""
    answers = {**{f"v{k}": ["m1"] * QUESTIONS for k in range(10)}, "x": ["m1"] * QUESTIONS, "a": ["m1"] * QUESTIONS, "b": ["m2"] * QUESTIONS}
    crowd = Crowd(field(answers), {p: "v" if p.startswith("v") else p for p in answers})
    assert crowd.votes((0, "says", "m1"), "a", "b") == pytest.approx(2.0)          # the family v, and x
    assert crowd.votes((0, "says", "m1"), "x", "v3") == pytest.approx(1.0)         # only a: x and all of v step down
    assert crowd.votes((0, "is wrong"), "a", "b") == pytest.approx(2.0)


def test_relatives_leave_the_crowd():
    """Six children of one parent make its odd mistakes look common. The blind search must see through that."""
    parent = alone("parent")
    answers = {**{f"child {k}": child(f"child {k}", parent, 0.45) for k in range(6)}, **{p: CROWD[p] for p in list(CROWD)[:5]}}
    f = field(answers)
    children = {p for p in answers if p.startswith("child")}
    first = [set(p) for p, k in tree.measure(f, {p: p for p in answers}).items() if k.related]
    family, pairs = tree.families(f)
    tied = [set(p) for p, k in pairs.items() if k.related]
    assert len(tied) == 15 > len(first)                                            # 6 children = 15 pairs
    assert all(p <= children for p in tied)
    assert len({family[p] for p in children}) == 1 and len(set(family.values())) == 6
    [largest, *rest] = tree.dendrogram(answers, pairs)
    assert isinstance(largest, tuple) and all(isinstance(t, str) for t in rest) and len(rest) == 5


def test_programs_without_common_mistakes():
    k = pair(["ok"] * QUESTIONS, alone("b"), CROWD)
    assert (k.both_wrong, k.share, k.low, k.evidence) == (0, 0.0, 0.0, 0.0) and not k.related


def test_no_answer_is_no_mistake():
    f = field({"a": [None] * QUESTIONS, "b": alone("b")})
    assert not f.wrong["a"] and len(f.wrong["b"]) > 200


def test_same_input_same_result():
    parent = alone("parent")
    ks = [pair(parent, child("child", parent, 0.5), CROWD) for _ in range(2)]
    assert ks[0] == ks[1] and np.isfinite(ks[0].evidence)
