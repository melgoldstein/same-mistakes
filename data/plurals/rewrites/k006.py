"""Stand-in for ``inflection.pluralize``, using no third-party code.

The aim is to give the same answers as the original, including its odd ones
("cow" -> "kine", "german" -> "germen", "safe" -> "saves", "hero" -> "heros").
"""

__all__ = ["pluralize"]

# Unchanged when they are the whole word or follow a non-word character
# ("jelly-fish"), but not inside a compound ("goldfish" -> "goldfishes").
_UNCOUNTABLE = (
    "equipment", "fish", "information", "jeans", "money",
    "rice", "series", "sheep", "species",
)

# Whole-word exceptions.
_WHOLE = {"ox": "oxen", "oxen": "oxen", "axis": "axes", "testis": "testes"}

# (ending, replacement): the first ending that matches wins, so order matters
# ("human" before "man", "matrix" before "x", "virus" before "s").
_ENDINGS = (
    # irregular nouns, also inside compounds ("policeman")
    ("zombie", "zombies"),
    ("cow", "kine"), ("kine", "kine"),
    ("child", "children"), ("children", "children"),
    ("human", "humans"),
    ("man", "men"), ("men", "men"),
    ("person", "people"), ("people", "people"),
    # special endings
    ("quiz", "quizzes"),
    ("mice", "mice"), ("lice", "lice"),
    ("mouse", "mice"), ("louse", "lice"),
    ("passerby", "passersby"), ("passersby", "passersby"),
    ("matrix", "matrices"), ("matrex", "matrices"),
    ("vertix", "vertices"), ("vertex", "vertices"),
    ("indix", "indices"), ("index", "indices"),
    # sibilants
    ("x", "xes"), ("ch", "ches"), ("ss", "sses"), ("sh", "shes"),
    # f -> v
    ("lf", "lves"), ("rf", "rves"), ("ffe", "ffes"),
    # Greek and Latin
    ("sis", "ses"),
    ("ta", "ta"), ("ia", "ia"), ("tum", "ta"), ("ium", "ia"),
    ("octopi", "octopi"), ("viri", "viri"),
    ("octopus", "octopi"), ("virus", "viri"),
    # -oes and -ses
    ("buffalo", "buffaloes"), ("potato", "potatoes"), ("tomato", "tomatoes"),
    ("bus", "buses"), ("alias", "aliases"), ("status", "statuses"),
    # anything else in -s is left alone
    ("s", "s"),
)


def _is_uncountable(word):
    for noun in _UNCOUNTABLE:
        if word.endswith(noun):
            before = word[:-len(noun)][-1:]
            if not (before.isalnum() or before == "_"):
                return True
    return False


def pluralize(word):
    """Return the plural of *word*, a lower-case singular English noun."""
    if not word or _is_uncountable(word):
        return word
    if word in _WHOLE:
        return _WHOLE[word]
    for ending, plural in _ENDINGS:
        if word.endswith(ending):
            return word[:-len(ending)] + plural
    # consonant + y, or "quy"
    if word.endswith("y") and len(word) > 1:
        if word[-2] not in "aeiouy" or word.endswith("quy"):
            return word[:-1] + "ies"
    # "ffe" was dealt with above
    if word.endswith("fe") and len(word) > 2:
        return word[:-2] + "ves"
    return word + "s"
