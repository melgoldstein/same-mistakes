"""Plural forms of lower-case English nouns.

The behaviour follows the pluralizer of the "inflection" library, version 0.6.1
(MIT licence, copyright Janne Vanhala); this is a rewrite of that code."""

# Forms that apply only when they make up the entire word.
_WHOLE = {
    "": "",
    "ox": "oxen",
    "oxen": "oxen",
    "axis": "axes",
    "testis": "testes",
    "gas": "gases",
}
# Nouns that stay as they are.
_WHOLE.update(
    (noun, noun)
    for noun in (
        "diabetes equipment fish information jeans money pasta rice series "
        "sheep species"
    ).split()
)

# Each line reads "old>new": a word ending in "old" gets "new" in its place.
# Where several endings fit, the longest one counts.
_SWAPS = """
    person>people people>people
    man>men men>men human>humans humans>humans
    child>children children>children
    sex>sexes sexes>sexes
    move>moves moves>moves
    cow>kine kine>kine
    zombie>zombies zombies>zombies
    goose>geese geese>geese mongoose>mongooses mongooses>mongooses
    foot>feet feet>feet

    quiz>quizzes
    mouse>mice louse>lice mice>mice lice>lice
    passerby>passersby passersby>passersby
    matrix>matrices matrex>matrices
    vertix>vertices vertex>vertices
    indix>indices index>indices
    x>xes ch>ches sh>shes ss>sses
    lf>lves rf>rves
    sis>ses
    ta>ta ia>ia tum>ta ium>ia
    buffalo>buffaloes potato>potatoes tomato>tomatoes
    bus>buses
    alias>aliases status>statuses bias>biases atlas>atlases _gas>_gases
    octopi>octopi viri>viri octopus>octopi virus>viri"""

_ENDINGS = dict(pair.split(">") for pair in _SWAPS.split())
_LONGEST = max(map(len, _ENDINGS))


def _by_ending(word):
    """Apply the longest listed ending, or return None if none fits."""
    for size in range(min(len(word), _LONGEST), 0, -1):
        replacement = _ENDINGS.get(word[-size:])
        if replacement is not None:
            return word[:-size] + replacement
    return None


def _by_spelling(word):
    """Handle the endings that depend on the letter in front of them."""
    if len(word) > 1 and word.endswith("y"):
        if word[-2] not in "aeiouy" or word.endswith("quy"):
            return word[:-1] + "ies"
    if len(word) > 2 and word.endswith("fe") and word[-3] != "f":
        return word[:-2] + "ves"
    return word if word.endswith("s") else word + "s"


def pluralize(word):
    """Return the plural of a lower-case English noun."""
    if word in _WHOLE:
        return _WHOLE[word]
    return _by_ending(word) or _by_spelling(word)
