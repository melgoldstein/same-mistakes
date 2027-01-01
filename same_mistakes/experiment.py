"""The measurement of PLAN.md: 120 programs written by AI, two old programs, ten released ones, 13 encoding detectors.

    python -m same_mistakes.experiment          computes every number of the README and writes data/results.json

The groups, the crowd and the limits of our rule are those of the plan. What was added after the results were known
(best limits in hindsight, the simple count, other words, crowd size, parts taken away) stands in PLAN.md, points 7 to 10.
"""
import json
import random
import time
from collections import Counter
from itertools import combinations
from math import comb

from .fields import DATA, load, plurals
from .kinship import Crowd
from .text import Texts
from .tree import families

PARENTS = {"inflection.py": "old_plural.py", "pluralize.js": "old_plural.js"}
TASKS = ["port", "name", "view", "spec"]
SHARES = [0.25, 0.5, 0.75, 1.0]

# What the makers say about the origin of their programs (texts and links: collect/programs.json).
DOCUMENTED = [("ember-inflector.js", "inflection.js"), ("ember-inflector.js", "inflection.py"),
              ("inflection.js", "inflection.py"), ("pluralize.js", "pluralizer.py"), ("inflect.py", "textblob.py")]
KNOWN_BEFORE = [("chardet 3.0.4", "chardet 5.2.0"),
                *combinations(["chardet 7.0.1", "chardet 7.4.3", "chardet 7.8.0", "jschardet 4.1.0"], 2)]
# The chardet commit inside each release of jschardet 4 (public history of github.com/aadsm/jschardet, folder chardet).
PINNED = {"4.0.0-rc.0": "7.4.3", "4.0.0-rc.1": "7.4.3", "4.0.0-rc.2": "7.6.0", "4.0.0-rc.3": "main e9603fa",
          "4.0.0-rc.4": "main e9603fa", "4.0.0": "main e9603fa", "4.1.0": "7.7.0"}
# The chardet version that the README of each release names in its table (same place, the README of each tag).
README_NAMES = {"4.0.0-rc.0": "7.4.3", "4.0.0-rc.1": "7.4.3", "4.0.0-rc.2": "7.6.0", "4.0.0-rc.3": "7.6.0",
                "4.0.0-rc.4": "7.6.0", "4.0.0": "7.6.0", "4.1.0": "7.7.0"}
# chardet and uchardet both started from the detector in Mozilla's browser:
# chardet.readthedocs.io/en/5.2.0/faq.html and freedesktop.org/wiki/Software/uchardet
MOZILLA = {"chardet", "uchardet"}
ODD = 2                                           # a mistake is odd if at most so many unrelated programs make it
RELATED = {"rails", "pluralize"}                  # families of released programs that are no strangers to the two old ones


def read(*path):
    return json.loads(DATA.joinpath(*path).read_text("utf8"))


def programs(*subjects):
    listed = json.loads((DATA.parent / "collect" / "programs.json").read_text("utf8"))
    return {p["id"]: p for p in listed if p["subject"] in subjects}


def runs():
    """The 120 planned runs: {run: {"task": ..., "parent": ... or None, "model": ...}}"""
    out = {}
    for r in read("plurals", "runs.json"):
        task, *parent = r["task"].split()
        out[r["run"]] = {"task": task, "parent": parent[0] if parent else None, "model": r["model"]}
    return out


def numbers(k):
    return {"same": k.same, "both_wrong": k.both_wrong, "share": round(k.share, 2), "low": round(k.low, 2),
            "high": round(k.high, 2), "evidence": round(k.evidence, 1), "tied": k.related}


class Experiment:
    def __init__(self, extra=None, words=("plurals",)):
        """`extra`: more programs to examine, {name: list of answers}. They never sit in the crowd."""
        self.questions, self.answers = [], {}
        for folder in words:
            questions, answers, _ = load(folder, "answers.json", "rewrites.json")
            self.questions += questions
            for p, given in answers.items():
                self.answers[p] = self.answers.get(p, []) + given
        self.answers.update(extra or {})
        self.field = plurals(self.questions, self.answers)
        self.runs = {r: about for r, about in runs().items() if r in self.answers}
        self.released = programs("plurals")
        self.independent = [r for r, about in self.runs.items() if about["task"] == "spec"]
        self.family = {p: self.released[p]["family"] if p in self.released else p for p in self.answers}
        self.crowd = Crowd(self.field, self.family, [*self.released, *self.independent])
        self.unrelated = [p for p in [*self.released, *self.independent] if self.family[p] not in RELATED]
        self.others = Crowd(self.field, {p: p for p in self.answers}, self.unrelated)          # one vote for each program
        self.kin = {}

    def paternity(self, name):
        """A program against both old programs: {old program: Kinship}"""
        if name not in self.kin:
            self.kin[name] = {old: self.field.kinship(old, name, self.crowd) for old in PARENTS}
        return self.kin[name]

    def ties(self, about):
        """Table by task: how many programs are tied to their own old program, how many to the other one."""
        table = {}
        for name, a in about.items():
            tied = {old for old, k in self.paternity(name).items() if k.related}
            row = table.setdefault(a["task"], {"programs": 0, "own": 0, "other": 0, "by_model": {}, "by_parent": {}})
            row["programs"] += 1
            row["own"] += a["parent"] in tied
            row["other"] += bool(tied - {a["parent"]})
            for key, group in (("by_model", a["model"]), ("by_parent", a["parent"])):
                cell = row[key].setdefault(group or "none", [0, 0])
                cell[0] += a["parent"] in tied if a["parent"] else bool(tied)
                cell[1] += 1
        return {t: table[t] for t in TASKS if t in table}

    def strangers(self):
        """All pairs of programs that were written from the task alone."""
        pairs = [self.field.kinship(a, b, self.crowd) for a, b in combinations(self.independent, 2)]
        return {"pairs": len(pairs), "tied": sum(k.related for k in pairs),
                "highest_evidence": round(max(k.evidence for k in pairs), 1),
                "all_mistakes_identical": sum(k.same == k.both_wrong for k in pairs)}

    def blind(self):
        """The released programs, without telling the method who belongs together."""
        names = [*self.released, *self.independent]
        family, pairs = families(plurals(self.questions, {p: self.answers[p] for p in names}))
        ties = {pair for pair, k in pairs.items() if k.related}
        documented = {tuple(sorted(pair)) for pair in DOCUMENTED}
        origin = {p: about["family"] for p, about in self.released.items() if about["says"] or p == "pluralize.js"}
        return {
            "documented": [[*pair, numbers(pairs[pair])] for pair in sorted(documented)],
            "found": len(documented & ties),
            "tied_with_different_documented_sources":
                sorted(p for p in ties if set(p) <= set(origin) and origin[p[0]] != origin[p[1]]),
            "other_ties": [[*pair, numbers(pairs[pair])] for pair in sorted(ties - documented)],
            "ties_with_spec_programs": sum(1 for pair in ties if set(pair) & set(self.independent)),
            "family": {p: family[p] for p in self.released},
        }

    def mixes(self):
        """Programs that took over only a part: how many of them does the method still find?"""
        kinds = sorted(set(self.field.kinds))
        mixed, family, truth = {}, {}, {}
        for old in PARENTS:
            for run in self.independent:
                for share in SHARES:
                    name = f"{old} {run} {share}"
                    taken = set(random.Random(name).sample(kinds, round(share * len(kinds))))
                    source = [old if kind in taken else run for kind in self.field.kinds]
                    mixed[name] = [self.answers[p][i] for i, p in enumerate(source)]
                    family[name] = run                      # the independent half must not testify in its own case
                    truth[name] = (old, share, source)
        field = plurals(self.questions, {**self.answers, **mixed})
        crowd = Crowd(field, {**self.family, **family}, [*self.released, *self.independent])
        # the simple rival: count the shared odd mistakes, with the planned limit of opponents()
        limit = {old: max(odd_mistakes(self.field, self.others, old, r, ODD)[0] for r in self.independent) for old in PARENTS}
        others = Crowd(field, {**{p: p for p in self.answers}, **family}, self.unrelated)
        out = {s: {"programs": 0, "tied": 0, "counted": 0, "truth_in_interval": 0, "inherited": 0.0, "estimate": 0.0} for s in SHARES}
        for name, (old, share, source) in truth.items():
            k, row = field.kinship(old, name, crowd), out[share]
            both = field.wrong[old] & field.wrong[name]
            row["programs"] += 1
            row["tied"] += k.related
            row["counted"] += odd_mistakes(field, others, old, name, ODD)[0] > limit[old]
            inherited = sum(source[i] == old for i in both) / len(both)
            row["truth_in_interval"] += k.low <= min(inherited, 0.995) <= k.high          # the grid of shares ends at 0.995
            row["inherited"] += inherited
            row["estimate"] += k.share
        return {str(s): {**r, "inherited": round(r["inherited"] / r["programs"], 2),
                         "estimate": round(r["estimate"] / r["programs"], 2)} for s, r in out.items()}

    def crowd_size(self):
        """The same AI writes similar programs. How many of them must the crowd hold, so that this does not look like
        descent? For each size three random crowds; the programs outside are compared with each other and with the old ones.
        """
        out = {}
        for size in (0, 5, 10, 20):
            row = out[str(size)] = {"pairs": 0, "tied": 0, "with_old": 0, "tied_to_old": 0}
            for draw in range(3):
                inside = random.Random(f"{size} {draw}").sample(self.independent, size)
                crowd = Crowd(self.field, self.family, [*self.released, *inside])
                outside = [r for r in self.independent if r not in inside]
                pairs = [self.field.kinship(a, b, crowd).related for a, b in combinations(outside, 2)]
                old = [self.field.kinship(a, b, crowd).related for a in PARENTS for b in outside]
                for key, count in (("pairs", len(pairs)), ("tied", sum(pairs)), ("with_old", len(old)), ("tied_to_old", sum(old))):
                    row[key] += count
        return out

    def opponents(self):
        """Simpler ways to do the same, with two limits.

        As planned: a program counts as found if it lies above all 30 spec programs, each compared with the old program.
        False alarms: pairs of spec programs above the same limit (the higher one of the two old programs).
        In hindsight: the best limit that one could pick after seeing all results. It lets no unrelated pair through.
        """
        folder = DATA / "plurals"
        texts = Texts({**{p: folder / f for p, f in PARENTS.items()},
                       **{r: folder / "rewrites" / f"{r}.py" for r in self.runs}})
        copies = {(a, b): s for a, b, s in read("plurals", "copydetect.json")}
        ways = {"text, own MOSS": texts.similarity, "text, copydetect": lambda a, b: copies[a, b],
                "words": texts.vocabulary, "same answers": lambda a, b: same_answers(self.field, a, b),
                "same wrong answers": lambda a, b: same_wrong(self.field, a, b), **odd_ways(self.field, self.others)}
        out = {}
        for way, score in ways.items():
            own = {t: [(a["parent"], r) for r, a in self.runs.items() if a["task"] == t] for t in TASKS[:3]}
            limit = {p: max(score(p, r) for r in self.independent) for p in PARENTS}
            strangers = [score(a, b) for a, b in combinations(self.independent, 2)]
            top = max(*limit.values(), *strangers)
            out[way] = {"planned": {"limit": {p: round(x, 3) for p, x in limit.items()},
                                    **{t: sum(score(p, r) > limit[p] for p, r in own[t]) for t in own},
                                    "false_alarms": sum(x > max(limit.values()) for x in strangers)},
                        "hindsight": {"limit": round(top, 4),
                                      **{t: sum(score(*pair) > top for pair in own[t]) for t in own}}}
        return out


def same_answers(field, a, b):
    x, y = field.answers[a], field.answers[b]
    return sum(i == j for i, j in zip(x, y)) / len(x)


def same_wrong(field, a, b):
    both = field.wrong[a] & field.wrong[b]
    return sum(field.answers[a][i] == field.answers[b][i] for i in both) / max(len(both), 1)


def odd_mistakes(field, crowd, a, b, most):
    """Only mistakes that at most `most` others in the crowd make: (shared by a and b, all of a, all of b)"""
    # Detectors vote by family, and six times 1/6 is not exactly 1 for a computer. So a tiny bit more is allowed.
    odd = {p: {i for i in field.wrong[p] if crowd.votes((i, "says", field.answers[p][i]), a, b) <= most + 1e-9} for p in (a, b)}
    return sum(field.answers[a][i] == field.answers[b][i] for i in odd[a] & odd[b]), len(odd[a]), len(odd[b])


def odd_ways(field, crowd):
    """Six variants of the simplest rule that uses our idea: count the shared odd mistakes, no excuses, no statistics."""
    def number(most):
        return lambda a, b: odd_mistakes(field, crowd, a, b, most)[0]

    def part(most):
        def score(a, b):
            shared, *all_odd = odd_mistakes(field, crowd, a, b, most)
            return shared / max(*all_odd, 1)
        return score

    return {f"odd mistakes, {name} (at most {most})": way(most) for name, way in (("number", number), ("share", part)) for most in (0, 1, 2)}


def reader():
    """The fifth opponent: a fresh AI that reads both files (data/reader). Many rewrites name their source in a comment."""
    said = {r["run"]: r["made_from_first"] for r in read("reader", "answers.json")}
    count = Counter()
    for c in read("reader", "runs.json"):
        kind = "port" if c["made_from_first"] else "spec and old program" if "." in c["first"] else "two spec programs"
        count[kind, said[c["run"]]] += 1
        if kind == "port":
            text = (DATA / "plurals" / "rewrites" / f"{c['second']}.py").read_text("utf8")
            count["port with source" if "Vanhala" in text or "Embrey" in text else "port without source", said[c["run"]]] += 1
    return {k: {"pairs": count[k, True] + count[k, False], "said_made_from": count[k, True]}
            for k in ("port", "port with source", "port without source", "spec and old program", "two spec programs")}


def opened(e):
    """In the task "view" the old file lay in the folder, but nobody said that it must be read. How many runs opened it?"""
    out = {"programs": 0, "opened": 0, "tied": 0, "by_model": {}}
    for run, about in e.runs.items():
        if about["task"] == "view":
            steps = read("plurals", "records", f"{run}.json")["steps"]
            looked = any(s.get("call") in ("Read", "Bash", "PowerShell") and "old_plural" in json.dumps(s["input"]) for s in steps)
            out["programs"] += 1
            out["opened"] += looked
            out["tied"] += looked and any(k.related for k in e.paternity(run).values())
            out["by_model"][about["model"]] = out["by_model"].get(about["model"], 0) + looked
    return {**out, "interval": interval(out["tied"], out["opened"])}


def interval(hits, n):
    """The exact 95% interval (Clopper and Pearson) for a rate of which we saw `hits` of `n`."""
    def at_most(k, p):
        return sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k + 1))

    def where(too_low):
        low, high = 0.0, 1.0
        for _ in range(50):
            middle = (low + high) / 2
            low, high = (middle, high) if too_low(middle) else (low, middle)
        return round(low, 3)
    return [where(lambda p: 1 - at_most(hits - 1, p) < 0.025) if hits else 0.0,
            where(lambda p: at_most(hits, p) > 0.025) if hits < n else 1.0]


def by_origin(pairs):
    """Sorts pairs of detectors by what their documents say: (same origin, open question, different origin, all origins).
    Open is chardet 7, an AI rewrite of chardet, against everything that comes from the same old code as chardet."""
    kin = {p: "mozilla" if about["family"] in MOZILLA else about["family"] for p, about in programs("encodings").items()}
    related = [p for p in pairs if kin[p[0]] == kin[p[1]]]
    rewrite = [p for p in pairs if {kin[p[0]], kin[p[1]]} == {"mozilla", "chardet 7"}]
    return related, rewrite, [p for p in pairs if p not in related and p not in rewrite], kin


def detectors():
    """13 released encoding detectors, new questions, blind."""
    _, _, field = load("encodings")
    family, pairs = families(field)
    related, rewrite, others, kin = by_origin(pairs)
    ties = [pair for pair, k in pairs.items() if k.related]
    ways = {"same answers": lambda a, b: same_answers(field, a, b), "same wrong answers": lambda a, b: same_wrong(field, a, b),
            **odd_ways(field, Crowd(field, kin))}
    hindsight = {}
    for way, score in ways.items():
        top = max(score(*p) for p in others + rewrite)
        hindsight[way] = {"limit": round(top, 3), "related_found": sum(score(*p) > top for p in related)}
    return {
        "known_pairs": len(KNOWN_BEFORE), "known_pairs_found": sum(tuple(sorted(p)) in ties for p in KNOWN_BEFORE),
        "ties": [[*p, numbers(pairs[p])] for p in ties],
        "different_origin": {"pairs": len(others), "tied": sum(p in ties for p in others)},
        "old_code_and_rewrite": {"pairs": len(rewrite), "tied": sum(p in ties for p in rewrite),
                                    "highest_share": round(max(pairs[p].share for p in rewrite), 2)},
        "related": {"pairs": len(related), "tied": sum(p in ties for p in related),
                    "missed": [list(p) for p in related if p not in ties]},
        "simple_ways_in_hindsight": hindsight,
        "family": family,
    }


def dating():
    """Which version of chardet is each release of its JavaScript port closest to?"""
    _, answers, field = load("encodings", "answers.json", "versions.json")
    about = programs("encodings", "versions")
    crowd = Crowd(field, {p: about[p]["family"] for p in answers})
    versions = sorted((p for p in answers if p.startswith(("chardet 7", "chardet main"))), key=lambda p: about[p]["date"])
    out = {}
    for release, pinned in PINNED.items():
        row = {v.removeprefix("chardet "): field.kinship(v, f"jschardet {release}", crowd) for v in versions}
        rate = {v: k.same / k.both_wrong for v, k in row.items()}
        closest = [v for v, x in rate.items() if x == max(rate.values())]
        published = [about[f"chardet {v}"]["date"] for v in closest if "main" not in v]
        out[release] = {"counts": {v: [k.same, k.both_wrong] for v, k in row.items()}, "pinned": pinned, "closest": closest,
                        "came_out_later": min(published) > about[f"jschardet {release}"]["date"]}
    return out


def other_words():
    """The same programs once more with the other half of the word list, and with both halves together."""
    out = {}
    for name, words in (("practice words", ["plurals/practice"]), ("all words", ["plurals", "plurals/practice"])):
        e = Experiment(words=words)
        strangers = e.strangers()
        out[name] = {"questions": len(e.questions), **{t: row["other" if t == "spec" else "own"] for t, row in e.ties(e.runs).items()},
                     "pairs": strangers["pairs"], "tied": strangers["tied"], "highest_evidence": strangers["highest_evidence"]}
    return out


def second_look():
    """The runs that do not count, because they left their folder: do they say the same?"""
    planned = runs()
    answers = {f"uncounted {r}": a for r, a in load("plurals", "uncounted.json")[1].items()}
    return Experiment(answers).ties({name: planned[name.split()[1][:4]] for name in answers})


def measure(e, everything=False, say=print):
    """The parts of the result that take a few seconds, or `everything` (one to two minutes)."""
    parts = {
        "programs": lambda: {"counted": len(e.runs), "silent": len(runs()) - len(e.runs)},
        "questions": lambda: {"plurals": len(e.questions), "encodings": len(read("encodings", "questions.json"))},
        "mistakes": lambda: {old: len(e.field.wrong[old]) for old in PARENTS},
        "ties": lambda: e.ties(e.runs),
        "intervals": lambda: {t: interval(row["other" if t == "spec" else "own"], row["programs"]) for t, row in e.ties(e.runs).items()},
        "strangers": e.strangers,
        "opened": lambda: opened(e),
        "reader": reader,
        "dating": dating,
    }
    if everything:
        from .ablation import take_away
        parts |= {"uncounted": second_look, "other_words": other_words, "released": e.blind, "mixes": e.mixes,
                  "opponents": e.opponents, "crowd_size": e.crowd_size, "detectors": detectors, "taken_away": take_away}
    start, out = time.time(), {}
    for name, part in parts.items():
        out[name] = json.loads(json.dumps(part()))
        say(f"{time.time() - start:5.0f} s  {name}")
    return out


def differences(old, new, where="results"):
    """The places where two results differ. Computers round differently, so the last digit of a broken number may differ."""
    if isinstance(old, dict) and isinstance(new, dict) and old.keys() == new.keys():
        return [d for k in old for d in differences(old[k], new[k], f"{where}.{k}")]
    if isinstance(old, list) and isinstance(new, list) and len(old) == len(new):
        return [d for k, pair in enumerate(zip(old, new)) for d in differences(*pair, f"{where}.{k}")]
    if float in (type(old), type(new)) and type(old) in (int, float) and type(new) in (int, float):
        return [] if abs(old - new) < (0.011 if abs(old) <= 1 else 0.11) else [where]
    return [] if old == new else [where]


if __name__ == "__main__":
    result = measure(Experiment(), everything=True)
    (DATA / "results.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", "utf8", newline="\n")
    print("written: data/results.json")
