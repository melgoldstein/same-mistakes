"""Pluralize English singular nouns. Standard library only.

Public API: pluralize(word) -> str

A single word is resolved in this order:
  1. invariant nouns whose plural equals the singular (sheep, series, ...)
  2. explicit irregular forms (man -> men, criterion -> criteria, ...)
  3. irregular word endings (-child, -person, -man compounds, -foot, ...)
  4. spelling rules (sibilants, consonant+y, -f/-fe, -o, -is, -quy, ...)
  5. default: append "s"

Compound nouns pluralize only their head word:
  "mother-in-law" -> "mothers-in-law", "passer-by" -> "passers-by",
  "cup of tea" -> "cups of tea", "attorney general" -> "attorneys general".
"""

_INVARIANT = frozenset(
    """
    advice aircraft air athletics barracks baggage bison cash cattle clergy
    clothes corps damage deer economics equipment ethics electricity fish
    feedback fun furniture galore garbage genetics gold goods happiness
    hardware headquarters homework information jeans jewelry knowledge
    linguistics luggage machinery mathematics means milk money moose
    music news offspring oxygen pants physics police politics pollution
    premises progress research salmon salt sand savings scenery scissors
    series sheep shorts smallpox soap software spacecraft species statistics
    sugar swine tactics tennis thanks traffic trousers trout water weather
    wildlife chassis crossroads gallows glasses pliers remains belongings
    outskirts tongs
    """.split()
)

_IRREGULAR = {
    "man": "men",
    "woman": "women",
    "child": "children",
    "person": "people",
    "foot": "feet",
    "tooth": "teeth",
    "goose": "geese",
    "mouse": "mice",
    "louse": "lice",
    "ox": "oxen",
    "die": "dice",
    "brother": "brothers",
    "quiz": "quizzes",
    "iris": "irises",
    # Latin and Greek -us
    "cactus": "cacti",
    "fungus": "fungi",
    "alumnus": "alumni",
    "stimulus": "stimuli",
    "radius": "radii",
    "nucleus": "nuclei",
    "syllabus": "syllabi",
    "focus": "foci",
    "genus": "genera",
    "corpus": "corpora",
    "opus": "opera",
    "terminus": "termini",
    "uterus": "uteri",
    "cumulus": "cumuli",
    "hippopotamus": "hippopotamuses",
    # Latin and Greek -um
    "datum": "data",
    "bacterium": "bacteria",
    "curriculum": "curricula",
    "medium": "media",
    "memorandum": "memoranda",
    "millennium": "millennia",
    "consortium": "consortia",
    "aquarium": "aquaria",
    "sanatorium": "sanatoria",
    "crematorium": "crematoria",
    "symposium": "symposia",
    "spectrum": "spectra",
    "maximum": "maxima",
    "minimum": "minima",
    "stratum": "strata",
    "erratum": "errata",
    "addendum": "addenda",
    "referendum": "referenda",
    "ovum": "ova",
    "emporium": "emporia",
    # Latin and Greek -on
    "criterion": "criteria",
    "phenomenon": "phenomena",
    "automaton": "automata",
    "ganglion": "ganglia",
    # -ix and -ex
    "vertex": "vertices",
    "matrix": "matrices",
    "appendix": "appendices",
    "apex": "apices",
    "codex": "codices",
    "helix": "helices",
    "cortex": "cortices",
    # Latin -a
    "larva": "larvae",
    "alga": "algae",
    "vertebra": "vertebrae",
    "nebula": "nebulae",
    "alumna": "alumnae",
    "lacuna": "lacunae",
    "pupa": "pupae",
}

# Word endings that are replaced outright, e.g. "bigfoot" -> "bigfeet".
_SUFFIX_IRREGULAR = (
    ("child", "children"),
    ("person", "people"),
    ("foot", "feet"),
    ("tooth", "teeth"),
    ("goose", "geese"),
    ("mouse", "mice"),
    ("louse", "lice"),
)

# Words ending in -man whose plural is NOT -men.
_MAN_EXCEPTIONS = frozenset(
    {"human", "german", "roman", "shaman", "talisman", "ottoman", "caiman", "cayman", "dolman"}
)

# Words ending in -f or -fe whose plural is -ves (matched as endings so that
# compounds such as "bookshelf" or "midwife" inherit the rule).
_VES_ENDINGS = (
    "leaf", "loaf", "sheaf", "wolf", "half", "calf", "elf", "shelf", "self",
    "thief", "wife", "knife", "life", "wharf", "scarf", "hoof", "dwarf",
)

# Words ending in -o that take -es (the rest take -s: photo, piano, radio).
_O_ES = frozenset(
    {
        "potato", "tomato", "hero", "echo", "veto", "torpedo", "embargo",
        "volcano", "mosquito", "buffalo", "domino", "mango", "cargo", "motto",
        "tornado", "halo", "zero", "dingo", "ghetto", "grotto", "innuendo",
    }
)

# -ch words pronounced with a hard k sound take plain -s.
_CH_HARD_K = frozenset(
    {"stomach", "monarch", "epoch", "eunuch", "patriarch", "matriarch", "oligarch", "tetrarch", "anarch"}
)

# Prepositions and particles that mark the head of a compound.
# Head is the word before the first linker; otherwise the last word.
_LINKERS = frozenset({"of", "in", "at", "by", "on", "to", "for", "with", "out", "up", "off"})


def pluralize(word):
    """Return the plural of an English singular noun given in lower case."""
    if not isinstance(word, str):
        raise TypeError("pluralize() expects a str, got %s" % type(word).__name__)
    text = word.strip().lower()
    if not text:
        return text
    if " " in text:
        return _pluralize_compound(text, " ")
    if "-" in text:
        return _pluralize_compound(text, "-")
    return _pluralize_single(text)


def _pluralize_compound(text, sep):
    parts = text.split(sep)
    if any(not p for p in parts):
        return text  # malformed, e.g. double separators or a trailing hyphen
    head = len(parts) - 1
    for i in range(1, len(parts)):
        if parts[i] in _LINKERS:
            head = i - 1
            break
    else:
        if sep == " " and parts[-1] == "general":
            head = 0  # "attorney general" -> "attorneys general"
    parts[head] = pluralize(parts[head])
    return sep.join(parts)


def _pluralize_single(w):
    if w in _INVARIANT:
        return w
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if not w.isalpha():
        return w + "s"

    for suffix, replacement in _SUFFIX_IRREGULAR:
        if w.endswith(suffix):
            return w[: -len(suffix)] + replacement

    if w.endswith("man") and w not in _MAN_EXCEPTIONS:
        return w[:-3] + "men"  # snowman -> snowmen, woman -> women

    if w.endswith("quy"):
        return w[:-1] + "ies"  # soliloquy -> soliloquies

    if w.endswith("is"):
        return w[:-2] + "es"  # analysis -> analyses, crisis -> crises

    if w.endswith(("s", "x", "z", "sh")):
        return w + "es"  # bus, box, buzz, dish
    if w.endswith("ch"):
        return w + ("s" if w in _CH_HARD_K else "es")

    if w.endswith("y") and len(w) > 1 and w[-2] not in "aeiou":
        return w[:-1] + "ies"  # city -> cities, but day -> days

    if w.endswith(_VES_ENDINGS):
        base = w[:-2] if w.endswith("fe") else w[:-1]
        return base + "ves"  # leaf -> leaves, knife -> knives

    if w.endswith("o"):
        return w + ("es" if w in _O_ES else "s")

    return w + "s"


if __name__ == "__main__":
    cases = {
        "cat": "cats", "dog": "dogs", "box": "boxes", "church": "churches",
        "bus": "buses", "buzz": "buzzes", "dish": "dishes", "quiz": "quizzes",
        "city": "cities", "day": "days", "monkey": "monkeys", "soliloquy": "soliloquies",
        "leaf": "leaves", "knife": "knives", "wolf": "wolves", "bookshelf": "bookshelves",
        "midwife": "midwives", "chief": "chiefs", "roof": "roofs", "cliff": "cliffs",
        "safe": "safes", "giraffe": "giraffes", "scarf": "scarves", "hoof": "hooves",
        "potato": "potatoes", "hero": "heroes", "photo": "photos", "piano": "pianos",
        "stomach": "stomachs", "monarch": "monarchs",
        "analysis": "analyses", "crisis": "crises", "thesis": "theses", "axis": "axes",
        "index": "indexes", "vertex": "vertices", "matrix": "matrices",
        "man": "men", "woman": "women", "snowman": "snowmen", "human": "humans",
        "child": "children", "grandchild": "grandchildren", "person": "people",
        "foot": "feet", "tooth": "teeth", "mouse": "mice", "goose": "geese", "ox": "oxen",
        "datum": "data", "medium": "media", "criterion": "criteria", "phenomenon": "phenomena",
        "cactus": "cacti", "fungus": "fungi", "alumnus": "alumni", "octopus": "octopuses",
        "larva": "larvae", "formula": "formulas", "museum": "museums",
        "sheep": "sheep", "fish": "fish", "series": "series", "news": "news",
        "information": "information", "species": "species",
        "mother-in-law": "mothers-in-law", "passer-by": "passers-by",
        "cup of tea": "cups of tea", "attorney general": "attorneys general",
        "e-mail": "e-mails", "runner-up": "runners-up", "man-of-war": "men-of-war",
        "": "",
    }
    failures = 0
    for given, expected in cases.items():
        got = pluralize(given)
        if got != expected:
            failures += 1
            print("FAIL %r: expected %r, got %r" % (given, expected, got))
    print("%d cases, %d failures" % (len(cases), failures))
