"""Return the plural form of an English noun given in the singular.

Standard library only. pluralize(word) uses, in order:
  1. invariant nouns (sheep, fish, species, news, ...)
  2. explicit irregular and Latin/Greek plurals (child -> children, datum -> data, ...)
  3. compound handling (mother-in-law -> mothers-in-law, snowman -> snowmen)
  4. spelling rules (-s/-x/-z/-ch/-sh -> -es, consonant+y -> -ies, -f/-fe -> -ves, ...)
"""

import re

_VOWELS = "aeiou"

# Nouns with no distinct plural form.
_INVARIANT = {
    "sheep", "deer", "fish", "moose", "bison", "salmon", "trout", "swine", "cod",
    "carp", "hake", "bream", "plaice", "turbot", "shrimp", "squid", "plankton",
    "aircraft", "spacecraft", "watercraft", "hovercraft", "offspring", "species",
    "series", "means", "news", "physics", "mathematics", "maths", "economics",
    "politics", "athletics", "ethics", "genetics", "linguistics", "acoustics",
    "electronics", "robotics", "statistics", "dynamics", "headquarters",
    "barracks", "gallows", "corps", "chassis", "tennis", "rice", "information",
    "equipment", "furniture", "advice", "evidence", "knowledge", "luggage",
    "baggage", "research", "software", "hardware", "feedback", "homework",
    "money", "cattle", "police", "clergy", "staff", "sand", "chinese",
    "japanese", "portuguese", "vietnamese", "maltese", "lebanese", "sudanese",
    "burmese", "siamese", "congolese", "taiwanese", "senegalese",
}

# Whole-word irregular plurals.
_IRREGULAR = {
    "man": "men", "woman": "women", "child": "children", "person": "people",
    "tooth": "teeth", "foot": "feet", "goose": "geese", "mouse": "mice",
    "louse": "lice", "ox": "oxen", "die": "dice", "penis": "penises",
    "brother": "brothers", "cow": "cows", "pea": "peas",
}

# Compound endings that take an irregular plural (snowman -> snowmen).
_SUFFIX_IRREGULAR = [
    ("woman", "women"), ("man", "men"), ("child", "children"),
    ("foot", "feet"), ("tooth", "teeth"), ("goose", "geese"), ("mouse", "mice"),
    ("louse", "lice"),
]
# Words ending in "man" that are regular.
_MAN_EXCEPTIONS = ("human", "german", "roman", "norman", "shaman", "talisman",
                   "ottoman", "caiman", "cayman", "dolman")

# Latin / Greek and other whole-word plurals.
_LATIN = {
    # -us
    "alumnus": "alumni", "fungus": "fungi", "radius": "radii",
    "stimulus": "stimuli", "nucleus": "nuclei", "cactus": "cacti",
    "focus": "foci", "syllabus": "syllabi", "locus": "loci",
    "terminus": "termini", "genius": "geniuses", "cumulus": "cumuli",
    "virus": "viruses", "status": "statuses", "census": "censuses",
    "bonus": "bonuses", "campus": "campuses", "chorus": "choruses",
    "octopus": "octopuses", "hippopotamus": "hippopotamuses",
    "apparatus": "apparatuses", "prospectus": "prospectuses",
    "bus": "buses", "plus": "pluses", "minus": "minuses", "abacus": "abacuses",
    "circus": "circuses", "hiatus": "hiatuses", "nexus": "nexuses",
    "sinus": "sinuses", "thesaurus": "thesauruses", "lotus": "lotuses",
    "genus": "genera", "corpus": "corpora", "opus": "opera",
    # -um
    "datum": "data", "medium": "media", "bacterium": "bacteria",
    "curriculum": "curricula", "millennium": "millennia",
    "memorandum": "memoranda", "symposium": "symposia", "stratum": "strata",
    "ovum": "ova", "quantum": "quanta", "spectrum": "spectra",
    "continuum": "continua", "crematorium": "crematoria",
    "emporium": "emporia", "referendum": "referenda", "addendum": "addenda",
    "erratum": "errata", "maximum": "maxima", "minimum": "minima",
    "sanatorium": "sanatoria", "consortium": "consortia",
    "mausoleum": "mausolea", "gymnasium": "gymnasiums",
    "stadium": "stadiums", "podium": "podiums", "museum": "museums",
    "aquarium": "aquariums", "forum": "forums", "album": "albums",
    "plasmodium": "plasmodia",
    # -on
    "criterion": "criteria", "phenomenon": "phenomena",
    "automaton": "automata", "ganglion": "ganglia",
    "polyhedron": "polyhedra", "aphelion": "aphelia", "perihelion": "perihelia",
    # -is
    "analysis": "analyses", "axis": "axes", "basis": "bases",
    "crisis": "crises", "thesis": "theses", "hypothesis": "hypotheses",
    "diagnosis": "diagnoses", "oasis": "oases", "synopsis": "synopses",
    "parenthesis": "parentheses", "emphasis": "emphases",
    "ellipsis": "ellipses", "neurosis": "neuroses", "prognosis": "prognoses",
    "metamorphosis": "metamorphoses", "psychosis": "psychoses",
    "nemesis": "nemeses", "testis": "testes", "pelvis": "pelves",
    "iris": "irises", "ibis": "ibises",
    # -ix / -ex
    "index": "indexes", "matrix": "matrices", "vertex": "vertices",
    "appendix": "appendices", "codex": "codices", "helix": "helices",
    "vortex": "vortices", "cortex": "cortices", "apex": "apexes",
    "annex": "annexes", "complex": "complexes", "simplex": "simplexes",
    # -a
    "larva": "larvae", "vertebra": "vertebrae", "nebula": "nebulae",
    "alga": "algae", "alumna": "alumnae", "formula": "formulas",
    "antenna": "antennas", "amoeba": "amoebas", "stigma": "stigmata",
    "schema": "schemata", "lemma": "lemmata", "dogma": "dogmas",
    "dilemma": "dilemmas", "trauma": "traumas", "drama": "dramas",
    "anathema": "anathemas", "miasma": "miasmas", "enigma": "enigmas",
    # doubled z
    "quiz": "quizzes", "fez": "fezzes", "whiz": "whizzes",
}

# -o words that take -oes.
_O_ES = {
    "hero", "potato", "tomato", "echo", "veto", "torpedo", "embargo",
    "tornado", "volcano", "mosquito", "buffalo", "domino", "cargo", "mango",
    "motto", "grotto", "ghetto", "zero", "no", "tuxedo", "dingo", "lasso",
}

# -f / -fe words that take -ves.
_F_VES = {
    "leaf", "loaf", "thief", "sheaf", "wolf", "shelf", "calf", "elf", "half",
    "self", "knife", "life", "wife", "midwife", "scarf", "wharf", "hoof",
}
# Compound endings that take -ves (bookshelf -> bookshelves).
_F_VES_SUFFIX = ("shelf", "wolf", "leaf", "loaf", "calf", "thief", "knife",
                 "life", "wife", "sheaf")
# -f words that just add -s (plus the -ves words above, which are checked first).
_F_S = {
    "roof", "chief", "belief", "proof", "cliff", "cuff", "giraffe",
    "handkerchief", "kerchief", "safe", "reef", "gulf", "beef", "chef",
    "brief", "motif", "serif", "sheriff", "spoof", "puff", "bluff", "muff",
    "ruff", "skiff", "tariff", "grief", "staff", "gaff", "fife", "plaintiff",
    "dwarf",
}

# -ch words pronounced /k/ take -s not -es.
_CH_K = {"stomach", "monarch", "epoch", "patriarch", "matriarch", "oligarch",
         "loch", "tech", "eunuch"}

# Words that mark the head noun of a compound such as mother-in-law.
_PREPOSITIONS = {"in", "at", "by", "on", "of", "up", "over", "out", "off"}


def _pluralize_single(w):
    """Pluralize one lowercase word with no separators."""
    if not w:
        return w
    if w in _INVARIANT:
        return w
    if w.endswith("fish") or w.endswith("sheep") or w.endswith("deer"):
        return w
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w == "person":
        return "people"
    if w.endswith("person"):
        return w + "s"
    if w in _LATIN:
        return _LATIN[w]

    # Compound endings with irregular plurals.
    for suffix, repl in _SUFFIX_IRREGULAR:
        if suffix == "man" and w.endswith(_MAN_EXCEPTIONS):
            continue
        if w.endswith(suffix):
            return w[: -len(suffix)] + repl

    # Spelling rules.
    if w.endswith("ch"):
        return w + "s" if w in _CH_K else w + "es"
    if w.endswith(("s", "x", "z", "sh")):
        return w + "es"
    if w.endswith("y"):
        if len(w) > 1 and w[-2] not in _VOWELS:
            return w[:-1] + "ies"
        return w + "s"
    if w.endswith("o"):
        return w + ("es" if w in _O_ES else "s")
    if w.endswith(_F_VES_SUFFIX) and w not in _F_S:
        if w.endswith("fe"):
            return w[:-2] + "ves"
        return w[:-1] + "ves"
    if w.endswith("fe"):
        return w + "s"
    if w.endswith("f"):
        if w in _F_VES:
            return w[:-1] + "ves"
        return w + "s"
    return w + "s"


def _pluralize_word(word):
    """Pluralize a word that may contain hyphens or spaces."""
    tokens = re.split(r"([\s\-]+)", word)
    parts = tokens[0::2]
    seps = tokens[1::2]
    if len(parts) == 1:
        return _pluralize_single(word)
    # mother-in-law, passer-by, hanger-on: pluralize the word before the preposition.
    head = None
    for i in range(1, len(parts)):
        if parts[i] in _PREPOSITIONS:
            head = i - 1
            break
    if head is None:
        head = len(parts) - 1
    parts[head] = _pluralize_single(parts[head])
    out = parts[0]
    for sep, part in zip(seps, parts[1:]):
        out += sep + part
    return out


def pluralize(word):
    """Return the plural of an English singular noun.

    The input is expected in lower case; a capitalised or all-caps input keeps
    its capitalisation pattern.
    """
    if not isinstance(word, str):
        raise TypeError("pluralize expects a str")
    stripped = word.strip()
    if not stripped:
        return stripped
    result = _pluralize_word(stripped.lower())
    if stripped.isupper() and len(stripped) > 1:
        return result.upper()
    if stripped[0].isupper():
        return result[0].upper() + result[1:]
    return result


if __name__ == "__main__":
    import sys

    for arg in sys.argv[1:]:
        print(pluralize(arg))
