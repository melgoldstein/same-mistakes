"""Return the plural form of an English noun given in the singular.

Public API: pluralize(word) -> str

Lookup order for a single word:
  1. Invariant nouns (sheep, series, information, ...) and plural-only nouns
     (scissors, pants, ...) are returned unchanged.
  2. An explicit table of irregular and Latin/Greek plurals (man -> men,
     crisis -> crises, medium -> media, ...).
  3. Compounds ending in a noun with an irregular plural (snowman -> snowmen,
     bookshelf -> bookshelves, step-child -> step-children).
  4. Spelling rules by final letters: -f/-fe, -y, -o, -z, -ch, -sh, -s, -x,
     -is, -us, -a, -um, ...
  5. Default: add "s".

Compound words (spaces or hyphens) inflect one element: the head before
"in/of/by/at" (mothers-in-law, men-of-war, passers-by), the head before a
trailing "general/martial/elect" (attorneys general), otherwise the last part.
"""

import re

__all__ = ["pluralize"]

VOWELS = frozenset("aeiou")

# Nouns whose plural is identical to the singular.
INVARIANT = frozenset("""
    aircraft bison cod craft deer fish moose offspring salmon series shrimp
    sheep species spacecraft swine trout cattle police
    advice baggage equipment evidence feedback firmware furniture hardware
    homework information knowledge luggage money news progress rice research
    software traffic weather means
    athletics aerobics economics electronics ethics genetics gymnastics
    linguistics logistics mathematics mechanics measles mumps optics physics
    politics rickets semantics statistics tactics tennis chess dynamics graphics
    phonetics thermodynamics
""".split())

# Words that exist only in plural form; returned unchanged.
PLURAL_ONLY = frozenset("""
    scissors pants trousers jeans shorts glasses binoculars pliers tongs
    clothes thanks riches goods outskirts odds premises savings belongings
    earnings contents surroundings
""".split())

# Explicit singular -> plural pairs (irregular, Latin and Greek loans).
IRREGULAR = {
    "person": "people", "die": "dice", "ox": "oxen", "iris": "irises",
    "penis": "penises", "genus": "genera", "corpus": "corpora", "opus": "opera",
    "datum": "data", "medium": "media", "bacterium": "bacteria",
    "curriculum": "curricula", "memorandum": "memoranda", "stratum": "strata",
    "millennium": "millennia", "symposium": "symposia", "spectrum": "spectra",
    "ultimatum": "ultimata", "maximum": "maxima", "minimum": "minima",
    "momentum": "momenta", "quantum": "quanta", "erratum": "errata",
    "addendum": "addenda", "serum": "sera", "compendium": "compendia",
    "consortium": "consortia", "crematorium": "crematoria",
    "emporium": "emporia", "planetarium": "planetaria",
    "sanatorium": "sanatoria", "auditorium": "auditoria",
    "aquarium": "aquaria", "stadium": "stadia", "gymnasium": "gymnasia",
    "alumnus": "alumni", "cactus": "cacti", "focus": "foci", "fungus": "fungi",
    "nucleus": "nuclei", "radius": "radii", "stimulus": "stimuli",
    "terminus": "termini", "locus": "loci", "syllabus": "syllabi",
    "thesaurus": "thesauri", "stylus": "styli", "bacillus": "bacilli",
    "hippopotamus": "hippopotami", "incubus": "incubi", "succubus": "succubi",
    "cumulus": "cumuli", "nimbus": "nimbi", "thrombus": "thrombi",
    "phenomenon": "phenomena", "criterion": "criteria",
    "automaton": "automata", "polyhedron": "polyhedra", "ganglion": "ganglia",
    "aphelion": "aphelia", "perihelion": "perihelia",
    "alumna": "alumnae", "alga": "algae", "amoeba": "amoebae",
    "antenna": "antennae", "vertebra": "vertebrae", "larva": "larvae",
    "nebula": "nebulae", "formula": "formulae", "lacuna": "lacunae",
    "trachea": "tracheae", "minutia": "minutiae", "pupa": "pupae",
    "stigma": "stigmata", "schema": "schemata", "lemma": "lemmata",
    "stoma": "stomata", "carcinoma": "carcinomata", "dogma": "dogmata",
    "apex": "apices", "codex": "codices", "cortex": "cortices",
    "vertex": "vertices", "vortex": "vortices", "matrix": "matrices",
    "appendix": "appendices", "helix": "helices", "radix": "radices",
    "bureau": "bureaux", "plateau": "plateaux", "tableau": "tableaux",
    "chateau": "chateaux", "gateau": "gateaux", "beau": "beaux",
    "lieu": "lieux", "milieu": "milieux",
    "analysis": "analyses", "axis": "axes", "basis": "bases",
    "crisis": "crises", "thesis": "theses", "hypothesis": "hypotheses",
    "diagnosis": "diagnoses", "synopsis": "synopses", "oasis": "oases",
    "emphasis": "emphases", "ellipsis": "ellipses", "parenthesis": "parentheses",
    "prognosis": "prognoses", "paralysis": "paralyses", "nemesis": "nemeses",
    "metamorphosis": "metamorphoses", "neurosis": "neuroses",
    "catharsis": "catharses",
    "mongoose": "mongooses", "kangaroo": "kangaroos",
    "cherub": "cherubim", "seraph": "seraphim", "leaf": "leaves",
    "half": "halves", "self": "selves", "dwarf": "dwarves", "wharf": "wharves",
    "hoof": "hooves", "scarf": "scarves", "beef": "beefs", "staff": "staffs",
    "roof": "roofs",
    "quiz": "quizzes", "fez": "fezzes", "whiz": "whizzes",
    "topaz": "topazes", "waltz": "waltzes",
}

# Words ending in a sound that take "-ves" (replacing f or fe).
F_TO_VES_SUFFIXES = (
    "shelf", "wolf", "loaf", "thief", "calf", "elf", "sheaf", "wife",
    "life", "knife", "leaf",
)

# Nouns ending in consonant + "o" that take "-es"; other "-o" words take "-s".
O_TO_ES = frozenset("""
    hero potato tomato echo veto torpedo embargo volcano mosquito buffalo
    domino cargo dingo ghetto grotto motto tornado innuendo
    mango desperado stiletto mulatto commando banjo
""".split())

# "-ch" words pronounced with a hard k sound take "-s".
HARD_CH = frozenset("""
    stomach monarch patriarch matriarch oligarch epoch eunuch loch tech
""".split())

# Compound suffixes whose plural is irregular ("snowman" -> "snowmen").
COMPOUND_IRREGULAR = (
    ("woman", "women"), ("man", "men"), ("child", "children"),
    ("tooth", "teeth"), ("foot", "feet"), ("goose", "geese"),
    ("mouse", "mice"), ("louse", "lice"), ("person", "persons"),
)

# Words ending in "-man" that take a regular "-s".
MAN_REGULAR = frozenset("""
    human shaman talisman caiman german roman norman ottoman brahman
    ataman dolman
""".split())

# Particles that make the head element (the word before them) the inflected one.
HEAD_PARTICLES = frozenset(["in", "of", "by", "at"])
# Trailing words that make the head element the inflected one (attorneys general).
HEAD_TRAILERS = frozenset(["general", "martial", "elect"])

_SPLIT = re.compile(r"([\s\-]+)")


def _pluralize_single(word):
    """Pluralize one lower-case element with no spaces or hyphens."""
    if not word:
        return word
    if word in INVARIANT or word in PLURAL_ONLY:
        return word
    if word in IRREGULAR:
        return IRREGULAR[word]
    if word in MAN_REGULAR:
        return word + "s"

    for suffix, replacement in COMPOUND_IRREGULAR:
        if suffix == "man" and word.endswith(tuple(MAN_REGULAR)):
            continue
        if word.endswith(suffix):
            return word[: -len(suffix)] + replacement

    for suffix in F_TO_VES_SUFFIXES:
        if word.endswith(suffix):
            stem = word[:-2] if suffix.endswith("fe") else word[:-1]
            return stem + "ves"

    last = word[-1]
    before = word[-2] if len(word) > 1 else ""

    if last == "y" and before and before not in VOWELS:
        return word[:-1] + "ies"
    if last == "f":
        return word + "s"
    if last == "o":
        return word + ("es" if word in O_TO_ES else "s")
    if last == "z":
        return word + ("zes" if word.endswith(("quiz", "fez", "whiz")) else "es")
    if last in "sx":
        return word + "es"
    if word.endswith("ch"):
        return word + ("s" if word in HARD_CH else "es")
    if word.endswith("sh"):
        return word + "es"
    if word.endswith("is"):
        return word[:-2] + "es"
    if word.endswith("us"):
        return word[:-2] + "uses"
    if word.endswith("ex") or word.endswith("ix"):
        return word + "es"
    return word + "s"


def _pluralize_compound(word):
    """Pluralize a word that may contain spaces or hyphens."""
    parts = _SPLIT.split(word)
    elements = parts[0::2]
    seps = parts[1::2]
    if len(elements) == 1:
        return _pluralize_single(word)

    for i in range(1, len(elements)):
        if elements[i] in HEAD_PARTICLES:
            elements[i - 1] = _pluralize_single(elements[i - 1])
            return _join(elements, seps)

    if elements[-1] in HEAD_TRAILERS and len(elements) >= 2:
        elements[-2] = _pluralize_single(elements[-2])
        return _join(elements, seps)

    elements[-1] = _pluralize_single(elements[-1])
    return _join(elements, seps)


def _join(elements, seps):
    out = [elements[0]]
    for sep, element in zip(seps, elements[1:]):
        out.append(sep)
        out.append(element)
    return "".join(out)


def pluralize(word):
    """Return the plural of a lower-case English singular noun.

    Surrounding whitespace is ignored. A leading capital is kept.
    """
    if not isinstance(word, str):
        raise TypeError("pluralize() expects a str")
    stripped = word.strip()
    if not stripped:
        return stripped

    lowered = stripped.lower()
    result = _pluralize_compound(lowered)
    if stripped[0].isupper():
        result = result[0].upper() + result[1:]
    return result
