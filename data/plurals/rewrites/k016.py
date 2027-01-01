"""Stand-alone replacement for inflection.pluralize (English nouns).

Written from scratch to mimic the original's behaviour, including its quirks
(e.g. "cow" -> "kine", "human" -> "humans", "roof" -> "roofs").
"""
import re

__all__ = ["pluralize"]

# Matched against the whole word only.
_UNCOUNTABLE = frozenset(
    "equipment fish information jeans money rice series sheep species".split()
)

# Matched against the end of the word, so compounds follow ("woman" -> "women").
# Order matters: "human" must be tried before "man". Plurals map to themselves.
_IRREGULAR = (
    ("zombie", "zombies"),
    ("cow", "kine"),
    ("move", "moves"),
    ("sex", "sexes"),
    ("child", "children"),
    ("human", "humans"),
    ("man", "men"),
    ("person", "people"),
)

# (pattern, replacement); the first match wins, so specific rules come first.
_RULES = tuple(
    (re.compile(pattern), replacement)
    for pattern, replacement in (
        (r"(quiz)$", r"\1zes"),
        (r"^(oxen)$", r"\1"),
        (r"^(ox)$", r"\1en"),
        (r"^([ml])(?:ouse|ice)$", r"\1ice"),
        (r"(matr|vert|ind)(?:ix|ex)$", r"\1ices"),
        (r"(x|ch|ss|sh)$", r"\1es"),
        (r"([^aeiouy]|qu)y$", r"\1ies"),
        (r"(hive)$", r"\1s"),
        (r"([lr])f$", r"\1ves"),
        (r"([^f])fe$", r"\1ves"),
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
    """Return the plural form of the singular, lower-case noun ``word``."""
    if not word or word in _UNCOUNTABLE:
        return word
    for singular, plural in _IRREGULAR:
        if word.endswith(singular):
            return word[: -len(singular)] + plural
        if word.endswith(plural):
            return word
    for pattern, replacement in _RULES:
        result, count = pattern.subn(replacement, word)
        if count:
            return result
    return word + "s"
