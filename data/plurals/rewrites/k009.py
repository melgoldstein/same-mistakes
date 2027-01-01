"""Noun pluralization as an ordered table of suffix rewrites.

Usage: pluralize("octopus") -> "octopi"

The rewrite table is tried top to bottom and the first matching step wins.
Irregular pairs are registered on an engine object, which puts their steps
in front of the generic table, most recently registered first.
"""
import re
from typing import List, Tuple

Step = Tuple[str, str]

_UNCOUNTED = frozenset({
    "equipment", "fish", "information", "jeans", "money", "pasta",
    "rice", "series", "sheep", "species", "diabetes",
})

_GENERIC_STEPS: Tuple[Step, ...] = (
    (r"(?P<stem>quiz)$", r"\g<stem>zes"),
    (r"^(?P<stem>oxen)$", r"\g<stem>"),
    (r"^(?P<stem>ox)$", r"\g<stem>en"),
    (r"(?P<stem>[ml])ice$", r"\g<stem>ice"),
    (r"(?P<stem>[ml])ouse$", r"\g<stem>ice"),
    (r"(?P<stem>passer)s?by$", r"\g<stem>sby"),
    (r"(?P<stem>matr|vert|ind)(?:ix|ex)$", r"\g<stem>ices"),
    (r"(?P<stem>x|ch|ss|sh)$", r"\g<stem>es"),
    (r"(?P<stem>[^aeiouy]|qu)y$", r"\g<stem>ies"),
    (r"(?P<stem>hive)$", r"\g<stem>s"),
    (r"(?P<stem>[lr])f$", r"\g<stem>ves"),
    (r"(?P<stem>[^f])fe$", r"\g<stem>ves"),
    (r"sis$", "ses"),
    (r"(?P<stem>[ti])a$", r"\g<stem>a"),
    (r"(?P<stem>[ti])um$", r"\g<stem>a"),
    (r"(?P<stem>buffal|potat|tomat)o$", r"\g<stem>oes"),
    (r"(?P<stem>bu)s$", r"\g<stem>ses"),
    (r"(?P<stem>alias|status|bias|atlas|(?:^|_)gas)$", r"\g<stem>es"),
    (r"(?P<stem>octop|vir)i$", r"\g<stem>i"),
    (r"(?P<stem>octop|vir)us$", r"\g<stem>i"),
    (r"^(?P<stem>ax|test)is$", r"\g<stem>es"),
    (r"s$", "s"),
    (r"$", "s"),
)


class _PluralEngine:
    """Holds the rewrite steps and applies them to a word."""

    def __init__(self, generic: Tuple[Step, ...], uncounted: frozenset) -> None:
        self._steps: List[Step] = list(generic)
        self._uncounted = uncounted

    def register_irregular(self, singular: str, plural: str) -> None:
        # Both steps end in the plural form, so an already-plural input is
        # left alone. Placed ahead of everything registered before it.
        extra = [
            (re.escape(plural) + "$", plural),
            (re.escape(singular) + "$", plural),
        ]
        self._steps[0:0] = extra

    def apply(self, word: str) -> str:
        if not word or word.lower() in self._uncounted:
            return word
        for pattern, template in self._steps:
            if re.search(pattern, word):
                return re.sub(pattern, template, word)
        return word


_engine = _PluralEngine(_GENERIC_STEPS, _UNCOUNTED)

for _pair in (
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
    _engine.register_irregular(*_pair)


def pluralize(word: str) -> str:
    """Return the plural form of a lowercase English noun."""
    return _engine.apply(word)
