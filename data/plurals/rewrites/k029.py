"""English noun plurals by table lookup on word endings.

The behaviour (not the code) follows the pluralizer of the "inflection"
package 0.6.1 by Janne Vanhala, which is MIT licensed.

Every known ending maps to an edit: how many letters to cut from the end of
the noun and what to attach instead. The longest known ending decides.
"""

# Nouns that are looked up as a whole, before any ending is considered.
_WHOLE_NOUNS = dict.fromkeys(
    "diabetes equipment fish information jeans money oxen pasta rice "
    "series sheep species".split(),
    (0, ""),
)
_WHOLE_NOUNS.update(ox=(0, "en"), gas=(0, "es"), axis=(2, "es"), testis=(2, "es"))

# (letters to cut, letters to attach) -> endings treated that way
_EDITS = {
    # already plural
    (0, ""): "s ia ta lice mice octopi viri passersby "
             "people men children kine geese feet",
    (0, "s"): "human mongoose",
    (0, "es"): "x ch sh ss bus alias bias atlas status "
               "buffalo potato tomato",
    (0, "zes"): "quiz",
    (0, "ren"): "child",
    (1, "ves"): "lf rf",
    (2, "i"): "octopus virus",
    (2, "a"): "ium tum",
    (2, "es"): "sis",
    (2, "en"): "man",
    (2, "sby"): "passerby",
    (2, "ices"): "matrix matrex vertix vertex indix index",
    (3, "eet"): "foot",
    (3, "kine"): "cow",
    (4, "ice"): "louse mouse",
    (4, "eese"): "goose",
    (5, "eople"): "person",
}

_BY_ENDING = {
    ending: edit for edit, endings in _EDITS.items() for ending in endings.split()
}
_LONGEST = max(map(len, _BY_ENDING))


def _edit_from_letters(noun):
    """Edit for nouns whose ending is in no table: -y, -fe and the rest."""
    before = noun[-2:-1]
    if noun.endswith("y") and before:
        if before not in "aeiouy" or noun.endswith("quy"):
            return 1, "ies"
    elif noun.endswith("fe") and noun[-3:-2] not in ("", "f"):
        return 2, "ves"
    return 0, "s"


def _find_edit(noun):
    if noun in _WHOLE_NOUNS:
        return _WHOLE_NOUNS[noun]
    if noun.endswith("_gas"):
        return 0, "es"
    for size in range(min(_LONGEST, len(noun)), 0, -1):
        edit = _BY_ENDING.get(noun[-size:])
        if edit:
            return edit
    return _edit_from_letters(noun)


def pluralize(word):
    """Give the plural of an English noun; an empty string stays empty."""
    cut, attach = _find_edit(word.lower()) if word else (0, "")
    return word[: len(word) - cut] + attach
