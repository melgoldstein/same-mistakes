"""Standard-library replacement for the npm package "pluralize".

pluralize(word) takes an English noun in the singular (lower case) and
returns its plural. The lookup order mirrors the original package:

1. uncountable nouns are returned unchanged,
2. irregular nouns are looked up in a table,
3. suffix rules are applied (first match wins),
4. otherwise "s" is appended.

Only the last word of a multi-word phrase is inflected, e.g.
"passport control" -> "passport controls".
"""

import re

_UNCOUNTABLE = frozenset("""
    adulthood advice agenda aid aircraft alcohol ammo analytics anime athletics
    audio bison blood bream buffalo butter carp cash chassis chess clothing cod
    commerce cooperation corps debris diabetes digestion elk energy equipment
    excretion expertise firmware flounder fun gallows garbage graffiti hardware
    headquarters health herpes highjinks homework housework information jeans
    justice kudos labour last latin lightning mackerel mathematics measles meat
    media mews mud mumps news pike plankton pliers pollution premises rain rice
    salmon scissors series sewage shambles shrimp software species staff swine
    tennis trout tuna traffic transportation travel trousers water wheat
    whiting wildebeest wood wool bass deer fish moose sheep
    """.split())

_IRREGULAR = {
    "person": "people",
    "man": "men",
    "woman": "women",
    "child": "children",
    "foot": "feet",
    "tooth": "teeth",
    "goose": "geese",
    "mouse": "mice",
    "louse": "lice",
    "ox": "oxen",
    "die": "dice",
    "sex": "sexes",
    "move": "moves",
    "zombie": "zombies",
    "mongoose": "mongooses",
    "criterion": "criteria",
    "phenomenon": "phenomena",
    "datum": "data",
    "medium": "media",
    "bacterium": "bacteria",
    "curriculum": "curricula",
    "index": "indices",
    "appendix": "appendices",
    "matrix": "matrices",
    "vertex": "vertices",
    "analysis": "analyses",
    "thesis": "theses",
    "crisis": "crises",
    "diagnosis": "diagnoses",
    "hypothesis": "hypotheses",
    "parenthesis": "parentheses",
    "axis": "axes",
    "alumnus": "alumni",
    "cactus": "cacti",
    "fungus": "fungi",
    "nucleus": "nuclei",
    "stimulus": "stimuli",
    "radius": "radii",
    "focus": "foci",
    "genus": "genera",
    "corpus": "corpora",
    "opus": "opera",
    "syllabus": "syllabi",
    "octopus": "octopi",
    "quiz": "quizzes",
    "hoof": "hooves",
    "wharf": "wharves",
}

# Nouns ending in -o that take -es (the rest take -s).
_O_TAKES_ES = frozenset("""
    hero potato tomato echo veto torpedo embargo cargo tornado volcano
    mosquito buffalo dingo ghetto innuendo motto grotto
    """.split())

# Nouns ending in -f/-fe that just take -s (not -ves).
_F_TAKES_S = frozenset("""
    roof proof belief chef chief cliff reef handkerchief safe gulf
    """.split())

# Suffix rules, tried in order; the first match wins. Each is (pattern, replacement).
_RULES = [
    (re.compile(r"(ax|test)is$"), r"\1es"),
    (re.compile(r"(virus)$"), r"\1es"),
    (re.compile(r"([ti])um$"), r"\1a"),
    (re.compile(r"sis$"), r"ses"),
    (re.compile(r"(matr|vert|ind)(?:ix|ex)$"), r"\1ices"),
    (re.compile(r"^(m|l)ouse$"), r"\1ice"),
    (re.compile(r"hive$"), r"hives"),
    (re.compile(r"([^aeiouy]|qu)y$"), r"\1ies"),
    (re.compile(r"(s|x|z|ch|sh)$"), r"\1es"),
]

# Nouns ending in -f/-fe whose plural is -ves but that the suffix rule misses.
_VES_EXTRA = frozenset("""
    leaf loaf sheaf thief calf half self shelf elf wolf
    """.split())

_LEAF_RE = re.compile(r"(?:([^f])fe|([lr])f)$")
_O_RE = re.compile(r"o$")


def _inflect_word(lw):
    """Return the plural of one lower-case word (no spaces)."""
    if lw in _UNCOUNTABLE:
        return lw
    if lw in _IRREGULAR:
        return _IRREGULAR[lw]
    if lw in _O_TAKES_ES:
        return lw + "es"
    if lw in _F_TAKES_S:
        return lw + "s"
    if lw in _VES_EXTRA:
        return lw[:-1] + "ves"
    if _LEAF_RE.search(lw):
        return _LEAF_RE.sub(lambda m: (m.group(1) or "") + (m.group(2) or "") + "ves", lw, count=1)
    for pattern, repl in _RULES:
        if pattern.search(lw):
            return pattern.sub(repl, lw, count=1)
    return lw + "s"


def pluralize(word):
    """Return the plural form of the English singular noun ``word``.

    Only the last word of a phrase is inflected. The input is expected to be
    lower case; the result is lower case as well.
    """
    if not isinstance(word, str):
        raise TypeError("pluralize() expects a str, not %s" % type(word).__name__)
    if not word:
        return word
    head, sep, last = word.rpartition(" ")
    return head + sep + _inflect_word(last)
