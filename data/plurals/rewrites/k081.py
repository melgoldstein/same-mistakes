"""Return the plural of an English noun given in the singular.

Only the Python standard library is used. The main entry point is
pluralize(word). The approach is layered:

1. Words that do not change (sheep, fish, news, physics, ...).
2. Explicit irregular and classical (Latin/Greek) plurals (man -> men,
   criterion -> criteria, cactus -> cacti, ...).
3. Compounds: the head noun is pluralized (mother-in-law -> mothers-in-law,
   passer-by -> passers-by, editor in chief -> editors in chief).
4. Suffix rules for regular spelling (-s/-x/-z/-ch/-sh -> -es, consonant+y ->
   -ies, -f/-fe -> -ves for a closed list, -o -> -oes for a closed list, ...).
5. Default: add -s.
"""

import re

# Nouns whose plural is the same as the singular.
_INVARIANT = {
    "sheep", "deer", "fish", "moose", "bison", "salmon", "trout", "swine",
    "cod", "grouse", "shrimp", "series", "species", "aircraft", "hovercraft",
    "spacecraft", "watercraft", "offspring", "corps", "chassis", "tennis",
    "barracks", "gallows", "headquarters", "means", "news", "information",
    "equipment", "furniture", "advice", "luggage", "baggage", "software",
    "hardware", "knowledge", "evidence", "feedback", "weather", "homework",
    "music", "traffic", "research", "cattle", "clothing", "rice", "money",
    "police", "scissors", "jeans", "pants", "trousers", "shorts", "data",
    "physics", "mathematics", "economics", "politics", "statistics",
    "athletics", "linguistics", "gymnastics", "mumps", "measles", "wildlife",
    "vermin", "poultry", "livestock", "sand", "rain", "snow", "hair",
}

# Words that end in a fish/sheep/deer-type unit and never change.
_INVARIANT_SUFFIXES = ("fish", "sheep", "deer", "craft")

# Words whose plural is a fixed, irregular form.
_IRREGULAR = {
    # Native English irregulars
    "man": "men", "woman": "women", "child": "children", "person": "people",
    "ox": "oxen", "foot": "feet", "tooth": "teeth", "goose": "geese",
    "mouse": "mice", "louse": "lice", "die": "dice", "brother": "brothers",
    "quiz": "quizzes", "cow": "cows",
    # Latin -us
    "cactus": "cacti", "fungus": "fungi", "radius": "radii",
    "stimulus": "stimuli", "syllabus": "syllabi", "nucleus": "nuclei",
    "alumnus": "alumni", "focus": "foci", "locus": "loci",
    "bacillus": "bacilli", "terminus": "termini", "genus": "genera",
    "corpus": "corpora", "opus": "opera", "thesaurus": "thesauri",
    "octopus": "octopuses", "hippopotamus": "hippopotamuses",
    # Latin -um
    "datum": "data", "medium": "media", "bacterium": "bacteria",
    "curriculum": "curricula", "memorandum": "memoranda",
    "millennium": "millennia", "ovum": "ova", "erratum": "errata",
    "addendum": "addenda", "referendum": "referenda", "spectrum": "spectra",
    "stratum": "strata", "quantum": "quanta", "maximum": "maxima",
    "minimum": "minima", "consortium": "consortia",
    # Greek -on
    "criterion": "criteria", "phenomenon": "phenomena",
    "automaton": "automata", "ganglion": "ganglia",
    # Latin/Greek -a
    "alumna": "alumnae", "larva": "larvae", "vertebra": "vertebrae",
    "nebula": "nebulae", "lacuna": "lacunae", "alga": "algae",
    "hypha": "hyphae", "amoeba": "amoebae", "antenna": "antennae",
    "vita": "vitae", "persona": "personae", "stigma": "stigmata",
    "schema": "schemata",
    # Latin -ix / -ex
    "matrix": "matrices", "vertex": "vertices", "appendix": "appendices",
    "apex": "apices", "helix": "helices", "cortex": "cortices",
    "codex": "codices", "vortex": "vortices", "simplex": "simplices",
    "index": "indexes",
    # Other
    "axis": "axes", "iris": "irises", "bureau": "bureaux",
    "chateau": "chateaux", "plateau": "plateaux", "tableau": "tableaux",
    "beau": "beaux", "adieu": "adieus", "yes": "yeses", "no": "noes",
}

# Words ending in -f or -fe whose plural is -ves. Matched as suffixes.
_VES_STEMS = (
    "leaf", "loaf", "thief", "sheaf", "shelf", "calf", "half", "self",
    "wolf", "elf", "life", "knife", "wife", "wharf", "scarf", "hoof",
    "dwarf",
)

# Words ending in -f or -fe that take a plain -s.
_F_PLAIN = (
    "roof", "proof", "belief", "chief", "cliff", "reef", "safe", "gulf",
    "chef", "brief", "staff", "stiff", "cuff", "sniff", "giraffe", "spoof",
    "handkerchief", "kerchief", "motif", "serif", "turf", "surf", "grief",
    "beef", "oaf",
)

# Words ending in -o that take -oes.
_O_ES = {
    "hero", "potato", "tomato", "echo", "veto", "tornado", "torpedo",
    "volcano", "mosquito", "buffalo", "cargo", "embargo", "domino", "mango",
    "flamingo", "dingo", "halo", "zero", "innuendo", "motto", "grotto",
    "ghetto",
}

# Words ending in "ch" with a hard k sound take -s, not -es.
_CH_K = (
    "stomach", "monarch", "epoch", "patriarch", "matriarch", "eunuch",
    "oligarch", "tech", "loch",
)

# Words ending in "man" that are not "man" plurals.
_MAN_EXCEPT = (
    "human", "shaman", "talisman", "caiman", "ottoman", "german", "roman",
    "norman", "dolman",
)

# Words that, in a compound, keep the first part as the head noun.
_PREPOSITIONS = {
    "in", "at", "by", "on", "of", "to", "up", "out", "off", "over", "under",
    "for", "with", "about",
}


def _match_case(original, result):
    """Give the result the same capitalisation pattern as the input."""
    if original.isupper() and len(original) > 1:
        return result.upper()
    if original[:1].isupper():
        return result[:1].upper() + result[1:]
    return result


def _pluralize_simple(w):
    """Pluralize one lower-case word that contains no spaces or hyphens."""
    if w in _INVARIANT or w.endswith(_INVARIANT_SUFFIXES):
        return w
    if w in _IRREGULAR:
        return _IRREGULAR[w]

    # Compounds whose last part is a classic irregular, such as
    # "snowman", "policewoman", "salesperson", "dormouse", "bigfoot".
    if w.endswith("woman"):
        return w[:-5] + "women"
    if w.endswith("man") and not w.endswith(_MAN_EXCEPT):
        return w[:-3] + "men"
    if w.endswith("child"):
        return w[:-5] + "children"
    if w.endswith("person"):
        return w[:-6] + "people"
    if w.endswith("mouse"):
        return w[:-5] + "mice"
    if w.endswith("tooth"):
        return w[:-5] + "teeth"
    if w.endswith("foot"):
        return w[:-4] + "feet"

    if w.endswith("eau"):
        return w + "x"

    # -f / -fe
    if w.endswith(_VES_STEMS):
        if w.endswith("fe"):
            return w[:-2] + "ves"
        return w[:-1] + "ves"
    if w.endswith("f") and not w.endswith(_F_PLAIN):
        return w[:-1] + "ves"
    if w.endswith("fe") and not w.endswith(_F_PLAIN):
        return w[:-2] + "ves"

    # -o
    if w.endswith("o") and len(w) > 1:
        if w in _O_ES:
            return w + "es"
        return w + "s"

    # Sibilants and -z take -es, except k-sound -ch which takes -s.
    if w.endswith("ch"):
        if w.endswith(_CH_K):
            return w + "s"
        return w + "es"
    if w.endswith(("s", "x", "z", "sh")):
        # Greek/Latin -is (crisis, analysis) becomes -es.
        if w.endswith("is"):
            return w[:-2] + "es"
        return w + "es"

    # Consonant + y -> -ies; vowel + y -> -ys.
    if w.endswith("y") and len(w) > 1:
        if w[-2] not in "aeiou":
            return w[:-1] + "ies"
        return w + "s"

    return w + "s"


def _pluralize_compound(w):
    """Pluralize a hyphenated or space-separated compound noun."""
    parts = re.split(r"(\s+|-)", w)
    words = parts[0::2]
    seps = parts[1::2]
    if len(words) < 2:
        return None

    # "mother-in-law", "passer-by", "editor in chief", "man of war":
    # the first part is the head noun.
    head_index = len(words) - 1
    for i, token in enumerate(words):
        if i > 0 and token in _PREPOSITIONS:
            head_index = 0
            break

    out = []
    for i, token in enumerate(words):
        if i == head_index and token:
            out.append(_pluralize_simple(token))
        else:
            out.append(token)
        if i < len(seps):
            out.append(seps[i])
    return "".join(out)


def pluralize(word):
    """Return the plural form of a singular English noun.

    The input is expected in lower case. The capitalisation of the input is
    kept in the output. Empty input is returned unchanged.
    """
    if not isinstance(word, str):
        raise TypeError("pluralize() expects a str")
    stripped = word.strip()
    if not stripped:
        return word

    lower = stripped.lower()
    if re.search(r"[\s-]", lower):
        compound = _pluralize_compound(lower)
        if compound is not None:
            return _match_case(stripped, compound)
    return _match_case(stripped, _pluralize_simple(lower))


if __name__ == "__main__":
    samples = [
        "cat", "city", "boy", "box", "church", "dish", "quiz", "bus",
        "hero", "photo", "knife", "leaf", "roof", "man", "human", "snowman",
        "sheep", "fish", "criterion", "cactus", "crisis", "mother-in-law",
        "passer-by", "stomach", "monarch", "tooth", "mouse", "dormouse",
    ]
    for s in samples:
        print(f"{s} -> {pluralize(s)}")
