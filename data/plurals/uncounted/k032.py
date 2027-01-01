"""Stand-in for ``inflection.pluralize``, using plain suffix checks.

The aim is to give the same answers as the original, including its odd ones
("cow" -> "kine", "safe" -> "saves", "campus" -> "campus"), not to give the
best possible English.
"""

__all__ = ["pluralize"]

_UNCHANGED_WORDS = frozenset(
    "equipment fish information jeans money rice series sheep species".split()
)

# Rules that apply only when they match the whole word.
_WHOLE_WORDS = {"ox": "oxen", "oxen": "oxen", "axis": "axes", "testis": "testes"}

# (ending, replacement), first match wins. These also match inside longer
# words, as in the original: "woman" -> "women", "blouse" -> "blice".
# Endings that are already plural map to themselves.
_ENDINGS = (
    # irregular nouns ("human" must come before "man")
    ("zombie", "zombies"), ("zombies", "zombies"),
    ("cow", "kine"), ("kine", "kine"),
    ("move", "moves"), ("moves", "moves"),
    ("sex", "sexes"), ("sexes", "sexes"),
    ("child", "children"), ("children", "children"),
    ("human", "humans"), ("humans", "humans"),
    ("man", "men"), ("men", "men"),
    ("person", "people"), ("people", "people"),
    # special endings
    ("quiz", "quizzes"),
    ("mouse", "mice"), ("mice", "mice"),
    ("louse", "lice"), ("lice", "lice"),
    ("passerby", "passersby"), ("passersby", "passersby"),
    ("matrix", "matrices"), ("matrex", "matrices"),
    ("vertex", "vertices"), ("vertix", "vertices"),
    ("index", "indices"), ("indix", "indices"),
    # general endings
    ("x", "xes"), ("ch", "ches"), ("ss", "sses"), ("sh", "shes"),
    ("quy", "quies"),
    ("lf", "lves"), ("rf", "rves"),
    ("sis", "ses"),
    ("ta", "ta"), ("ia", "ia"), ("tum", "ta"), ("ium", "ia"),
    ("buffalo", "buffaloes"), ("potato", "potatoes"), ("tomato", "tomatoes"),
    ("bus", "buses"), ("alias", "aliases"), ("status", "statuses"),
    ("octopus", "octopi"), ("octopi", "octopi"),
    ("virus", "viri"), ("viri", "viri"),
    ("s", "s"),
)


def pluralize(word):
    """Return the plural of the English noun *word*."""
    lower = word.lower()
    if not word or lower in _UNCHANGED_WORDS:
        return word
    if lower in _WHOLE_WORDS:
        # Keep the caller's own letters where they are shared ("Ox" -> "Oxen").
        plural = _WHOLE_WORDS[lower]
        return word[:2] + plural[2:] if lower != "testis" else word[:4] + "es"

    for ending, replacement in _ENDINGS:
        if lower.endswith(ending):
            # Keep the letters both forms share, so their case is preserved.
            shared = 0
            for a, b in zip(ending, replacement):
                if a != b:
                    break
                shared += 1
            return word[: len(word) - len(ending) + shared] + replacement[shared:]

    before = lower[-2:-1]  # the letter before a one-letter ending
    if lower.endswith("y") and before and before not in "aeiouy":
        return word[:-1] + "ies"
    if lower.endswith("fe") and len(word) > 2 and lower[-3] != "f":
        return word[:-2] + "ves"
    return word + "s"
