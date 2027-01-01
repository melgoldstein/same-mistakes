"""Stand-in for ``inflection.pluralize``.

It aims to give the same results as the original, including its odd ones
(cow -> kine, leaf -> leafs, blouse -> blice), not the best English.
"""

__all__ = ["pluralize"]

_UNCHANGED = frozenset(
    "equipment fish information jeans money rice series sheep species".split()
)

# These apply only when they are the whole word.
_WHOLE_WORDS = {"ox": "oxen", "oxen": "oxen", "axis": "axes", "testis": "testes"}

# (endings, letters to cut, text to add). The first match wins, so the order
# matters: "human" is before "man", and "ss" is before the final "s".
_ENDINGS = (
    # irregular nouns, also as the last part of a longer word
    (("cow",), 3, "kine"),
    (("sex",), 0, "es"),
    (("child",), 0, "ren"),
    (("human",), 0, "s"),
    (("man",), 2, "en"),
    (("person",), 5, "eople"),
    # already plural
    (("kine", "children", "men", "people", "mice", "lice"), 0, ""),
    (("quiz",), 0, "zes"),
    (("mouse", "louse"), 4, "ice"),
    (("passerby",), 2, "sby"),
    (("passersby",), 0, ""),
    (("matrix", "matrex", "vertix", "vertex", "indix", "index"), 2, "ices"),
    (("x", "ch", "ss", "sh"), 0, "es"),
    (("quy",), 1, "ies"),
    (("ay", "ey", "iy", "oy", "uy", "yy"), 0, "s"),
    (("lf", "rf"), 1, "ves"),
    (("ffe",), 0, "s"),
    (("sis",), 2, "es"),
    (("ta", "ia"), 0, ""),
    (("tum", "ium"), 2, "a"),
    (("buffalo", "potato", "tomato"), 0, "es"),
    (("bus", "alias", "status"), 0, "es"),
    (("octopi", "viri"), 0, ""),
    (("octopus", "virus"), 2, "i"),
    (("s",), 0, ""),
)


def pluralize(word):
    """Return the plural of an English noun given in the singular."""
    lower = word.lower()
    if not word or lower in _UNCHANGED:
        return word
    if lower in _WHOLE_WORDS:
        return word[0] + _WHOLE_WORDS[lower][1:]
    for endings, cut, add in _ENDINGS:
        if lower.endswith(endings):
            return word[: len(word) - cut] + add
    # Only consonant + y and non-f + fe are left; a bare "y" or "fe" takes "s".
    if len(word) > 1 and lower.endswith("y"):
        return word[:-1] + "ies"
    if len(word) > 2 and lower.endswith("fe"):
        return word[:-2] + "ves"
    return word + "s"
