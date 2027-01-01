"""Pluralize lowercase English nouns using an ordered rule table.

Standard library only. Rules are tried in order; the first one whose
pattern matches the word is applied and the result is returned.
"""

import re

# Nouns that never change between singular and plural.
_UNCHANGED = frozenset((
    "equipment", "fish", "information", "jeans", "money",
    "pasta", "rice", "series", "sheep", "species", "diabetes",
))

# (singular, plural) pairs. Later entries take priority over earlier ones,
# because each pair's rules are placed in front of the rules already built.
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

# Suffix rules, highest priority first.
_SUFFIX_TABLE = (
    (r"quiz$", r"quizzes"),
    (r"^(oxen)$", r"\1"),
    (r"^ox$", r"oxen"),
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


def _rules_for_irregular(singular, plural):
    """Return the (pattern, replacement) rules for one irregular pair.

    The plural-form rule comes first, then the singular-form rule.
    """
    if singular[0] == plural[0]:
        head = singular[0]
        singular_rule = (f"({head}){singular[1:]}$", r"\1" + plural[1:])
        plural_rule = (f"({head}){plural[1:]}$", r"\1" + plural[1:])
        return [plural_rule, singular_rule]
    singular_rule = (f"{singular}$", plural)
    plural_rule = (f"{plural}$", plural)
    return [plural_rule, singular_rule]


def _build_rule_table():
    table = []
    for singular, plural in _IRREGULAR_PAIRS:
        table = _rules_for_irregular(singular, plural) + table
    table.extend(_SUFFIX_TABLE)
    return [(re.compile(pattern), repl) for pattern, repl in table]


_RULE_TABLE = _build_rule_table()


def pluralize(word):
    """Return the plural form of a lowercase English noun.

    >>> pluralize("octopus")
    'octopi'
    >>> pluralize("sheep")
    'sheep'
    >>> pluralize("goose")
    'geese'
    """
    if not word or word.lower() in _UNCHANGED:
        return word
    for pattern, repl in _RULE_TABLE:
        if pattern.search(word):
            return pattern.sub(repl, word)
    return word
