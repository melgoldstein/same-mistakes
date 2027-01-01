"""Stand-in for inflection.pluralize, using only the standard library.

Meant for lower-case singular English nouns. The behaviour (including its
oddities, such as "german" -> "germen") follows the original as recalled;
it has not been compared against the package itself.
"""
import re

_UNCOUNTABLE = frozenset(
    "equipment fish information jeans money rice series sheep species".split()
)

# (pattern, replacement); the first match wins, so specific rules come first.
_RULES = tuple(
    (re.compile(pattern, re.IGNORECASE), replacement)
    for pattern, replacement in (
        # Irregular nouns, matched as word endings.
        (r"(z)ombies?$", r"\1ombies"),
        (r"(m)oves?$", r"\1oves"),
        (r"(s)ex(es)?$", r"\1exes"),
        (r"(c)hild(ren)?$", r"\1hildren"),
        (r"(h)umans?$", r"\1umans"),
        (r"(m)(?:an|en)$", r"\1en"),
        (r"(p)(?:erson|eople)$", r"\1eople"),
        # Whole words only.
        (r"^(ox)(?:en)?$", r"\1en"),
        (r"^([ml])(?:ouse|ice)$", r"\1ice"),
        (r"^(ax|test)is$", r"\1es"),
        # Endings.
        (r"(quiz)$", r"\1zes"),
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
        (r"s$", "s"),
    )
)


def pluralize(word):
    """Return the plural of the singular English noun ``word``."""
    if not word or word.lower() in _UNCOUNTABLE:
        return word
    for pattern, replacement in _RULES:
        if pattern.search(word):
            return pattern.sub(replacement, word)
    return word + "s"
