"""How many of its mistakes did one program inherit from another?

Two programs answer the same questions, and both are wrong. If they give the same wrong answer, that can have an
innocent reason. There are two:

  crowd   Everybody falls into this trap. Unrelated programs give this wrong answer here as well.
  habit   The program makes this kind of mistake all the time. "Always says Latin-1" is ONE shared decision,
          although it shows up in a hundred questions.

So every shared mistake first gets its best innocent explanation: the larger of the two chances, q. What is left over
is explained by descent. If a share x of the mistakes was inherited, then b gives the same wrong answer as a with

  P(same) = x + (1 - x) * q

and x is chosen so that the agreement that we see is most likely (maximum likelihood on a grid). The question is asked
in both directions, a against b and b against a, and the two log likelihoods are averaged.

Two more numbers say how far x can be trusted:

  interval  One rule inside a program decides many questions, so the questions are not independent. The interval is
            therefore a bootstrap over KINDS of questions, not over questions.
  evidence  How many times more likely is this agreement with the best x than with x = 0? As a power of ten. Three
            shared mistakes that everybody makes also fit x = 1 perfectly, but they are evidence for nothing.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass

import numpy as np

GRID = np.linspace(0.0, 0.995, 200)      # possible shares of inherited mistakes
PRIOR = 2.0                              # how many votes "usual for this kind of question" has against the crowd here
ROUNDS = 1000                            # bootstrap rounds
TIE = 0.10                               # two programs are related if even the low end of the interval is above this ...
EVIDENCE = 3.0                           # ... and if descent explains the agreement at least 1,000 times better


@dataclass(frozen=True)
class Kinship:
    both_wrong: int                      # questions that both programs got wrong
    same: int                            # of these: the same wrong answer
    chance: float                        # mean chance of the best innocent explanation
    share: float                         # share of inherited mistakes, best estimate
    low: float                           # 95% interval
    high: float
    evidence: float                      # log10 of the likelihood ratio, best share against no descent

    @property
    def related(self):
        return self.low > TIE and self.evidence >= EVIDENCE


class Field:
    """Questions of one subject and the answers of many programs.

    kinds[i]        kind of question i. Habits are only compared within one kind.
    right[i]        set of accepted answers
    answers[p][i]   answer of program p to question i, None if it gave none
    habit(i, a)     the general form of answer a to question i, for example "adds -es"
    apply(h, i)     what habit h would answer to question i
    """

    def __init__(self, kinds, right, answers, habit, apply):
        self.kinds, self.right, self.answers, self.apply = kinds, right, answers, apply
        self.wrong = {p: {i for i, a in enumerate(given) if a is not None and a not in right[i]}
                      for p, given in answers.items()}
        self.habits = {p: {i: habit(i, answers[p][i]) for i in wrong} for p, wrong in self.wrong.items()}
        self.known = defaultdict(set)                                # kind -> all habits that ever showed up in it
        for p in answers:
            for i, h in self.habits[p].items():
                self.known[kinds[i]].add(h)
        self.memo = {}

    def leading(self, i, answer):
        """All known habits of this kind of question that would give `answer` to question i."""
        if (i, answer) not in self.memo:
            self.memo[i, answer] = [h for h in self.known[self.kinds[i]] if self.apply(h, i) == answer]
        return self.memo[i, answer]

    def innocent(self, a, b, both, crowd):
        """For each question that both got wrong: how likely does b say the same as a without being related to a?"""
        own, size = Counter((self.kinds[i], self.habits[b][i]) for i in both), Counter(self.kinds[i] for i in both)
        chances = []
        for i in both:
            kind, said = self.kinds[i], self.answers[a][i]
            habits = self.leading(i, said)
            usual = sum(crowd.votes((kind, h), a, b) for h in habits) / max(crowd.votes(kind, a, b), 1e-9)
            here = crowd.votes((i, "says", said), a, b)
            everybody = (here + PRIOR * usual) / (crowd.votes((i, "is wrong"), a, b) + PRIOR)
            # b's habits in all OTHER questions of this kind: question i is no witness in its own case
            mine = sum(own[kind, h] for h in habits) - (self.habits[b][i] in habits)
            chances.append(max(everybody, mine / max(size[kind] - 1, 1)))
        return np.clip(chances, 0.002, 0.998)

    def kinship(self, a, b, crowd, seed=0):
        both = sorted(self.wrong[a] & self.wrong[b])
        if not both:
            return Kinship(0, 0, 0.0, 0.0, 0.0, float(GRID[-1]), 0.0)
        same = np.array([self.answers[a][i] == self.answers[b][i] for i in both])
        loglik, mean = 0.0, 0.0
        for q in (self.innocent(a, b, both, crowd), self.innocent(b, a, both, crowd)):
            p = GRID[:, None] + (1 - GRID[:, None]) * q
            loglik = loglik + np.where(same, np.log(p), np.log1p(-p)) / 2
            mean += float(q.mean()) / 2
        names = sorted({self.kinds[i] for i in both})
        kind = np.array([names.index(self.kinds[i]) for i in both])
        per_kind = np.stack([np.bincount(kind, row, len(names)) for row in loglik])                # grid x kinds
        draws = np.random.default_rng(seed).multinomial(len(names), [1 / len(names)] * len(names), ROUNDS)
        low, high = np.quantile(GRID[(per_kind @ draws.T).argmax(0)], [0.025, 0.975])
        total = per_kind.sum(1)
        return Kinship(len(both), int(same.sum()), mean, float(GRID[total.argmax()]), float(low), float(high),
                       float((total.max() - total[0]) / np.log(10)))


class Crowd:
    """What everybody else does. Each family has one vote, however many versions of the program it has.

    votes(key, a, b) counts the votes of all families except those of a and b. Keys: (i, "is wrong"),
    (i, "says", answer), kind, (kind, habit). `voters` are the programs that count; without it, all of them.
    """

    def __init__(self, field, family, voters=None):
        self.family = family
        voters = list(field.answers) if voters is None else voters
        size = Counter(family[p] for p in voters)
        self.all, self.of = Counter(), defaultdict(Counter)
        for p in voters:
            f, vote = family[p], 1 / size[family[p]]
            for i, h in field.habits[p].items():
                kind = field.kinds[i]
                for key in ((i, "is wrong"), (i, "says", field.answers[p][i]), kind, (kind, h)):
                    self.all[key] += vote
                    self.of[f][key] += vote

    def votes(self, key, a, b):
        left = self.all[key]
        for f in {self.family[a], self.family[b]}:
            left -= self.of[f][key]
        return left if left > 1e-9 else 0.0
