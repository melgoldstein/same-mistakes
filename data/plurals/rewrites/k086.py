"""English noun pluralizer (standard library only).

pluralize(word) takes an English noun in the singular, lower case, and
returns its plural. Irregular, Latin/Greek, invariant and uncountable nouns
are handled from tables; everything else follows suffix rules. Compounds
("mother-in-law", "bus stop", "attorney general") pluralize the right part.
"""

import re

# Nouns whose plural is the same as the singular.
_INVARIANT = {
    "sheep", "deer", "fish", "moose", "bison", "salmon", "trout", "swine",
    "aircraft", "spacecraft", "hovercraft", "series", "species", "offspring",
    "corps", "news", "means", "headquarters", "police", "cattle", "gallows",
    "tennis", "chassis", "barracks", "mathematics", "physics", "economics",
    # uncountable / mass nouns
    "information", "advice", "furniture", "equipment", "luggage", "baggage",
    "software", "hardware", "evidence", "research", "knowledge", "feedback",
    "homework", "traffic", "weather", "water", "music", "dust", "rice",
    "money", "sand", "butter", "milk", "bread", "happiness", "beauty",
}

# Irregular and foreign (Latin/Greek) plurals, matched on the whole word.
_IRREGULAR = {
    "man": "men", "woman": "women", "child": "children", "person": "people",
    "tooth": "teeth", "foot": "feet", "goose": "geese", "mouse": "mice",
    "louse": "lice", "ox": "oxen", "die": "dice", "cherub": "cherubim",
    "seraph": "seraphim", "quiz": "quizzes", "fez": "fezzes",
    "sphinx": "sphinxes", "mongoose": "mongooses",
    # -um / -on / -a Greek and Latin
    "criterion": "criteria", "phenomenon": "phenomena",
    "automaton": "automata", "polyhedron": "polyhedra",
    "ganglion": "ganglia", "datum": "data", "medium": "media",
    "bacterium": "bacteria", "curriculum": "curricula",
    "memorandum": "memoranda", "millennium": "millennia",
    "symposium": "symposia", "spectrum": "spectra", "stratum": "strata",
    "ovum": "ova", "larva": "larvae", "vertebra": "vertebrae",
    "nebula": "nebulae", "alga": "algae", "alumna": "alumnae",
    "formula": "formulae", "antenna": "antennae", "graffito": "graffiti",
    "virtuoso": "virtuosi", "libretto": "libretti",
    # -is -> -es
    "analysis": "analyses", "basis": "bases", "crisis": "crises",
    "thesis": "theses", "hypothesis": "hypotheses",
    "diagnosis": "diagnoses", "prognosis": "prognoses",
    "oasis": "oases", "parenthesis": "parentheses",
    "synopsis": "synopses", "neurosis": "neuroses",
    "emphasis": "emphases", "ellipsis": "ellipses", "axis": "axes",
    # -us -> -i or other
    "nucleus": "nuclei", "radius": "radii", "stimulus": "stimuli",
    "fungus": "fungi", "cactus": "cacti", "focus": "foci",
    "syllabus": "syllabi", "alumnus": "alumni", "locus": "loci",
    "terminus": "termini", "thesaurus": "thesauri", "uterus": "uteri",
    "hippopotamus": "hippopotami", "genus": "genera", "corpus": "corpora",
    "opus": "opera", "stylus": "styli",
    # -matrix / -ex / -ix
    "matrix": "matrices", "vertex": "vertices", "apex": "apices",
    "index": "indices", "appendix": "appendices", "helix": "helices",
    "vortex": "vortices", "cortex": "cortices", "codex": "codices",
    # French loanwords
    "plateau": "plateaus", "chateau": "chateaux", "beau": "beaux",
    "tableau": "tableaux", "gateau": "gateaux", "bureau": "bureaux",
}

# Words ending in -man that are regular (not "-men").
_MAN_EXCEPTIONS = {
    "human", "german", "roman", "muslim", "norman", "shaman", "talisman",
    "ottoman", "caiman", "brahman", "amman",
}

# -ch words pronounced with a hard "k" take only -s.
_CH_HARD_K = ("stomach", "monarch", "epoch", "patriarch", "matriarch",
              "oligarch", "eunuch", "anarch", "tech", "gastric")

# -f / -fe words that change to -ves. Everything else takes -s.
_VES = {
    "wolf", "leaf", "loaf", "calf", "elf", "half", "self", "shelf", "thief",
    "sheaf", "scarf", "wharf", "hoof", "dwarf", "life", "knife", "wife",
    "midwife",
}

# -o words that take -es. Other -o words (radio, photo, piano) take -s.
_O_ES = ("hero", "potato", "tomato", "veto", "echo", "embargo", "torpedo",
         "volcano", "mosquito", "tornado", "buffalo", "domino", "dingo",
         "mango", "motto", "grotto", "ghetto", "zero")

# Words that join a compound and mark the head noun as the first word.
_CONNECTORS = {"in", "of", "by", "on", "at", "to"}

# Compounds whose head noun is the first word (attorney general, court martial).
_HEAD_FIRST = {"general", "martial", "public", "major"}


def _plural_word(w):
    """Pluralize a single word (no spaces or hyphens)."""
    if not w:
        return w
    if w in _INVARIANT:
        return w
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w.endswith("person"):
        return w[:-6] + "people"
    if w.endswith("man") and w not in _MAN_EXCEPTIONS:
        return w[:-3] + "men"
    if w.endswith("ch"):
        return w + ("s" if w.endswith(_CH_HARD_K) else "es")
    if w.endswith(("s", "x", "z", "sh")):
        return w + "es"
    if w.endswith("y"):
        if len(w) > 1 and w[-2] not in "aeiou":
            return w[:-1] + "ies"
        return w + "s"
    if w.endswith("fe"):
        return (w[:-2] + "ves") if w in _VES else w + "s"
    if w.endswith("f"):
        return (w[:-1] + "ves") if w in _VES else w + "s"
    if w.endswith("o"):
        return w + ("es" if w.endswith(_O_ES) else "s")
    return w + "s"


def pluralize(word):
    """Return the plural of an English singular noun.

    Handles compounds: the noun part is pluralized, e.g.
    "mother-in-law" -> "mothers-in-law", "bus stop" -> "bus stops",
    "attorney general" -> "attorneys general".
    """
    text = word.strip()
    if not text:
        return text

    # Split into words and the separators between them, keeping separators.
    parts = re.split(r"([ \-])", text)
    words = parts[0::2]
    seps = parts[1::2]
    if len(words) == 1:
        return _plural_word(text)

    lowered = [w.lower() for w in words]
    head = len(words) - 1
    connector_positions = [i for i, w in enumerate(lowered)
                           if i > 0 and w in _CONNECTORS]
    if connector_positions:
        head = connector_positions[0] - 1
    elif lowered[-1] in _HEAD_FIRST:
        head = 0

    out = []
    for i, w in enumerate(words):
        out.append(_plural_word(w) if i == head else w)
        if i < len(seps):
            out.append(seps[i])
    return "".join(out)


if __name__ == "__main__":
    import sys
    for arg in sys.argv[1:]:
        print(pluralize(arg))
