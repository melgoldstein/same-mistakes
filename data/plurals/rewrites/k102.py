"""English noun pluralization using only the Python standard library.

Public API:
    pluralize(word) -> str

The function takes a lower-case English noun in the singular and returns its
plural. It checks, in order: invariant nouns (sheep, fish, news ...), an
explicit table of irregular and classical plurals (man/men, criterion/criteria,
analysis/analyses ...), compound nouns (mother-in-law, passer-by, attorney
general, snowman), and finally regular suffix rules.
"""

import re

_INVARIANT = frozenset("""
    sheep fish deer moose bison salmon trout swine aircraft spacecraft
    hovercraft watercraft craft species series news information equipment
    furniture advice luggage baggage rice cattle police offspring means
    mathematics physics economics athletics gallows headquarters barracks
    corps plankton shrimp squid cod carp bass grouse elk quail reindeer tuna
    halibut wildlife jeans pants scissors glasses clothes trousers shorts
    sunglasses binoculars tongs pliers chopsticks thanks software hardware
    feedback sushi bream turbot tennis chassis politics ethics statistics
    measles mumps pelf behalf money afoot itself himself herself myself
    oneself
""".split())

# Irregular and classical plurals, keyed by singular.
_IRREGULAR = {
    # Germanic irregulars
    "man": "men", "woman": "women", "child": "children", "person": "people",
    "foot": "feet", "tooth": "teeth", "goose": "geese", "mouse": "mice",
    "louse": "lice", "ox": "oxen", "die": "dice", "brother": "brothers",
    "cow": "cows",
    # Latin / Greek -us, -um, -on, -a, -is, -ex, -ix, -eau
    "genus": "genera", "corpus": "corpora", "opus": "opera",
    "cactus": "cacti", "fungus": "fungi", "focus": "foci",
    "nucleus": "nuclei", "radius": "radii", "stimulus": "stimuli",
    "syllabus": "syllabi", "alumnus": "alumni", "stratum": "strata",
    "octopus": "octopuses", "hippopotamus": "hippopotamuses",
    "genius": "geniuses", "virus": "viruses", "bonus": "bonuses",
    "status": "statuses", "census": "censuses", "campus": "campuses",
    "prospectus": "prospectuses", "emporium": "emporia",
    "datum": "data", "medium": "media", "bacterium": "bacteria",
    "curriculum": "curricula", "memorandum": "memoranda",
    "maximum": "maxima", "minimum": "minima", "spectrum": "spectra",
    "millennium": "millennia", "symposium": "symposia",
    "addendum": "addenda", "erratum": "errata", "ovum": "ova",
    "stadium": "stadia",
    "phenomenon": "phenomena", "criterion": "criteria",
    "automaton": "automata", "polyhedron": "polyhedra",
    "formula": "formulae", "larva": "larvae", "vertebra": "vertebrae",
    "nebula": "nebulae", "alumna": "alumnae", "antenna": "antennae",
    "amoeba": "amoebae", "alga": "algae",
    "analysis": "analyses", "basis": "bases", "crisis": "crises",
    "thesis": "theses", "hypothesis": "hypotheses",
    "diagnosis": "diagnoses", "synopsis": "synopses",
    "parenthesis": "parentheses", "emphasis": "emphases",
    "oasis": "oases", "axis": "axes", "ellipsis": "ellipses",
    "neurosis": "neuroses", "psychosis": "psychoses", "nemesis": "nemeses",
    "iris": "irises", "pelvis": "pelves",
    "index": "indices", "appendix": "appendices", "matrix": "matrices",
    "vertex": "vertices", "apex": "apices", "codex": "codices",
    "helix": "helices", "cortex": "cortices",
    "cherub": "cherubim", "seraph": "seraphim",
    "bureau": "bureaux", "tableau": "tableaux", "chateau": "chateaux",
    "plateau": "plateaux", "beau": "beaux", "gateau": "gateaux",
    "mongoose": "mongooses", "lens": "lenses",
}

# Nouns ending in consonant + "o" that take "-es" (the rest take "-s").
_ES_O = frozenset("""
    hero potato tomato echo veto torpedo embargo mosquito volcano tornado
    cargo domino motto grotto buffalo mango flamingo ghetto innuendo
    manifesto dingo stiletto
""".split())

# Nouns whose "f"/"fe" becomes "ves" (matched as whole word or as the final
# component of a compound, e.g. bookshelf -> bookshelves).
_VES_ROOTS = sorted(
    ["leaf", "loaf", "half", "calf", "self", "shelf", "wolf", "knife",
     "wife", "life", "elf", "thief", "sheaf", "wharf", "scarf", "dwarf",
     "hoof"],
    key=len, reverse=True)

# Pronouns that must not take the "ves" rule.
_PRONOUN_SELF = frozenset(["itself", "himself", "herself", "myself", "oneself"])

# Words ending in "ch" pronounced /k/ that take a plain "-s".
_CH_K = ("stomach", "epoch", "monarch", "patriarch", "matriarch",
         "oligarch", "tetrarch", "anarch", "hierarch", "eunuch", "loch")

# Words ending in "z" that double it before "-es".
_Z_DOUBLE = frozenset(["quiz", "whiz", "fez", "biz"])

# Compound suffixes with irregular plurals (order matters: "woman" before "man").
_COMPOUND_IRREGULAR = (
    ("woman", "women"), ("man", "men"), ("foot", "feet"),
    ("tooth", "teeth"), ("goose", "geese"), ("mouse", "mice"),
    ("child", "children"),
)

# Words that end in a compound-irregular suffix but are regular.
_NOT_COMPOUND_IRREGULAR = frozenset([
    "human", "shaman", "talisman", "ottoman", "caiman", "dolman", "german",
    "roman", "norman", "mongoose",
])

# Separator-based tails that attach to the head noun (passer-by, runner-up).
_COMPOUND_TAIL = re.compile(
    r"(.+?)([- ])(in-law|in law|by|up|on|off|out|over|down|of[- ].+|to[- ].+|at[- ].+)")


def _pluralize_compound(word):
    m = _COMPOUND_TAIL.fullmatch(word)
    if m:
        return pluralize(m.group(1)) + m.group(2) + m.group(3)

    m = re.match(r"^(.*[- ])([^- ]+)$", word)
    if not m:
        return word + "s"
    prefix, last = m.group(1), m.group(2)

    # "attorney general", "court martial": the first word is the head.
    if last in ("general", "martial"):
        first = re.match(r"^([^- ]+)([- ])(.+)$", word)
        if first:
            return pluralize(first.group(1)) + first.group(2) + first.group(3)

    return prefix + pluralize(last)


def pluralize(word):
    """Return the plural form of a lower-case English singular noun."""
    if not isinstance(word, str):
        raise TypeError("pluralize() expects a str")
    w = word.strip().lower()
    if not w:
        return w

    if w in _INVARIANT:
        return w
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if re.search(r"[- ]", w):
        return _pluralize_compound(w)

    # Compound nouns ending in an irregular component (snowman, stepchild).
    if w not in _NOT_COMPOUND_IRREGULAR:
        for suffix, repl in _COMPOUND_IRREGULAR:
            if w.endswith(suffix) and len(w) > len(suffix):
                return w[:-len(suffix)] + repl

    # "-f" / "-fe" -> "-ves" (leaf, wife, bookshelf), except pronouns.
    if w not in _PRONOUN_SELF:
        for root in _VES_ROOTS:
            if w.endswith(root):
                stem = w[:-len(root)]
                if root.endswith("fe"):
                    return stem + root[:-2] + "ves"
                return stem + root[:-1] + "ves"

    if w.endswith("eau"):
        return w + "x"

    if w.endswith(_CH_K):
        return w + "s"

    # Sibilant endings: -s, -x, -z, -ch, -sh take "-es".
    if w.endswith(("s", "x", "z", "ch", "sh")):
        if w.endswith("z") and w in _Z_DOUBLE:
            return w + "zes"
        if w.endswith("is"):
            return w[:-2] + "es"
        return w + "es"

    # Consonant + "y" -> "-ies"; vowel + "y" -> "-ys".
    if w.endswith("y") and len(w) > 1 and w[-2] not in "aeiou":
        return w[:-1] + "ies"

    # Consonant + "o": "-es" for the listed nouns, "-s" otherwise.
    if w.endswith("o"):
        if w in _ES_O:
            return w + "es"
        return w + "s"

    return w + "s"
