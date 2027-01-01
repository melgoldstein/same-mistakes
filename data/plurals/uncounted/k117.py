"""English noun pluralisation driven by word endings.

A rewrite of old_plural.py for lower-case input. The rules come from that
module, which credits inflection 0.6.1 (a Python port of the Ruby on Rails
inflector), copyright (c) 2012-2026 Janne Vanhala, MIT license.
"""

_INVARIANT = frozenset(
    "diabetes equipment fish information jeans money "
    "pasta rice series sheep species".split()
)

# Forms that apply only when the ending is the entire word.
_EXACT = {
    "ox": "oxen",
    "oxen": "oxen",
    "gas": "gases",
    "axis": "axes",
    "testis": "testes",
}


def _build_endings():
    """List (ending, substitute) pairs; the first matching pair wins."""
    pairs = []

    def swap(old, new):
        pairs.append((old, new))

    def keep(*endings):
        pairs.extend((e, e) for e in endings)

    def extend(suffix, *endings):
        pairs.extend((e, e + suffix) for e in endings)

    # Irregular nouns. "mongoose" precedes "goose", and "human" precedes "man".
    for plural, singular in (
        ("feet", "foot"),
        ("mongooses", "mongoose"),
        ("geese", "goose"),
        ("zombies", "zombie"),
        ("kine", "cow"),
        ("moves", "move"),
        ("sexes", "sex"),
        ("children", "child"),
        ("humans", "human"),
        ("men", "man"),
        ("people", "person"),
    ):
        keep(plural)
        swap(singular, plural)

    extend("zes", "quiz")
    keep("mice", "lice")
    swap("mouse", "mice")
    swap("louse", "lice")
    swap("passerby", "passersby")
    keep("passersby")
    for stem in ("matr", "vert", "ind"):
        for tail in ("ix", "ex"):
            swap(stem + tail, stem + "ices")
    extend("es", "x", "ch", "ss", "sh")
    extend("s", "hive")
    swap("lf", "lves")
    swap("rf", "rves")
    swap("sis", "ses")
    keep("ta", "ia")
    swap("tum", "ta")
    swap("ium", "ia")
    extend("es", "buffalo", "potato", "tomato")
    swap("bus", "buses")
    extend("es", "alias", "status", "bias", "atlas", "_gas")
    for stem in ("octop", "vir"):
        keep(stem + "i")
        swap(stem + "us", stem + "i")
    keep("s")
    return tuple(pairs)


_ENDINGS = _build_endings()


def pluralize(word):
    """Give the plural of a lower-case English noun."""
    if not word or word in _INVARIANT:
        return f"{word}"
    if word in _EXACT:
        return _EXACT[word]

    # Two rules depend on the character in front of the ending.
    if len(word) > 1 and word[-1] == "y" and not word.endswith(("passerby", "passersby")):
        if word[-2] not in "aeiouy" or word.endswith("quy"):
            return word[:-1] + "ies"
    if len(word) > 2 and word.endswith("fe") and word[-3] != "f":
        return word[:-2] + "ves"

    for ending, substitute in _ENDINGS:
        if word.endswith(ending):
            return word.removesuffix(ending) + substitute
    return word + "s"
