"""Standalone replacement for inflection.pluralize (standard library only).

Written from memory of the original's Rails-style behaviour, including its
quirks (e.g. "cow" -> "kine", "german" -> "germen", "roof" -> "roofs").
"""
import re

__all__ = ["pluralize"]

# Returned unchanged, but only when the whole word matches.
_UNCOUNTABLE = frozenset(
    "equipment fish information jeans money rice series sheep species".split()
)

# (pattern, replacement); the first match wins, so specific rules come first.
_RULES = tuple(
    (re.compile(pattern, re.IGNORECASE), replacement)
    for pattern, replacement in (
        # Irregular words. These match word endings ("woman", "grandchild"),
        # and already-plural forms stay as they are.
        (r"(p)(?:erson|eople)$", r"\1eople"),
        (r"(h)uman(s?)$", r"\1umans"),
        (r"(m)(?:an|en)$", r"\1en"),
        (r"(c)hild(?:ren)?$", r"\1hildren"),
        (r"(s)ex(?:es)?$", r"\1exes"),
        (r"(m)oves?$", r"\1oves"),
        (r"(?:cow|kine)$", "kine"),
        (r"(z)ombies?$", r"\1ombies"),
        # Regular patterns.
        (r"(quiz)$", r"\1zes"),
        (r"^(ox)(?:en)?$", r"\1en"),
        (r"^([ml])(?:ouse|ice)$", r"\1ice"),
        (r"(matr|vert|ind)(?:ix|ex)$", r"\1ices"),
        (r"(x|ch|ss|sh)$", r"\1es"),
        (r"([^aeiouy]|qu)y$", r"\1ies"),
        (r"(hive)$", r"\1s"),
        (r"([^f])fe$", r"\1ves"),
        (r"([lr])f$", r"\1ves"),
        (r"sis$", "ses"),
        (r"([ti])(?:um|a)$", r"\1a"),
        (r"(buffal|tomat)o$", r"\1oes"),
        (r"(bu)s$", r"\1ses"),
        (r"(alias|status)$", r"\1es"),
        (r"(octop|vir)(?:us|i)$", r"\1i"),
        (r"^(ax|test)is$", r"\1es"),
        (r"s$", "s"),
    )
)


def pluralize(word: str) -> str:
    """Return the plural of a singular, lower-case English noun."""
    if not word or word.lower() in _UNCOUNTABLE:
        return word
    for pattern, replacement in _RULES:
        if pattern.search(word):
            return pattern.sub(replacement, word)
    return word + "s"
