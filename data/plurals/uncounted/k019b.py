# English noun pluralisation driven by a longest-ending lookup.
#
# A rewrite of old_plural.py for lower-case nouns. The word rules come from
# inflection 0.6.1 (a Python port of the Ruby on Rails inflector),
# Copyright (c) 2012-2026 Janne Vanhala, released under the MIT License.

# Nouns that are settled only when they make up the entire word.
_WHOLE_WORDS = {
    **{
        noun: noun
        for noun in (
            "diabetes equipment fish information jeans money "
            "pasta rice series sheep species oxen"
        ).split()
    },
    "": "",
    "ox": "oxen",
    "axis": "axes",
    "testis": "testes",
    "gas": "gases",
}

# Each group maps an ending to the text that takes its place.
_ENDINGS = {}


def _keep(endings):
    """Register endings that are left as they are."""
    _ENDINGS.update((ending, ending) for ending in endings.split())


def _swap(old_tail, new_tail, stems=""):
    """Register old_tail -> new_tail behind each of the given stems."""
    for stem in stems.split() or [""]:
        _ENDINGS[stem + old_tail] = stem + new_tail


# Irregular nouns and their plurals.
for _one, _many in (
    ("person", "people"),
    ("man", "men"),
    ("human", "humans"),
    ("child", "children"),
    ("sex", "sexes"),
    ("move", "moves"),
    ("cow", "kine"),
    ("zombie", "zombies"),
    ("goose", "geese"),
    ("mongoose", "mongooses"),
    ("foot", "feet"),
):
    _swap(_one, _many)
    _keep(_many)

_keep("s mice lice octopi viri ta ia")

_swap("", "zes", "quiz")
_swap("", "es", "x ch ss sh alias status bias atlas _gas bus")
_swap("o", "oes", "buffal potat tomat")
_swap("ouse", "ice", "m l")
_swap("um", "a", "t i")
_swap("us", "i", "octop vir")
_swap("f", "ves", "l r")
_swap("sis", "ses")
_swap("ix", "ices", "matr vert ind")
_swap("ex", "ices", "matr vert ind")
_swap("by", "sby", "passer")
_keep("passersby")

_LONGEST = max(map(len, _ENDINGS))


def _by_spelling(word):
    """Handle a word that has no listed ending."""
    before_last = word[-2:-1]
    if word.endswith("y") and before_last:
        if before_last not in "aeiouy" or word.endswith("quy"):
            return word[:-1] + "ies"
    if word.endswith("fe") and word[-3:-2] not in ("", "f"):
        return word[:-2] + "ves"
    return word + "s"


def pluralize(word):
    """Return the plural of a lower-case English noun."""
    if word in _WHOLE_WORDS:
        return _WHOLE_WORDS[word]

    for size in range(min(len(word), _LONGEST), 0, -1):
        tail = word[-size:]
        if tail in _ENDINGS:
            return word[:-size] + _ENDINGS[tail]

    return _by_spelling(word)
