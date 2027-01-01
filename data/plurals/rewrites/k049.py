"""Return the plural of an English noun given in the singular, lower case.

Only the Python standard library is used. The function applies, in order:
an uncountable list, an irregular-plural table (including Latin and Greek
plurals), compound-word handling (hyphenated or spaced), and then
suffix-based spelling rules with exception lists.
"""

_UNCOUNTABLE = frozenset("""
    sheep fish deer moose bison salmon trout cod swine offspring aircraft
    spacecraft watercraft hovercraft series species means news corps
    headquarters chassis tennis information advice evidence feedback research
    knowledge equipment furniture luggage baggage software hardware money rice
    water milk butter music traffic homework weather happiness physics
    mathematics economics politics athletics gymnastics scissors pants jeans
    glasses trousers shorts clothes chinese japanese portuguese vietnamese
    burmese sudanese maltese lebanese congolese taiwanese
""".split())

_IRREGULAR = {
    # Common irregular and suppletive plurals.
    "foot": "feet",
    "tooth": "teeth",
    "goose": "geese",
    "louse": "lice",
    "ox": "oxen",
    "die": "dice",
    "court-martial": "courts-martial",
    "iris": "irises",
    "penis": "penises",
    "quiz": "quizzes",
    "fez": "fezzes",
    "cow": "cows",
    # Latin and Greek plurals.
    "index": "indexes",
    "appendix": "appendices",
    "matrix": "matrices",
    "vertex": "vertices",
    "vortex": "vortices",
    "apex": "apices",
    "helix": "helices",
    "codex": "codices",
    "cortex": "cortices",
    "simplex": "simplices",
    "radix": "radices",
    "cactus": "cacti",
    "fungus": "fungi",
    "nucleus": "nuclei",
    "radius": "radii",
    "stimulus": "stimuli",
    "syllabus": "syllabi",
    "alumnus": "alumni",
    "focus": "foci",
    "terminus": "termini",
    "locus": "loci",
    "uterus": "uteri",
    "hippopotamus": "hippopotami",
    "cumulus": "cumuli",
    "bacillus": "bacilli",
    "incubus": "incubi",
    "succubus": "succubi",
    "nimbus": "nimbi",
    "genus": "genera",
    "corpus": "corpora",
    "opus": "opera",
    "datum": "data",
    "medium": "media",
    "bacterium": "bacteria",
    "curriculum": "curricula",
    "memorandum": "memoranda",
    "millennium": "millennia",
    "stratum": "strata",
    "ovum": "ova",
    "maximum": "maxima",
    "minimum": "minima",
    "symposium": "symposia",
    "spectrum": "spectra",
    "erratum": "errata",
    "addendum": "addenda",
    "compendium": "compendia",
    "phenomenon": "phenomena",
    "criterion": "criteria",
    "automaton": "automata",
    "ganglion": "ganglia",
    "alga": "algae",
    "larva": "larvae",
    "vertebra": "vertebrae",
    "nebula": "nebulae",
    "alumna": "alumnae",
    "amoeba": "amoebae",
    "hypha": "hyphae",
    "lacuna": "lacunae",
    "bureau": "bureaux",
    "plateau": "plateaux",
    "chateau": "chateaux",
    "tableau": "tableaux",
    "beau": "beaux",
    "gateau": "gateaux",
    "cherub": "cherubs",
    "seraph": "seraphs",
    "mongoose": "mongooses",
}

# Words ending in -ch that are pronounced with a hard k sound take -s.
_HARD_CH = frozenset({
    "monarch", "patriarch", "matriarch", "oligarch", "tetrarch", "hierarch",
    "anarch", "epoch", "stomach", "eunuch", "loch",
})

# Words ending in -o that take -es. Other consonant+o words take -s.
_O_ES = frozenset({
    "hero", "potato", "tomato", "echo", "veto", "torpedo", "embargo", "cargo",
    "mosquito", "buffalo", "volcano", "domino", "tornado", "mango", "flamingo",
    "dingo", "innuendo", "hobo", "grotto", "motto",
})

# Words ending in -f or -fe that change to -ves.
_F_VES_ENDINGS = (
    "leaf", "loaf", "sheaf", "thief", "shelf", "half", "calf", "elf", "self",
    "wolf", "life", "knife", "wife", "wharf", "hoof", "scarf", "turf",
)

# Compounds ending in these words are not pluralised as -man -> -men.
_MAN_EXCEPTIONS = (
    "human", "shaman", "talisman", "ottoman", "caiman", "brahman", "german",
    "roman", "norman",
)

# Particles that mark the first element of a compound as the head noun.
_PARTICLES = frozenset({"in", "on", "by", "up", "at", "out", "off", "over", "down", "of"})


def _pluralize_single(w):
    if w in _UNCOUNTABLE:
        return w
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w.endswith("fish"):
        return w
    if w.endswith("man") and not w.endswith(_MAN_EXCEPTIONS):
        return w[:-3] + "men"
    if w.endswith("mouse"):
        return w[:-5] + "mice"
    if w.endswith("child"):
        return w[:-5] + "children"
    if w.endswith("person"):
        return w[:-6] + "people"
    if w.endswith("is"):
        # Greek-derived -sis nouns: analysis -> analyses, crisis -> crises.
        # Other -is nouns (iris, penis, chassis) are listed above or uncountable.
        return w[:-2] + "es"
    if w.endswith("ch"):
        return w + ("s" if w in _HARD_CH else "es")
    if w.endswith(("s", "x", "z", "sh")):
        return w + "es"
    if w.endswith("y") and len(w) > 1 and w[-2] not in "aeiou":
        return w[:-1] + "ies"
    if w.endswith("o"):
        return w + ("es" if w in _O_ES else "s")
    if w.endswith("f") or w.endswith("fe"):
        if w.endswith(_F_VES_ENDINGS):
            stem = w[:-2] if w.endswith("fe") else w[:-1]
            return stem + "ves"
        return w + "s"
    return w + "s"


def _pluralize_compound(w):
    sep = "-" if "-" in w else " "
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    parts = [p for p in w.split(sep) if p]
    if not parts:
        return w
    if len(parts) == 1:
        return _pluralize_single(parts[0])
    if any(p in _PARTICLES for p in parts[1:]):
        # mother-in-law -> mothers-in-law, passer-by -> passers-by
        parts[0] = _pluralize_single(parts[0])
    else:
        # man-eater -> man-eaters, step-child -> step-children
        parts[-1] = _pluralize_single(parts[-1])
    return sep.join(parts)


def pluralize(word):
    """Return the plural form of the singular English noun ``word``."""
    w = word.strip().lower()
    if not w:
        return w
    if "-" in w or " " in w:
        return _pluralize_compound(w)
    return _pluralize_single(w)
