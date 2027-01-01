"""English noun plurals by longest-ending lookup.

Each ending maps to an edit "N+text": drop N letters, then append text.
The longest ending of the noun found in the table decides; a noun without
any known ending simply takes an "s". Input is expected in lower case.

Credit: the behaviour and word data are derived from the MIT-licensed
"inflection" package, version 0.6.1, copyright 2012-2026 Janne Vanhala.
"""

KEEP = "0+"

# Nouns that must match in full.
_EXACT = dict.fromkeys(
    "diabetes equipment fish information jeans money oxen pasta rice "
    "series sheep species".split(),
    KEEP,
)
_EXACT.update(ox="0+en", gas="0+es", axis="2+es", testis="2+es", y="0+s", fe="0+s")

# Edit -> the endings it applies to.
_ENDINGS_BY_EDIT = {
    KEEP: "s ta ia mice lice octopi viri feet geese kine children men people passersby",
    "0+s": "human mongoose ay ey iy oy uy yy ffe",
    "0+es": "x ch sh ss bus alias status bias atlas _gas buffalo potato tomato",
    "0+zes": "quiz",
    "0+ren": "child",
    "1+ies": "y quy",
    "1+ves": "lf rf",
    "2+ves": "fe",
    "2+es": "sis",
    "2+sby": "passerby",
    "2+ices": "matrix matrex vertix vertex indix index",
    "2+a": "tum ium",
    "2+i": "octopus virus",
    "2+en": "man",
    "3+eet": "foot",
    "3+kine": "cow",
    "4+ice": "mouse louse",
    "4+ople": "person",
    "4+eese": "goose",
}
_EDIT_FOR = {
    ending: edit
    for edit, endings in _ENDINGS_BY_EDIT.items()
    for ending in endings.split()
}
_LONGEST = max(map(len, _EDIT_FOR))


def _find_edit(noun):
    if noun in _EXACT:
        return _EXACT[noun]
    for size in range(min(_LONGEST, len(noun)), 0, -1):
        edit = _EDIT_FOR.get(noun[-size:])
        if edit is not None:
            return edit
    return "0+s"


def pluralize(noun):
    """Give the plural of a lower-case English noun ("" stays "")."""
    if noun == "":
        return noun
    drop, _, tail = _find_edit(noun).partition("+")
    return noun[: len(noun) - int(drop)] + tail
