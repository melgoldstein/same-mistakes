"""English noun pluralization, standard library only.

pluralize(word) takes an English noun in the singular (lower case expected) and
returns its plural. Resolution order:
  1. invariant nouns (sheep, fish, species, police, ...)
  2. exact exceptions: irregular, Latin and Greek plurals (man -> men, datum -> data)
  3. compound forms (mother-in-law, attorney general, passer-by, snowman, ...)
  4. regular spelling rules (-s/-x/-ch/-sh -> -es, consonant + y -> -ies, -f/-fe -> -ves, ...)
"""

import re

_INVARIANT = {
    "sheep", "fish", "deer", "moose", "bison", "salmon", "trout", "cod", "elk",
    "shrimp", "carp", "swine", "cattle", "aircraft", "spacecraft", "watercraft",
    "hovercraft", "offspring", "species", "series", "means", "corps",
    "headquarters", "police", "gallows", "news", "information", "equipment",
    "furniture", "rice", "money", "advice", "evidence", "feedback", "research",
    "software", "hardware", "luggage", "baggage", "knowledge", "traffic",
    "weather", "progress", "homework", "jewelry", "machinery", "pliers",
    "scissors", "jeans", "trousers", "pants", "tongs", "binoculars", "shorts",
    "sand", "water", "milk", "butter", "debris", "tennis", "chassis",
}

# Words ending in these strings are invariant too (shellfish, reindeer, ...).
_INVARIANT_SUFFIXES = ("fish", "sheep", "deer")

_EXACT = {
    # Irregular plurals
    "man": "men", "woman": "women", "child": "children", "person": "people",
    "tooth": "teeth", "foot": "feet", "goose": "geese", "mouse": "mice",
    "louse": "lice", "ox": "oxen", "die": "dice",
    # Latin and Greek -us
    "fungus": "fungi", "radius": "radii", "stimulus": "stimuli",
    "nucleus": "nuclei", "syllabus": "syllabi", "focus": "foci",
    "alumnus": "alumni", "cactus": "cacti", "terminus": "termini",
    "locus": "loci", "thesaurus": "thesauri", "bacillus": "bacilli",
    "genus": "genera", "corpus": "corpora", "incubus": "incubi",
    "humerus": "humeri", "uterus": "uteri", "hippopotamus": "hippopotami",
    "sarcophagus": "sarcophagi", "papyrus": "papyri", "nimbus": "nimbi",
    "cumulus": "cumuli", "stylus": "styli", "calculus": "calculi", "opus": "opera",
    # Latin and Greek -um
    "datum": "data", "bacterium": "bacteria", "curriculum": "curricula",
    "memorandum": "memoranda", "millennium": "millennia", "spectrum": "spectra",
    "maximum": "maxima", "minimum": "minima", "aquarium": "aquaria",
    "erratum": "errata", "ovum": "ova", "stratum": "strata",
    "sanatorium": "sanatoria", "referendum": "referenda", "symposium": "symposia",
    "gymnasium": "gymnasia", "quantum": "quanta", "addendum": "addenda",
    "medium": "media", "emporium": "emporia", "continuum": "continua",
    "crematorium": "crematoria", "consortium": "consortia",
    "mausoleum": "mausolea",
    # Latin and Greek -on
    "criterion": "criteria", "phenomenon": "phenomena",
    "automaton": "automata", "ganglion": "ganglia",
    "polyhedron": "polyhedra", "lexicon": "lexica",
    # Latin and Greek -a
    "larva": "larvae", "vertebra": "vertebrae", "alga": "algae",
    "nebula": "nebulae", "alumna": "alumnae", "amoeba": "amoebae",
    "lacuna": "lacunae", "stigma": "stigmata",
    # Latin -ix and -ex
    "index": "indices", "matrix": "matrices", "vertex": "vertices",
    "apex": "apices", "appendix": "appendices", "codex": "codices",
    "cortex": "cortices", "helix": "helices", "vortex": "vortices",
    # Compound exceptions that the rules below would get wrong
    "passerby": "passersby",
}

_COMPOUND = {
    "passer-by": "passers-by",
    "runner-up": "runners-up",
    "hanger-on": "hangers-on",
    "man-of-war": "men-of-war",
    "maid of honor": "maids of honor",
    "attorney general": "attorneys general",
    "court martial": "courts martial",
}

_MAN_EXCEPTIONS = {
    "human", "shaman", "talisman", "ottoman", "caiman", "german", "roman",
    "norman", "brahman", "mormon", "dolman",
}

_PERSON_PREFIXES_PEOPLE = {"sales", "spokes", "business", "camera"}

_IS_EXCEPTIONS = {"tennis", "chassis", "debris", "lis"}

# -ix/-ex words that take -ices (others simply take -es: annexes, prefixes).
# Words ending in -ex/-ix that are already in _EXACT are handled before this.

# Single-letter-doubled -z plurals.
_Z_DOUBLE = {"quiz", "whiz", "fez"}

# -ch words pronounced /k/ take -s.
_HARD_CH = {"stomach", "monarch", "epoch", "patriarch", "matriarch", "oligarch", "tech", "mech", "loch"}

# -o words that take -es (the rest take -s: photo, piano, kangaroo, ...).
_O_ES_SUFFIXES = (
    "hero", "potato", "tomato", "echo", "veto", "torpedo", "embargo", "volcano",
    "mosquito", "tornado", "buffalo", "domino", "mango", "cargo", "motto",
    "zero", "grotto", "halo", "dingo", "ghetto",
)

# -f/-fe stems whose plural is -ves (the rest take -s: roof, chief, cliff, safe).
_F_VES_STEMS = (
    "leaf", "loaf", "half", "calf", "self", "shelf", "wolf", "life", "wife",
    "knife", "elf", "thief", "sheaf", "scarf", "dwarf", "hoof", "wharf",
)


def _plural_simple(w):
    """Pluralize a single lower-case word (no spaces or hyphens)."""
    if not w:
        return w
    if w in _INVARIANT or w.endswith(_INVARIANT_SUFFIXES):
        return w
    if w in _EXACT:
        return _EXACT[w]

    # -man compounds (snowman, gentleman) but not human, German, ...
    if w.endswith("man") and w not in _MAN_EXCEPTIONS:
        return w[:-3] + "men"
    for suffix, plural_suffix in (
        ("child", "children"), ("tooth", "teeth"), ("foot", "feet"),
        ("goose", "geese"), ("mouse", "mice"), ("louse", "lice"),
    ):
        if w.endswith(suffix):
            return w[: -len(suffix)] + plural_suffix
    if w.endswith("person"):
        prefix = w[:-6]
        if prefix in _PERSON_PREFIXES_PEOPLE:
            return prefix + "people"
        return w + "s"

    # Latin-style endings not covered by the exact table
    if w.endswith("is"):
        return w if w in _IS_EXCEPTIONS else w[:-2] + "es"  # crisis -> crises
    if w.endswith("us"):
        return w + "es"  # bus -> buses, status -> statuses
    if w.endswith(("ix", "ex")):
        return w + "es"  # annex -> annexes, prefix -> prefixes

    # Regular spelling rules
    if w.endswith("o"):
        return w + ("es" if w.endswith(_O_ES_SUFFIXES) else "s")
    if w.endswith("fe"):
        if w.endswith(_F_VES_STEMS):
            return w[:-2] + "ves"
        return w + "s"
    if w.endswith("f"):
        if w.endswith(_F_VES_STEMS):
            return w[:-1] + "ves"
        return w + "s"
    if w.endswith("y") and len(w) > 1 and w[-2] not in "aeiou":
        return w[:-1] + "ies"  # city -> cities
    if w.endswith("z"):
        return w + ("zes" if w in _Z_DOUBLE else "es")
    if w.endswith(("s", "x", "sh")):
        return w + "es"
    if w.endswith("ch"):
        return w + ("s" if w in _HARD_CH else "es")
    return w + "s"


def _plural_compound(w):
    """Pluralize a hyphenated or space-separated compound."""
    if w in _COMPOUND:
        return _COMPOUND[w]
    tokens = re.split(r"([ -])", w)
    words = tokens[0::2]  # word positions are even; separators are odd
    if "law" in words:
        head = 0  # mother-in-law -> mothers-in-law
    elif "of" in words[1:]:
        head = words.index("of", 1) - 1  # maid of honor -> maids of honor
    elif words[-1] in ("general", "martial"):
        head = 0  # attorney general -> attorneys general
    else:
        head = len(words) - 1  # ice cream -> ice creams, snowman handled below
    tokens[2 * head] = _plural_simple(words[head])
    return "".join(tokens)


def _plural_lower(w):
    if w in _INVARIANT:
        return w
    if " " in w or "-" in w:
        return _plural_compound(w)
    return _plural_simple(w)


def pluralize(word):
    """Return the plural of the English singular noun ``word``.

    Example: pluralize("city") -> "cities", pluralize("mother-in-law") ->
    "mothers-in-law", pluralize("criterion") -> "criteria".
    """
    if not isinstance(word, str):
        raise TypeError("word must be a str")
    stripped = word.strip()
    if not stripped:
        return stripped
    result = _plural_lower(stripped.lower())
    if stripped.isupper() and len(stripped) > 1:
        return result.upper()
    if stripped[0].isupper():
        return result[0].upper() + result[1:]
    return result
