"""English pluralization meant to behave like plural() of the npm "pluralize".

Quirks of the original are kept on purpose (money -> monies, virus -> viri,
schema -> schemata, lens -> lens). Input is expected in lower case.
"""

_IRREGULAR = dict(pair.split(":") for pair in """
i:we me:us he:they she:they them:them myself:ourselves yourself:yourselves
itself:themselves herself:themselves himself:themselves themself:themselves
is:are was:were has:have this:these that:those
echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes torpedo:torpedoes
genus:genera viscus:viscera
stigma:stigmata stoma:stomata dogma:dogmata lemma:lemmata schema:schemata
anathema:anathemata
ox:oxen axe:axes die:dice yes:yeses foot:feet eave:eaves goose:geese
tooth:teeth quiz:quizzes human:humans proof:proofs carve:carves valve:valves
looey:looies thief:thieves groove:grooves pickaxe:pickaxes passerby:passersby
thou:you
""".split())
_IRREGULAR_PLURALS = frozenset(_IRREGULAR.values())

# Unchanged when they are the whole word.
_UNCOUNTABLE = frozenset("""
adulthood advice agenda aid aircraft alcohol ammo analytics anime athletics
audio bison blood bream buffalo butter carp cash chassis chess clothing cod
commerce cooperation corps debris diabetes digestion elk energy equipment
excretion expertise firmware flounder fun gallows garbage graffiti hardware
headquarters health herpes highjinks homework housework information jeans
justice kudos labour literature machinery mackerel mail manga media mews moose
mud music news only personnel pike plankton pliers police pollution premises
rain research rice salmon scissors series sewage shambles shrimp software
species staff swine tennis traffic transportation trout tuna wealth welfare
whiting wildebeest wildlife you
""".split())

# Unchanged when the word ends in one of these.
_UNCOUNTABLE_ENDINGS = (
    "pokemon", "pok\u00e9mon", "deer", "fish", "measles", "ois", "ous", "pox",
    "sheep",
)

_VOWELS = "aeiou"


def _family(stems, endings, plural):
    """Map every stem + ending to stem + plural."""
    return {s + e: s + plural for s in stems.split() for e in endings.split()}


# Word ending -> replacement. The longest matching ending wins.
_ENDINGS = {
    **_family("alumn syllab vir radi nucle fung cact stimul termin bacill foc "
              "uter loc strat", "us i", "i"),
    **_family("alumn alg vertebr", "a ae", "ae"),
    **_family("agend addend millenni dat extrem bacteri desiderat strat "
              "candelabr errat ov symposi curricul quor", "um a", "a"),
    **_family("apheli hyperbat periheli asyndet noumen phenomen criteri organ "
              "prolegomen hedr automat", "on a", "a"),
    **_family("matr cod mur sil vert ind append", "ix ex", "ices"),
    **_family("kni wi li", "fe", "ves"),
    **_family("ar l ea eo oa hoo", "f", "ves"),
    **_family("her at gr", "o", "oes"),
    **_family("ax test", "is", "es"),
    "seraph": "seraphim", "seraphim": "seraphim",
    "cherub": "cherubim", "cherubim": "cherubim",
    "person": "people", "people": "people",
    "child": "children", "children": "children",
    "man": "men", "men": "men",
    "eaux": "eaux",
    "sis": "ses",
}
_LONGEST_ENDING = max(map(len, _ENDINGS))

_MICE = {"mouse": "mice", "mice": "mice", "louse": "lice", "lice": "lice",
         "titmouse": "titmice", "titmice": "titmice"}

_ADD_ES = ("x", "ch", "ss", "sh", "zz", "alias", "tlas", "tmas", "gas", "ris")


def _mouse_or_louse(word):
    """Only as a separate word: field-mouse, but not blouse or dormouse."""
    start = len(word)
    while start and (word[start - 1].isascii()
                     and (word[start - 1].isalnum() or word[start - 1] == "_")):
        start -= 1
    plural = _MICE.get(word[start:])
    return None if plural is None else word[:start] + plural


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word or word in _IRREGULAR_PLURALS:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCOUNTABLE or word.endswith(_UNCOUNTABLE_ENDINGS):
        return word
    # japanese, but not cheese
    if word.endswith("ese") and len(word) > 3 and word[-4] not in _VOWELS:
        return word

    mice = _mouse_or_louse(word)
    if mice is not None:
        return mice

    for size in range(min(_LONGEST_ENDING, len(word)), 0, -1):
        plural = _ENDINGS.get(word[-size:])
        if plural is not None:
            return word[:-size] + plural

    if word.endswith("y") and len(word) > 1:
        if word[-2] not in "aeiouy" or word.endswith("quy"):
            return word[:-1] + "ies"
        # money -> monies, but honey -> honeys
        if (len(word) > 4 and word.endswith(("ley", "ney"))
                and word[-4] in "ieo" and word[-5] not in "ch"):
            return word[:-2] + "ies"

    if word.endswith(_ADD_ES):
        return word + "es"
    if word.endswith("us") and len(word) > 2 and word[-3] not in "aou":
        # emus and menus are already plural
        return word if word.endswith(("emus", "enus")) else word + "es"

    # Other words in -s, and words ending in a non-ASCII letter, stay as is.
    if word.endswith("s") or not word[-1].isascii():
        return word
    return word + "s"
