"""Pluralize English nouns using an ordered table of suffix rewrites.

Rewritten as a table of rule objects. Irregular nouns are compiled into
the same table ahead of the general suffix rules, most recently declared
irregular first.
"""

import re
from typing import List, Optional, Tuple


class _Rewrite:
    """A single rule: a search pattern and the template used to rewrite it."""

    def __init__(self, pattern: str, template: str, ignore_case: bool = False) -> None:
        flags = re.IGNORECASE if ignore_case else 0
        self._finder = re.compile(pattern, flags)
        self._template = template

    def attempt(self, word: str) -> Optional[str]:
        """Return the rewritten word, or None when the rule does not apply."""
        if self._finder.search(word) is None:
            return None
        return self._finder.sub(self._template, word)


# General suffix rules, checked in order; the first match wins.
_GENERAL_REWRITES: List[Tuple[str, str]] = [
    (r"(quiz)$", r"\1zes"),
    (r"^(oxen)$", r"\1"),
    (r"^(ox)$", r"\1en"),
    (r"(m|l)ice$", r"\1ice"),
    (r"(m|l)ouse$", r"\1ice"),
    (r"(passer)s?by$", r"\1sby"),
    (r"(matr|vert|ind)(?:ix|ex)$", r"\1ices"),
    (r"(x|ch|ss|sh)$", r"\1es"),
    (r"([^aeiouy]|qu)y$", r"\1ies"),
    (r"(hive)$", r"\1s"),
    (r"([lr])f$", r"\1ves"),
    (r"([^f])fe$", r"\1ves"),
    (r"sis$", "ses"),
    (r"([ti])a$", r"\1a"),
    (r"([ti])um$", r"\1a"),
    (r"(buffal|potat|tomat)o$", r"\1oes"),
    (r"(bu)s$", r"\1ses"),
    (r"(alias|status|bias|atlas|(?:^|_)gas)$", r"\1es"),
    (r"(octop|vir)i$", r"\1i"),
    (r"(octop|vir)us$", r"\1i"),
    (r"^(ax|test)is$", r"\1es"),
    (r"s$", "s"),
    (r"$", "s"),
]

# Irregular nouns, in the order they were originally declared.
_IRREGULAR_NOUNS: List[Tuple[str, str]] = [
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
]

_UNCOUNTABLE_NOUNS = frozenset({
    "equipment",
    "fish",
    "information",
    "jeans",
    "money",
    "pasta",
    "rice",
    "series",
    "sheep",
    "species",
    "diabetes",
})


def _any_case(text: str) -> str:
    """Build a regex fragment matching `text` in either letter case."""
    return "".join(f"[{c}{c.upper()}]" for c in text)


def _irregular_rules(singular: str, plural: str) -> List[_Rewrite]:
    """Return the rules for one irregular noun, in priority order."""
    s_head, s_tail = singular[:1], singular[1:]
    p_head, p_tail = plural[:1], plural[1:]

    if s_head.upper() == p_head.upper():
        # Same leading letter: a single case-insensitive pattern per form.
        return [
            _Rewrite(f"({p_head}){p_tail}$", r"\1" + p_tail, ignore_case=True),
            _Rewrite(f"({s_head}){s_tail}$", r"\1" + p_tail, ignore_case=True),
        ]

    # Different leading letters: explicit case variants, no global flag.
    return [
        _Rewrite(p_head.lower() + _any_case(p_tail) + "$",
                 p_head.lower() + p_tail),
        _Rewrite(p_head.upper() + _any_case(p_tail) + "$",
                 p_head.upper() + p_tail),
        _Rewrite(s_head.lower() + _any_case(s_tail) + "$",
                 p_head.lower() + p_tail),
        _Rewrite(s_head.upper() + _any_case(s_tail) + "$",
                 p_head.upper() + p_tail),
    ]


def _build_rule_table() -> List[_Rewrite]:
    table = [_Rewrite(pat, rep, ignore_case=True) for pat, rep in _GENERAL_REWRITES]
    for singular, plural in _IRREGULAR_NOUNS:
        # Each newly declared irregular takes precedence over earlier ones.
        table = _irregular_rules(singular, plural) + table
    return table


_RULE_TABLE = _build_rule_table()


def pluralize(word: str) -> str:
    """Return the plural form of a word.

    Examples::

        >>> pluralize("posts")
        'posts'
        >>> pluralize("octopus")
        'octopi'
        >>> pluralize("sheep")
        'sheep'
        >>> pluralize("CamelOctopus")
        'CamelOctopi'

    """
    if not word or word.lower() in _UNCOUNTABLE_NOUNS:
        return word
    for rewrite in _RULE_TABLE:
        result = rewrite.attempt(word)
        if result is not None:
            return result
    return word
