"""English noun pluralisation by inspecting how a word ends.

The word rules are derived from inflection 0.6.1 (MIT license,
copyright Janne Vanhala), a Python port of the Rails inflector.
"""

_INVARIABLE = frozenset(
    "diabetes equipment fish information jeans money "
    "pasta rice series sheep species".split()
)

# Each row is (endings, letters to drop, letters to attach).
# The first row with a matching ending decides, so row order matters.
# A leading "^" means the ending has to be the entire word.
_EXCEPTIONS = (
    ("feet", 0, ""),
    ("foot", 3, "eet"),
    ("mongooses", 0, ""),
    ("mongoose", 0, "s"),
    ("geese", 0, ""),
    ("goose", 4, "eese"),
    ("zombies", 0, ""),
    ("zombie", 0, "s"),
    ("kine", 0, ""),
    ("cow", 3, "kine"),
    ("moves", 0, ""),
    ("move", 0, "s"),
    ("sexes", 0, ""),
    ("sex", 0, "es"),
    ("children", 0, ""),
    ("child", 0, "ren"),
    ("humans", 0, ""),
    ("human", 0, "s"),
    ("men", 0, ""),
    ("man", 2, "en"),
    ("people", 0, ""),
    ("person", 4, "ople"),
)

_EARLY = (
    ("quiz", 0, "zes"),
    ("^oxen", 0, ""),
    ("^ox", 0, "en"),
    ("mice lice", 0, ""),
    ("mouse louse", 4, "ice"),
    ("passersby", 0, ""),
    ("passerby", 2, "sby"),
    ("matrix matrex vertix vertex indix index", 2, "ices"),
    ("x ch ss sh", 0, "es"),
)

_LATE = (
    ("hive", 0, "s"),
    ("lf rf", 1, "ves"),
)

_LAST = (
    ("sis", 2, "es"),
    ("ta ia", 0, ""),
    ("tum ium", 2, "a"),
    ("buffalo potato tomato", 0, "es"),
    ("bus", 0, "es"),
    ("alias status bias atlas ^gas _gas", 0, "es"),
    ("octopi viri", 0, ""),
    ("octopus virus", 2, "i"),
    ("^axis ^testis", 2, "es"),
    ("s", 0, ""),
)


def _matches(noun, ending):
    if ending.startswith("^"):
        return noun == ending[1:]
    return noun.endswith(ending)


def _apply(noun, table):
    """Return the plural given by the first fitting row, else None."""
    for endings, drop, attach in table:
        if any(_matches(noun, ending) for ending in endings.split()):
            return noun[: len(noun) - drop] + attach
    return None


def _consonant_y(noun):
    """Handle the -y to -ies change (city, soliloquy)."""
    if len(noun) < 2 or noun[-1] != "y":
        return None
    if noun[-2] in "aeiouy" and not noun.endswith("quy"):
        return None
    return noun[:-1] + "ies"


def _fe_ending(noun):
    """Handle knife-like words; a doubled f (giraffe) is left alone."""
    if len(noun) > 2 and noun.endswith("fe") and noun[-3] != "f":
        return noun[:-2] + "ves"
    return None


def _unchanging(noun):
    """Keep the empty string and nouns with no separate plural."""
    if not noun or noun in _INVARIABLE:
        return noun
    return None


def pluralize(word):
    """Give the plural of an English noun written in lower case."""
    stages = (
        _unchanging,
        lambda noun: _apply(noun, _EXCEPTIONS),
        lambda noun: _apply(noun, _EARLY),
        _consonant_y,
        lambda noun: _apply(noun, _LATE),
        _fe_ending,
        lambda noun: _apply(noun, _LAST),
    )
    for stage in stages:
        result = stage(word)
        if result is not None:
            return result
    return word + "s"
