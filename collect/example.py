"""Writes examples/detectors.json: every fourth encoding question with the labels of all 13 detectors, in small letters.

This is the format that `python -m same_mistakes --compare FILE.json` reads. A label is right if it reads the bytes right.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from same_mistakes.fields import load, reading  # noqa: E402

INDEPENDENT = ["cchardet 3.2.0", "chardet 5.2.0", "chardet 7.8.0", "chardet.js", "chardetng", "charset-normalizer"]


def main():
    questions = load("encodings")[0]
    said = {p: [a and a.lower() for a in given]
            for p, given in json.loads((HERE / "data" / "encodings" / "answers.json").read_text("utf8")).items()}
    out = {"questions": [], "independent": INDEPENDENT, "answers": {p: given[::4] for p, given in said.items()}}
    for i, q in list(enumerate(questions))[::4]:
        labels = sorted({given[i] for given in said.values() if given[i]})
        right = [a for a in labels if reading(bytes.fromhex(q["bytes"]), a) == q["text"]]
        out["questions"].append({"kind": q["kind"], "right": right or [q["kind"].split()[1]]})
    lines = [f'"{key}": [\n' + ",\n".join(json.dumps(q) for q in out[key]) + "\n]" for key in ("questions",)]
    lines += [f'"independent": {json.dumps(INDEPENDENT)}',
              '"answers": {\n' + ",\n".join(f"{json.dumps(p)}: {json.dumps(a)}" for p, a in out["answers"].items()) + "\n}"]
    (HERE / "examples").mkdir(exist_ok=True)
    (HERE / "examples" / "detectors.json").write_text("{\n" + ",\n".join(lines) + "\n}\n", "utf8", newline="\n")
    print(len(out["questions"]), "questions,", len(out["answers"]), "programs")


if __name__ == "__main__":
    main()
