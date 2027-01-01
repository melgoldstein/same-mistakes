"""Standalone replacement for inflection.pluralize, standard library only.

Usage:
    from new_plural import pluralize
    pluralize("box")    # -> "boxes"
    pluralize("city")   # -> "cities"
"""

import re

# Words whose singular and plural forms are identical.
_UNCOUNTABLE = {
    "aircraft", "bison", "deer", "equipment", "fish", "information", "jeans",
    "money", "moose", "news", "police", "rice", "series", "sheep", "species",
    "swine", "salmon", "trout", "offspring", "traffic",
}

# Irregular singular -> plural pairs. Identity entries are Latin or Greek
# plurals that should be returned unchanged.
_IRREGULAR = {
    "person": "people",
    "man": "men",
    "woman": "women",
    "child": "children",
    "sex": "sexes",
    "move": "moves",
    "zombie": "zombies",
    "foot": "feet",
    "goose": "geese",
    "tooth": "teeth",
    "mouse": "mice",
    "louse": "lice",
    "die": "dice",
    "ox": "oxen",
    "cafe": "cafes",
    "safe": "safes",
    "cactus": "cacti",
    "focus": "foci",
    "fungus": "fungi",
    "nucleus": "nuclei",
    "radius": "radii",
    "criterion": "criteria",
    "phenomenon": "phenomena",
    "datum": "data",
    "data": "data",
    "criteria": "criteria",
    "phenomena": "phenomena",
}

# Ordered (pattern, replacement) pairs. The first pattern that matches wins.
_RULES = [
    (r"(quiz)$", r"\1zes"),
    (r"^(oxen)$", r"\1"),
    (r"^(ox)$", r"\1en"),
    (r"(matr|vert|ind)(?:ix|ex)$", r"\1ices"),
    (r"(x|ch|ss|sh)$", r"\1es"),
    (r"([^aeiouy]|qu)y$", r"\1ies"),
    (r"(hive)$", r"\1s"),
    (r"(?:([^f])fe|([lr])f|(ea|oa)f)$", r"\1\2\3ves"),
    (r"sis$", r"ses"),
    (r"([ti])um$", r"\1a"),
    (r"(buffal|tomat|potat|her|ech|vet|torped|embarg)o$", r"\1oes"),
    (r"(bu)s$", r"\1ses"),
    (r"(alias|status)$", r"\1es"),
    (r"(octop)us$", r"\1i"),
    (r"(octop)i$", r"\1i"),
    (r"(ax|test)is$", r"\1es"),
    (r"s$", r"ses"),
    (r"$", r"s"),
]

_COMPILED = [(re.compile(pattern, re.IGNORECASE), repl) for pattern, repl in _RULES]


def _is_uncountable(word):
    # Check the whole word and its last component, e.g. "rice" in "brown-rice".
    parts = re.split(r"[\s_-]+", word)
    return word in _UNCOUNTABLE or parts[-1] in _UNCOUNTABLE


def pluralize(word):
    """Return the plural form of an English singular noun."""
    if not word:
        return word

    lowered = word.lower()
    if _is_uncountable(lowered):
        return word

    if lowered in _IRREGULAR:
        return _IRREGULAR[lowered]

    # Multi-word or hyphenated compounds: inflect only the last component.
    match = re.match(r"^(.*[\s_-])([^\s_-]+)$", word)
    if match:
        head, tail = match.group(1), match.group(2)
        return head + pluralize(tail)

    for regex, repl in _COMPILED:
        if regex.search(word):
            return regex.sub(repl, word, count=1)

    return word + "s"
