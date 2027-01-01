"""Standard-library replacement for inflection.pluralize(word)."""
import re

__all__ = ["pluralize"]

# Returned unchanged, only when the whole word matches ("swordfish" is not here).
_UNCOUNTABLE = frozenset(
    "equipment fish information jeans money rice series sheep species".split()
)

# Matched against the end of the word, so "woman" and "grandchild" work too.
# "human" comes before "man" so that it wins. A plural is left as it is.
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

# (pattern, replacement): the first match wins, so specific rules come first.
_RULES = tuple(
    (re.compile(pattern), replacement)
    for pattern, replacement in (
        (r"(quiz)\Z", r"\1zes"),
        (r"^(oxen)\Z", r"\1"),
        (r"^(ox)\Z", r"\1en"),
        (r"([ml])ice\Z", r"\1ice"),
        (r"([ml])ouse\Z", r"\1ice"),
        (r"(passer)by\Z", r"\1sby"),
        (r"(matr|vert|ind)(?:ix|ex)\Z", r"\1ices"),
        (r"(x|ch|ss|sh)\Z", r"\1es"),
        (r"([^aeiouy]|qu)y\Z", r"\1ies"),
        (r"(hive)\Z", r"\1s"),
        (r"([lr])f\Z", r"\1ves"),
        (r"([^f])fe\Z", r"\1ves"),
        (r"sis\Z", "ses"),
        (r"([ti])a\Z", r"\1a"),
        (r"([ti])um\Z", r"\1a"),
        (r"(buffal|tomat)o\Z", r"\1oes"),
        (r"(bu)s\Z", r"\1ses"),
        (r"(alias|status)\Z", r"\1es"),
        (r"(octop|vir)i\Z", r"\1i"),
        (r"(octop|vir)us\Z", r"\1i"),
        (r"^(ax|test)is\Z", r"\1es"),
        (r"s\Z", "s"),
    )
)


def pluralize(word: str) -> str:
    """Return the plural of a lower-case singular English noun."""
    if not word or word in _UNCOUNTABLE:
        return word

    for singular, plural in _IRREGULAR:
        if word.endswith(plural):
            return word
        if word.endswith(singular):
            return word[: -len(singular)] + plural

    for pattern, replacement in _RULES:
        result, count = pattern.subn(replacement, word)
        if count:
            return result

    return word + "s"
