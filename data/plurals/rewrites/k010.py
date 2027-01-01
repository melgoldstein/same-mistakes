"""Pluralise English nouns by looking up their longest known ending.

A table-driven rewrite whose word knowledge and results are derived from
the ``inflection`` package, version 0.6.1 (MIT licence, Janne Vanhala).

Each table entry is an edit ``(cut, tail)``: remove ``cut`` characters from
the end of the noun, then append ``tail``.
"""

_ADD_S = (0, "s")
_ADD_ES = (0, "es")
_KEEP = (0, "")

# Edits that apply only if the entire noun is the key.
_WHOLE = {
    "ox": (0, "en"),
    "oxen": _KEEP,
    "axis": (2, "es"),
    "testis": (2, "es"),
    "gas": _ADD_ES,
    "y": _ADD_S,
    "fe": _ADD_S,
}
_WHOLE.update(dict.fromkeys(
    "diabetes equipment fish information jeans money "
    "pasta rice series sheep species".split(),
    _KEEP,
))

# Edits chosen by ending; a longer key beats a shorter one.
_BY_ENDING = {
    # nouns with a form of their own, and those forms again
    "person": (5, "eople"), "people": (5, "eople"),
    "man": (2, "en"), "men": (2, "en"),
    "human": _ADD_S,
    "child": (4, "hildren"), "children": (7, "hildren"),
    "cow": (3, "kine"), "kine": (3, "ine"),
    "goose": (4, "eese"), "geese": (4, "eese"),
    "mongoose": _ADD_S,
    "foot": (3, "eet"), "feet": (3, "eet"),
    "mouse": (4, "ice"), "mice": (3, "ice"),
    "louse": (4, "ice"), "lice": (3, "ice"),
    "passerby": (2, "sby"), "passersby": (3, "sby"),
    "quiz": (0, "zes"),
    # Latin and Greek
    "matrix": (2, "ices"), "matrex": (2, "ices"),
    "vertix": (2, "ices"), "vertex": (2, "ices"),
    "indix": (2, "ices"), "index": (2, "ices"),
    "octopus": (2, "i"), "octopi": (1, "i"),
    "virus": (2, "i"), "viri": (1, "i"),
    "tum": (2, "a"), "ium": (2, "a"),
    "ta": (1, "a"), "ia": (1, "a"),
    "sis": (3, "ses"),
    # hissing sounds
    "s": (1, "s"),
    "bus": (1, "ses"),
    "x": _ADD_ES, "ch": _ADD_ES, "sh": _ADD_ES, "ss": _ADD_ES,
    "alias": _ADD_ES, "atlas": _ADD_ES, "bias": _ADD_ES,
    "status": _ADD_ES, "_gas": _ADD_ES,
    # -o
    "buffalo": _ADD_ES, "potato": _ADD_ES, "tomato": _ADD_ES,
    # -f and -fe
    "lf": (1, "ves"), "rf": (1, "ves"),
    "fe": (2, "ves"), "ffe": _ADD_S,
    # -y, regular after a vowel except in -quy
    "y": (1, "ies"), "quy": (1, "ies"),
    "ay": _ADD_S, "ey": _ADD_S, "iy": _ADD_S,
    "oy": _ADD_S, "uy": _ADD_S, "yy": _ADD_S,
}
_LONGEST = max(map(len, _BY_ENDING))


def _edit_for(noun):
    if noun in _WHOLE:
        return _WHOLE[noun]
    endings = (noun[-size:] for size in range(min(_LONGEST, len(noun)), 0, -1))
    return next((_BY_ENDING[e] for e in endings if e in _BY_ENDING), _ADD_S)


def pluralize(word):
    """Give the plural of *word*; the empty string stays empty."""
    if not word:
        return ""
    cut, tail = _edit_for(word.lower())
    kept, removed = word[:len(word) - cut], word[len(word) - cut:]
    if removed[:1] == "C":  # only "Cow" loses its initial: Cow -> Kine
        tail = tail.capitalize()
    return kept + tail
