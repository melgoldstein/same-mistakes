"""Make the list of the 120 AI runs. The order is fixed by a seed before the first run.

usage: plan_runs.py OUT.json

Ten blocks of twelve runs. In each block every condition comes once per model, so that a day that goes badly, or an
early stop, hits all conditions alike. Port, view and name take turns with the two old programs.
"""
import json
import random
import sys
from pathlib import Path

MODELS = ["opus", "sonnet", "haiku"]
PARENTS = ["inflection.py", "pluralize.js"]


def plan():
    rnd, runs = random.Random(20261229), []
    for block in range(10):
        cell = [{"task": "spec", "model": m} for m in MODELS]
        cell += [{"task": f"{c} {PARENTS[(block + k) % 2]}", "model": m}
                 for c in ("port", "view", "name") for k, m in enumerate(MODELS)]
        rnd.shuffle(cell)
        runs += cell
    return [{"run": f"k{i:03d}", **r} for i, r in enumerate(runs, 1)]


if __name__ == "__main__":
    lines = [json.dumps(r) for r in plan()]
    Path(sys.argv[1]).write_text("[\n" + ",\n".join(lines) + "\n]\n", "utf8", newline="\n")
    print(len(lines), "runs")
