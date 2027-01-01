"""Return the plural form of an English noun given in the singular, lower case.

Public API: pluralize(word) -> str

Resolution order for a single word:
  1. Explicit exceptions (irregular, Latin/Greek, and hyphen-specific forms).
  2. Invariant nouns (sheep, fish, news, ...), returned unchanged.
  3. Compounds ("mother-in-law", "attorney general"): only the head element
     is pluralized.
  4. Suffix rules, applied in order: -man/-person, -f/-fe, -s/-x/-z/-ch/-sh,
     consonant+y, -o, -ex/-ix, -is, -us, default -s.
"""

import re

__all__ = ["pluralize"]

_INVARIANT = frozenset("""
    aircraft behalf bison cattle deer equipment fish furniture information
    luggage moose offspring police salmon sheep species swine trout advice
    baggage evidence feedback knowledge research software hardware homework
    money traffic weather wildlife rice news physics economics mathematics
    politics series means tennis chassis
""".split())

_EXCEPTIONS = {
    # irregular plurals
    "ox": "oxen",
    "die": "dice",
    "mouse": "mice",
    "dormouse": "dormice",
    "louse": "lice",
    "tooth": "teeth",
    "goose": "geese",
    "foot": "feet",
    "child": "children",
    "person": "people",
    "man": "men",
    "woman": "women",
    "quiz": "quizzes",
    "passerby": "passersby",
    "passer-by": "passers-by",
    "hanger-on": "hangers-on",
    # -is -> -es (Greek)
    "axis": "axes",
    "crisis": "crises",
    "basis": "bases",
    "thesis": "theses",
    "antithesis": "antitheses",
    "hypothesis": "hypotheses",
    "analysis": "analyses",
    "paralysis": "paralyses",
    "diagnosis": "diagnoses",
    "prognosis": "prognoses",
    "synopsis": "synopses",
    "parenthesis": "parentheses",
    "emphasis": "emphases",
    "ellipsis": "ellipses",
    "oasis": "oases",
    "neurosis": "neuroses",
    "psychosis": "psychoses",
    "metamorphosis": "metamorphoses",
    "genesis": "geneses",
    "testis": "testes",
    # -ex / -ix -> -ices
    "index": "indexes",
    "appendix": "appendices",
    "matrix": "matrices",
    "vertex": "vertices",
    "vortex": "vortices",
    "apex": "apices",
    "codex": "codices",
    "helix": "helices",
    "cortex": "cortices",
    "simplex": "simplices",
    # Greek -on
    "criterion": "criteria",
    "phenomenon": "phenomena",
    "automaton": "automata",
    "polyhedron": "polyhedra",
    "ganglion": "ganglia",
    # Latin -um
    "datum": "data",
    "medium": "media",
    "bacterium": "bacteria",
    "curriculum": "curricula",
    "memorandum": "memoranda",
    "millennium": "millennia",
    "referendum": "referenda",
    "addendum": "addenda",
    "spectrum": "spectra",
    "symposium": "symposia",
    "consortium": "consortia",
    "stigma": "stigmata",
    # Latin -us
    "cactus": "cacti",
    "focus": "foci",
    "fungus": "fungi",
    "nucleus": "nuclei",
    "radius": "radii",
    "stimulus": "stimuli",
    "alumnus": "alumni",
    "syllabus": "syllabi",
    "locus": "loci",
    "terminus": "termini",
    "stylus": "styli",
    "hippopotamus": "hippopotami",
    "thesaurus": "thesauri",
    "abacus": "abaci",
    "uterus": "uteri",
    "bacillus": "bacilli",
    "nimbus": "nimbi",
    "genus": "genera",
    "corpus": "corpora",
    "opus": "opera",
    # Latin -a
    "alumna": "alumnae",
    "alga": "algae",
    "amoeba": "amoebae",
    "hypha": "hyphae",
    "lacuna": "lacunae",
    "larva": "larvae",
    "nebula": "nebulae",
    "vertebra": "vertebrae",
}

# Nouns ending in -f or -fe that take -ves.
_VES_ENDINGS = (
    "leaf", "loaf", "sheaf", "thief", "wolf", "calf", "half", "self", "shelf",
    "elf", "knife", "life", "wife", "wharf", "hoof", "dwarf", "scarf",
)

# Consonant+o nouns that take -es. Everything else takes -s (photo, piano...).
_OES = frozenset("""
    hero potato tomato echo veto torpedo embargo cargo domino mosquito
    volcano tornado buffalo mango motto grotto halo zero dingo flamingo
    innuendo mulatto
""".split())

# Words ending in -ch pronounced /k/ take only -s.
_CH_AS_K = frozenset("""
    stomach monarch epoch eunuch patriarch matriarch oligarch anarch loch
""".split())

# Words ending in -man that are not "man" compounds.
_MAN_NOT_MEN = frozenset("""
    human shaman talisman caiman german roman norman ottoman dolman
""".split())

_CONNECTORS = frozenset("""
    in of at by to on for from with under over about after within without
    into upon
""".split())

# Two-word compounds whose head is the first word ("attorney general").
_HEAD_FIRST_TAILS = frozenset({"general", "martial", "public", "elect"})

_VOWELS = "aeiou"


def _inflect(word):
    """Pluralize one lower-case element (no spaces or hyphens)."""
    if not word:
        return word
    if word in _EXCEPTIONS:
        return _EXCEPTIONS[word]
    if word in _INVARIANT:
        return word
    if word.endswith("man") and word not in _MAN_NOT_MEN:
        return word[:-3] + "men"
    if word.endswith("person"):
        return word[:-6] + "people"
    if word.endswith(_VES_ENDINGS):
        if word.endswith("fe"):
            return word[:-2] + "ves"
        return word[:-1] + "ves"
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"
    if word.endswith("ch"):
        return word + ("s" if word in _CH_AS_K else "es")
    if word.endswith("y") and len(word) > 1 and word[-2] not in _VOWELS:
        return word[:-1] + "ies"
    if word.endswith("o"):
        return word + ("es" if word in _OES else "s")
    if word.endswith(("ex", "ix", "is")):
        return word + "es"
    if word.endswith("us"):
        return word + "es"
    return word + "s"


def _head_index(words):
    """Index of the element that carries the plural in a compound."""
    n = len(words)
    # "mother-in-law", "man-of-war": head is the word before the connector,
    # provided the connector is not the last element ("sit-in" -> "sit-ins").
    for i in range(1, n - 1):
        if words[i] in _CONNECTORS:
            return i - 1
    if n > 1 and words[-1] in _HEAD_FIRST_TAILS:
        return 0
    return n - 1


def pluralize(word):
    """Return the plural of the singular English noun ``word``."""
    if not isinstance(word, str):
        raise TypeError("pluralize() expects a str")
    w = word.strip().lower().strip(" -")
    if not w:
        return w
    if w in _EXCEPTIONS:
        return _EXCEPTIONS[w]
    if w in _INVARIANT:
        return w

    # Split into words and their separators, keeping the separators.
    parts = re.split(r"([\s-]+)", w)
    words = parts[0::2]
    seps = parts[1::2]
    if len(words) == 1:
        return _inflect(w)

    head = _head_index(words)
    words[head] = _inflect(words[head])
    out = []
    for i, token in enumerate(words):
        out.append(token)
        if i < len(seps):
            out.append(seps[i])
    return "".join(out)
