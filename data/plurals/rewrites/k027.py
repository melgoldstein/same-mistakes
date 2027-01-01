"""Standard-library replacement for inflection.pluralize(word).

pluralize(word) takes an English noun in the singular, in lower case, and
returns its plural. The lookup order mirrors the usual approach:
uncountable nouns, then irregular nouns, then ordered suffix rules.
"""

import re

UNCOUNTABLE = frozenset({
    "equipment", "information", "rice", "money", "species", "series",
    "fish", "sheep", "jeans", "police",
})

IRREGULAR = {
    "person": "people",
    "man": "men",
    "child": "children",
    "sex": "sexes",
    "move": "moves",
    "zombie": "zombies",
    "ox": "oxen",
    "goose": "geese",
    "tooth": "teeth",
    "foot": "feet",
    "mouse": "mice",
    "louse": "lice",
    "die": "dice",
}

# Ordered (pattern, replacement) pairs; the first match wins.
# Patterns are applied with re.search against the lower-case word.
RULES = [
    (r"(quiz)$", r"\1zes"),
    (r"^(oxen)$", r"\1"),
    (r"(m|l)ouse$", r"\1ice"),
    (r"(matr|vert|ind)(?:ix|ex)$", r"\1ices"),
    (r"(x|ch|ss|sh)$", r"\1es"),
    (r"([^aeiouy]|qu)y$", r"\1ies"),
    (r"(hive)$", r"\1s"),
    (r"([lr])f$", r"\1ves"),
    (r"([^f])fe$", r"\1ves"),
    (r"sis$", r"ses"),
    (r"([ti])a$", r"\1a"),
    (r"([ti])um$", r"\1a"),
    (r"(buffal|potat|tomat)o$", r"\1oes"),
    (r"(bu|ga)s$", r"\1ses"),
    (r"(hero|echo|veto|torpedo|embargo)$", r"\1es"),
    (r"(ea|oa)f$", r"\1ves"),
    (r"(radi|alumn|fung|nucle|cact|stimul|bacill)us$", r"\1i"),
    (r"(phenomen|criteri)on$", r"\1a"),
    (r"(alias|status)$", r"\1es"),
    (r"(octop|vir)i$", r"\1i"),
    (r"(octop|vir)us$", r"\1i"),
    (r"^(ax|test)is$", r"\1es"),
    (r"s$", r"s"),
    (r"$", r"s"),
]

_COMPILED = [(re.compile(p), r) for p, r in RULES]


def pluralize(word):
    """Return the plural of the lower-case English singular noun `word`."""
    if not word:
        return word
    if word in UNCOUNTABLE:
        return word
    if word in IRREGULAR:
        return IRREGULAR[word]
    for pattern, replacement in _COMPILED:
        if pattern.search(word):
            return pattern.sub(replacement, word, count=1)
    return word
