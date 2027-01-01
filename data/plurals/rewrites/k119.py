"""Standard-library replacement for inflection.pluralize.

Written from memory of the original's rules (Rails-style inflections);
it has not been compared against the package itself.
"""
import re

__all__ = ["pluralize"]

# Matched only as a whole word (also after a hyphen or space: "sea-fish").
_UNCOUNTABLE = re.compile(
    r"\b(?:equipment|fish|information|jeans|money|rice|series|sheep|species)\Z",
    re.IGNORECASE,
)

# Matched as word endings, so "woman" and "grandchild" work too.
# "human" must come before "man".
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

# (pattern, replacement), most specific first; the first match wins.
_RULES = tuple(
    (re.compile(pattern, re.IGNORECASE), replacement)
    for pattern, replacement in (
        (r"(quiz)\Z", r"\1zes"),
        (r"^(oxen)\Z", r"\1"),
        (r"^(ox)\Z", r"\1en"),
        (r"^([ml])(?:ouse|ice)\Z", r"\1ice"),
        (r"(matr|vert|ind)(?:ix|ex)\Z", r"\1ices"),
        (r"(x|ch|ss|sh)\Z", r"\1es"),
        (r"([^aeiouy]|qu)y\Z", r"\1ies"),
        (r"(hive)\Z", r"\1s"),
        (r"([^f])fe\Z", r"\1ves"),
        (r"([lr])f\Z", r"\1ves"),
        (r"sis\Z", "ses"),
        (r"([ti])um\Z", r"\1a"),
        (r"([ti])a\Z", r"\1a"),
        (r"(buffal|tomat)o\Z", r"\1oes"),
        (r"(bu)s\Z", r"\1ses"),
        (r"(alias|status)\Z", r"\1es"),
        (r"(octop|vir)(?:us|i)\Z", r"\1i"),
        (r"^(ax|test)is\Z", r"\1es"),
        (r"s\Z", "s"),
    )
)


def pluralize(word):
    """Return the plural of an English noun."""
    if not word or _UNCOUNTABLE.search(word):
        return word

    lower = word.lower()
    for singular, plural in _IRREGULAR:
        for ending in (singular, plural):
            if lower.endswith(ending):
                start = len(word) - len(ending)
                # Keep the case of the first letter of the matched ending.
                first = plural[0].upper() if word[start].isupper() else plural[0]
                return word[:start] + first + plural[1:]

    for pattern, replacement in _RULES:
        if pattern.search(word):
            return pattern.sub(replacement, word)

    return word + "s"
