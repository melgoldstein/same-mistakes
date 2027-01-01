"""Stand-in for ``inflection.pluralize``, standard library only.

The aim is to give the same results as the original, including where they
are not good English (``gas`` -> ``gas``, ``cow`` -> ``kine``).
"""

__all__ = ["pluralize"]

# Unchanged when they are the last whole word of the input
# ("fish" and "jelly fish", but not "goldfish").
_UNCOUNTABLE = frozenset(
    "equipment fish information jeans money rice series sheep species".split()
)

# Apply only when they are the entire input.
_WHOLE_WORDS = {
    "ox": "oxen",
    "oxen": "oxen",
    "axis": "axes",
    "testis": "testes",
}

# (ending, characters to drop, text to add). The first match wins, so
# special endings must stand before the general ones that they overlap.
_ENDINGS = (
    # irregular nouns, also at the end of compounds
    ("human", 0, "s"),
    ("man", 2, "en"),
    ("men", 0, ""),  # already plural; also hits "specimen"
    ("person", 4, "ople"),
    ("people", 0, ""),
    ("child", 0, "ren"),
    ("children", 0, ""),
    ("cow", 3, "kine"),
    ("kine", 0, ""),
    # special endings
    ("quiz", 0, "zes"),
    ("mouse", 4, "ice"),
    ("louse", 4, "ice"),  # also hits "blouse"
    ("mice", 0, ""),
    ("lice", 0, ""),  # also hits "slice"
    ("passerby", 2, "sby"),
    ("passersby", 0, ""),
    ("matrix", 2, "ices"),
    ("matrex", 2, "ices"),
    ("vertix", 2, "ices"),
    ("vertex", 2, "ices"),
    ("indix", 2, "ices"),
    ("index", 2, "ices"),
    ("buffalo", 0, "es"),
    ("potato", 0, "es"),
    ("tomato", 0, "es"),
    ("octopus", 2, "i"),
    ("virus", 2, "i"),
    ("octopi", 0, ""),
    ("viri", 0, ""),
    ("alias", 0, "es"),
    ("status", 0, "es"),
    ("bus", 0, "es"),
    # general endings
    ("sis", 2, "es"),
    ("ss", 0, "es"),
    ("sh", 0, "es"),
    ("ch", 0, "es"),
    ("x", 0, "es"),
    ("quy", 1, "ies"),
    ("tum", 2, "a"),
    ("ium", 2, "a"),
    ("ta", 0, ""),
    ("ia", 0, ""),
    ("lf", 1, "ves"),
    ("rf", 1, "ves"),
    ("ffe", 0, "s"),
    ("s", 0, ""),  # any other final "s" counts as plural already
)


def _last_word(text):
    """Return the trailing run of letters, digits and underscores."""
    start = len(text)
    while start and (text[start - 1].isalnum() or text[start - 1] == "_"):
        start -= 1
    return text[start:]


def pluralize(word):
    """Return the plural form of the English noun *word*."""
    lowered = word.lower()
    if not word or _last_word(lowered) in _UNCOUNTABLE:
        return word
    if lowered in _WHOLE_WORDS:
        plural = _WHOLE_WORDS[lowered]
        return word[0] + plural[1:]

    for ending, drop, add in _ENDINGS:
        if lowered.endswith(ending):
            return word[: len(word) - drop] + add

    if len(word) > 1:
        if lowered.endswith("y") and lowered[-2] not in "aeiouy":
            return word[:-1] + "ies"
        if len(word) > 2 and lowered.endswith("fe"):
            return word[:-2] + "ves"
    return word + "s"
