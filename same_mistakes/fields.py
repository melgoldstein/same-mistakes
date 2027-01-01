"""The subjects in which programs are examined: what is a question, what is a habit, which answers count as equal."""
import codecs
import json
from functools import lru_cache
from pathlib import Path

from .kinship import Field

DATA = Path(__file__).resolve().parent.parent / "data"

# Names that detectors use and Python's codec table does not know.
ENCODING_NAMES = {"x-mac-cyrillic": "mac-cyrillic", "windows-874": "cp874", "mac-centraleurope": "mac-latin2"}


@lru_cache(maxsize=None)
def codec(label):
    try:
        return codecs.lookup(ENCODING_NAMES.get(label.lower(), label)).name
    except LookupError:
        return None


@lru_cache(maxsize=None)
def reading(raw, label):
    """What the bytes say if the label is right. Two labels with the same reading are the same answer."""
    name = codec(label)
    return raw.decode(name, "replace") if name else f"unknown encoding {label}"


def ending(word, answer):
    """The rule behind a plural, as cut and add: knife, knifes -> ('', 's'); blouse, blice -> ('ouse', 'ice')."""
    k = 0
    while k < min(len(word), len(answer)) and word[k] == answer[k]:
        k += 1
    return word[k:], answer[k:]


def encodings(questions, answers):
    raw = [bytes.fromhex(q["bytes"]) for q in questions]
    given = {p: [reading(raw[i], a) if a else None for i, a in enumerate(said)] for p, said in answers.items()}
    label = {}
    for said in answers.values():
        for i, a in enumerate(said):
            if a:
                label.setdefault((i, reading(raw[i], a)), a)
    return Field([q["kind"] for q in questions], [{q["text"]} for q in questions], given,
                 habit=lambda i, a: label[i, a], apply=lambda h, i: reading(raw[i], h))


def plurals(questions, answers):
    word = [q["word"] for q in questions]

    def apply(rule, i):
        cut, add = rule
        return word[i][:len(word[i]) - len(cut)] + add if word[i].endswith(cut) else None

    return Field([q["kind"] for q in questions], [set(q["right"]) for q in questions], answers,
                 habit=lambda i, a: ending(word[i], a), apply=apply)


SUBJECTS = {"encodings": encodings, "plurals": plurals}


def unpack(given, questions):
    """Short form of a program's answers: only those that differ from the first accepted answer."""
    return [given.get(str(i), q["right"][0]) for i, q in enumerate(questions)]


def load(subject, *answer_files):
    folder = DATA / subject
    questions = json.loads((folder / "questions.json").read_text("utf8"))
    answers = {}
    for name in answer_files or ["answers.json"]:
        for program, given in json.loads((folder / name).read_text("utf8")).items():
            answers[program] = given if isinstance(given, list) else unpack(given, questions)
    return questions, answers, SUBJECTS[subject.split("/")[0]](questions, answers)
