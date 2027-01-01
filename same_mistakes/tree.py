"""Find the families among many programs, without being told who is related to whom.

The kinship of two programs is measured against the mistakes of unrelated programs. But which programs are unrelated is
the very question. So we start with "nobody is related", measure all pairs, join the pairs with a clear tie, and measure
again: now relatives no longer sit in the crowd that decides what a natural mistake is. Families only ever grow, so this
must come to an end.
"""
from itertools import combinations

from .kinship import Crowd


def measure(field, family):
    crowd = Crowd(field, family)
    return {(a, b): field.kinship(a, b, crowd) for a, b in combinations(sorted(field.answers), 2)}


def families(field):
    """Returns the family of each program (named after its first member) and the kinship of every pair."""
    family = {p: p for p in field.answers}
    while True:
        pairs = measure(field, family)
        joined = dict(family)
        for (a, b), k in pairs.items():
            if k.related and joined[a] != joined[b]:
                old, new = max(joined[a], joined[b]), min(joined[a], joined[b])
                joined = {p: new if f == old else f for p, f in joined.items()}
        if joined == family:
            return family, pairs
        family = joined


def dendrogram(programs, pairs):
    """Average linkage: join the two closest groups again and again. Returns nested (share, left, right) or a name.

    The list holds one tree per family, closest family first.
    """
    share = {frozenset(p): k.share if k.related else 0.0 for p, k in pairs.items()}
    groups = [([p], p) for p in sorted(programs)]

    def between(x, y):
        return sum(share[frozenset((a, b))] for a in x for b in y) / (len(x) * len(y))

    while len(groups) > 1:
        best, i, j = max((between(groups[i][0], groups[j][0]), -i, -j)
                         for i, j in combinations(range(len(groups)), 2))
        if best <= 0:
            break
        i, j = -i, -j
        members, tree = groups[i][0] + groups[j][0], (best, groups[i][1], groups[j][1])
        groups = [g for k, g in enumerate(groups) if k not in (i, j)] + [(members, tree)]
    return [tree for _, tree in sorted(groups, key=lambda g: (-len(g[0]), g[0]))]
