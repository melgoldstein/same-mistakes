"""Rule-table based pluralization of English nouns.

pluralize(word) applies the first matching rule from an ordered table.
Irregular nouns are compiled into rules placed ahead of the generic table.
"""
import re
from typing import Iterable, Optional

_Rule = tuple[re.Pattern, str]

# Irregular pairs, in the order they were registered. Later entries take
# precedence over earlier ones when rules are assembled.
_IRREGULAR_PAIRS = [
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

# Generic suffix rules, checked in order (first match wins).
_GENERIC_TABLE = [
    ("quiz$", "quizzes"),
    ("^oxen$", r"\g<0>"),
    ("^ox$", "oxen"),
    ("[ml]ice$", r"\g<0>"),
    ("([ml])ouse$", r"\1ice"),
    ("passers?by$", "passersby"),
    ("(matr|vert|ind)(?:ix|ex)$", r"\1ices"),
    ("(x|ch|ss|sh)$", r"\1es"),
    ("([^aeiouy]|qu)y$", r"\1ies"),
    ("(hive)$", r"\1s"),
    ("([lr])f$", r"\1ves"),
    ("([^f])fe$", r"\1ves"),
    ("sis$", "ses"),
    ("[ti]a$", r"\g<0>"),
    ("([ti])um$", r"\1a"),
    ("(buffal|potat|tomat)o$", r"\1oes"),
    ("(bu)s$", r"\1ses"),
    ("(alias|status|bias|atlas|(?:^|_)gas)$", r"\1es"),
    ("(octop|vir)i$", r"\1i"),
    ("(octop|vir)us$", r"\1i"),
    ("^(ax|test)is$", r"\1es"),
    ("s$", "s"),
    ("$", "s"),
]

UNCOUNTABLE_NOUNS = frozenset({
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


def _alternating_case(text: str) -> str:
    """Wrap each character in a two-way case class, e.g. 'ow' -> '[oO][wW]'."""
    return "".join("[" + ch + ch.upper() + "]" for ch in text)


def _rules_for_irregular(singular: str, plural: str) -> list[_Rule]:
    """Return the rules for one irregular pair, highest priority first."""
    s_head, s_tail = singular[0], singular[1:]
    p_head, p_tail = plural[0], plural[1:]
    if s_head.upper() == p_head.upper():
        return [
            (re.compile(f"({p_head}){p_tail}$", re.IGNORECASE), "\\1" + p_tail),
            (re.compile(f"({s_head}){s_tail}$", re.IGNORECASE), "\\1" + p_tail),
        ]
    return [
        (re.compile(p_head.lower() + _alternating_case(p_tail) + "$"),
         p_head.lower() + p_tail),
        (re.compile(p_head.upper() + _alternating_case(p_tail) + "$"),
         p_head.upper() + p_tail),
        (re.compile(s_head.lower() + _alternating_case(s_tail) + "$"),
         p_head.lower() + p_tail),
        (re.compile(s_head.upper() + _alternating_case(s_tail) + "$"),
         p_head.upper() + p_tail),
    ]


def _assemble_rules(pairs: Iterable[tuple[str, str]]) -> list[_Rule]:
    """Build the full ordered rule list, irregulars first (last registered first)."""
    rules: list[_Rule] = []
    for singular, plural in reversed(list(pairs)):
        rules.extend(_rules_for_irregular(singular, plural))
    rules.extend((re.compile(pat), repl) for pat, repl in _GENERIC_TABLE)
    return rules


_RULES = _assemble_rules(_IRREGULAR_PAIRS)


def _apply_first_rule(word: str, rules: list[_Rule]) -> Optional[str]:
    """Apply the first rule that matches; return None if none match."""
    for pattern, replacement in rules:
        result, hits = pattern.subn(replacement, word)
        if hits:
            return result
    return None


def pluralize(word: str) -> str:
    """Return the plural form of an English noun.

    >>> pluralize("posts")
    'posts'
    >>> pluralize("octopus")
    'octopi'
    >>> pluralize("sheep")
    'sheep'
    """
    if not word or word.lower() in UNCOUNTABLE_NOUNS:
        return word
    result = _apply_first_rule(word, _RULES)
    return word if result is None else result
