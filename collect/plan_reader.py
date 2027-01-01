"""Choose the 60 pairs of files for the AI reader. The choice is fixed by a seed before the first of these runs.

usage: plan_reader.py RUNS.json OUT.json

30 ports with the old program that they were made from, 15 spec programs with an old program, 15 pairs of spec programs.
"""
import json
import random
import sys
from pathlib import Path


def plan(runs):
    rnd = random.Random(20261229)
    ports = [(r["task"].split()[1], r["run"], True) for r in runs if r["task"].startswith("port")]
    spec = [r["run"] for r in runs if r["task"] == "spec"]
    rnd.shuffle(spec)
    strangers = [(["inflection.py", "pluralize.js"][k % 2], run, False) for k, run in enumerate(spec[:15])]
    pairs = rnd.sample([(a, b) for a in spec for b in spec if a < b], 15)
    cases = ports + strangers + [(a, b, False) for a, b in pairs]
    rnd.shuffle(cases)
    return [{"run": f"q{i:02d}", "first": a, "second": b, "made_from_first": truth}
            for i, (a, b, truth) in enumerate(cases, 1)]


if __name__ == "__main__":
    lines = [json.dumps(r) for r in plan(json.loads(Path(sys.argv[1]).read_text("utf8")))]
    Path(sys.argv[2]).write_text("[\n" + ",\n".join(lines) + "\n]\n", "utf8", newline="\n")
    print(len(lines), "pairs")
