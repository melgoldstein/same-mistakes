"""Turn a lower-case English noun into its plural.

The longest known ending of the noun decides how it changes; a noun with no
known ending simply gains an "s".

The spelling rules derive from inflection 0.6.1 (MIT license),
Copyright (c) 2012-2026 Janne Vanhala, itself a port of the inflector in
Ruby on Rails.
"""

VOWEL_LIKE = frozenset("aeiouy")

# Nouns that are looked up as a whole, never as the tail of a longer noun.
WHOLE_NOUNS = {
    "ox": "oxen",
    "axis": "axes",
    "testis": "testes",
    "gas": "gases",
    "fe": "fes",
}
WHOLE_NOUNS.update(
    (noun, noun)
    for noun in "oxen equipment fish information money rice sheep".split()
)


def _build_endings():
    """Map every known ending to (letters to cut, letters to add)."""
    table = {}

    # Already plural, or the same in both numbers.
    for tail in ("s ta ia lice mice octopi viri passersby "
                 "people men children kine geese feet").split():
        table[tail] = (0, "")

    for tail in ("x ch sh ss bus alias bias atlas status _gas "
                 "buffalo potato tomato").split():
        table[tail] = (0, "es")

    # Regular nouns that end like an irregular one.
    for tail in ("human", "mongoose", "ffe"):
        table[tail] = (0, "s")

    for cut, add, tails in (
        (0, "zes", "quiz"),
        (0, "ren", "child"),
        (1, "ves", "lf rf"),
        (2, "ves", "fe"),
        (2, "es", "sis"),
        (2, "a", "tum ium"),
        (2, "i", "octopus virus"),
        (2, "ices", "matrix matrex vertix vertex indix index"),
        (2, "en", "man"),
        (2, "sby", "passerby"),
        (3, "eet", "foot"),
        (3, "kine", "cow"),
        (4, "ice", "louse mouse"),
        (4, "eese", "goose"),
        (5, "eople", "person"),
    ):
        for tail in tails.split():
            table[tail] = (cut, add)
    return table


ENDINGS = _build_endings()
LONGEST_ENDING = max(map(len, ENDINGS))


def _change_for(noun):
    """Return (letters to cut, letters to add) for a noun."""
    for size in range(min(LONGEST_ENDING, len(noun)), 0, -1):
        change = ENDINGS.get(noun[-size:])
        if change is not None:
            return change
    if noun.endswith("y") and len(noun) > 1:
        if noun[-2] not in VOWEL_LIKE or noun.endswith("quy"):
            return 1, "ies"
    return 0, "s"


def pluralize(word):
    """Return the plural of ``word``; plurals and "" come back unchanged."""
    if word == "":
        return ""
    if word in WHOLE_NOUNS:
        return WHOLE_NOUNS[word]
    cut, add = _change_for(word)
    return word[:len(word) - cut] + add
