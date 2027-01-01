"""English noun pluralisation, meant to give the results of pluralize.plural()
from the npm package "pluralize", oddities included (stomach -> stomaches,
lens -> lens, german -> germen).

pluralize(word) expects a lower-case singular noun. A word that is already
plural is normally returned unchanged.
"""

_UNCOUNTABLE = frozenset("""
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

# These match whole words only: "ox" is here, "musk-ox" is not covered.
_IRREGULAR = dict(pair.split(":") for pair in """
    i:we thou:you me:us he:they she:they them:them myself:ourselves
    yourself:yourselves itself:themselves herself:themselves
    himself:themselves themself:themselves is:are was:were has:have
    this:these that:those
    echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes
    torpedo:torpedoes
    genus:genera viscus:viscera
    stigma:stigmata stoma:stomata dogma:dogmata lemma:lemmata
    schema:schemata anathema:anathemata
    ox:oxen axe:axes pickaxe:pickaxes die:dice yes:yeses foot:feet
    goose:geese tooth:teeth quiz:quizzes thief:thieves looey:looies
    passerby:passersby canvas:canvases human:humans proof:proofs
    eave:eaves carve:carves valve:valves groove:grooves
""".split())
_IRREGULAR_PLURALS = frozenset(_IRREGULAR.values())

# Word endings that never change.
_INVARIANT_ENDINGS = ("pokemon", "pok\u00e9mon", "deer", "fish", "measles",
                      "ois", "ous", "pox", "sheep", "eaux")


def _forms(stems, *endings):
    return tuple(stem + end for stem in stems.split() for end in endings)


# (endings to look for, characters to cut, text to add). The listed plurals
# (cacti, data, ...) are matched too, so that they stay as they are.
_LATIN_GREEK = []
for _stems, _singular, _plural in (
    ("matr cod mur sil vert ind append", "ix", "ices"),
    ("matr cod mur sil vert ind append", "ex", "ices"),
    ("apheli hyperbat periheli asyndet noumen phenomen criteri organ "
     "prolegomen hedr automat", "on", "a"),
    ("agend addend millenni dat extrem bacteri desiderat strat candelabr "
     "errat ov symposi curricul quor", "um", "a"),
    ("seraph cherub", "", "im"),
    ("alumn alg vertebr", "a", "ae"),
    ("alumn syllab vir radi nucle fung cact stimul termin bacill foc uter "
     "loc strat", "us", "i"),
):
    _LATIN_GREEK.append((_forms(_stems, _singular), len(_singular), _plural))
    if _plural != "ices":
        _LATIN_GREEK.append((_forms(_stems, _plural), 0, ""))

_VOWELS = "aeiou"


def _swap(word, cut, add):
    return word[:len(word) - cut] + add


def _before(word, ending):
    """The character in front of `ending`, or "" if there is none."""
    return word[-len(ending) - 1:-len(ending)]


def _is_mouse_or_louse(word):
    # Only as a separate word: "field mouse" yes, "dormouse" and "blouse" no.
    for name in ("mouse", "titmouse", "louse"):
        if word.endswith(name):
            prev = _before(word, name)
            if not (prev == "_" or (prev.isascii() and prev.isalnum())):
                return True
    return False


def _plural_in_y(word):
    """Plural of a word in -y, or None if it only takes -s."""
    prev = word[-2:-1]
    if prev and (prev not in _VOWELS + "y" or word.endswith("quy")):
        return _swap(word, 1, "ies")
    # money -> monies, but honey -> honeys
    if (len(word) >= 5 and prev == "e" and word[-3] in "ln"
            and word[-4] in "ieo" and word[-5] not in "ch"):
        return _swap(word, 2, "ies")
    return None


def _plural_in_s(word):
    """Plural of a word in a single -s."""
    if word.endswith("sis"):
        return _swap(word, 2, "es")
    if word.endswith(("axis", "testis")):
        return _swap(word, 2, "es")
    if word.endswith(("alias", "tlas", "tmas", "gas", "ris")):
        return word + "es"
    if word.endswith("us") and _before(word, "us") not in ("", "a", "o", "u"):
        return word + "es"
    return word


def pluralize(word):
    """Return the plural of a lower-case English singular noun."""
    if not word or word in _UNCOUNTABLE or word in _IRREGULAR_PLURALS:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]

    if word.endswith(_INVARIANT_ENDINGS):
        return word
    if word.endswith("ese") and _before(word, "ese") not in ("", *_VOWELS):
        return word                                 # japanese, diocese

    if word.endswith("man"):
        return _swap(word, 2, "en")
    if word.endswith(("men", "children", "people")):
        return word
    if word.endswith("child"):
        return word + "ren"
    if word.endswith("person"):
        return _swap(word, 4, "ople")
    if _is_mouse_or_louse(word):
        return _swap(word, 4, "ice")

    for endings, cut, add in _LATIN_GREEK:
        if word.endswith(endings):
            return _swap(word, cut, add)

    if word.endswith(("x", "ch", "ss", "sh", "zz")):
        return word + "es"
    if word.endswith("y"):
        return _plural_in_y(word) or word + "s"
    if word.endswith(("knife", "wife", "life")):
        return _swap(word, 2, "ves")
    if word.endswith(("arf", "lf", "eaf", "eof", "oaf", "hoof")):
        return _swap(word, 1, "ves")
    if word.endswith(("hero", "ato", "gro")):
        return word + "es"
    if word.endswith("s"):
        return _plural_in_s(word)
    if word.endswith(("iam", "uam")) or not word[-1].isascii():
        return word
    return word + "s"
