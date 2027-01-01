"""Pure-Python English noun pluralizer: a stand-in for npm "pluralize".

Usage:
    from new_plural import pluralize
    pluralize("cat")    # "cats"
    pluralize("box")    # "boxes"
    pluralize("person") # "people"

Standard library only. Behaviour follows the same approach as the npm package:
uncountable nouns are returned unchanged, irregular nouns come from a lookup
table, and everything else goes through an ordered list of suffix rules where
the first matching rule wins. Input is expected to be a singular English noun,
normally lower case.
"""

import re

__all__ = ["pluralize"]

# Nouns whose plural is the same as the singular.
_UNCOUNTABLE = frozenset({
    "advice", "aircraft", "bison", "cod", "deer", "equipment", "evidence",
    "feedback", "fish", "furniture", "homework", "information", "jeans",
    "knowledge", "luggage", "money", "moose", "news", "offspring", "police",
    "rice", "salmon", "scissors", "series", "sheep", "species", "swine",
    "traffic", "trout", "tuna", "wildlife", "work",
})

# Irregular singular -> plural.
_IRREGULAR = {
    "person": "people",
    "man": "men",
    "child": "children",
    "woman": "women",
    "foot": "feet",
    "tooth": "teeth",
    "goose": "geese",
    "mouse": "mice",
    "louse": "lice",
    "ox": "oxen",
    "die": "dice",
    "sex": "sexes",
    "move": "moves",
    "criterion": "criteria",
    "phenomenon": "phenomena",
    "datum": "data",
    "medium": "media",
    "index": "indices",
    "appendix": "appendices",
    "matrix": "matrices",
    "vertex": "vertices",
    "analysis": "analyses",
    "basis": "bases",
    "crisis": "crises",
    "thesis": "theses",
    "diagnosis": "diagnoses",
    "hypothesis": "hypotheses",
    "parenthesis": "parentheses",
    "synopsis": "synopses",
    "genus": "genera",
    "corpus": "corpora",
    "opus": "opera",
    "cactus": "cacti",
    "focus": "foci",
    "fungus": "fungi",
    "nucleus": "nuclei",
    "radius": "radii",
    "stimulus": "stimuli",
    "syllabus": "syllabi",
    "alumnus": "alumni",
    "bacterium": "bacteria",
    "curriculum": "curricula",
    "memorandum": "memoranda",
    "addendum": "addenda",
    "quiz": "quizzes",
    "cow": "cows",
    "octopus": "octopi",
    "leaf": "leaves",
    "loaf": "loaves",
    "sheaf": "sheaves",
    "thief": "thieves",
    "half": "halves",
    "calf": "calves",
    "wolf": "wolves",
    "shelf": "shelves",
    "self": "selves",
}

# Ordered (pattern, replacement) suffix rules. The first match wins.
_RULES = [
    (r"(alias|status|campus|atlas)$", r"\1es"),
    (r"(ax|test)is$", r"\1es"),
    (r"sis$", "ses"),
    (r"(buffal|tomat|potat|her|ech|vet)o$", r"\1oes"),
    (r"([ti])um$", r"\1a"),
    (r"([ti])a$", r"\1a"),
    (r"(bu)s$", r"\1ses"),
    (r"(?<=[^f])fe$", "ves"),
    (r"(hive)$", r"\1s"),
    (r"([^aeiouy]|qu)y$", r"\1ies"),
    (r"(x|ch|ss|sh|z)$", r"\1es"),
    (r"(matr|vert|ind)(ix|ex)$", r"\1ices"),
    (r"^(ox)$", r"\1en"),
    (r"(m)an$", r"\1en"),
    (r"(pe)rson$", r"\1ople"),
    (r"(child)$", r"\1ren"),
    (r"s$", "ses"),
]
_COMPILED = [(re.compile(p, re.IGNORECASE), r) for p, r in _RULES]


def _match_case(template, original):
    """Give template the capitalisation pattern of original."""
    if len(original) > 1 and original.isupper():
        return template.upper()
    if original[:1].isupper():
        return template[:1].upper() + template[1:]
    return template


def _pluralize_single(word):
    lower = word.lower()
    if lower in _UNCOUNTABLE:
        return word
    if lower in _IRREGULAR:
        return _match_case(_IRREGULAR[lower], word)
    for pattern, replacement in _COMPILED:
        if pattern.search(word):
            return pattern.sub(replacement, word, count=1)
    return word + "s"


def pluralize(word):
    """Return the plural of an English singular noun.

    Compound words such as "mother-in-law" or "attorney general" are handled by
    pluralizing the head word only. Empty input is returned unchanged.
    """
    if not word:
        return word

    if word.lower().endswith("-in-law") and len(word) > len("-in-law"):
        head = word[: -len("-in-law")]
        return _pluralize_single(head) + word[-len("-in-law"):]

    for sep in (" ", "-"):
        if sep in word:
            head, _, tail = word.rpartition(sep)
            if head and tail:
                return head + sep + _pluralize_single(tail)
            break

    return _pluralize_single(word)
