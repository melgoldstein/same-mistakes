"""Standard-library replacement for inflection.pluralize(word).

Takes an English singular noun (lower case) and returns its plural.
"""
import re

# Rules are checked in list order; the first matching rule wins.
_PLURAL_RULES = [
    (r"(?i)(quiz)$", r"\1zes"),
    (r"(?i)^(oxen)$", r"\1"),
    (r"(?i)^(ox)$", r"\1en"),
    (r"(?i)(m|l)ice$", r"\1ice"),
    (r"(?i)(m|l)ouse$", r"\1ice"),
    (r"(?i)(passer)s?by$", r"\1sby"),
    (r"(?i)(matr|vert|ind)(?:ix|ex)$", r"\1ices"),
    (r"(?i)(x|ch|ss|sh)$", r"\1es"),
    (r"(?i)([^aeiouy]|qu)y$", r"\1ies"),
    (r"(?i)(hive)$", r"\1s"),
    (r"(?i)(le|lo)af$", r"\1aves"),
    (r"(?i)(sh)eaf$", r"\1eaves"),
    (r"(?i)(th)ief$", r"\1ieves"),
    (r"(?i)(hero)$", r"\1es"),
    (r"(?i)([^f])fe$", r"\1ves"),
    (r"(?i)([lr])f$", r"\1ves"),
    (r"(?i)sis$", "ses"),
    (r"(?i)([ti])a$", r"\1a"),
    (r"(?i)([ti])um$", r"\1a"),
    (r"(?i)(buffal|potat|tomat)o$", r"\1oes"),
    (r"(?i)(bu)s$", r"\1ses"),
    (r"(?i)(alias|status)$", r"\1es"),
    (r"(?i)(octop|vir)i$", r"\1i"),
    (r"(?i)(octop|vir)us$", r"\1i"),
    (r"(?i)^(ax|test)is$", r"\1es"),
    (r"(?i)s$", "s"),
    (r"$", "s"),
]

_UNCOUNTABLE = {
    "equipment", "information", "rice", "money", "species",
    "series", "fish", "sheep", "jeans", "police",
}

_IRREGULAR = {
    "person": "people",
    "man": "men",
    "child": "children",
    "sex": "sexes",
    "move": "moves",
    "mombie": "mombies",
}


def pluralize(word: str) -> str:
    """Return the plural form of a lower-case English singular noun."""
    if not word:
        return word
    if word in _UNCOUNTABLE:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    # Uncountable or irregular nouns used as the last word of a compound.
    last = word.split()[-1] if " " in word else word
    head = word[: len(word) - len(last)]
    if last in _UNCOUNTABLE:
        return word
    if last in _IRREGULAR:
        return head + _IRREGULAR[last]
    for pattern, replacement in _PLURAL_RULES:
        if re.search(pattern, word):
            return re.sub(pattern, replacement, word)
    return word + "s"
