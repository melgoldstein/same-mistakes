"""Stand-in for inflection.pluralize, following the Rails inflection rules.

Written from memory of those rules; not checked against the original package.
Input is a singular English noun in lower case.
"""
import re

__all__ = ["pluralize"]

# Matched against the whole word only.
_UNCOUNTABLE = frozenset(
    "equipment fish information jeans money rice series sheep species".split()
)

# Matched at the end of the word, so compounds follow ("fireman", "grandchild").
# Order matters: "human" must be tried before "man". A plural maps to itself.
_IRREGULAR = (
    ("human", "humans"),
    ("person", "people"),
    ("man", "men"),
    ("child", "children"),
    ("sex", "sexes"),
    ("move", "moves"),
    ("cow", "kine"),
    ("zombie", "zombies"),
)

# The first pattern that matches wins, so specific rules come first.
_RULES = tuple(
    (re.compile(pattern), replacement)
    for pattern, replacement in (
        (r"(quiz)$", r"\1zes"),
        (r"^(oxen)$", r"\1"),
        (r"^(ox)$", r"\1en"),
        (r"([ml])ice$", r"\1ice"),
        (r"([ml])ouse$", r"\1ice"),
        (r"(passer)by$", r"\1sby"),
        (r"(matr|vert|ind)(?:ix|ex)$", r"\1ices"),
        (r"(x|ch|ss|sh)$", r"\1es"),
        (r"([^aeiouy]|qu)y$", r"\1ies"),
        (r"(hive)$", r"\1s"),
        (r"([lr])f$", r"\1ves"),
        (r"([^f])fe$", r"\1ves"),
        (r"sis$", "ses"),
        (r"([ti])a$", r"\1a"),
        (r"([ti])um$", r"\1a"),
        (r"(buffal|tomat)o$", r"\1oes"),
        (r"(bu)s$", r"\1ses"),
        (r"(alias|status)$", r"\1es"),
        (r"(octop|vir)(?:us|i)$", r"\1i"),
        (r"^(ax|test)is$", r"\1es"),
        (r"s$", "s"),
        (r"$", "s"),
    )
)


def pluralize(word: str) -> str:
    """Return the plural of a lower-case singular English noun."""
    if not word or word in _UNCOUNTABLE:
        return word

    for singular, plural in _IRREGULAR:
        for ending in (singular, plural):
            if word.endswith(ending):
                return word[: -len(ending)] + plural

    for pattern, replacement in _RULES:
        if pattern.search(word):
            return pattern.sub(replacement, word, count=1)
    return word  # not reached: the last rule matches every word
