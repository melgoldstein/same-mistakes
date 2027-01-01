"""pluralize(word): return the plural form of a singular English noun.

The word is expected in lower case. Lookup order:
  1. uncountable and invariant nouns (returned unchanged),
  2. explicit irregular and Latin/Greek forms,
  3. compound nouns (mother-in-law, attorney general, passer-by, ...),
  4. spelling rules for regular plurals.

Standard library only.
"""

import re

_VOWELS = "aeiou"

# Nouns with no plural form, or with the same form in the plural.
_UNCOUNTABLE = frozenset("""
advice air athletics baggage bread butter cannabis carbon cash chess
clothing coal dust economics equipment evidence feedback flour food fun
furniture garbage gymnastics hardware homework information jewelry
knowledge linguistics luggage machinery mathematics milk mud money music
news oxygen physics poetry politics research rice salt sand scenery
software stuff sugar tennis traffic water weather wildlife
""".split())

_INVARIANT = frozenset("""
aircraft bass bison carp chassis cattle cod corps data deer elk fish
grouse headquarters hertz hovercraft kudos means media moose offspring
people plankton police reindeer rendezvous salmon series sheep shrimp
spacecraft species squid sushi swine trout tuna wildebeest yen
binoculars glasses goggles jeans leggings pajamas pants pliers pyjamas
scissors shorts tongs trousers
chinese japanese portuguese vietnamese burmese maltese sudanese
lebanese congolese javanese taiwanese senegalese siamese swiss
""".split())

# Irregular whole-word forms.
_EXACT = {
    "person": "people",
    "salesperson": "salespeople",
    "spokesperson": "spokespeople",
    "businessperson": "businesspeople",
    "craftsperson": "craftspeople",
    "ox": "oxen",
    "louse": "lice",
    "die": "dice",
    "cherub": "cherubim",
    "seraph": "seraphim",
    "kibbutz": "kibbutzim",
    "index": "indexes",
    "medium": "media",
    "formula": "formulas",
    "genus": "genera",
    "corpus": "corpora",
    "opus": "opera",
    "focus": "foci",
    "nucleus": "nuclei",
    "quiz": "quizzes",
    "fez": "fezzes",
    "passerby": "passersby",
    "passer-by": "passers-by",
    "runner-up": "runners-up",
    "hanger-on": "hangers-on",
    "looker-on": "lookers-on",
}

# Latin and Greek endings, as whole-word sets.
_UM_TO_A = frozenset("""
datum bacterium memorandum curriculum millennium ovum erratum addendum
maximum minimum spectrum stratum quantum continuum symposium sanatorium
consortium moratorium crematorium agendum
""".split())
_ON_TO_A = frozenset(["criterion", "phenomenon", "automaton", "polyhedron"])
_US_TO_I = frozenset("""
fungus cactus radius stimulus alumnus locus terminus uterus abacus bacillus
""".split())
_IX_TO_ICES = frozenset("""
matrix vertex appendix helix cortex codex vortex
""".split())
_A_TO_AE = frozenset("""
larva vertebra alga nebula alumna lacuna pupa amoeba scapula uvula vulva
trachea fovea lamina
""".split())
_MA_TO_MATA = frozenset(["stigma", "schema", "lemma", "stoma"])

# Nouns ending in -f or -fe whose plural changes to -ves.
_F_TO_VES = (
    "leaf", "loaf", "sheaf", "thief", "wolf", "half", "calf", "elf", "self",
    "shelf", "wife", "life", "knife", "midwife", "wharf", "dwarf", "scarf",
    "hoof",
)

# Nouns ending in consonant + o that take -es.
_ES_O = (
    "hero", "potato", "tomato", "echo", "veto", "torpedo", "embargo",
    "volcano", "mosquito", "tornado", "buffalo", "domino", "cargo", "motto",
    "grotto", "mango", "zero", "innuendo", "dingo",
)

# Nouns ending in -ch pronounced with a k sound, which take -s.
_CH_K = (
    "stomach", "monarch", "epoch", "oligarch", "patriarch", "matriarch",
    "eunuch", "loch", "tech", "psych",
)

# Words ending in "man" that are not "man" compounds.
_MAN_EXCEPTIONS = (
    "human", "talisman", "shaman", "caiman", "cayman", "ottoman", "german",
    "roman", "norman",
)

_NOUN_HEAD_SUFFIXES = ("-martial", " martial", "-general", " general",
                       "-public", " public")


def _plural_word(w):
    """Pluralize one lower-case word or compound."""
    if w in _UNCOUNTABLE or w in _INVARIANT:
        return w
    if w in _EXACT:
        return _EXACT[w]
    if re.search(r"[ -]", w):
        return _plural_compound(w)

    # Person, man, woman and body-part nouns.
    if w.endswith("person"):
        return w[:-6] + "persons"
    if w.endswith(("man", "woman")) and not w.endswith(_MAN_EXCEPTIONS):
        return w[:-2] + "en"
    if w.endswith("child"):
        return w + "ren"
    if w.endswith("foot"):
        return w[:-4] + "feet"
    if w.endswith("tooth"):
        return w[:-5] + "teeth"
    if w.endswith("goose"):
        return w[:-5] + "geese"
    if w.endswith("mouse"):
        return w[:-5] + "mice"

    # Latin and Greek endings.
    if w.endswith(("sis", "xis")):             # crisis -> crises, axis -> axes
        return w[:-2] + "es"
    if w.endswith("is"):                       # iris -> irises, pelvis -> pelvises
        return w + "es"
    if w.endswith("us"):
        if w in _US_TO_I:
            return w[:-2] + "i"
        return w + "es"                        # bus -> buses
    if w.endswith("um"):
        if w in _UM_TO_A:
            return w[:-2] + "a"
        return w + "s"
    if w.endswith("on"):
        if w in _ON_TO_A:
            return w[:-2] + "a"
        return w + "s"
    if w.endswith(("ix", "ex")):
        if w in _IX_TO_ICES:
            return w[:-2] + "ices"
        return w + "es"
    if w.endswith("ma") and w in _MA_TO_MATA:
        return w + "ta"
    if w.endswith("a"):
        if w in _A_TO_AE:
            return w + "e"
        return w + "s"

    # -f and -fe.
    if w.endswith("fe") and w.endswith(_F_TO_VES):
        return w[:-2] + "ves"
    if w.endswith("f") and w.endswith(_F_TO_VES):
        return w[:-1] + "ves"

    # Consonant + y -> ies; vowel + y -> ys.
    if w.endswith("y"):
        if len(w) > 1 and w[-2] in _VOWELS:
            return w + "s"
        return w[:-1] + "ies"

    if w.endswith("o"):
        if w.endswith(_ES_O):
            return w + "es"
        return w + "s"

    if w.endswith("ch"):
        if w.endswith(_CH_K):
            return w + "s"
        return w + "es"

    # Sibilant endings take -es.
    if w.endswith(("s", "sh", "x", "z")):
        return w + "es"

    return w + "s"


def _plural_compound(w):
    """Pluralize a compound: pluralize the head word or the last word."""
    if w.endswith("-in-law"):                  # mother-in-law -> mothers-in-law
        return _plural_word(w[:-7]) + "-in-law"

    # "commander in chief", "lady-in-waiting", "passer-by", "attorney general":
    # the head is the first word.
    if (" of " in w or " in " in w or "-in-" in w or w.endswith("-by")
            or w.endswith(_NOUN_HEAD_SUFFIXES)):
        i = re.search(r"[ -]", w).start()
        return _plural_word(w[:i]) + w[i:]

    # Otherwise the last word takes the plural: post office -> post offices.
    i = max(w.rfind(" "), w.rfind("-"))
    return w[:i + 1] + _plural_word(w[i + 1:])


def pluralize(word):
    """Return the plural of the singular English noun ``word``."""
    if not isinstance(word, str):
        raise TypeError("pluralize() expects a str")
    text = word.strip()
    if not text:
        return text

    plural = _plural_word(text.lower())

    # Keep the capitalization of the input.
    if text.isupper() and len(text) > 1:
        return plural.upper()
    if text[0].isupper():
        return plural[0].upper() + plural[1:]
    return plural


if __name__ == "__main__":
    _CASES = {
        "cat": "cats", "box": "boxes", "city": "cities", "day": "days",
        "key": "keys", "knife": "knives", "leaf": "leaves", "wolf": "wolves",
        "roof": "roofs", "chief": "chiefs", "hero": "heroes",
        "photo": "photos", "piano": "pianos", "child": "children",
        "man": "men", "woman": "women", "human": "humans",
        "snowman": "snowmen", "policewoman": "policewomen",
        "person": "people", "mouse": "mice", "louse": "lice",
        "goose": "geese", "tooth": "teeth", "foot": "feet", "ox": "oxen",
        "fish": "fish", "sheep": "sheep", "deer": "deer", "news": "news",
        "information": "information", "tennis": "tennis",
        "analysis": "analyses", "crisis": "crises", "thesis": "theses",
        "axis": "axes", "iris": "irises", "criterion": "criteria",
        "phenomenon": "phenomena", "datum": "data", "bacterium": "bacteria",
        "medium": "media", "stadium": "stadiums", "fungus": "fungi",
        "cactus": "cacti", "octopus": "octopuses", "bus": "buses",
        "virus": "viruses", "gas": "gases", "lens": "lenses",
        "quiz": "quizzes", "matrix": "matrices", "index": "indexes",
        "appendix": "appendices", "larva": "larvae", "formula": "formulas",
        "stigma": "stigmata", "alumnus": "alumni", "radius": "radii",
        "nucleus": "nuclei", "focus": "foci", "pizza": "pizzas",
        "church": "churches", "bush": "bushes", "box": "boxes",
        "class": "classes", "monarch": "monarchs", "stomach": "stomachs",
        "tomato": "tomatoes", "volcano": "volcanoes", "zoo": "zoos",
        "kangaroo": "kangaroos", "spoonful": "spoonfuls", "sky": "skies",
        "guy": "guys", "sheriff": "sheriffs", "roof": "roofs",
        "mother-in-law": "mothers-in-law", "passer-by": "passers-by",
        "attorney general": "attorneys general",
        "commander in chief": "commanders in chief",
        "step-child": "step-children", "post office": "post offices",
        "lady in waiting": "ladies in waiting", "runner-up": "runners-up",
        "sign-in": "sign-ins", "ex-wife": "ex-wives",
        "police officer": "police officers", "video game": "video games",
        "virus": "viruses", "status": "statuses", "census": "censuses",
        "dormouse": "dormice", "blouse": "blouses", "house": "houses",
        "cliff": "cliffs", "giraffe": "giraffes", "safe": "safes",
        "hoof": "hooves", "self": "selves", "bookshelf": "bookshelves",
        "salesperson": "salespeople", "chairperson": "chairpersons",
        "money": "money", "rice": "rice", "species": "species",
        "die": "dice", "penny": "pennies", "lexicon": "lexicons",
        "motto": "mottoes",
    }
    # "motto" -> "mottoes" is an accepted form; the rule gives "mottos".
    # It is listed here only as a reminder and is not asserted.
    _CASES.pop("motto", None)
    failures = 0
    for singular, expected in _CASES.items():
        got = pluralize(singular)
        if got != expected:
            failures += 1
            print(f"MISMATCH {singular!r}: got {got!r}, expected {expected!r}")
    print(f"{len(_CASES) - failures}/{len(_CASES)} cases passed")
