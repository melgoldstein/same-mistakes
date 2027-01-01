"""Standard-library replacement for inflection.pluralize.

pluralize(word) takes an English noun in the singular, lower case, and
returns its plural form. Only the standard library is used.
"""

import re

__all__ = ["pluralize"]

# Nouns whose singular and plural are identical.
_UNCOUNTABLE = {
    "equipment", "information", "rice", "money", "species", "series",
    "fish", "sheep", "jeans", "police", "deer", "moose", "aircraft",
    "bison", "salmon", "trout", "offspring", "news",
}

# Whole-word irregular plurals.
_IRREGULAR_WORDS = {
    "person": "people",
    "man": "men",
    "woman": "women",
    "human": "humans",
    "child": "children",
    "sex": "sexes",
    "move": "moves",
    "zombie": "zombies",
    "mombie": "mombies",
    "ox": "oxen",
}

# Suffixes that behave like irregular words inside compounds
# (e.g. "chairman" -> "chairmen", "salesperson" -> "salespeople").
_IRREGULAR_SUFFIXES = (
    ("person", "people"),
    ("man", "men"),
    ("child", "children"),
)

# Words ending in "man" that are regular, not irregular.
_MAN_EXCEPTIONS = {"human", "roman", "german", "shaman", "ottoman",
                   "talisman", "caiman", "superhuman", "inhuman"}

# Ordered regex rules, checked top to bottom; the first match wins.
_RULES = [
    (r"(quiz)$", r"\1zes"),
    (r"^(m|l)ouse$", r"\1ice"),
    (r"^(m|l)ice$", r"\1ice"),
    (r"(matr|vert|ind)(?:ix|ex)$", r"\1ices"),
    (r"(x|ch|ss|sh|zz)$", r"\1es"),
    (r"([^aeiouy]|qu)y$", r"\1ies"),
    (r"(hive)$", r"\1s"),
    (r"(?:([^f])fe|([lr]|ea)f)$", r"\1\2ves"),
    (r"sis$", "ses"),
    (r"(criteri)on$", r"\1a"),
    (r"([ti])a$", r"\1a"),
    (r"([ti])um$", r"\1a"),
    (r"(her|potat|ech|vet|embarg|buffal|tomat)o$", r"\1oes"),
    (r"(bu)s$", r"\1ses"),
    (r"(alias|status)$", r"\1es"),
    (r"(octop|vir)i$", r"\1i"),
    (r"(octop|vir)us$", r"\1i"),
    (r"(ax|test)is$", r"\1es"),
    (r"s$", "s"),
    (r"$", "s"),
]

_COMPILED_RULES = [(re.compile(pat), repl) for pat, repl in _RULES]


def _irregular(word):
    if word in _IRREGULAR_WORDS:
        return _IRREGULAR_WORDS[word]
    for suffix, plural in _IRREGULAR_SUFFIXES:
        if word.endswith(suffix) and len(word) > len(suffix):
            if suffix == "man" and word in _MAN_EXCEPTIONS:
                continue
            if suffix == "man" and word.endswith(tuple(_MAN_EXCEPTIONS)):
                continue
            return word[: -len(suffix)] + plural
    return None


def pluralize(word):
    """Return the plural of a lower-case English singular noun."""
    if not word:
        return word
    if word in _UNCOUNTABLE:
        return word
    irregular = _irregular(word)
    if irregular is not None:
        return irregular
    for pattern, replacement in _COMPILED_RULES:
        if pattern.search(word):
            return pattern.sub(replacement, word)
    return word + "s"
