"""English noun pluralization using only the Python standard library.

Public API:
    pluralize(word) -> str

Lookup order for a (lower-case) singular noun:
  1. Whole phrase or hyphenated exceptions (passer-by -> passers-by).
  2. Irregular nouns with a fixed plural (child -> children, criterion -> criteria).
  3. Invariant nouns that do not change (sheep, species, physics, news).
  4. Compounds: "X of Y", "X-in-law", "X-at-Y" pluralize the head word;
     other multi-word phrases pluralize the last word ("ice cream" -> "ice creams").
  5. Suffix rules: -man/-foot/-tooth/-goose/-mouse compounds, -sis -> -ses,
     consonant+y -> -ies, vowel+y -> -ys, -ch, -sh, -s, -x, -z -> -es,
     -f/-fe -> -ves for a known list, -o -> -oes for a known list, else -s.
"""

import re

# Nouns whose plural cannot be produced by a rule: classical plurals and
# the common irregular English words.
_IRREGULAR = {
    # Common Old English irregulars
    "child": "children",
    "person": "people",
    "ox": "oxen",
    "die": "dice",
    "quiz": "quizzes",
    "fez": "fezzes",
    "passer-by": "passers-by",
    "passerby": "passersby",
    "beau": "beaux",
    "bureau": "bureaux",
    "chateau": "chateaux",
    "tableau": "tableaux",
    "gateau": "gateaux",
    "plateau": "plateaux",
    "mouse": "mice",
    "louse": "lice",
    "goose": "geese",
    "tooth": "teeth",
    "foot": "feet",
    # -us (Latin 2nd declension)
    "alumnus": "alumni",
    "cactus": "cacti",
    "focus": "foci",
    "fungus": "fungi",
    "genus": "genera",
    "hippopotamus": "hippopotami",
    "locus": "loci",
    "nucleus": "nuclei",
    "opus": "opera",
    "corpus": "corpora",
    "radius": "radii",
    "stimulus": "stimuli",
    "syllabus": "syllabi",
    "terminus": "termini",
    "uterus": "uteri",
    # -um
    "addendum": "addenda",
    "bacterium": "bacteria",
    "curriculum": "curricula",
    "datum": "data",
    "erratum": "errata",
    "gymnasium": "gymnasia",
    "maximum": "maxima",
    "mausoleum": "mausolea",
    "medium": "media",
    "memorandum": "memoranda",
    "millennium": "millennia",
    "minimum": "minima",
    "optimum": "optima",
    "ovum": "ova",
    "quantum": "quanta",
    "referendum": "referenda",
    "spectrum": "spectra",
    "stratum": "strata",
    "symposium": "symposia",
    # -on (Greek)
    "automaton": "automata",
    "criterion": "criteria",
    "ganglion": "ganglia",
    "phenomenon": "phenomena",
    "polyhedron": "polyhedra",
    "aphelion": "aphelia",
    "perihelion": "perihelia",
    # -ix / -ex / -ax (Latin and Greek)
    "apex": "apices",
    "appendix": "appendices",
    "axis": "axes",
    "codex": "codices",
    "cortex": "cortices",
    "helix": "helices",
    "index": "indexes",
    "matrix": "matrices",
    "vertex": "vertices",
    "vortex": "vortices",
    # -a (Latin 1st declension and Greek)
    "alga": "algae",
    "alumna": "alumnae",
    "antenna": "antennae",
    "larva": "larvae",
    "nebula": "nebulae",
    "vertebra": "vertebrae",
    # Quirky compounds
    "forget-me-not": "forget-me-nots",
}

# Nouns that do not change in the plural (or are already in a shared form).
_INVARIANT = {
    # Animals and fish
    "aircraft", "bison", "carp", "cattle", "cod", "deer", "fish", "moose",
    "offspring", "salmon", "sheep", "species", "series", "spacecraft",
    "swine", "trout",
    # Mass nouns and collectives
    "advice", "baggage", "corps", "equipment", "evidence", "feedback",
    "furniture", "hardware", "information", "knowledge", "luggage", "means",
    "money", "news", "police", "plankton", "research", "rice", "software",
    "sushi",
    # Academic subjects and -ics words
    "acoustics", "aerobics", "athletics", "dynamics", "economics",
    "electronics", "ergonomics", "ethics", "genetics", "graphics",
    "gymnastics", "linguistics", "logistics", "mathematics", "mechanics",
    "optics", "phonetics", "physics", "politics", "robotics", "statistics",
    "tactics",
    # Greek/Latin singulars that look plural or are fixed
    "chassis", "tennis", "hovercraft",
    # Nationality adjectives used as nouns
    "chinese", "japanese", "portuguese", "swiss",
}

# Suffixes that give an irregular plural in compounds
# (postman -> postmen, dormouse -> dormice, bigfoot -> bigfeet).
_SUFFIX_IRREGULAR = (
    ("mouse", "mice"),
    ("tooth", "teeth"),
    ("goose", "geese"),
    ("foot", "feet"),
    ("man", "men"),
)

# Words ending in "man" that are not compounds of "man"; they take -s.
_MAN_EXCEPTIONS = {
    "amman", "brahman", "caiman", "human", "german", "ottoman", "roman",
    "shaman", "talisman",
}

# -ch words pronounced with a hard k sound take -s, not -es.
_HARD_CH = {
    "anarch", "cinch", "eunuch", "epoch", "matriarch", "monarch",
    "oligarch", "patriarch", "stomach", "tech",
}

# -f / -fe words that change to -ves.
_F_TO_VES = {
    "calf", "dwarf", "elf", "half", "hoof", "knife", "leaf", "life",
    "loaf", "midwife", "housewife", "scarf", "self", "sheaf", "shelf",
    "thief", "wife", "wolf", "wharf",
}

# -o words that take -es (the rest take -s: photo -> photos, piano -> pianos).
_O_ES = {
    "buffalo", "cargo", "domino", "echo", "embargo", "flamingo", "hero",
    "mango", "mosquito", "motto", "potato", "tomato", "tornado", "torpedo",
    "veto", "volcano", "zero",
}

# Multi-word separators whose left part is the head noun.
_HEAD_LINKS = (" of ", "-of-", " in ", "-in-", " at ", "-at-", " by ", "-by-",
               " on ", "-on-", " to ", "-to-")

_VOWELS = "aeiou"


def _plural_word(word: str) -> str:
    """Return the plural of a single lower-case word with no separators."""
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _INVARIANT:
        return word

    for suffix, replacement in _SUFFIX_IRREGULAR:
        if word.endswith(suffix):
            if suffix == "man" and word in _MAN_EXCEPTIONS:
                break
            return word[: -len(suffix)] + replacement

    # Greek -sis nouns (analysis -> analyses, crisis -> crises).
    if word.endswith("sis"):
        return word[:-2] + "es"

    if word.endswith("y"):
        if len(word) > 1 and word[-2] not in _VOWELS:
            return word[:-1] + "ies"
        return word + "s"

    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")

    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"

    if word.endswith("fe") and word[:-2] + "fe" in _F_TO_VES:
        return word[:-2] + "ves"
    if word.endswith("f") and word in _F_TO_VES:
        return word[:-1] + "ves"

    if word.endswith("o") and word in _O_ES:
        return word + "es"

    return word + "s"


def _pluralize_phrase(phrase: str) -> str:
    """Pluralize a lower-case phrase, which may contain spaces or hyphens."""
    if phrase in _IRREGULAR:
        return _IRREGULAR[phrase]
    if phrase in _INVARIANT:
        return phrase

    # "mother-in-law", "man of war", "court at arms": pluralize the head.
    for link in _HEAD_LINKS:
        if link in phrase:
            head, tail = phrase.split(link, 1)
            return _pluralize_phrase(head) + link + tail

    # "ice cream", "half-life": pluralize the last word.
    match = re.match(r"^(.*[ -])([^ -]+)$", phrase)
    if match:
        return match.group(1) + _plural_word(match.group(2))

    return _plural_word(phrase)


def _match_case(original: str, result: str) -> str:
    """Give the result the same capitalization style as the input."""
    if len(original) > 1 and original.isupper():
        return result.upper()
    if original[:1].isupper():
        return result[:1].upper() + result[1:]
    return result


def pluralize(word: str) -> str:
    """Return the plural form of an English singular noun.

    The input is expected to be a singular noun in lower case. Compounds
    ("mother-in-law", "ice cream") are handled by inflecting the head word.
    Unknown or unusual nouns fall back to the regular rules.
    """
    if not isinstance(word, str):
        raise TypeError("pluralize() expects a string")
    text = word.strip()
    if not text:
        return text
    plural = _pluralize_phrase(text.lower())
    return _match_case(text, plural)
