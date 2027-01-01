"""English noun pluralization, meant to match pluralize.plural() from npm.

pluralize(word) takes a singular, lower-case noun. Some results are not what a
dictionary gives (german -> germen, lens -> lens, schema -> schemata). They are
deliberate: they follow the npm package's behaviour. To deviate from it, add
the word to IRREGULAR, which is looked up first.
"""

__all__ = ["pluralize"]

IRREGULAR = {
    # pronouns, determiners and verbs
    "i": "we", "me": "us", "he": "they", "she": "they", "them": "them",
    "myself": "ourselves", "yourself": "yourselves",
    "itself": "themselves", "herself": "themselves",
    "himself": "themselves", "themself": "themselves",
    "is": "are", "was": "were", "has": "have",
    "this": "these", "that": "those", "thou": "you",
    "my": "our", "its": "their", "his": "their", "her": "their",
    # -o
    "echo": "echoes", "dingo": "dingoes", "volcano": "volcanoes",
    "tornado": "tornadoes", "torpedo": "torpedoes",
    # Latin and Greek
    "genus": "genera", "viscus": "viscera",
    "stigma": "stigmata", "stoma": "stomata", "dogma": "dogmata",
    "lemma": "lemmata", "schema": "schemata", "anathema": "anathemata",
    # others
    "ox": "oxen", "axe": "axes", "pickaxe": "pickaxes", "die": "dice",
    "yes": "yeses", "foot": "feet", "goose": "geese", "tooth": "teeth",
    "quiz": "quizzes", "human": "humans", "proof": "proofs",
    "eave": "eaves", "carve": "carves", "valve": "valves",
    "groove": "grooves", "thief": "thieves", "looey": "looies",
    "passerby": "passersby", "canvas": "canvases",
}
_IRREGULAR_PLURALS = frozenset(IRREGULAR.values())

UNCOUNTABLE = frozenset("""
    adulthood advice agenda aid aircraft alcohol ammo analytics anime athletics
    audio bison blood bream buffalo butter carp cash chassis chess clothing cod
    commerce cooperation corps debris diabetes digestion elk energy equipment
    excretion expertise firmware flounder fun gallows garbage graffiti hardware
    headquarters health herpes highjinks homework housework information jeans
    justice kudos labour literature machinery mackerel mail manga media mews
    moose mud music news only personnel pike plankton pliers police pollution
    premises rain research rice salmon scissors series sewage shambles shrimp
    software species staff swine tennis traffic transportation trout tuna
    wealth welfare whiting wildebeest wildlife you
""".split())

_INVARIANT_ENDINGS = ("pokemon", "pok\u00e9mon", "deer", "fish", "measles",
                      "ois", "ous", "pox", "sheep", "eaux")

_VOWELS = "aeiou"


def _table(stems, singular_endings, plural_ending):
    """Return (singular suffixes, characters to drop, plural ending) rows."""
    stems = stems.split()
    return [(tuple(stem + end for stem in stems), len(end), plural_ending)
            for end in singular_endings]


# Suffix replacements, first match wins. Endings which are already plural are
# listed too, so that such words come back unchanged.
_CLASSICAL = (
    _table("matr cod mur sil vert ind append", ("ix", "ex"), "ices")
    + _table("kni wi li", ("fe",), "ves")
    + _table("ar l ea eo oa hoo", ("f",), "ves")
    + _table("s", ("is",), "es")
    + _table("apheli hyperbat periheli asyndet noumen phenomen criteri organ "
             "prolegomen hedr automat", ("on", "a"), "a")
    + _table("agend addend millenni dat extrem bacteri desiderat strat "
             "candelabr errat ov symposi curricul quor", ("um", "a"), "a")
    + _table("her at gr", ("o",), "oes")
    + _table("seraph cherub", ("im", ""), "im")
    + _table("alumn alg vertebr", ("ae", "a"), "ae")
    + _table("alumn syllab vir radi nucle fung cact stimul termin bacill foc "
             "uter loc strat", ("us", "i"), "i")
)


def _is_mouse_or_louse(word):
    """True for the whole word only: not for dormouse, blouse or spouse."""
    start = len(word)
    while start and (word[start - 1].isalnum() or word[start - 1] == "_"):
        start -= 1
    return word[start:] in ("mouse", "titmouse", "louse",
                            "mice", "titmice", "lice")


def _y_becomes_ies(word):
    if word.endswith("quy"):
        return True
    return len(word) > 1 and word[-1] == "y" and word[-2] not in "aeiouy"


def _ey_becomes_ies(word):
    """money -> monies, but honey -> honeys and valley -> valleys."""
    return (len(word) >= 5 and word.endswith("ey") and word[-3] in "ln"
            and word[-4] in "ieo" and word[-5] not in "ch")


def _s_word_is_invariant(word):
    """bias, pancreas, ... stay as they are."""
    if word.endswith("ias"):
        return len(word) > 3 and word[-4] != "l"
    if word.endswith("las"):
        return len(word) > 3 and word[-4] in _VOWELS
    return word.endswith(("eas", "jas", "zas", "ras", "iam", "uam"))


def _us_takes_es(word):
    return len(word) > 2 and word.endswith("us") and word[-3] not in "aou"


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word or word in _IRREGULAR_PLURALS:
        return word
    if word in IRREGULAR:
        return IRREGULAR[word]
    if word in UNCOUNTABLE or word.endswith(_INVARIANT_ENDINGS):
        return word
    if len(word) > 3 and word.endswith("ese") and word[-4] not in _VOWELS:
        return word  # japanese

    if word.endswith(("man", "men")):
        return word[:-2] + "en"
    if word.endswith("child"):
        return word + "ren"
    if word.endswith(("children", "people")):
        return word
    if word.endswith("person"):
        return word[:-4] + "ople"
    if _is_mouse_or_louse(word):
        return word if word.endswith("ice") else word[:-4] + "ice"

    for suffixes, drop, ending in _CLASSICAL:
        if word.endswith(suffixes):
            return word[:len(word) - drop] + ending

    if word.endswith(("x", "ch", "ss", "sh", "zz")):
        return word + "es"
    if _ey_becomes_ies(word):
        return word[:-2] + "ies"
    if _y_becomes_ies(word):
        return word[:-1] + "ies"
    if _s_word_is_invariant(word):
        return word
    if word.endswith(("alias", "tlas", "tmas", "gas", "ris")) or _us_takes_es(word):
        return word + "es"
    if word.endswith(("axis", "testis")):
        return word[:-2] + "es"
    if word.endswith("s") or ord(word[-1]) > 127:
        return word
    return word + "s"
