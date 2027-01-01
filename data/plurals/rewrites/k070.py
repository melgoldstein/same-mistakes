"""Return the plural of an English singular noun.

Only the Python standard library is used.

    >>> pluralize("city")
    'cities'
    >>> pluralize("mother-in-law")
    'mothers-in-law'

The function works in layers: an invariant list (sheep, information, ...),
an irregular dictionary (man -> men, criterion -> criteria, ...), suffix
irregulars for compounds (snowman -> snowmen), then regular spelling rules
(consonant + y -> ies, sibilant + es, -f/-fe -> ves for known words, ...).
Hyphenated and spaced compounds pluralize the head word.
"""

import re

_VOWELS = frozenset("aeiou")

# Nouns that do not change in the plural (or are used as a single form).
_INVARIANT = frozenset({
    "sheep", "deer", "fish", "moose", "bison", "salmon", "trout", "swine",
    "cod", "grouse", "carp", "elk", "reindeer", "plankton",
    "aircraft", "spacecraft", "hovercraft", "craft", "offspring", "species",
    "series", "news", "information", "equipment", "software", "hardware",
    "furniture", "advice", "luggage", "baggage", "money", "rice", "sugar",
    "water", "milk", "means", "headquarters", "gallows", "physics",
    "mathematics", "economics", "politics", "measles", "mumps", "police",
    "staff", "corps", "chassis", "cattle", "jeans", "scissors", "research",
    "evidence", "feedback", "knowledge", "music", "weather", "homework",
    "jewelry", "machinery", "traffic", "wildlife", "scenery", "poetry",
    "data", "itself", "himself", "herself", "ourselves", "oneself",
    "yourself", "themself", "behalf",
})

# Whole-word irregulars (including Latin and Greek plurals).
_IRREGULAR = {
    "ox": "oxen",
    "louse": "lice",
    "die": "dice",
    "cow": "cows",
    "criterion": "criteria",
    "phenomenon": "phenomena",
    "medium": "media",
    "bacterium": "bacteria",
    "curriculum": "curricula",
    "memorandum": "memoranda",
    "millennium": "millennia",
    "stadium": "stadiums",
    "aquarium": "aquariums",
    "automaton": "automata",
    "ganglion": "ganglia",
    "polyhedron": "polyhedra",
    "index": "indexes",
    "appendix": "appendices",
    "matrix": "matrices",
    "vertex": "vertices",
    "cortex": "cortices",
    "codex": "codices",
    "helix": "helices",
    "axis": "axes",
    "axe": "axes",
    "ax": "axes",
    "genus": "genera",
    "corpus": "corpora",
    "opus": "opera",
    "libretto": "libretti",
    "focus": "foci",
    "locus": "loci",
    "fungus": "fungi",
    "nucleus": "nuclei",
    "radius": "radii",
    "stimulus": "stimuli",
    "syllabus": "syllabi",
    "alumnus": "alumni",
    "terminus": "termini",
    "cactus": "cacti",
    "bacillus": "bacilli",
    "hippopotamus": "hippopotami",
    "thesaurus": "thesauri",
    "nimbus": "nimbi",
    "alumna": "alumnae",
    "formula": "formulas",
    "antenna": "antennas",
    "larva": "larvae",
    "vertebra": "vertebrae",
    "nebula": "nebulae",
    "alga": "algae",
    "amoeba": "amoebas",
    "lacuna": "lacunae",
    "stigma": "stigmata",
    "schema": "schemata",
    "lemma": "lemmata",
    "minutia": "minutiae",
    "genie": "genies",
    "octopus": "octopuses",
    "genius": "geniuses",
    "virus": "viruses",
    "bus": "buses",
    "beef": "beefs",
    "roof": "roofs",
    "chef": "chefs",
    "chief": "chiefs",
    "belief": "beliefs",
    "cliff": "cliffs",
    "gulf": "gulfs",
    "proof": "proofs",
    "safe": "safes",
    "staff": "staff",
}

# Compound endings whose last part is irregular: "snowman" -> "snowmen".
# Checked in order; the first matching suffix wins.
_SUFFIX_IRREGULAR = (
    ("woman", "women"),
    ("mouse", "mice"),
    ("foot", "feet"),
    ("tooth", "teeth"),
    ("goose", "geese"),
    ("child", "children"),
    ("person", "people"),
    ("man", "men"),
)
_MAN_EXCLUSIONS = frozenset({
    "human", "shaman", "talisman", "caiman", "ottoman", "german", "norman",
    "dolman", "roman",
})

# -f / -fe words that take -ves.
_F_TO_VES = (
    "wolf", "half", "calf", "elf", "leaf", "loaf", "sheaf", "shelf",
    "thief", "wife", "knife", "life", "self", "wharf", "dwarf", "hoof",
    "scarf",
)

# -o words that take -oes (the rest take -os).
_O_TO_OES = (
    "hero", "potato", "tomato", "echo", "veto", "torpedo", "embargo",
    "cargo", "volcano", "mosquito", "buffalo", "domino", "tornado", "halo",
    "mango", "motto", "ghetto", "grotto", "innuendo", "flamingo", "dingo",
)

# -ch words pronounced /k/ take -s rather than -es.
_HARD_CH = frozenset({
    "stomach", "monarch", "epoch", "patriarch", "matriarch", "oligarch",
    "eunuch", "anarch", "loch",
})

# Words that double the z before -es.
_DOUBLE_Z = frozenset({"quiz", "whiz", "fez", "biz"})

# Tokens that mark the head of a compound as the first word
# ("mother-in-law", "passer-by", "attorney general", "maid of honor").
_HEAD_FIRST_MARKERS = frozenset({
    "in", "by", "at", "on", "of", "general", "martial", "after", "over", "to",
})

_SEPARATOR = re.compile(r"([ \-]+)")


def _plural_simple(word):
    """Pluralize one lower-case word with no separators."""
    if not word:
        return word
    if word in _INVARIANT:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]

    for suffix, repl in _SUFFIX_IRREGULAR:
        if word.endswith(suffix):
            if suffix == "man" and word in _MAN_EXCLUSIONS:
                break
            return word[: -len(suffix)] + repl

    for stem in _F_TO_VES:
        if word.endswith(stem) and word not in _INVARIANT:
            if stem in ("wife", "knife", "life"):
                return word[:-2] + "ves"
            return word[:-1] + "ves"

    if word.endswith("sis"):
        return word[:-2] + "es"

    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith("z"):
        return word + ("zes" if word in _DOUBLE_Z else "es")
    if word.endswith(("s", "x", "sh")):
        return word + "es"

    if word.endswith("y") and len(word) > 1 and word[-2] not in _VOWELS:
        return word[:-1] + "ies"

    if word.endswith("o"):
        if any(word.endswith(stem) for stem in _O_TO_OES):
            return word + "es"
        return word + "s"

    return word + "s"


def _head_index(words):
    """Index (into words) of the word that takes the plural in a compound."""
    last = len(words) - 1
    for pos, tok in enumerate(words):
        if pos < 1 or tok not in _HEAD_FIRST_MARKERS:
            continue
        # "drive-in" and "sit-in" end in a marker and pluralize the last word,
        # while "passer-by" and "hanger-on" pluralize the first word.
        if pos < last or tok in ("by", "on"):
            return 0
    return last


def _pluralize_lower(word):
    word = word.strip()
    if not word:
        return ""
    if word in _INVARIANT:
        return word

    pieces = _SEPARATOR.split(word)
    # pieces alternate: word, separator, word, separator, ...
    words = pieces[0::2]
    seps = pieces[1::2]
    if len(words) == 1:
        return _plural_simple(words[0])

    head = _head_index(words)
    words[head] = _plural_simple(words[head])
    out = []
    for i, w in enumerate(words):
        out.append(w)
        if i < len(seps):
            out.append(seps[i])
    return "".join(out)


def pluralize(word):
    """Return the plural form of the English singular noun ``word``.

    ``word`` is expected to be a singular common noun, normally lower case.
    An upper-case first letter is kept in the result.
    """
    if not isinstance(word, str):
        raise TypeError("pluralize() expects a str, got %s" % type(word).__name__)
    stripped = word.strip()
    if not stripped:
        return ""
    if len(stripped) > 1 and stripped.isupper():
        # Acronyms and initialisms: CD -> CDs, NGO -> NGOs.
        return stripped + "s"

    result = _pluralize_lower(stripped.lower())
    if stripped[0].isupper():
        result = result[:1].upper() + result[1:]
    return result
