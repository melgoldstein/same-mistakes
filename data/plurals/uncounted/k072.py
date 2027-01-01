"""Stand-in for inflection.pluralize, written from memory of its behaviour.

Takes a lower-case singular English noun and returns its plural. Some results
are odd English ("cow" -> "kine", "potato" -> "potatos") on purpose: they
follow the Rails-style rules that the original package uses.
"""
import re

__all__ = ["pluralize"]

_UNCOUNTABLE = frozenset(
    "equipment fish information jeans money rice series sheep species".split()
)

# (pattern, replacement); the first match wins, so specific rules come first.
_RULES = tuple(
    (re.compile(pattern), replacement)
    for pattern, replacement in (
        # Irregular nouns, matched as word endings ("woman", "grandchild").
        # The second of each pair leaves an existing plural unchanged.
        (r"zombie$", "zombies"),
        (r"zombies$", "zombies"),
        (r"cow$", "kine"),
        (r"kine$", "kine"),
        (r"move$", "moves"),
        (r"moves$", "moves"),
        (r"sex$", "sexes"),
        (r"sexes$", "sexes"),
        (r"child$", "children"),
        (r"children$", "children"),
        (r"human$", "humans"),
        (r"humans$", "humans"),
        (r"man$", "men"),
        (r"men$", "men"),
        (r"person$", "people"),
        (r"people$", "people"),
        # Spelling rules.
        (r"(quiz)$", r"\1zes"),
        (r"^(oxen)$", r"\1"),
        (r"^(ox)$", r"\1en"),
        (r"([ml])ice$", r"\1ice"),
        (r"([ml])ouse$", r"\1ice"),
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
        (r"(octop|vir)i$", r"\1i"),
        (r"(octop|vir)us$", r"\1i"),
        (r"^(ax|test)is$", r"\1es"),
        (r"s$", "s"),
    )
)


def pluralize(word: str) -> str:
    """Return the plural of a lower-case singular English noun."""
    if not word or word in _UNCOUNTABLE:
        return word
    for pattern, replacement in _RULES:
        if pattern.search(word):
            return pattern.sub(replacement, word)
    return word + "s"
