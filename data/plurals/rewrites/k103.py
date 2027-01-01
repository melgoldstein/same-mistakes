"""English noun pluralisation, rebuilt as an ordered table of rewrite rules.

Public entry point: pluralize(word).
"""
import re
from typing import FrozenSet, List, Pattern, Tuple

Rule = Tuple[Pattern[str], str]


def _any_case(text: str) -> str:
    """Regex fragment matching `text` with each letter in either case."""
    return "".join("[%s%s]" % (ch, ch.upper()) for ch in text)


def _irregular_rules(singular: str, plural: str) -> List[Rule]:
    """Rules for one irregular pair, already in the order they must be tried."""
    s_head, s_rest = singular[0], singular[1:]
    p_head, p_rest = plural[0], plural[1:]

    if s_head.upper() == p_head.upper():
        # Same initial letter: keep the first letter, swap the tail.
        singular_rule = (re.compile(r"(?i)(%s)%s$" % (s_head, s_rest)),
                         "\\1" + p_rest)
        plural_rule = (re.compile(r"(?i)(%s)%s$" % (p_head, p_rest)),
                       "\\1" + p_rest)
        return [plural_rule, singular_rule]

    # Different initial letter: literal, case-variant matches only.
    c_upper = (re.compile(s_head.upper() + _any_case(s_rest) + "$"),
               p_head.upper() + p_rest)
    c_lower = (re.compile(s_head.lower() + _any_case(s_rest) + "$"),
               p_head.lower() + p_rest)
    p_upper = (re.compile(p_head.upper() + _any_case(p_rest) + "$"),
               p_head.upper() + p_rest)
    p_lower = (re.compile(p_head.lower() + _any_case(p_rest) + "$"),
               p_head.lower() + p_rest)
    return [p_lower, p_upper, c_lower, c_upper]


# Irregulars in the order they were registered. Later entries take priority.
_IRREGULAR_PAIRS = (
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
)

# Generic suffix rules, tried after the irregulars, first match wins.
_SUFFIX_SPECS = (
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
)

_SUFFIX_RULES: List[Rule] = [
    (re.compile(pattern, re.IGNORECASE), template)
    for pattern, template in _SUFFIX_SPECS
]

_RULE_TABLE: List[Rule] = []
for _singular, _plural in reversed(_IRREGULAR_PAIRS):
    _RULE_TABLE.extend(_irregular_rules(_singular, _plural))
_RULE_TABLE.extend(_SUFFIX_RULES)

_UNCOUNTABLE: FrozenSet[str] = frozenset((
    "equipment", "fish", "information", "jeans", "money", "pasta",
    "rice", "series", "sheep", "species", "diabetes",
))


def pluralize(word: str) -> str:
    """Return the plural form of an English noun.

    >>> pluralize("octopus")
    'octopi'
    >>> pluralize("sheep")
    'sheep'
    >>> pluralize("CamelOctopus")
    'CamelOctopi'
    """
    if not word or word.lower() in _UNCOUNTABLE:
        return word
    for pattern, template in _RULE_TABLE:
        if pattern.search(word):
            return pattern.sub(template, word)
    return word
