"""Stand-in for ``inflection.pluralize``.

It reproduces the behaviour of the package, including results that are not
good English (cow -> kine, roof -> roofs, campus -> campus, blouse -> blice).
"""

__all__ = ["pluralize"]

# Same in singular and plural; compared with the whole word only.
_UNCOUNTABLE = frozenset(
    "equipment fish information jeans money rice series sheep species".split()
)

# Whole-word exceptions.
_WHOLE = {"ox": "oxen", "oxen": "oxen"}

# (word endings, characters to cut, text to add). The first match wins, so
# specific endings must stay above general ones.
_ENDINGS = (
    # irregular nouns, also as the last part of a compound
    (("human",), 0, "s"),
    (("man",), 2, "en"),
    (("person",), 4, "ople"),
    (("child",), 0, "ren"),
    (("cow",), 3, "kine"),
    # already plural (this also catches words such as "omen" and "slice")
    (("men", "people", "children", "kine", "mice", "lice"), 0, ""),
    (("octopi", "viri", "ta", "ia"), 0, ""),
    (("passersby",), 0, ""),
    # Latin and Greek
    (("matrix", "matrex", "vertix", "vertex", "indix", "index"), 2, "ices"),
    (("octopus", "virus"), 2, "i"),
    (("sis", "axis", "testis"), 2, "es"),
    (("tum", "ium"), 2, "a"),
    # other special words
    (("mouse", "louse"), 4, "ice"),
    (("passerby",), 2, "sby"),
    (("quiz",), 0, "zes"),
    (("buffalo", "potato", "tomato"), 0, "es"),
    # general spelling rules
    (("bus", "alias", "status", "x", "ch", "ss", "sh"), 0, "es"),
    (("lf", "rf"), 1, "ves"),
    (("ffe",), 0, "s"),
    (("s",), 0, ""),
)


def pluralize(word):
    """Return the plural form of the English noun *word*."""
    lower = word.lower()
    if not word or lower in _UNCOUNTABLE:
        return word
    if lower in _WHOLE:
        return word[0] + _WHOLE[lower][1:]

    for endings, cut, add in _ENDINGS:
        if lower.endswith(endings):
            return word[: len(word) - cut] + add

    # The next two rules need at least one letter before the ending.
    if len(word) > 2 and lower.endswith("fe"):
        return word[:-2] + "ves"
    if len(word) > 1 and lower[-1] == "y":
        if lower[-2] not in "aeiouy" or lower.endswith("quy"):
            return word[:-1] + "ies"
    return word + "s"
