"""English noun pluralization, standard library only.

    pluralize(word) -> str

``word`` is a singular English noun in lower case. The return value is its
plural. Resolution order:

1. Uncountable and plural-only nouns (sheep, information, scissors) stay as-is.
2. Irregular nouns and Latin/Greek plurals come from explicit tables
   (child -> children, criterion -> criteria, cactus -> cacti, ...).
3. Compound nouns are pluralized on the head element
   (mother-in-law -> mothers-in-law, passer-by -> passers-by,
   attorney general -> attorneys general, tennis ball -> tennis balls).
4. Otherwise the regular English rules apply (sibilants, consonant+y,
   -f/-fe, -o, -man/-woman, default -s).
"""

import re

# ---------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------

# Same form in singular and plural, or no plural in ordinary use.
_UNCOUNTABLE = {
    # animals and food with fixed plural forms
    "sheep", "deer", "fish", "moose", "bison", "salmon", "trout", "cod",
    "swine", "cattle", "poultry", "aircraft", "spacecraft", "offspring",
    "species", "series", "chassis", "corps", "headquarters", "means",
    "rice", "butter", "milk", "water", "air", "bread", "cheese", "sugar",
    "salt", "wildlife", "traffic", "weather", "homework", "money", "music",
    "news", "information", "equipment", "furniture", "advice", "software",
    "hardware", "luggage", "baggage", "evidence", "feedback", "research",
    "knowledge", "happiness", "pollution", "padding", "ammunition",
    "police", "clothing", "footwear", "cutlery", "crockery", "jewelry",
    "machinery", "scenery", "stationery", "poetry", "pottery", "rolling-stock",
    # plural-only nouns and academic subjects
    "scissors", "pants", "jeans", "trousers", "glasses", "shorts", "pliers",
    "tongs", "gallows", "mathematics", "physics", "economics", "politics",
    "athletics", "statistics", "electronics", "gymnastics", "linguistics",
    "ethics", "tennis", "cannabis",
}

# Irregular and suppletive plurals, plus Latin/Greek forms that the
# generic rules would get wrong.
_IRREGULAR = {
    "man": "men", "woman": "women", "child": "children", "person": "people",
    "foot": "feet", "goose": "geese", "tooth": "teeth", "mouse": "mice",
    "louse": "lice", "ox": "oxen", "die": "dice", "cow": "cows",
    "cherub": "cherubim", "seraph": "seraphim", "genus": "genera",
    "corpus": "corpora", "opus": "opera", "viscus": "viscera",
    "pelvis": "pelves", "penis": "penises", "metropolis": "metropolises",
    "ephemeris": "ephemerides", "quiz": "quizzes", "fez": "fezzes",
    "bureau": "bureaus", "beau": "beaux", "tableau": "tableaux",
    "chateau": "chateaux", "plateau": "plateaux", "gateau": "gateaux",
    "milieu": "milieux", "bandit": "banditti", "graffito": "graffiti",
    "matrix": "matrices", "index": "indices", "appendix": "appendices",
    "vertex": "vertices", "apex": "apices", "cortex": "cortices",
    "vortex": "vortices", "helix": "helices", "codex": "codices",
    "radix": "radices", "larynx": "larynges", "annex": "annexes",
    "criterion": "criteria", "phenomenon": "phenomena",
    "automaton": "automata", "stigma": "stigmata", "dogma": "dogmata",
    "datum": "data", "medium": "media", "memorandum": "memoranda",
    "addendum": "addenda", "erratum": "errata", "bacterium": "bacteria",
    "curriculum": "curricula", "millennium": "millennia", "ovum": "ova",
    "stratum": "strata", "maximum": "maxima", "minimum": "minima",
    "spectrum": "spectra", "quantum": "quanta", "forum": "fora",
    "aquarium": "aquaria", "sanatorium": "sanatoria", "symposium": "symposia",
    "podium": "podia", "crematorium": "crematoria", "mausoleum": "mausolea",
    "emporium": "emporia", "desideratum": "desiderata",
    "compendium": "compendia", "consortium": "consortia",
    "alumna": "alumnae", "alumnus": "alumni", "fungus": "fungi",
    "nucleus": "nuclei", "stimulus": "stimuli", "syllabus": "syllabi",
    "radius": "radii", "focus": "foci", "cactus": "cacti", "terminus": "termini",
    "locus": "loci", "stylus": "styli", "cumulus": "cumuli", "nimbus": "nimbi",
    "bacillus": "bacilli", "incubus": "incubi", "succubus": "succubi",
    "antenna": "antennae", "formula": "formulae", "larva": "larvae",
    "alga": "algae", "nebula": "nebulae", "vertebra": "vertebrae",
    "lacuna": "lacunae", "amoeba": "amoebae", "pupa": "pupae",
    "vita": "vitae", "hippopotamus": "hippopotami", "octopus": "octopuses",
    "genius": "geniuses", "census": "censuses", "virus": "viruses",
    "bus": "buses", "status": "statuses", "fetus": "fetuses",
    "mongoose": "mongooses", "moose": "moose", "wharf": "wharves",
    "scarf": "scarves", "dwarf": "dwarfs", "turf": "turfs",
    "staff": "staffs", "hoof": "hooves", "handkerchief": "handkerchiefs",
    "kerchief": "kerchiefs", "boomerang": "boomerangs",
}

# -f / -fe nouns that take -ves. Everything else with -f or -fe takes -s.
_F_TO_VES = {
    "knife", "wife", "life", "leaf", "loaf", "half", "calf", "elf", "shelf",
    "self", "wolf", "sheaf", "thief", "midwife", "housewife", "afterlife",
}

# -o nouns that take -es. Other -o nouns take -s (photo -> photos).
_O_TO_ES = {
    "hero", "potato", "tomato", "echo", "veto", "embargo", "torpedo",
    "volcano", "mosquito", "domino", "buffalo", "tornado", "cargo", "mango",
    "motto", "zero", "halo", "lasso", "dingo", "flamingo", "hobo",
    "innuendo", "tuxedo", "ghetto", "manifesto", "grotto", "mulatto",
}

# -ch words that take -s because the ch is pronounced /k/.
_CH_TO_S = {
    "stomach", "monarch", "epoch", "patriarch", "matriarch", "oligarch",
    "eunuch", "tetrarch", "anarch", "tech", "distich",
}

# Words ending in -man that are not "-men" plurals.
_MAN_EXCEPTIONS = {
    "human", "shaman", "talisman", "ottoman", "caiman", "ramadan", "dolman",
    "german", "roman", "norman", "mongolian",
}

# Compound-noun markers. In "X <marker> Y" the head is X (pluralize X).
# Otherwise the head is the last element (pluralize the last element).
_HEAD_BEFORE = {
    "in", "by", "on", "up", "out", "off", "over", "to", "at", "of",
    "general", "laureate", "public", "martial", "errant", "bleu", "de",
    "camp", "honour", "honor",
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _regular(word):
    """Pluralize a single word with the generic English rules."""
    if word in _UNCOUNTABLE:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]

    if word in _F_TO_VES:
        return word[:-2] + "ves" if word.endswith("fe") else word[:-1] + "ves"
    if word.endswith(("f", "fe")):
        # Everything else (chef, roof, safe, cafe, cliff, ...) takes -s.
        return word + "s"

    if word.endswith("o"):
        return word + ("es" if word in _O_TO_ES else "s")

    if word.endswith("man") and word not in _MAN_EXCEPTIONS and len(word) > 3:
        return word[:-3] + "men"
    if word.endswith("woman") and len(word) > 5:
        return word[:-5] + "women"

    if word.endswith("ch") and word not in _CH_TO_S:
        return word + "es"
    if word.endswith("ch"):
        return word + "s"

    # Greek-style -sis / -xis words (analysis, crisis, basis, axis) -> -ses / -xes.
    if word.endswith(("sis", "xis")):
        return word[:-2] + "es"

    # Sibilants: -s, -sh, -x, -z (and -is, as in iris -> irises).
    if word.endswith(("s", "sh", "x", "z")):
        return word + "es"

    # Consonant + y -> -ies; vowel + y -> -ys.
    if word.endswith("y") and len(word) > 1 and word[-2] not in "aeiou":
        return word[:-1] + "ies"

    return word + "s"


def _pluralize_compound(phrase):
    """Pluralize a hyphenated or space-separated compound noun."""
    sep = "-" if "-" in phrase else " "
    parts = phrase.split(sep)

    # Last element uncountable (e.g. "fruit fly" is fine, but "milk" is not).
    if parts[-1] in _UNCOUNTABLE:
        return phrase

    # Find the first marker after the first element ("mother-in-law",
    # "passer-by", "attorney general", "coat of arms").
    for i in range(1, len(parts)):
        if parts[i] in _HEAD_BEFORE:
            parts[i - 1] = pluralize(parts[i - 1])
            return sep.join(parts)

    parts[-1] = pluralize(parts[-1])
    return sep.join(parts)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def pluralize(word):
    """Return the plural of the singular English noun ``word``.

    ``word`` should be a lower-case singular noun. Surrounding whitespace is
    ignored. Unknown words follow the regular rules, so the result is
    usually right even for words that are not in the tables.
    """
    if not isinstance(word, str):
        raise TypeError("pluralize() expects a str")
    w = word.strip()
    if not w:
        return w
    if w in _UNCOUNTABLE:
        return w
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if " " in w or "-" in w:
        return _pluralize_compound(w)
    return _regular(w)


if __name__ == "__main__":
    import sys

    for arg in sys.argv[1:]:
        print(pluralize(arg))
