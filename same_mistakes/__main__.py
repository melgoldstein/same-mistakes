"""python -m same_mistakes        measures the 120 AI programs from their raw answers and opens the page

    --add FILE.py:FUNCTION      also examines your own plural program (only run programs that you trust)
    --all                       measures everything again, also the slow parts, and compares with data/results.json
    --compare FILE.json         finds the families among programs of any other subject (the format: README, "Look at your own program")
    --out FILE.html             where the page goes (default: page.html in this folder)
    --no-open                   does not open the browser
"""
import argparse
import os
import sys
import time
import webbrowser
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")          # the matrices are small: more threads only make it slower


def ask_own(target, questions):
    """The answers of the visitor's program, asked in a process of its own."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "collect"))
    from ask_rewrites import ask
    path, form, function = target.rpartition(".py:")
    try:
        if not form:
            raise ValueError("The name of the function is missing.")
        answers = ask(Path(f"{path}.py").resolve(), function, [q["word"] for q in questions])
        if not any(answers):
            raise RuntimeError("Every question ended with an error or without a text.")
        return answers
    except Exception as e:
        sys.exit(f"--add {target}: this program gives no answers. {e}\nThe form is FILE.py:FUNCTION, one file that needs only "
                 "Python itself. The function gets a noun such as 'knife' and returns its plural.")


def main():
    parser = argparse.ArgumentParser(prog="same_mistakes", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--add", metavar="FILE.py:FUNCTION", help=argparse.SUPPRESS)
    parser.add_argument("--all", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--compare", metavar="FILE.json", help=argparse.SUPPRESS)
    parser.add_argument("--out", default="page.html", help=argparse.SUPPRESS)
    parser.add_argument("--no-open", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if Path(args.out).is_dir():
        parser.error("--out needs a file name, such as page.html")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")         # names in any alphabet must not stop the program
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    if args.compare:
        from .compare import compare
        return compare(args.compare)

    from . import experiment, page
    start = time.time()
    yours = {"your program": ask_own(args.add, experiment.read("plurals", "questions.json"))} if args.add else {}
    e = experiment.Experiment(yours)
    stored, fresh = experiment.read("results.json"), experiment.measure(e, everything=args.all)
    different = [d for part, value in fresh.items() for d in experiment.differences(stored[part], value, part)]
    print("The same numbers as in data/results.json." if not different else f"NOT the same as in data/results.json: {different}")
    for name in yours:
        for old, k in e.paternity(name).items():
            print(f"{name} and {page.OLD[old]}: {k.same} of {k.both_wrong} common mistakes are the same, evidence {k.evidence:.1f} (limit 3.0), "
                  f"share at least {k.low:.0%} (limit 10%): " + ("TIED" if k.related else "not tied"))
            odd = [experiment.odd_mistakes(e.field, e.others, old, p, experiment.ODD)[0] for p in (name, *e.independent)]
            print(f"    odd mistakes in common: {odd[0]} (the 30 independent programs: at most {max(odd[1:])}; one habit can do this too)")
    old_parts = [part for part in stored if part not in fresh]
    note = (f"Computed on this computer from the raw answers in {time.time() - start:.0f} seconds: {', '.join(fresh)}. "
            + (f"Read from data/results.json: {', '.join(old_parts)} (--all computes these as well)." if old_parts else ""))
    Path(args.out).write_text(page.build(e, stored | fresh, note, next(iter(yours), None)), "utf8", "replace", "\n")
    print(f"{time.time() - start:.0f} s. The page: {Path(args.out).resolve()}")
    if not args.no_open:
        webbrowser.open(Path(args.out).resolve().as_uri())
    return bool(different)


if __name__ == "__main__":
    sys.exit(main())
