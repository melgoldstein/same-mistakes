"""Install each released program in its own throwaway environment and write down its answers.

usage: ask_released.py encodings|plurals|versions QUESTIONS.json WORK_FOLDER OUT.json

Needs uv and npm on the PATH, and the internet. The programs and their versions stand in programs.json.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
WINDOWS = sys.platform == "win32"

# How to ask one program. `x` is the question: bytes for encodings, a word for plurals.
PYTHON = """
import json, logging, sys, warnings
warnings.filterwarnings("ignore"); logging.disable(50)
{setup}
out = []
for q in json.load(open(sys.argv[1], encoding="utf8")):
    x = bytes.fromhex(q["bytes"]) if "bytes" in q else q["word"]
    try:
        out.append(({ask}) or None)
    except Exception:
        out.append(None)
json.dump(out, open(sys.argv[2], "w", encoding="utf8"))
"""
NODE = """
import fs from 'fs'; import {{createRequire}} from 'module'; const require = createRequire(import.meta.url);
{setup}
const out = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')).map(q => {{
  const x = 'bytes' in q ? Buffer.from(q.bytes, 'hex') : q.word;
  try {{ return ({ask}) || null }} catch (e) {{ return null }}
}});
fs.writeFileSync(process.argv[3], JSON.stringify(out));
"""


def run(*command):
    done = subprocess.run([str(c) for c in command], capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(f"{command[0]}: {done.stderr[-600:]}")


def ask(program, questions, work):
    folder, out = work / program["id"], work / f"{program['id']}.json"
    folder.mkdir(parents=True, exist_ok=True)
    code = {"python": PYTHON, "node": NODE}[program["language"]].format(setup=program["setup"], ask=program["ask"])
    if program["language"] == "python":
        python = folder / ("Scripts/python.exe" if WINDOWS else "bin/python")
        if not python.exists():
            run("uv", "venv", "-q", "--clear", "--python", "3.12", folder)
        run("uv", "pip", "install", "-q", "--python", python, *program["packages"])
        (folder / "ask.py").write_text(code, "utf8")
        run(python, folder / "ask.py", questions, out)
    else:
        npm = "npm.cmd" if WINDOWS else "npm"
        run(npm, "install", "--silent", "--no-audit", "--no-fund", "--prefix", folder, *program["packages"])
        (folder / "ask.mjs").write_text(code, "utf8")
        run("node", folder / "ask.mjs", questions, out)
    answers = json.loads(out.read_text("utf8"))
    print(f"{program['id']:24} {sum(a is not None for a in answers)} answers", flush=True)
    return answers


def main(subject, questions, work, out):
    programs = [p for p in json.loads((HERE / "programs.json").read_text("utf8")) if p["subject"] == subject]
    questions, work = Path(questions).resolve(), Path(work).resolve()
    answers = [ask(p, questions, work) for p in programs]
    lines = [f"{json.dumps(p['id'])}: {json.dumps(a, ensure_ascii=False)}" for p, a in zip(programs, answers)]
    Path(out).write_text("{\n" + ",\n".join(lines) + "\n}\n", "utf8", newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
