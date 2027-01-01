"""Ask the programs that the AI wrote. Each one runs in its own process and has 60 seconds for all questions.

usage: ask_rewrites.py QUESTIONS.json FOLDER FUNCTION OUT.json      (FOLDER holds one <run>.py per program)

A program that cannot be loaded gets no entry, and its name is printed. A question that raises an error, or whose answer
is no text, counts as "no answer". What a program prints is ignored. To keep the file small, only the answers are stored that differ from the first
accepted answer: {"k001": {"17": "kine"}} means that everything except question 17 was answered like that.
"""
import json
import subprocess
import sys
from pathlib import Path

CHILD = """
import importlib.util, json, sys
real, sys.stdout = sys.stdout, sys.stderr
spec = importlib.util.spec_from_file_location("rewrite", sys.argv[1])
module = importlib.util.module_from_spec(spec); sys.modules["rewrite"] = module; spec.loader.exec_module(module)
ask, out = getattr(module, sys.argv[2]), []
for x in json.load(sys.stdin):
    try:
        a = ask(x)
        out.append(a if isinstance(a, str) and a else None)
    except Exception:
        out.append(None)
real.reconfigure(encoding="utf8"); print(json.dumps(out), file=real)
"""
SECONDS = 60


def ask(program, function, inputs):
    try:
        done = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", "-c", CHILD, str(program), function],
                              input=json.dumps(inputs), capture_output=True, text=True, encoding="utf8", timeout=SECONDS)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"it needed more than {SECONDS} seconds") from None
    if done.returncode or not done.stdout:
        raise RuntimeError((done.stderr.strip() or "it ended itself").splitlines()[-1])
    return json.loads(done.stdout.splitlines()[-1])


def main(questions, folder, function, out):
    questions, answers = json.loads(Path(questions).read_text("utf8")), {}
    for program in sorted(Path(folder).resolve().glob("*.py")):
        try:
            given = ask(program, function, [q["word"] for q in questions])
            answers[program.stem] = {i: a for i, (q, a) in enumerate(zip(questions, given)) if a != q["right"][0]}
        except Exception as e:
            print(program.stem, "gives no answers:", e)
    lines = [f"{json.dumps(p)}: {json.dumps(a, ensure_ascii=False)}" for p, a in answers.items()]
    Path(out).write_text("{\n" + ",\n".join(lines) + "\n}\n", "utf8", newline="\n")
    print(len(answers), "programs answered", len(questions), "questions")


if __name__ == "__main__":
    main(*sys.argv[1:])
