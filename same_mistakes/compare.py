"""python -m same_mistakes --compare FILE.json: who belongs together among programs of any other subject?

The rule is the measured one (kinship.py, tree.py). Only the habit behind an answer must be guessed here. If the questions
have a "text", it is what a program cuts off at the end of the text and what it adds (as for plurals). Otherwise it is the
answer itself (as for encodings: "always says Latin-1").
"""
import json
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

from .experiment import ODD
from .fields import plurals
from .kinship import Crowd, Field
from .tree import families

ENOUGH = 20                                       # so many independent programs were needed in our own test


def as_text(answer):
    """Numbers, lists and objects become text, so that `true` and `1` are two answers."""
    return answer if answer is None or isinstance(answer, str) else json.dumps(answer, sort_keys=True, ensure_ascii=False)


def read_own(path):
    """The visitor's file. If something in it cannot be right, the program stops with one sentence about it."""
    try:
        given = json.loads(Path(path).read_text("utf-8-sig"))
        questions, independent = given["questions"], given.get("independent") or []
        no_answers = [p for p, said in given["answers"].items() if not isinstance(said, list)]
        no_list = [i for i, q in enumerate(questions) if not isinstance(q["right"], list)]
        answers = {p: [as_text(a) for a in said] for p, said in given["answers"].items()}
        questions = [{"kind": str(q.get("kind", "")), "word": q.get("text"), "right": [as_text(a) for a in q["right"]]} for q in questions]
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        sys.exit(f"--compare {path}: cannot be read ({type(e).__name__}: {e}). The README shows the form.")
    if no_list:
        sys.exit(f'--compare {path}: "right" must be a list, see question {no_list[0] + 1}.')
    if no_answers:
        sys.exit(f"--compare {path}: the answers of {no_answers[0]} must be a list.")
    for p, said in answers.items():
        if len(said) != len(questions):
            sys.exit(f"--compare {path}: {p} has {len(said)} answers for {len(questions)} questions. Write null where it gave none.")
    if not isinstance(independent, list):
        sys.exit(f'--compare {path}: "independent" must be a list of names.')
    independent = list(dict.fromkeys(map(str, independent)))
    if unknown := set(independent) - set(answers):
        sys.exit(f"--compare {path}: \"independent\" names programs without answers: {', '.join(sorted(unknown))}")
    return questions, answers, independent


def warnings(field):
    """What makes the numbers above worthless, in words. Both were found by feeding the tool with the wrong kind of file."""
    if len(set(field.kinds)) == 1:
        yield 'All questions have the same "kind", so the interval means nothing. Sort them into kinds.'
    places = Counter((field.kinds[i], h) for i, h in {(i, h) for made in field.habits.values() for i, h in made.items()})
    once = sum(places[field.kinds[i], h] == 1 for made in field.habits.values() for i, h in made.items())
    if once > sum(map(len, field.habits.values())) / 2:
        yield ('Most mistakes never come back in another question of the same kind, so habits cannot be seen. Do not trust the ties. '
               'The tool needs answers from a list, such as labels, or a "text" of which only the ending changes (README).')


def one_habit(field, crowd, a, b):
    """The habit behind more than half of the shared odd mistakes, if there is one. Then this may be one decision, not a copy.
    Traps that catch many programs do not count here: they are no reason for the tie, and they could hide the habit."""
    shared = Counter(field.habits[a][i] for i in field.wrong[a] & field.wrong[b] if field.answers[a][i] == field.answers[b][i]
                     and crowd.votes((i, "says", field.answers[a][i]), a, b) <= ODD + 1e-9)        # a family votes in fractions
    habit, times = shared.most_common(1)[0] if shared else (None, 0)
    return habit if times > shared.total() / 2 else None


def compare(path):
    """Finds the families and prints them."""
    questions, answers, independent = read_own(path)
    by_text = all(isinstance(q["word"], str) for q in questions)
    field = plurals(questions, answers) if by_text else Field(
        [q["kind"] for q in questions], [set(q["right"]) for q in questions], answers, habit=lambda i, a: a, apply=lambda habit, i: habit)
    family, pairs = families(field)
    crowd = Crowd(field, family)
    print(f"{'program':24} {'program':24} {'same':>5} {'of':>5} {'share':>6}   {'95% interval':12} {'evidence':>8}")
    for (a, b), k in sorted(pairs.items(), key=lambda p: -p[1].evidence):
        habit = one_habit(field, crowd, a, b) if k.related else None
        print(f"{a:24} {b:24} {k.same:5} {k.both_wrong:5} {k.share:6.2f}   {k.low:.2f} to {k.high:.2f} {k.evidence:8.1f}"
              + ("  tied" if k.related else "") + (f", but mostly by one habit: {habit!r}" if habit else ""))
    groups = {f: [p for p in answers if family[p] == f] for f in dict.fromkeys(family.values())}
    print("\nFamilies:", "; ".join(", ".join(g) for g in groups.values()))
    for warning in warnings(field):
        print("Warning:", warning)
    # The control: programs that surely have nothing to do with each other must not be tied, each judged by the rest.
    alone = Crowd(field, {p: p if p in independent else family[p] for p in answers})
    control = [k.related or pairs[a, b].related for a, b in combinations(sorted(independent), 2)
               if (k := field.kinship(a, b, alone)).both_wrong]
    if not control:
        print("Control: not possible. It needs programs that are surely independent of each other (\"independent\") and make mistakes.")
    else:
        print(f"Control: {sum(control)} of {len(control)} pairs of independent programs are tied. "
              + ("Do not trust the other ties. More independent programs may help, or finer kinds." if any(control) else
                 "Good." if len(independent) >= ENOUGH else f"A good sign, but {len(independent)} programs prove little."))
