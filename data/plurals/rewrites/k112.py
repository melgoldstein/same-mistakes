"""English noun plurals for lower-case words.

The vocabulary and rule behaviour are derived from the JavaScript library
"pluralize" 8.0.0, Copyright (c) 2013 Blake Embrey, MIT License.

Lookup runs in three steps: a dictionary of one-off forms, a set of words that
never change, then a table of word endings in which the first hit wins.
"""

from typing import Callable, NamedTuple, Optional

_ONE_OFF = dict(
    pair.split(":")
    for pair in """
    i:we me:us he:they she:they them:them is:are was:were has:have
    this:these that:those thou:you
    myself:ourselves yourself:yourselves itself:themselves
    herself:themselves himself:themselves themself:themselves
    echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes
    torpedo:torpedoes genus:genera viscus:viscera
    stigma:stigmata stoma:stomata dogma:dogmata lemma:lemmata
    schema:schemata anathema:anathemata
    foot:feet tooth:teeth goose:geese ox:oxen die:dice quiz:quizzes
    axe:axes pickaxe:pickaxes yes:yeses eave:eaves human:humans proof:proofs
    carve:carves valve:valves groove:grooves looey:looies thief:thieves
    passerby:passersby
    """.split()
)

_INVARIANT = frozenset(
    """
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
    """.split()
).union(_ONE_OFF.values())  # words that already are a one-off plural stay put


def _anything(_before: str) -> bool:
    return True


def _other_than(letters: str) -> Callable[[str], bool]:
    """Require a preceding character that is not one of `letters`."""
    return lambda before: before != "" and before not in letters


def _starts_a_word(before: str) -> bool:
    return not (before.isascii() and (before.isalnum() or before == "_"))


class _Family(NamedTuple):
    """Words made of stem + ending, whose plural is stem + plural_ending."""

    stems: str
    endings: tuple
    plural_ending: str
    allows: Callable[[str], bool] = _anything  # test on the character before

    def inflect(self, word: str) -> Optional[str]:
        for stem in self.stems.split() or [""]:
            for ending in self.endings:
                if not word.endswith(stem + ending):
                    continue
                start = len(word) - len(stem) - len(ending)
                if self.allows(word[max(start - 1, 0):start]):
                    return word[:start] + stem + self.plural_ending
        return None


_BARE = ("",)

# Order matters: specific families come before the general ones they overlap.
_FAMILIES = (
    # Unchanged
    _Family("sheep pox ois ous measles fish deer pokemon pok\u00e9mon", _BARE, ""),
    _Family("ese", _BARE, "", _other_than("aeiou")),
    # Germanic leftovers
    _Family("m", ("an", "en"), "en"),
    _Family("eaux", _BARE, ""),
    _Family("child", ("", "ren"), "ren"),
    _Family("pe", ("rson", "ople"), "ople"),
    _Family("m titm l", ("ouse", "ice"), "ice", _starts_a_word),
    # Spelling adjustments
    _Family("matr cod mur sil vert ind append", ("ix", "ex"), "ices"),
    _Family("x ch ss sh zz", _BARE, "es"),
    _Family("il in el en ol on", ("ey",), "ies", _other_than("ch")),
    _Family("qu", ("y",), "ies"),
    _Family("", ("y",), "ies", _other_than("aeiouy")),
    _Family("kni wi li", ("fe",), "ves"),
    _Family("ar l ea eo oa hoo", ("f",), "ves"),
    # Greek, Latin and Hebrew
    _Family("s", ("is",), "es"),
    _Family(
        "apheli hyperbat periheli asyndet noumen phenomen criteri organ"
        " prolegomen hedr automat",
        ("on", "a"),
        "a",
    ),
    _Family(
        "agend addend millenni dat extrem bacteri desiderat strat candelabr"
        " errat ov symposi curricul automat quor",
        ("um", "a"),
        "a",
    ),
    _Family("her at gr", ("o",), "oes"),
    _Family("seraph cherub", ("", "im"), "im"),
    _Family("alumn alg vertebr", ("a", "ae"), "ae"),
    _Family(
        "alumn syllab vir radi nucle fung cact stimul termin bacill foc uter"
        " loc strat",
        ("us", "i"),
        "i",
    ),
    # Words in -s and their neighbours
    _Family("ias", _BARE, "", _other_than("l")),
    _Family("alas elas ilas olas ulas eas jas zas ras iam uam", _BARE, ""),
    _Family("emu enu", ("", "s"), "s"),
    _Family("alias tlas tmas gas ris", _BARE, "es"),
    _Family("us", _BARE, "es", _other_than("aou")),
    _Family("ax test", ("is",), "es"),
)


def pluralize(word: str) -> str:
    """Return the plural of a lower-case English noun."""
    if not word or word in _INVARIANT:
        return word
    if word in _ONE_OFF:
        return _ONE_OFF[word]
    for family in _FAMILIES:
        plural = family.inflect(word)
        if plural is not None:
            return plural
    if word.endswith("s") or not word[-1].isascii():
        return word
    return word + "s"
