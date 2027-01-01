"""English noun pluralisation by longest matching ending.

The word rules come from inflection 0.6.1, a Python port of the Ruby on
Rails inflector. Copyright (c) Janne Vanhala, MIT license."""

# Marks the front of a word, so that an ending can demand the whole word.
_START = "\0"

_INVARIANT = frozenset(
    "diabetes equipment fish information jeans money pasta rice series "
    "sheep species".split()
)

# Endings that already count as plural and are returned as they are.
_KEEP = [_START + "oxen"] + (
    "s ia ta mice lice passersby octopi viri "
    "people men humans children sexes moves kine zombies geese mongooses feet"
).split()

# Endings that take "es".
_ADD_ES = [_START + "gas", "_gas"]
_ADD_ES += "x ch ss sh bus alias status bias atlas buffalo potato tomato".split()

# Endings where the last so many letters give way to something else.
_SWAPS = (
    # (letters dropped, new tail, endings)
    (1, "ies", ["quy"] + [c + "y" for c in "bcdfghjklmnpqrstvwxz0123456789 -'."]),
    (1, "ves", ["lf", "rf"]),
    (2, "ves", ["fe"]),
    (2, "es", ["sis", _START + "axis", _START + "testis"]),
    (2, "ices", ["matrix", "matrex", "vertix", "vertex", "indix", "index"]),
    (2, "a", ["tum", "ium"]),
    (2, "i", ["octopus", "virus"]),
    (4, "ice", ["mouse", "louse"]),
    (0, "en", [_START + "ox"]),
    (0, "zes", ["quiz"]),
    (2, "sby", ["passerby"]),
    (6, "people", ["person"]),
    (3, "men", ["man"]),
    (0, "s", ["human", "move", "zombie", "mongoose"]),
    (0, "ren", ["child"]),
    (3, "kine", ["cow"]),
    (5, "geese", ["goose"]),
    (4, "feet", ["foot"]),
)

# Endings that only get "s", listed because a shorter ending would
# otherwise claim them.
_PLAIN = ["ffe", _START + "fe"]


def _compile():
    """Map each ending to (letters to drop, text to append)."""
    table = {"": (0, "s")}
    table.update((ending, (0, "")) for ending in _KEEP)
    table.update((ending, (0, "es")) for ending in _ADD_ES)
    table.update((ending, (0, "s")) for ending in _PLAIN)
    for drop, tail, endings in _SWAPS:
        table.update((ending, (drop, tail)) for ending in endings)
    return table


_TABLE = _compile()
_LONGEST = max(map(len, _TABLE))


def _consonant_y(word):
    """True for a final "y" after anything that is not a vowel or "y"."""
    return len(word) > 1 and word[-1] == "y" and word[-2] not in "aeiouy"


def _ending_rule(word):
    """Pick the rule of the longest listed ending that the word has."""
    marked = _START + word
    for size in range(min(len(marked), _LONGEST), 0, -1):
        rule = _TABLE.get(marked[-size:])
        if rule:
            return rule
    # Covers letters outside the listed consonants, such as accented ones.
    return (1, "ies") if _consonant_y(word) else _TABLE[""]


def pluralize(word):
    """Return the plural of an English noun written in lower case."""
    plural = word
    if word and word not in _INVARIANT:
        drop, tail = _ending_rule(word)
        plural = word[: len(word) - drop] + tail
    return plural
