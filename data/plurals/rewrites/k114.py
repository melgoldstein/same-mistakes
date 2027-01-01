"""Return the plural of an English noun given in the singular.

Public API: pluralize(word) -> str

Lookup order for a single word:
  1. Uncountable nouns and nouns that are already plural in form: unchanged.
  2. Irregular plurals, whole-word or by ending (woman -> women, grandchild -> grandchildren).
  3. Ending rules: -ff, -f/-fe -> -ves, -ch, -sis, sibilants (s, x, z, sh),
     consonant+y, -o, and the default of adding -s.

Phrases: "mother-in-law", "cup of tea" and "passer-by" pluralize the head
noun; otherwise the last word of a phrase is pluralized ("bus driver").
"""

import re

_UNCHANGED = frozenset({
    # mass and collective nouns, and nouns with the same singular and plural
    "sheep", "deer", "fish", "moose", "bison", "salmon", "trout", "cod", "swine",
    "aircraft", "species", "series", "news", "information", "rice", "equipment",
    "money", "data", "media", "criteria", "advice", "evidence", "knowledge",
    "furniture", "luggage", "homework", "feedback", "progress", "traffic",
    "research", "weather", "water", "milk", "bread", "butter", "sugar", "tennis",
    "wood", "offspring", "means", "mumps", "measles", "chess", "athletics",
    "physics", "mathematics", "maths", "economics", "politics", "statistics",
    "linguistics", "ethics", "gymnastics", "police", "cattle", "clergy", "people",
    "gallows", "swiss",
    # words that are already plural in form
    "scissors", "pants", "jeans", "trousers", "shorts", "glasses", "clothes",
    "goods", "thanks", "riches", "outskirts", "savings", "belongings", "earnings",
    "premises", "pliers", "tongs", "tweezers", "binoculars", "headquarters",
    # demonyms that do not change
    "chinese", "japanese", "portuguese", "vietnamese", "sudanese", "lebanese",
    "maltese", "burmese", "congolese", "taiwanese",
})

# Words ending in these strings are uncountable (softwar, hardware, fishes are rare).
_UNCHANGED_ENDINGS = ("fish", "sheep", "deer", "ware")

_IRREGULAR = {
    "ox": "oxen", "die": "dice", "louse": "lice", "goose": "geese",
    "datum": "data", "medium": "media", "bacterium": "bacteria",
    "criterion": "criteria", "phenomenon": "phenomena", "automaton": "automata",
    "ganglion": "ganglia", "polyhedron": "polyhedra", "curriculum": "curricula",
    "memorandum": "memoranda", "millennium": "millennia", "spectrum": "spectra",
    "ovum": "ova", "alumnus": "alumni", "alumna": "alumnae", "cactus": "cacti",
    "fungus": "fungi", "nucleus": "nuclei", "stimulus": "stimuli",
    "syllabus": "syllabi", "stylus": "styli", "radius": "radii", "focus": "foci",
    "locus": "loci", "terminus": "termini", "bacillus": "bacilli", "genus": "genera",
    "corpus": "corpora", "opus": "opera", "analysis": "analyses", "basis": "bases",
    "crisis": "crises", "thesis": "theses", "hypothesis": "hypotheses",
    "diagnosis": "diagnoses", "synopsis": "synopses", "parenthesis": "parentheses",
    "oasis": "oases", "axis": "axes", "testis": "testes", "vertex": "vertices",
    "matrix": "matrices", "apex": "apices", "codex": "codices", "helix": "helices",
    "appendix": "appendices", "cortex": "cortices", "larva": "larvae",
    "antenna": "antennae", "vertebra": "vertebrae", "nebula": "nebulae",
    "alga": "algae", "amoeba": "amoebae", "pupa": "pupae", "cherub": "cherubim",
    "seraph": "seraphim", "quiz": "quizzes", "tooth": "teeth", "foot": "feet",
    "man": "men", "woman": "women", "person": "people", "child": "children",
    "leaf": "leaves", "loaf": "loaves", "thief": "thieves", "wolf": "wolves",
    "half": "halves", "calf": "calves", "self": "selves", "shelf": "shelves",
    "elf": "elves", "sheaf": "sheaves", "hoof": "hooves", "scarf": "scarves",
    "knife": "knives", "wife": "wives", "life": "lives",
}

# Ending-based irregulars, applied after whole-word lookup. Order matters:
# "woman" must be tested before "man".
_ENDING_IRREGULAR = (
    ("woman", "women"),
    ("child", "children"),
    ("person", "people"),
    ("foot", "feet"),
    ("tooth", "teeth"),
    ("mouse", "mice"),
    ("man", "men"),
)

# Compounds ending in "man" that keep the regular plural.
_MAN_EXCEPTIONS = frozenset({
    "human", "shaman", "talisman", "german", "roman", "norman", "ottoman", "caiman",
    "cayman",
})

# -lf and -lfe style nouns that take -ves. "behalf" is excluded (ends in "half").
_F_TO_VES = ("calf", "half", "wolf", "self", "shelf", "elf", "leaf", "loaf",
             "thief", "sheaf", "hoof")
_FE_TO_VES = ("knife", "wife", "life")
_F_TO_VES_EXCLUDE = frozenset({"behalf"})

# Words ending in "ch" that are pronounced with a hard k sound take -s, not -es.
_HARD_CH = ("stomach", "monarch", "epoch", "eunuch", "patriarch", "matriarch",
            "oligarch", "anarch", "tech", "loch")

# Consonant + o nouns that take -s rather than -es.
_O_TO_S = frozenset({
    "photo", "piano", "solo", "memo", "kilo", "ego", "auto", "logo", "promo",
    "combo", "disco", "casino", "dynamo", "stereo", "cargo", "hippo", "typo",
    "metro", "micro", "macro", "retro", "pro", "demo", "info", "intro", "mango",
    "tuxedo", "halo", "silo", "rhino", "kimono", "tempo", "alto", "soprano",
    "cello", "concerto", "bravo", "commando", "crescendo", "inferno", "manifesto",
    "innuendo", "pinto", "zero", "lasso", "ghetto", "taco", "burrito", "sombrero",
    "tango", "bingo", "bongo", "gizmo", "fiasco",
})
_O_TO_S_ENDINGS = ("ino", "ello")

_VOWELS = "aeiou"

# "passer-by", "mother-in-law", "cup of tea", "man-of-war": head noun is first.
_HEAD_SPLIT = re.compile(r"^(.+?)([ -](?:in|of|by|on|at|to|from|with)(?:[ -].*)?)$")


def _plural_word(word):
    """Return the plural of a single lower-case word with no spaces or hyphens."""
    if word in _UNCHANGED or word.endswith(_UNCHANGED_ENDINGS):
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    for ending, replacement in _ENDING_IRREGULAR:
        if word.endswith(ending):
            if ending == "man" and word in _MAN_EXCEPTIONS:
                continue
            return word[:-len(ending)] + replacement

    if word.endswith("ff"):
        return word + "s"
    if word not in _F_TO_VES_EXCLUDE:
        if word.endswith(_F_TO_VES):
            return word[:-1] + "ves"
        if word.endswith(_FE_TO_VES):
            return word[:-2] + "ves"

    if word.endswith("ch"):
        return word + ("s" if word.endswith(_HARD_CH) else "es")
    if word.endswith("sis"):
        return word[:-2] + "es"
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"

    if word.endswith("quy"):
        return word[:-1] + "ies"
    if word.endswith("y"):
        if len(word) > 1 and word[-2] not in _VOWELS:
            return word[:-1] + "ies"
        return word + "s"

    if word.endswith("o"):
        if len(word) > 1 and word[-2] in _VOWELS:
            return word + "s"
        if word in _O_TO_S or word.endswith(_O_TO_S_ENDINGS):
            return word + "s"
        return word + "es"

    return word + "s"


def _plural_phrase(text):
    """Pluralize the last word of a phrase, keeping spaces and hyphens."""
    head, sep, last = text.rpartition(" ")
    hy_head, hy_sep, hy_last = text.rpartition("-")
    if hy_sep and (not sep or len(hy_head) > len(head)):
        return hy_head + hy_sep + _plural_word(hy_last)
    if sep:
        return head + sep + _plural_word(last)
    return _plural_word(text)


def pluralize(word):
    """Return the plural form of the singular English noun ``word``."""
    if not isinstance(word, str):
        raise TypeError("pluralize() expects a str")
    text = word.strip()
    if not text:
        return text

    lower = text.lower()
    if lower == "attorney general":
        result = "attorneys general"
    else:
        match = _HEAD_SPLIT.match(lower)
        if match:
            result = _plural_phrase(match.group(1)) + match.group(2)
        else:
            result = _plural_phrase(lower)

    if text.isupper() and len(text) > 1:
        return result.upper()
    if text[0].isupper():
        return result[0].upper() + result[1:]
    return result
