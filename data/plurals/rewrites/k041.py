"""Rule-based English noun pluralizer using only the standard library.

Public API:
    pluralize(word) -> str

The input is expected to be an English noun in the singular, in lower case.
The function lower-cases and strips its input, then applies, in order:

1. Uncountable and invariant nouns (sheep, fish, information, ...) stay as they are.
2. Explicit irregular forms (man -> men, child -> children, ...).
3. Compounds: separated by a space or hyphen. The noun that takes the plural
   is the head (mother-in-law -> mothers-in-law, passer-by -> passers-by,
   attorney general -> attorneys general, editor in chief -> editors in chief).
   Otherwise the last element is pluralized (fire engine -> fire engines).
4. Known Latin and Greek plurals (datum -> data, cactus -> cacti, ...).
5. Ending-based spelling rules (-s/-x/-ch/-sh/-z -> -es, consonant+y -> -ies,
   -f/-fe -> -ves for a known list, -o -> -oes for a known list, ...).
6. Default: add -s.

Unknown words fall back to the regular rules, so the result is always a string.
"""

import re

# Nouns whose plural is the same as the singular.
UNCOUNTABLE = {
    "sheep", "fish", "deer", "moose", "bison", "salmon", "trout", "swine",
    "species", "series", "aircraft", "spacecraft", "hovercraft", "offspring",
    "news", "information", "equipment", "furniture", "luggage", "baggage",
    "money", "advice", "evidence", "software", "hardware", "music", "rice",
    "homework", "knowledge", "happiness", "courage", "traffic", "weather",
    "research", "feedback", "work", "milk", "water", "air", "sand", "tennis",
    "physics", "mathematics", "economics", "politics", "news", "chassis",
    "corps", "means", "headquarters", "police", "cattle", "mackerel", "cod",
}

# Suffixes that mark compounds whose plural is the same.
UNCOUNTABLE_SUFFIXES = ("fish", "sheep", "deer", "craft")

# Irregular singular -> plural pairs (whole word).
IRREGULAR = {
    "man": "men",
    "woman": "women",
    "child": "children",
    "person": "people",
    "tooth": "teeth",
    "foot": "feet",
    "goose": "geese",
    "mouse": "mice",
    "louse": "lice",
    "ox": "oxen",
    "die": "dice",
    "penny": "pennies",
    "brother": "brothers",
    "pence": "pence",
    "quiz": "quizzes",
    "pelvis": "pelves",
    "genus": "genera",
    "corpus": "corpora",
    "opus": "opera",
    "ego": "egos",
    "graffito": "graffiti",
    "addendum": "addenda",
    "erratum": "errata",
    "stigma": "stigmata",
    "schema": "schemata",
    "bureau": "bureaus",
    "chateau": "chateaux",
    "beau": "beaux",
    "tableau": "tableaux",
}

# Suffixes (compound endings) with irregular plurals.
IRREGULAR_SUFFIXES = {
    "child": "children",
    "tooth": "teeth",
    "foot": "feet",
    "goose": "geese",
    "mouse": "mice",
    "louse": "lice",
}

# Words ending in "man" that are NOT compounds of "man".
MAN_EXCEPTIONS = {
    "human", "german", "roman", "shaman", "talisman", "caiman", "ottoman",
    "norman", "brahman", "mormon", "shaman", "dolman", "kaftan", "cayman",
    "albumen", "omen",
}

# Latin and Greek singular -> plural pairs.
LATIN_PLURALS = {
    "datum": "data",
    "medium": "media",
    "memorandum": "memoranda",
    "curriculum": "curricula",
    "bacterium": "bacteria",
    "millennium": "millennia",
    "ovum": "ova",
    "criterion": "criteria",
    "phenomenon": "phenomena",
    "automaton": "automata",
    "ganglion": "ganglia",
    "polyhedron": "polyhedra",
    "cactus": "cacti",
    "fungus": "fungi",
    "nucleus": "nuclei",
    "radius": "radii",
    "stimulus": "stimuli",
    "alumnus": "alumni",
    "syllabus": "syllabi",
    "focus": "foci",
    "locus": "loci",
    "terminus": "termini",
    "thesis": "theses",
    "hypothesis": "hypotheses",
    "analysis": "analyses",
    "basis": "bases",
    "crisis": "crises",
    "diagnosis": "diagnoses",
    "oasis": "oases",
    "emphasis": "emphases",
    "parenthesis": "parentheses",
    "synopsis": "synopses",
    "ellipsis": "ellipses",
    "axis": "axes",
    "matrix": "matrices",
    "vertex": "vertices",
    "vortex": "vortices",
    "appendix": "appendices",
    "codex": "codices",
    "apex": "apices",
    "cortex": "cortices",
    "helix": "helices",
    "index": "indexes",
    "larva": "larvae",
    "vertebra": "vertebrae",
    "nebula": "nebulae",
    "alumna": "alumnae",
    "formula": "formulas",
    "amoeba": "amoebas",
    "virus": "viruses",
    "bonus": "bonuses",
    "genius": "geniuses",
    "octopus": "octopuses",
    "status": "statuses",
    "campus": "campuses",
    "prospectus": "prospectuses",
    "corpus": "corpora",
    "hippopotamus": "hippopotamuses",
    "modulus": "moduli",
    "sinus": "sinuses",
    "stadium": "stadiums",
    "podium": "podiums",
    "museum": "museums",
    "forum": "forums",
    "aquarium": "aquariums",
    "gymnasium": "gymnasiums",
    "emporium": "emporiums",
    "consortium": "consortia",
    "quorum": "quorums",
    "referendum": "referenda",
    "spectrum": "spectra",
    "maximum": "maxima",
    "minimum": "minima",
    "bacillus": "bacilli",
    "hippo": "hippos",
    "lacuna": "lacunae",
    "fez": "fezzes",
    "tuxedo": "tuxedos",
    "soprano": "sopranos",
    "solo": "solos",
    "photo": "photos",
    "piano": "pianos",
    "halo": "halos",
    "zero": "zeroes",
    "kilo": "kilos",
    "logo": "logos",
    "memo": "memos",
    "studio": "studios",
    "radio": "radios",
    "video": "videos",
    "patio": "patios",
    "ratio": "ratios",
    "auto": "autos",
    "disco": "discos",
    "combo": "combos",
    "typo": "typos",
    "avocado": "avocados",
    "banjo": "banjos",
    "canto": "cantos",
    "lasso": "lassos",
    "silo": "silos",
    "kangaroo": "kangaroos",
}

# Nouns ending in -o that take -oes.
O_TO_OES = {
    "hero", "potato", "tomato", "echo", "veto", "embargo", "torpedo",
    "volcano", "mosquito", "buffalo", "domino", "tornado", "cargo", "hobo",
    "mango", "motto", "grotto", "ghetto", "innuendo", "desperado", "dingo",
    "flamingo", "mulatto", "negro", "tornado", "halo",
}

# Nouns ending in -f or -fe that take -ves.
F_TO_VES = {
    "leaf", "loaf", "half", "calf", "self", "shelf", "elf", "wolf", "thief",
    "sheaf", "life", "knife", "wife", "wharf", "hoof", "scarf", "dwarf",
    "beef", "midwife", "housewife", "yourself", "themself", "himself",
    "herself", "itself", "ourselves", "bookshelf", "bookshelves",
}

# Nouns ending in -ch that are pronounced /k/ and take a plain -s.
CH_K_EXCEPTIONS = {
    "stomach", "monarch", "patriarch", "matriarch", "eunuch", "epoch",
    "oligarch", "cinch", "larch", "tech", "stomach", "anarch", "gecko",
}

# Compound-head prepositions: the noun before the preposition is pluralized.
PREPOSITIONS = {
    "in", "of", "at", "by", "on", "to", "from", "with", "for", "under",
    "over", "after", "about", "upon", "into",
}

# First words whose plural goes on the first element of a two-part compound.
FIRST_ELEMENT_HEADS = {"attorney", "major", "lieutenant", "postmaster", "court"}

_SEPARATOR = re.compile(r"([ -])")
_VOWELS = "aeiou"


def _pluralize_regular(w):
    """Plural of a single lower-case word, with no compound handling."""
    if w in UNCOUNTABLE:
        return w
    if w.endswith(UNCOUNTABLE_SUFFIXES):
        return w
    if w in IRREGULAR:
        return IRREGULAR[w]
    if w in LATIN_PLURALS:
        return LATIN_PLURALS[w]

    # Irregular compound endings (grandchild -> grandchildren, etc.).
    for suffix, plural in IRREGULAR_SUFFIXES.items():
        if w.endswith(suffix) and len(w) > len(suffix):
            return w[: -len(suffix)] + plural

    # -man compounds (postman -> postmen, chairman -> chairmen).
    if w.endswith("man") and w not in MAN_EXCEPTIONS and len(w) > 3:
        if not w.endswith("human") and not w.endswith("roman"):
            return w[:-3] + "men"

    # -is -> -es (analysis handled above; this catches the general case).
    if w.endswith("is"):
        return w[:-2] + "es"

    # -us -> -uses for ordinary Latin-ending nouns.
    if w.endswith("us") and len(w) > 2:
        return w + "es"

    # -um -> -a for Latin neuter nouns not listed above.
    if w.endswith("um") and len(w) > 3:
        return w[:-2] + "a"

    # -on -> -a for Greek neuter nouns not listed above.
    if w.endswith("on") and len(w) > 3 and w.endswith(("nomenon", "ganglion")):
        return w[:-2] + "a"

    # -ix / -ex.
    if w.endswith("ix") or w.endswith("ex"):
        return w + "es"

    # Sibilants and -z: -s, -x, -z, -ss, -sh, -ch.
    if w.endswith(("s", "x", "z", "ss", "sh")):
        return w + "es"
    if w.endswith("ch"):
        if w in CH_K_EXCEPTIONS:
            return w + "s"
        return w + "es"

    # Consonant + y -> -ies; vowel + y -> -ys.
    if w.endswith("y") and len(w) > 1:
        if w[-2] not in _VOWELS:
            return w[:-1] + "ies"
        return w + "s"

    # -f / -fe.
    if w in F_TO_VES:
        if w.endswith("fe"):
            return w[:-2] + "ves"
        return w[:-1] + "ves"
    if w.endswith("fe") and w not in F_TO_VES:
        return w + "s"

    # -o: -oes for a known list, otherwise -os.
    if w.endswith("o"):
        if w in O_TO_OES:
            return w + "es"
        return w + "s"

    return w + "s"


def _pluralize_compound(w):
    """Plural of a compound joined by spaces or hyphens."""
    parts = _SEPARATOR.split(w)  # alternates: word, separator, word, ...
    words = parts[0::2]
    seps = parts[1::2]

    # Preposition-headed compound: pluralize the element before the preposition.
    head = None
    for i, token in enumerate(words):
        if i > 0 and token in PREPOSITIONS:
            head = i - 1
            break
    if head is None:
        if words[0] in FIRST_ELEMENT_HEADS and len(words) == 2:
            head = 0
        else:
            head = len(words) - 1

    out = []
    for i, token in enumerate(words):
        if i == head:
            out.append(_pluralize_regular(token))
        else:
            out.append(token)
    result = []
    for i, token in enumerate(out):
        result.append(token)
        if i < len(seps):
            result.append(seps[i])
    return "".join(result)


def pluralize(word):
    """Return the plural form of an English singular noun.

    The word is lower-cased and stripped first. Empty input returns "".
    """
    if not isinstance(word, str):
        raise TypeError("pluralize() expects a str, got %s" % type(word).__name__)
    w = word.strip().lower()
    if not w:
        return ""
    if w in UNCOUNTABLE:
        return w
    if w in IRREGULAR:
        return IRREGULAR[w]
    if " " in w or "-" in w:
        return _pluralize_compound(w)
    return _pluralize_regular(w)


if __name__ == "__main__":
    samples = {
        "cat": "cats", "box": "boxes", "church": "churches", "bus": "buses",
        "city": "cities", "day": "days", "key": "keys", "knife": "knives",
        "leaf": "leaves", "roof": "roofs", "hero": "heroes", "photo": "photos",
        "man": "men", "woman": "women", "child": "children", "tooth": "teeth",
        "sheep": "sheep", "fish": "fish", "information": "information",
        "analysis": "analyses", "crisis": "crises", "index": "indexes",
        "matrix": "matrices", "datum": "data", "cactus": "cacti",
        "phenomenon": "phenomena", "stomach": "stomachs", "quiz": "quizzes",
        "mother-in-law": "mothers-in-law", "passer-by": "passers-by",
        "attorney general": "attorneys general", "postman": "postmen",
        "human": "humans", "fox": "foxes", "stadium": "stadiums",
        "toy": "toys", "wish": "wishes", "motto": "mottoes",
    }
    failures = 0
    for word, expected in samples.items():
        got = pluralize(word)
        if got != expected:
            failures += 1
            print("FAIL %r: got %r, expected %r" % (word, got, expected))
    print("%d/%d checks passed" % (len(samples) - failures, len(samples)))
