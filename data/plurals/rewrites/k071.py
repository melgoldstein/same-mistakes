"""English noun pluralisation by ordered word endings, without regular expressions.

A rewrite of old_plural.py, whose rules come from inflection 0.6.1
(a Python port of the Ruby on Rails inflector).
Original work: Copyright (c) 2012-2026 Janne Vanhala, MIT License.

Intended for lower-case input.
"""

_INVARIANT = frozenset(
    "diabetes equipment fish information jeans money pasta "
    "rice series sheep species".split()
)

_VOWELS_AND_Y = "aeiouy"


def _swap(stem_end, new_end):
    """Build a step that exchanges one word ending for another."""
    def step(noun):
        if noun.endswith(stem_end):
            return noun[:len(noun) - len(stem_end)] + new_end
        return None
    return step


def _whole(mapping):
    """Build a step that applies only when the entire word is listed."""
    return mapping.get


def _consonant_y(noun):
    if noun.endswith("quy") or (
        len(noun) > 1 and noun[-1] == "y" and noun[-2] not in _VOWELS_AND_Y
    ):
        return noun[:-1] + "ies"
    return None


def _fe_ending(noun):
    if len(noun) > 2 and noun.endswith("fe") and noun[-3] != "f":
        return noun[:-2] + "ves"
    return None


def _gas(noun):
    if noun == "gas" or noun.endswith("_gas"):
        return noun + "es"
    return None


def _swaps(table):
    """Turn 'old>new' tokens into steps, keeping their order."""
    return [_swap(*token.split(">")) for token in table.split()]


# The first step that gives an answer wins, so the order matters.
_STEPS = (
    # Irregular nouns, matched at the end of longer words too.
    *_swaps(
        "feet>feet foot>feet "
        "mongooses>mongooses mongoose>mongooses "
        "geese>geese goose>geese "
        "zombies>zombies zombie>zombies "
        "kine>kine cow>kine "
        "moves>moves move>moves "
        "sexes>sexes sex>sexes "
        "children>children child>children "
        "humans>humans human>humans "
        "men>men man>men "
        "people>people person>people"
    ),
    *_swaps("quiz>quizzes"),
    _whole({"oxen": "oxen", "ox": "oxen"}),
    *_swaps(
        "mice>mice lice>lice mouse>mice louse>lice "
        "passerby>passersby passersby>passersby "
        "matrix>matrices matrex>matrices "
        "vertix>vertices vertex>vertices "
        "indix>indices index>indices "
        "x>xes ch>ches ss>sses sh>shes"
    ),
    _consonant_y,
    *_swaps("hive>hives lf>lves rf>rves"),
    _fe_ending,
    *_swaps(
        "sis>ses "
        "ta>ta ia>ia tum>ta ium>ia "
        "buffalo>buffaloes potato>potatoes tomato>tomatoes "
        "bus>buses "
        "alias>aliases status>statuses bias>biases atlas>atlases"
    ),
    _gas,
    *_swaps("octopi>octopi viri>viri octopus>octopi virus>viri"),
    _whole({"axis": "axes", "testis": "testes"}),
    *_swaps("s>s"),
)


def pluralize(word):
    """Give the plural of an English noun.

    >>> pluralize("church"), pluralize("woman"), pluralize("rice")
    ('churches', 'women', 'rice')
    """
    if not word or word.lower() in _INVARIANT:
        plural = word
    else:
        answers = (step(word) for step in _STEPS)
        plural = next((a for a in answers if a is not None), word + "s")
    return plural
