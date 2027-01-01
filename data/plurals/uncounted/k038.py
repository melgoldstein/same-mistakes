"""Standalone replacement for inflection.pluralize (Rails-style English rules).

Meant to mimic the original, including its quirks (e.g. "german" -> "germen",
"cow" -> "kine"). Input is a singular English noun in lower case.
"""
import re

__all__ = ["pluralize"]

# Matched against the whole word, or the last part after a non-word character
# ("tuna-fish"), but not inside a compound ("swordfish").
_UNCOUNTABLE = re.compile(
    r"\b(?:equipment|fish|information|jeans|money|police|rice|series|sheep|species)\Z"
)

# Matched as word endings, so "woman" and "grandchild" work too.
# "human" must be tried before "man".
_IRREGULAR = (
    ("person", "people"),
    ("human", "humans"),
    ("man", "men"),
    ("child", "children"),
    ("sex", "sexes"),
    ("move", "moves"),
    ("cow", "kine"),
    ("zombie", "zombies"),
)

# (pattern, replacement); the first match wins, so specific rules come first.
_RULES = tuple(
    (re.compile(pattern), replacement)
    for pattern, replacement in (
        (r"(quiz)\Z", r"\1zes"),
        (r"^(oxen)\Z", r"\1"),
        (r"^(ox)\Z", r"\1en"),
        (r"([ml])ice\Z", r"\1ice"),
        (r"([ml])ouse\Z", r"\1ice"),
        (r"(passer)s?by\Z", r"\1sby"),
        (r"(matr|vert|ind)(?:ix|ex)\Z", r"\1ices"),
        (r"(x|ch|ss|sh)\Z", r"\1es"),
        (r"([^aeiouy]|qu)y\Z", r"\1ies"),
        (r"(hive)\Z", r"\1s"),
        (r"([lr])f\Z", r"\1ves"),
        (r"([^f])fe\Z", r"\1ves"),
        (r"sis\Z", "ses"),
        (r"([ti])a\Z", r"\1a"),
        (r"([ti])um\Z", r"\1a"),
        (r"(buffal|potat|tomat)o\Z", r"\1oes"),
        (r"(bu)s\Z", r"\1ses"),
        (r"(alias|status)\Z", r"\1es"),
        (r"(octop|vir)(?:us|i)\Z", r"\1i"),
        (r"^(ax|test)is\Z", r"\1es"),
        (r"s\Z", "s"),
        (r"\Z", "s"),
    )
)


def pluralize(word: str) -> str:
    """Return the plural of a singular, lower-case English noun."""
    if not word or _UNCOUNTABLE.search(word):
        return word

    for singular, plural in _IRREGULAR:
        if word.endswith(singular):
            return word[: -len(singular)] + plural
        if word.endswith(plural):  # already plural
            return word

    for pattern, replacement in _RULES:
        if pattern.search(word):
            return pattern.sub(replacement, word, count=1)
    return word  # unreachable: the last rule always matches
