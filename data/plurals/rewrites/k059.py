"""Stand-in for ``inflection.pluralize`` (standard library only).

The aim is to give the same results as the original, including its known
oddities (``cow`` -> ``kine``, ``blouse`` -> ``blice``, ``gas`` -> ``gas``),
not to give the best English plural.
"""

__all__ = ["pluralize"]

# Unchanged when they are the last whole word of the input.
_UNCOUNTABLE = (
    "equipment", "fish", "information", "jeans", "money",
    "rice", "series", "sheep", "species",
)

# Rules for complete words only.
_WHOLE_WORDS = {"ox": "oxen", "oxen": "oxen", "axis": "axes", "testis": "testes"}

# (ending, letters to drop, letters to add). The first match wins, so order
# matters: "human" must come before "man", "status" before "s".
_ENDINGS = (
    # irregular nouns, also inside compounds ("salesperson", "woman")
    ("zombie", 0, "s"),
    ("cow", 3, "kine"), ("kine", 0, ""),
    ("child", 0, "ren"), ("children", 0, ""),
    ("human", 0, "s"),
    ("man", 2, "en"), ("men", 0, ""),
    ("person", 5, "eople"), ("people", 0, ""),
    # special endings
    ("quiz", 0, "zes"),
    ("mice", 0, ""), ("lice", 0, ""),
    ("mouse", 4, "ice"), ("louse", 4, "ice"),
    ("passerby", 2, "sby"),
    ("matrix", 2, "ices"), ("matrex", 2, "ices"),
    ("vertix", 2, "ices"), ("vertex", 2, "ices"),
    ("indix", 2, "ices"), ("index", 2, "ices"),
    # general endings
    ("x", 0, "es"), ("ch", 0, "es"), ("ss", 0, "es"), ("sh", 0, "es"),
    ("quy", 1, "ies"),
    ("lf", 1, "ves"), ("rf", 1, "ves"),
    ("sis", 2, "es"),
    ("ta", 0, ""), ("ia", 0, ""),
    ("tum", 2, "a"), ("ium", 2, "a"),
    ("buffalo", 0, "es"), ("potato", 0, "es"), ("tomato", 0, "es"),
    ("bus", 0, "es"), ("alias", 0, "es"), ("status", 0, "es"),
    ("octopus", 2, "i"), ("virus", 2, "i"),
    ("octopi", 0, ""), ("viri", 0, ""),
    ("s", 0, ""),
)


def _is_uncountable(lower):
    for noun in _UNCOUNTABLE:
        if lower.endswith(noun):
            before = lower[:-len(noun)][-1:]
            if not (before.isalnum() or before == "_"):
                return True
    return False


def pluralize(word):
    """Return the plural form of the English noun *word*."""
    lower = word.lower()
    if not word or _is_uncountable(lower):
        return word
    if lower in _WHOLE_WORDS:
        plural = _WHOLE_WORDS[lower]
        return word[0] + plural[1:]
    for ending, drop, add in _ENDINGS:
        if lower.endswith(ending):
            return word[:len(word) - drop] + add
    # Endings that depend on the letter in front of them.
    before = lower[-2:-1]
    if lower.endswith("y") and before and before not in "aeiouy":
        return word[:-1] + "ies"
    before = lower[-3:-2]
    if lower.endswith("fe") and before and before != "f":
        return word[:-2] + "ves"
    return word + "s"
