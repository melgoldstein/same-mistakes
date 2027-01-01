"""Stand-alone replacement for inflection.pluralize (standard library only)."""
import re

__all__ = ["pluralize"]

# Returned unchanged, but only when they are the whole word ("catfish" is not).
_UNCOUNTABLE = frozenset(
    "equipment fish information jeans money rice series sheep species".split()
)

# (pattern, replacement), most specific first: the first match wins.
_RULES = [
    (re.compile(pattern, re.IGNORECASE), replacement)
    for pattern, replacement in (
        # Irregular words. These match word endings ("woman", "grandchild").
        (r"(z)ombies?$", r"\1ombies"),
        (r"cow$|kine$", r"kine"),
        (r"(m)oves?$", r"\1oves"),
        (r"(s)ex(es)?$", r"\1exes"),
        (r"(c)hild(ren)?$", r"\1hildren"),
        (r"(h)umans?$", r"\1umans"),
        (r"(m)[ae]n$", r"\1en"),
        (r"(p)(erson|eople)$", r"\1eople"),
        # Exceptions and suffix rules.
        (r"(quiz)$", r"\1zes"),
        (r"^(oxen)$", r"\1"),
        (r"^(ox)$", r"\1en"),
        (r"^([ml])(ouse|ice)$", r"\1ice"),
        (r"(matr|vert|ind)(ix|ex)$", r"\1ices"),
        (r"(x|ch|ss|sh)$", r"\1es"),
        (r"([^aeiouy]|qu)y$", r"\1ies"),
        (r"(hive)$", r"\1s"),
        (r"([lr])f$", r"\1ves"),
        (r"([^f])fe$", r"\1ves"),
        (r"sis$", r"ses"),
        (r"([ti])(um|a)$", r"\1a"),
        (r"(buffal|tomat)o$", r"\1oes"),
        (r"(bu)s$", r"\1ses"),
        (r"(alias|status)$", r"\1es"),
        (r"(octop|vir)(us|i)$", r"\1i"),
        (r"^(ax|test)is$", r"\1es"),
        (r"s$", r"s"),
    )
]


def pluralize(word):
    """Return the plural of an English noun given in the singular."""
    if not word or word.lower() in _UNCOUNTABLE:
        return word
    for pattern, replacement in _RULES:
        if pattern.search(word):
            return pattern.sub(replacement, word)
    return word + "s"
