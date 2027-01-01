"""Make the plural questions by a fixed rule. No word is chosen by hand.

usage: plural_questions.py AGID_infl.txt WORDNET_noun.exc UNIMORPH_eng OUT.json [--part 0|1]

Every noun of AGID in lower case with 3 to 14 letters is a candidate. Right is every plural that AGID, WordNet or
UniMorph lists for it. The kind of a question is how AGID's first plural is formed (y>ies). The common endings >s and
>es are split by the last two letters, because programs decide by the ending. At most 25 words per kind.
--part cuts the word list in two halves (by a hash), so that one half can be kept back.
"""
import hashlib
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

PER_KIND = 25


def ending(word, plural):
    k = 0
    while k < min(len(word), len(plural)) and word[k] == plural[k]:
        k += 1
    return f"{word[k:]}>{plural[k:]}"


def read(agid, wordnet, unimorph):
    first, right = {}, defaultdict(set)
    for line in Path(agid).read_text("latin-1").splitlines():
        m = re.match(r"([a-z]{3,14}) N: (.*)", line)                   # "N?:" means: not sure that it is a noun
        if not m:
            continue
        forms = [f for f in (re.match(r"([a-z]+)([~<!?]*)", part.strip()) for part in m[2].split(",")) if f]
        sure = [f[1] for f in forms if "?" not in f[2]]
        if sure:
            first[m[1]] = sure[0]
            right[m[1]].update(f[1] for f in forms)
    for line in Path(wordnet).read_text("latin-1").splitlines():
        plural, *singulars = line.split()
        for s in singulars:
            right[s].add(plural)
    for line in Path(unimorph).read_text("utf8").splitlines():
        part = line.split("\t")
        if len(part) > 2 and part[2] == "N;PL":
            right[part[0]].add(part[1])
    return first, right


def main(agid, wordnet, unimorph, out, *part):
    first, right = read(agid, wordnet, unimorph)
    if part:
        first = {w: p for w, p in first.items() if hashlib.sha256(w.encode()).digest()[0] % 2 == int(part[1])}
    kinds = defaultdict(list)
    for word, plural in sorted(first.items()):
        rule = ending(word, plural)
        kinds[f"{rule} {word[-2:]}" if rule in (">s", ">es") else rule].append(word)
    rnd = random.Random(20261229)
    questions = [{"word": w, "kind": k, "right": sorted(right[w])}
                 for k, words in sorted(kinds.items()) for w in sorted(rnd.sample(words, min(PER_KIND, len(words))))]
    Path(out).write_text("[\n" + ",\n".join(json.dumps(q) for q in questions) + "\n]\n", "utf8", newline="\n")
    print(len(first), "nouns,", len(kinds), "kinds,", len(questions), "questions")


if __name__ == "__main__":
    main(*sys.argv[1:])
