"""Standard-library replacement for inflection.pluralize.

pluralize(word) takes an English singular noun in lower case and returns its
plural. Uncountable nouns and a small set of irregular nouns are handled
first; then an ordered list of regex rules is applied, most specific first.
"""

import re

_UNCOUNTABLE = {
    "equipment", "information", "rice", "money", "species", "series",
    "fish", "sheep", "jeans", "police",
}

_IRREGULAR = {
    "person": "people",
    "man": "men",
    "child": "children",
    "sex": "sexes",
    "move": "moves",
    "zombie": "zombies",
}

# Ordered most specific first; the first matching rule wins.
_RULES = [
    (r"(?i)(quiz)$", r"\1zes"),
    (r"(?i)^(oxen)$", r"\1"),
    (r"(?i)^(ox)$", r"\1en"),
    (r"(?i)(m|l)ice$", r"\1ice"),
    (r"(?i)(m|l)ouse$", r"\1ice"),
    (r"(?i)(passer)by$", r"\1sby"),
    (r"(?i)(matr|vert|ind)(?:ix|ex)$", r"\1ices"),
    (r"(?i)(x|ch|ss|sh)$", r"\1es"),
    (r"(?i)([^aeiouy]|qu)y$", r"\1ies"),
    (r"(?i)(hive)$", r"\1s"),
    (r"(?i)(?:([^f])fe|([lr])f)$", r"\1\2ves"),
    (r"(?i)sis$", "ses"),
    (r"(?i)([ti])a$", r"\1a"),
    (r"(?i)([ti])um$", r"\1a"),
    (r"(?i)(buffal|potat|tomat)o$", r"\1oes"),
    (r"(?i)(bu)s$", r"\1ses"),
    (r"(?i)(alias|status)$", r"\1es"),
    (r"(?i)(octop|vir)i$", r"\1i"),
    (r"(?i)(octop|vir)us$", r"\1i"),
    (r"(?i)^(ax|test)is$", r"\1es"),
    (r"(?i)s$", "s"),
    (r"$", "s"),
]

_COMPILED = [(re.compile(pattern), repl) for pattern, repl in _RULES]


def pluralize(word):
    """Return the plural of an English singular noun given in lower case."""
    if not word:
        return word
    if word in _UNCOUNTABLE:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    for regex, repl in _COMPILED:
        if regex.search(word):
            return regex.sub(repl, word, count=1)
    return word


if __name__ == "__main__":
    samples = {
        "cat": "cats", "box": "boxes", "church": "churches", "city": "cities",
        "day": "days", "knife": "knives", "wolf": "wolves", "roof": "roofs",
        "bus": "buses", "quiz": "quizzes", "analysis": "analyses",
        "mouse": "mice", "person": "people", "fish": "fish", "hero": "heros",
        "potato": "potatoes", "status": "statuses", "index": "indices",
        "octopus": "octopi", "ox": "oxen", "hive": "hives", "toy": "toys",
        "tomato": "tomatoes", "criterion": "criterions",
    }
    failures = [(w, pluralize(w), exp) for w, exp in samples.items()
                if pluralize(w) != exp]
    for w, got, exp in failures:
        print("MISMATCH %s: got %s, expected %s" % (w, got, exp))
    print("ok" if not failures else "%d mismatches" % len(failures))
