"""English noun pluralisation, meant to behave like plural() of the npm
package "pluralize" (8.x), including results that differ from a dictionary
("bias" -> "bias", "german" -> "germen", "waltz" -> "waltzs").

Lookup order: irregular words, uncountable words, then ending rules.
"""

_VOWELS = "aeiou"

# Matched as whole words only.
_IRREGULAR = {
    # pronouns, determiners, verbs
    "i": "we", "me": "us", "he": "they", "she": "they", "them": "them",
    "myself": "ourselves", "yourself": "yourselves",
    "itself": "themselves", "herself": "themselves",
    "himself": "themselves", "themself": "themselves",
    "is": "are", "was": "were", "has": "have",
    "this": "these", "that": "those",
    "my": "our", "its": "their", "his": "their", "her": "their",
    # -o
    "echo": "echoes", "dingo": "dingoes", "volcano": "volcanoes",
    "tornado": "tornadoes", "torpedo": "torpedoes",
    # Latin and Greek
    "genus": "genera", "viscus": "viscera",
    "stigma": "stigmata", "stoma": "stomata", "dogma": "dogmata",
    "lemma": "lemmata", "schema": "schemata", "anathema": "anathemata",
    # others
    "ox": "oxen", "axe": "axes", "die": "dice", "yes": "yeses",
    "foot": "feet", "eave": "eaves", "goose": "geese", "tooth": "teeth",
    "quiz": "quizzes", "human": "humans", "proof": "proofs",
    "carve": "carves", "valve": "valves", "looey": "looies",
    "thief": "thieves", "groove": "grooves", "pickaxe": "pickaxes",
    "passerby": "passersby", "canvas": "canvases",
}
_IRREGULAR_PLURALS = frozenset(_IRREGULAR.values())

_UNCOUNTABLE = frozenset("""
    adulthood advice agenda aid aircraft alcohol ammo analytics anime
    athletics audio bison blood bream buffalo butter carp cash chassis chess
    clothing cod commerce cooperation corps debris diabetes digestion elk
    energy equipment excretion expertise firmware flounder fun gallows
    garbage graffiti hardware headquarters health herpes highjinks homework
    housework information jeans justice kudos labour literature machinery
    mackerel mail manga media mews moose mud music news only personnel pike
    plankton pliers police pollution premises rain research rice salmon
    scissors series sewage shambles shrimp software staff swine tennis
    traffic transportation trout tuna wealth welfare whiting wildebeest
    wildlife you
""".split())

_UNCOUNTABLE_ENDINGS = (
    "pokemon", "pok\u00e9mon", "deer", "fish", "measles", "ois", "ous",
    "pox", "sheep",
)

# (stems, endings that may follow the stem, plural ending); a word matches
# when it ends in stem + ending. Tried in this order.
_STEM_GROUPS = (
    ("matr cod mur sil vert ind append", ("ix", "ex"), "ices"),
    ("apheli hyperbat periheli asyndet noumen phenomen criteri organ "
     "prolegomen hedr automat", ("on", "a"), "a"),
    ("agend addend millenni dat extrem bacteri desiderat strat candelabr "
     "errat ov symposi curricul quor", ("um", "a"), "a"),
    ("seraph cherub", ("im", ""), "im"),
    ("alumn alg vertebr", ("ae", "a"), "ae"),
    ("alumn syllab vir radi nucle fung cact stimul termin bacill foc uter "
     "loc strat", ("us", "i"), "i"),
)
_STEM_GROUPS = tuple(
    (tuple(stems.split()), endings, plural)
    for stems, endings, plural in _STEM_GROUPS
)


def _is_ese(word):
    """chinese, japanese; not cheese."""
    return len(word) > 3 and word.endswith("ese") and word[-4] not in _VOWELS


def _from_stem(word):
    for stems, endings, plural in _STEM_GROUPS:
        for ending in endings:
            if word.endswith(ending):
                base = word[:len(word) - len(ending)]
                if base.endswith(stems):
                    return base + plural
    return None


def _is_mouse_or_louse(word):
    """mouse, louse, titmouse as a separate word; not house, dormouse."""
    for tail in ("titmouse", "mouse", "louse"):
        if word.endswith(tail):
            before = word[:-len(tail)][-1:]
            if not (before == "_" or (before.isascii() and before.isalnum())):
                return True
    return False


def _apply_rules(word):
    ends = word.endswith

    if ends(_UNCOUNTABLE_ENDINGS) or _is_ese(word):
        return word
    if word == "thou":
        return "you"
    if ends(("man", "men")):
        return word[:-2] + "en"
    if ends(("eaux", "children", "people")):
        return word
    if ends("child"):
        return word + "ren"
    if ends("person"):
        return word[:-4] + "ople"
    if _is_mouse_or_louse(word):
        return word[:-4] + "ice"

    # Index-type words must be seen before the general -x rule.
    if ends(("ix", "ex")):
        stemmed = _from_stem(word)
        if stemmed is not None:
            return stemmed
    if ends(("x", "ch", "ss", "sh", "zz")):
        return word + "es"

    # money -> monies, but honey -> honeys, valley -> valleys
    if (len(word) >= 5 and ends("ey") and word[-3] in "ln"
            and word[-4] in "ieo" and word[-5] not in "ch"):
        return word[:-2] + "ies"
    if ends("quy") or (len(word) > 1 and ends("y")
                       and word[-2] not in "aeiouy"):
        return word[:-1] + "ies"

    if ends(("knife", "wife", "life")):
        return word[:-2] + "ves"
    if ends(("arf", "lf", "eaf", "eof", "oaf", "hoof")):
        return word[:-1] + "ves"
    if ends("sis"):
        return word[:-2] + "es"

    if ends(("hero", "ato", "gro")):
        return word + "es"
    stemmed = _from_stem(word)
    if stemmed is not None:
        return stemmed

    if ends(("eas", "jas", "zas", "ras", "iam", "uam")):
        return word
    if len(word) > 3 and ((ends("ias") and word[-4] != "l")
                          or (ends("las") and word[-4] in _VOWELS)):
        return word
    if ends(("emu", "enu")):
        return word + "s"
    if ends(("alias", "tlas", "tmas", "gas", "ris")) or (
            len(word) > 2 and ends("us") and word[-3] not in "aou"):
        return word + "es"
    if ends(("axis", "testis")):
        return word[:-2] + "es"

    if ends("s") or not word[-1].isascii():
        return word
    return word + "s"


def _match_case(original, plural):
    if original == original.lower():
        return plural
    if original == original.upper() and len(original) > 1:
        return plural.upper()
    if original[0].isupper():
        return plural[0].upper() + plural[1:]
    return plural


def pluralize(word):
    """Return the plural of an English noun given in the singular."""
    if not word:
        return word
    lower = word.lower()
    if lower in _IRREGULAR_PLURALS:
        return word
    if lower in _IRREGULAR:
        return _match_case(word, _IRREGULAR[lower])
    if lower in _UNCOUNTABLE:
        return word
    return _match_case(word, _apply_rules(lower))
