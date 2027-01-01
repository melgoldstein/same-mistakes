"""Is every part of the method needed? Take one away and count what goes wrong.

Two groups of pairs must not be tied: the 435 pairs of programs that were written from the task alone, and the 33 pairs of
released encoding detectors with different origins.
"""
from itertools import combinations
from unittest import mock

import numpy as np

from . import kinship, tree
from .experiment import Experiment, by_origin
from .fields import load


def without_habit(self, a, b, both, crowd):
    """Field.innocent, but only with the crowd as an excuse."""
    chances = []
    for i in both:
        kind, said = self.kinds[i], self.answers[a][i]
        usual = sum(crowd.votes((kind, h), a, b) for h in self.leading(i, said)) / max(crowd.votes(kind, a, b), 1e-9)
        here = crowd.votes((i, "says", said), a, b)
        chances.append((here + kinship.PRIOR * usual) / (crowd.votes((i, "is wrong"), a, b) + kinship.PRIOR))
    return np.clip(chances, 0.002, 0.998)


PARTS = {
    "nothing": lambda: mock.patch.object(kinship, "ROUNDS", kinship.ROUNDS),
    "the evidence rule": lambda: mock.patch.object(kinship, "EVIDENCE", -1.0),
    "the interval rule": lambda: mock.patch.object(kinship, "TIE", -1.0),
    "the excuse 'habit'": lambda: mock.patch.object(kinship.Field, "innocent", without_habit),
    "the excuse 'crowd'": lambda: mock.patch.object(kinship.Crowd, "votes", lambda self, key, a, b: 0.0),
}


def false_ties():
    """[tied, all pairs] in both groups."""
    e = Experiment()
    strangers = [e.field.kinship(a, b, e.crowd).related for a, b in combinations(e.independent, 2)]
    _, _, field = load("encodings")
    _, _, others, origin = by_origin(list(combinations(sorted(field.answers), 2)))
    pairs = tree.measure(field, origin)
    detectors = [pairs[p].related for p in others]
    return {"independent programs": [sum(strangers), len(strangers)], "different origin": [sum(detectors), len(detectors)]}


def take_away():
    out = {}
    for part, patch in PARTS.items():
        with patch():
            out[part] = false_ties()
    return out
