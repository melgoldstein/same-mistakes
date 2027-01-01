"""Standard-library replacement for the npm "pluralize" package's plural().

Usage:
    from new_plural import pluralize
    pluralize("cat")    # "cats"
    pluralize("city")   # "cities"
"""

import re

# Words that do not change in the plural.
_UNCOUNTABLE = {
    "equipment", "information", "rice", "money", "species", "series", "fish",
    "sheep", "jeans", "police", "deer", "moose", "aircraft", "bison", "salmon",
    "trout", "swine", "news", "physics", "mathematics", "economics", "software",
    "hardware", "furniture", "advice", "knowledge", "luggage", "homework",
    "feedback", "research", "traffic", "content",
}

# Irregular singular -> plural pairs.
_IRREGULAR = {
    "person": "people", "man": "men", "woman": "women", "child": "children",
    "ox": "oxen", "foot": "feet", "tooth": "teeth", "goose": "geese",
    "mouse": "mice", "louse": "lice", "die": "dice", "genus": "genera",
    "criterion": "criteria", "datum": "data", "medium": "media",
    "index": "indices", "appendix": "appendices", "matrix": "matrices",
    "vertex": "vertices", "analysis": "analyses", "basis": "bases",
    "crisis": "crises", "thesis": "theses", "hypothesis": "hypotheses",
    "diagnosis": "diagnoses", "phenomenon": "phenomena",
    "bacterium": "bacteria", "cactus": "cacti", "focus": "foci",
    "fungus": "fungi", "nucleus": "nuclei", "radius": "radii",
    "stimulus": "stimuli", "alumnus": "alumni", "octopus": "octopi",
    "syllabus": "syllabi", "quiz": "quizzes", "move": "moves",
    "sex": "sexes", "zombie": "zombies", "lens": "lenses",
    "corpus": "corpora", "opus": "opera", "viscus": "viscera",
}

# Words ending in "f" or "fe" that take "ves".
_F_TO_VES = {
    "leaf", "loaf", "thief", "sheaf", "wolf", "half", "calf", "elf", "shelf",
    "self", "life", "wife", "knife", "midwife", "scarf", "dwarf", "hoof",
    "wharf", "yourself", "themself",
}

# Words ending in "o" that take "es" (the rest take "s").
_O_TO_ES = {
    "hero", "potato", "tomato", "echo", "veto", "torpedo", "embargo",
    "tornado", "mosquito", "volcano", "domino", "cargo", "motto", "buffalo",
}

_VOWELS = "aeiou"
_SIBILANT_END = re.compile(r"(s|x|z|ch|sh)$")


def pluralize(word: str) -> str:
    """Return the plural form of a lower-case singular English noun."""
    if not word:
        return word

    # Multi-word phrases: pluralize the last word only.
    head, sep, last = word.rpartition(" ")
    if sep:
        return head + sep + pluralize(last)

    if word in _UNCOUNTABLE:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]

    if word.endswith("is") and len(word) > 3:
        # Greek/Latin "-is" nouns (e.g. "axis", "oasis") -> "-es".
        return word[:-2] + "es"

    if _SIBILANT_END.search(word):
        return word + "es"

    if word.endswith("y") and len(word) > 1 and word[-2] not in _VOWELS:
        return word[:-1] + "ies"

    if word.endswith("fe") and word in _F_TO_VES:
        return word[:-2] + "ves"
    if word.endswith("f") and word in _F_TO_VES:
        return word[:-1] + "ves"

    if word.endswith("o") and word in _O_TO_ES:
        return word + "es"

    return word + "s"


if __name__ == "__main__":
    samples = ["cat", "city", "box", "bus", "church", "day", "leaf", "knife",
               "hero", "photo", "person", "sheep", "analysis", "boy", "wish",
               "quiz", "status", "address", "bush", "key"]
    for s in samples:
        print(f"{s} -> {pluralize(s)}")
