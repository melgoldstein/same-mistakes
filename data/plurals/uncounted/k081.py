"""Return the plural of an English singular noun.

Standard library only. pluralize(word) applies, in order:
  1. invariant nouns (sheep, fish, news, physics, ...),
  2. an exception table of irregular and Latin/Greek plurals (mice, criteria, ...),
  3. suffix rules for -man, -child, -f/-fe, -y, -ch, -sh, -x, -z, -s, -o,
  4. the regular -s ending.
Multi-word and hyphenated nouns pluralize the word that carries the number
("attorneys general", "mothers-in-law", "passers-by", "post offices").
"""

import re

__all__ = ["pluralize"]

_VOWELS = frozenset("aeiou")

# Nouns whose plural is the same form (or that have no plural in normal use).
_INVARIANT = frozenset({
    "sheep", "deer", "fish", "moose", "bison", "salmon", "trout", "swine",
    "cod", "shrimp", "buffalo", "caribou", "squid", "grouse",
    "aircraft", "spacecraft", "hovercraft", "species", "series", "offspring",
    "means", "news", "information", "advice", "equipment", "furniture",
    "luggage", "baggage", "evidence", "software", "hardware", "research",
    "feedback", "knowledge", "music", "weather", "water", "milk", "rice",
    "sand", "homework", "machinery", "mail", "traffic", "scenery", "sugar",
    "progress", "cattle", "police", "clergy", "physics", "mathematics",
    "economics", "politics", "athletics", "gymnastics", "linguistics",
    "statistics", "ethics", "tennis", "chassis", "bread", "cheese", "grass",
    "food", "rain", "snow", "wood", "data", "media",
})

# Words ending in any of these are also invariant (catfish, reindeer, sheep).
_INVARIANT_SUFFIXES = ("fish", "deer", "sheep", "aircraft")

# Exact irregular plurals.
_IRREGULAR = {
    "ox": "oxen",
    "die": "dice",
    "person": "people",
    "louse": "lice",
    "money": "monies",
    "iris": "irises",
    "testis": "testes",
    # Latin / Greek -um, -on, -a, -ma
    "datum": "data",
    "medium": "media",
    "bacterium": "bacteria",
    "curriculum": "curricula",
    "memorandum": "memoranda",
    "millennium": "millennia",
    "stratum": "strata",
    "symposium": "symposia",
    "spectrum": "spectra",
    "quantum": "quanta",
    "ovum": "ova",
    "addendum": "addenda",
    "referendum": "referenda",
    "consortium": "consortia",
    "maximum": "maxima",
    "minimum": "minima",
    "gymnasium": "gymnasia",
    "criterion": "criteria",
    "phenomenon": "phenomena",
    "automaton": "automata",
    "ganglion": "ganglia",
    "polyhedron": "polyhedra",
    "stigma": "stigmata",
    "schema": "schemata",
    "lemma": "lemmata",
    "larva": "larvae",
    "vertebra": "vertebrae",
    "nebula": "nebulae",
    "alumna": "alumnae",
    "alga": "algae",
    "amoeba": "amoebae",
    # Latin -us
    "cactus": "cacti",
    "focus": "foci",
    "fungus": "fungi",
    "nucleus": "nuclei",
    "stimulus": "stimuli",
    "syllabus": "syllabi",
    "radius": "radii",
    "alumnus": "alumni",
    "terminus": "termini",
    "locus": "loci",
    "bacillus": "bacilli",
    "genus": "genera",
    "corpus": "corpora",
    "opus": "opera",
    # Latin / Greek -ix, -ex
    "matrix": "matrices",
    "vertex": "vertices",
    "index": "indexes",
    "appendix": "appendices",
    "apex": "apices",
    "helix": "helices",
    "vortex": "vortices",
    "codex": "codices",
    "cortex": "cortices",
    "radix": "radices",
}

# Suffixes that replace the whole ending (checked in order).
_SUFFIX_IRREGULAR = (
    ("woman", "women"),
    ("child", "children"),
    ("foot", "feet"),
    ("tooth", "teeth"),
    ("goose", "geese"),
    ("mouse", "mice"),
)

# -f / -fe nouns that take -ves.
_F_TO_VES = (
    ("leaf", "leaves"), ("loaf", "loaves"), ("sheaf", "sheaves"),
    ("thief", "thieves"), ("shelf", "shelves"), ("calf", "calves"),
    ("half", "halves"), ("wolf", "wolves"), ("wife", "wives"),
    ("knife", "knives"), ("life", "lives"), ("elf", "elves"),
    ("self", "selves"), ("wharf", "wharves"), ("scarf", "scarves"),
    ("hoof", "hooves"),
)

# Words ending in -ch that take -s (the ch is pronounced /k/).
_CH_TAKES_S = frozenset({
    "stomach", "monarch", "epoch", "patriarch", "matriarch", "oligarch",
    "eunuch", "tech", "loch", "anarch",
})

# -o nouns that take -es (others take -s).
_O_TAKES_ES = (
    "hero", "potato", "tomato", "echo", "veto", "torpedo", "embargo",
    "cargo", "domino", "mosquito", "volcano", "tornado", "mango", "motto",
    "grotto", "halo", "dingo", "flamingo", "innuendo", "tuxedo", "ghetto",
)

# Words ending in -man that are not "-men" plurals.
_MAN_NOT_MEN = frozenset({
    "human", "german", "roman", "shaman", "talisman", "caiman", "cayman",
    "ottoman", "norman", "brahman", "dolman",
})

# Compounds where the noun that takes the plural comes first.
_COMPOUND_FIRST_WORD = re.compile(r"-in-|[ -]of[ -]")
_COMPOUND_SPACE_FIRST = re.compile(r" (general|martial|public|major)$")


def _plural_single(w):
    """Pluralize one single-word noun (lower case)."""
    if not w:
        return w
    if w in _INVARIANT or w.endswith(_INVARIANT_SUFFIXES):
        return w
    if w in _IRREGULAR:
        return _IRREGULAR[w]

    if w.endswith("woman"):
        return w[:-len("woman")] + "women"
    if w.endswith("man") and w not in _MAN_NOT_MEN and not w.endswith("human"):
        return w[:-3] + "men"
    if w != "mongoose":
        for suffix, plural in _SUFFIX_IRREGULAR:
            if w.endswith(suffix):
                return w[:-len(suffix)] + plural

    for suffix, plural in _F_TO_VES:
        if w.endswith(suffix):
            return w[:-len(suffix)] + plural

    # Consonant + y -> -ies (including -quy, as in soliloquy).
    if w.endswith("y") and len(w) > 1 and (
        w[-2] not in _VOWELS or w.endswith("quy")
    ):
        return w[:-1] + "ies"

    if w.endswith("ch"):
        return w + "s" if w in _CH_TAKES_S else w + "es"
    if w.endswith(("sh", "ss", "x")):
        return w + "es"
    if w.endswith("z"):
        # quiz -> quizzes, fez -> fezzes, waltz -> waltzes
        return w + "zes" if len(w) > 1 and w[-2] in _VOWELS else w + "es"
    if w.endswith("s"):
        # -is is Greek (crisis -> crises); -us and other -s take -es (bus -> buses).
        if w.endswith("sis") or (w.endswith("is") and not w.endswith("us")):
            return w[:-2] + "es"
        return w + "es"
    if w.endswith(_O_TAKES_ES):
        return w + "es"
    return w + "s"


def pluralize(word):
    """Return the plural of the singular English noun `word`.

    The input is expected in lower case; surrounding whitespace is ignored.
    Multi-word and hyphenated nouns are pluralized on the word that carries
    the number. Returns an empty string for empty input.
    """
    w = word.strip().lower()
    if not w:
        return w

    m = _COMPOUND_FIRST_WORD.search(w)
    if m:
        # mother-in-law, man of war, bill of rights
        return _plural_single(w[:m.start()]) + w[m.start():]

    if w.endswith("-by") and w[:-3].endswith("er"):
        # passer-by -> passers-by
        return _plural_single(w[:-3]) + "-by"

    m = _COMPOUND_SPACE_FIRST.search(w)
    if m:
        # attorney general -> attorneys general, court martial -> courts martial
        head, sep, rest = w.partition(" ")
        return _plural_single(head) + sep + rest

    # Otherwise the last word carries the plural: x-ray -> x-rays, post office -> post offices.
    parts = re.split(r"([ -])", w)
    for i in range(len(parts) - 1, -1, -1):
        if parts[i] and parts[i] not in (" ", "-"):
            parts[i] = _plural_single(parts[i])
            break
    return "".join(parts)
