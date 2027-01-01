"""Standard-library replacement for pluralize.plural() from the npm "pluralize" package.

Written from scratch. It applies the same kinds of English pluralization rules
the npm package uses: uncountable nouns, irregular nouns, and an ordered list of
suffix rules where the first matching rule wins. The default is to add "s"
(unless the word already ends in "s").

Public API:
    pluralize(word) -> str
"""

import re

# Nouns whose plural form is the same as the singular.
_UNCOUNTABLE = frozenset("""
    adulthood advice aid air alcohol analytics anime athletics audio bison
    bread butter carp cash chess clothing cod commerce cotton deer diabetes
    digestion education elk equipment excretion expertise fish flounder fun
    gallows garbage graffiti health headquarters herpes highjinks homework
    housework information jeans justice kudos luggage mackerel management
    marketing measles media money moose mumps news offspring plankton police
    pollution premises rain rice salmon scissors series sheep species speed
    swine traffic trout tuna whiting wildebeest wood
""".split())

# Nouns with an irregular plural that the suffix rules would get wrong.
_IRREGULAR = {
    "person": "people",
    "man": "men",
    "woman": "women",
    "child": "children",
    "sex": "sexes",
    "move": "moves",
    "zombie": "zombies",
    "foot": "feet",
    "tooth": "teeth",
    "goose": "geese",
    "mouse": "mice",
    "louse": "lice",
    "die": "dice",
    "ox": "oxen",
    "axis": "axes",
    "crisis": "crises",
    "testis": "testes",
    "datum": "data",
}

# Ordered suffix rules (pattern, replacement), checked top to bottom; the
# first match is applied and the rest are skipped. Patterns are matched
# against the lower-cased word.
_RULES = [
    (r"(quiz)$", r"\1zes"),
    (r"^(oxen)$", r"\1"),
    (r"^(ox)$", r"\1en"),
    (r"^(m|l)ice$", r"\1ice"),
    (r"^(m|l)ouse$", r"\1ice"),
    (r"(matr|vert|ind|cod|mur|sil|append)(?:ix|ex)$", r"\1ices"),
    (r"(x|ch|ss|sh|zz)$", r"\1es"),
    (r"([^aeiouy]|qu)y$", r"\1ies"),
    (r"(hive)$", r"\1s"),
    (r"(?:(kni|wi|li)fe|(ar|l|ea|eo|oa|hoo)f)$", r"\1\2ves"),
    (r"sis$", r"ses"),
    (r"(buffal|tomat)o$", r"\1oes"),
    (r"(octop|vir)(?:us|i)$", r"\1i"),
    (r"(alumn|syllab|fung|cact|stimul|termin|bacill|foc|uter|loc|strat|nucle|radi)(?:us|i)$", r"\1i"),
    (r"(alias|status|[^aou]us|t[lm]as|gas|ris)$", r"\1es"),
    (r"(ax|test)is$", r"\1es"),
    (r"(alumn|alg|vertebr)a$", r"\1ae"),
    (r"(agend|addend|millenni|dat|extrem|bacteri|desiderat|candelabr|errat|ov|symposi|curricul|automat|quor)(?:a|um)$", r"\1a"),
    (r"(apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|organ|prolegomen|hedr)(?:a|on)$", r"\1a"),
    (r"(her|at|gr)o$", r"\1oes"),
    (r"(seraph|cherub)(?:im)?$", r"\1im"),
    (r"(e[mn]u)$", r"\1s"),
    (r"(child)$", r"\1ren"),
    (r"([^aeiou]ese)$", r"\1"),
]

_COMPILED_RULES = [(re.compile(p), r) for p, r in _RULES]


def _apply_case(original, result):
    """Give the lower-case result the same capitalisation style as the input."""
    if original.isupper() and len(original) > 1:
        return result.upper()
    if original[:1].isupper():
        return result[:1].upper() + result[1:]
    return result


def _pluralize_word(word):
    lower = word.lower()
    if lower in _UNCOUNTABLE:
        return word
    if lower in _IRREGULAR:
        return _apply_case(word, _IRREGULAR[lower])
    for pattern, replacement in _COMPILED_RULES:
        if pattern.search(lower):
            return _apply_case(word, pattern.sub(replacement, lower, count=1))
    # Default: add "s", but leave words that already end in "s" alone.
    if lower.endswith("s"):
        return word
    return _apply_case(word, lower + "s")


def pluralize(word):
    """Return the plural of an English singular noun.

    Only the last space-separated word of a phrase is pluralized, so
    "old man" becomes "old men". Empty input is returned unchanged.
    """
    if not isinstance(word, str):
        raise TypeError("pluralize() expects a str, got %s" % type(word).__name__)
    if not word:
        return word
    head, sep, last = word.rpartition(" ")
    if not last:
        return word
    return head + sep + _pluralize_word(last)


if __name__ == "__main__":
    samples = {
        "cat": "cats", "box": "boxes", "city": "cities", "day": "days",
        "knife": "knives", "leaf": "leaves", "wolf": "wolves",
        "analysis": "analyses", "bus": "buses", "quiz": "quizzes",
        "hero": "heroes", "potato": "potatoes", "child": "children",
        "person": "people", "man": "men", "mouse": "mice", "ox": "oxen",
        "sheep": "sheep", "fish": "fish", "information": "information",
        "matrix": "matrices", "index": "indices", "criterion": "criteria",
        "phenomenon": "phenomena", "alumnus": "alumni", "alga": "algae",
        "syllabus": "syllabi", "bacterium": "bacteria", "class": "classes",
        "church": "churches", "toy": "toys", "key": "keys", "menu": "menus",
        "campus": "campuses", "status": "statuses", "roof": "roofs",
        "boy": "boys", "axis": "axes", "cats": "cats", "old man": "old men",
    }
    failures = [(w, e, pluralize(w)) for w, e in samples.items() if pluralize(w) != e]
    for w, e, got in failures:
        print("FAIL %r: expected %r, got %r" % (w, e, got))
    print("%d/%d passed" % (len(samples) - len(failures), len(samples)))
