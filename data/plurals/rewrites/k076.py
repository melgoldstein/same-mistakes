"""Stand-in for ``inflection.pluralize``.

It aims at the behaviour of the original, not at perfect English. The original
works on word endings, so it has quirks that are kept here on purpose, for
example cow -> kine, german -> germen, blouse -> blice, leaf -> leafs.
"""

_UNCOUNTABLE = frozenset(
    "equipment fish information jeans money rice series sheep species".split()
)

# Whole words only.
_WHOLE_WORDS = {"ox": "oxen", "oxen": "oxen"}

# (singular ending, plural ending); the first match wins, so order matters:
# "human" must precede "man", and "axis" must follow "sis".
_ENDINGS = (
    # irregular nouns, also as the last part of a longer word
    ("zombie", "zombies"),
    ("cow", "kine"),
    ("move", "moves"),
    ("sex", "sexes"),
    ("child", "children"),
    ("human", "humans"),
    ("man", "men"),
    ("person", "people"),
    # endings that already count as plural
    ("kine", "kine"),
    ("children", "children"),
    ("men", "men"),
    ("people", "people"),
    ("mice", "mice"),
    ("lice", "lice"),
    # special nouns
    ("quiz", "quizzes"),
    ("mouse", "mice"),
    ("louse", "lice"),
    ("passerby", "passersby"),
    ("passersby", "passersby"),
    ("matrix", "matrices"),
    ("matrex", "matrices"),
    ("vertex", "vertices"),
    ("vertix", "vertices"),
    ("index", "indices"),
    ("indix", "indices"),
    # general endings
    ("x", "xes"),
    ("ch", "ches"),
    ("ss", "sses"),
    ("sh", "shes"),
    ("quy", "quies"),
    ("lf", "lves"),
    ("rf", "rves"),
    ("sis", "ses"),
    ("ta", "ta"),
    ("ia", "ia"),
    ("tum", "ta"),
    ("ium", "ia"),
    ("buffalo", "buffaloes"),
    ("potato", "potatoes"),
    ("tomato", "tomatoes"),
    ("bus", "buses"),
    ("alias", "aliases"),
    ("status", "statuses"),
    ("octopi", "octopi"),
    ("viri", "viri"),
    ("octopus", "octopi"),
    ("virus", "viri"),
    ("axis", "axes"),
    ("testis", "testes"),
    ("s", "s"),
)


def pluralize(word):
    """Return the plural of *word*, a singular English noun in lower case."""
    if not word or word in _UNCOUNTABLE:
        return word
    if word in _WHOLE_WORDS:
        return _WHOLE_WORDS[word]

    for singular, plural in _ENDINGS:
        if word.endswith(singular):
            return word[: -len(singular)] + plural

    # The last two rules depend on the letter before the ending.
    if len(word) > 1 and word[-1] == "y" and word[-2] not in "aeiouy":
        return word[:-1] + "ies"
    if len(word) > 2 and word.endswith("fe") and word[-3] != "f":
        return word[:-2] + "ves"
    return word + "s"
