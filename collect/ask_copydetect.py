"""Similarity by the package copydetect 0.5.0, an open version of MOSS, with its default settings.

usage: ask_copydetect.py RUNS.json FOLDER OUT.json       (needs: pip install copydetect==0.5.0)

Compares every counted program with both old programs, and all pairs of spec programs. The number is the larger of the
two shares "copied tokens / all tokens of this file".
"""
import json
import sys
from itertools import combinations
from pathlib import Path

from copydetect import CodeFingerprint, compare_files

NOISE, GUARANTEE = 25, 30                                                   # the defaults of its command line


def main(runs, folder, out):
    runs, folder = json.loads(Path(runs).read_text("utf8")), Path(folder)
    old = {"inflection.py": folder.parent / "old_plural.py", "pluralize.js": folder.parent / "old_plural.js"}
    files = {**old, **{r["run"]: folder / f"{r['run']}.py" for r in runs}}
    prints = {name: CodeFingerprint(str(p), NOISE, GUARANTEE - NOISE + 1) for name, p in files.items()}
    spec = [r["run"] for r in runs if r["task"] == "spec"]
    pairs = [(o, r["run"]) for o in old for r in runs] + list(combinations(spec, 2))
    lines = [json.dumps([a, b, round(float(max(compare_files(prints[a], prints[b])[1])), 4)]) for a, b in pairs]
    Path(out).write_text("[\n" + ",\n".join(lines) + "\n]\n", "utf8", newline="\n")
    print(len(lines), "pairs")


if __name__ == "__main__":
    main(*sys.argv[1:])
