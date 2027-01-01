"""English noun plurals for lower-case input.

A Python reimplementation of the plural() behaviour of pluralize 8.0.0.
The original library's licence notice follows.

The MIT License (MIT)

Copyright (c) 2013 Blake Embrey (hello@blakeembrey.com)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
"""

from itertools import product
from string import ascii_letters, digits

_VOWELS = frozenset("aeiou")
_WORD_CHARS = frozenset(ascii_letters + digits + "_")

# Words with a plural of their own, written as singular:plural.
_SPECIAL = dict(pair.split(":") for pair in """
    i:we me:us he:they she:they them:them thou:you
    myself:ourselves yourself:yourselves itself:themselves
    herself:themselves himself:themselves themself:themselves
    is:are was:were has:have this:these that:those yes:yeses
    echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes
    torpedo:torpedoes genus:genera viscus:viscera
    stigma:stigmata stoma:stomata dogma:dogmata lemma:lemmata
    schema:schemata anathema:anathemata
    ox:oxen axe:axes die:dice foot:feet goose:geese tooth:teeth
    eave:eaves quiz:quizzes human:humans proof:proofs carve:carves
    valve:valves looey:looies thief:thieves groove:grooves
    pickaxe:pickaxes passerby:passersby
""".split())

# Words returned untouched: the mass nouns, then every special plural.
_FROZEN = frozenset("""
    adulthood advice agenda aid aircraft alcohol ammo analytics anime
    athletics audio bison blood bream buffalo butter carp cash chassis
    chess clothing cod commerce cooperation corps debris diabetes
    digestion elk energy equipment excretion expertise firmware flounder
    fun gallows garbage graffiti hardware headquarters health herpes
    highjinks homework housework information jeans justice kudos labour
    literature machinery mackerel mail manga media mews moose mud music
    news only personnel pike plankton pliers police pollution premises
    rain research rice salmon scissors series sewage shambles shrimp
    software species staff swine tennis traffic transportation trout tuna
    wealth welfare whiting wildebeest wildlife you
""".split()) | frozenset(_SPECIAL.values())

_INVARIANT_TAILS = (
    "deer", "fish", "measles", "ois", "ous", "pox", "sheep",
    "pokemon", "pokémon",
)


def _endings(*parts):
    """Spell out every suffix made by picking one option from each part."""
    return tuple("".join(choice) for choice in product(*parts))


def _stems(names, *tails):
    return _endings(names.split(), tails)


_LATIN_US = ("alumn syllab vir radi nucle fung cact stimul termin bacill "
             "foc uter loc strat")
_LATIN_UM = ("agend addend millenni dat extrem bacteri desiderat strat "
             "candelabr errat ov symposi curricul automat quor")
_GREEK_ON = ("apheli hyperbat periheli asyndet noumen phenomen criteri "
             "organ prolegomen hedr automat")

# (suffixes, letters to drop, text to add); the first hit decides.
_SWAPS = (
    (("knife", "wife", "life"), 2, "ves"),
    (_stems("ar l ea eo oa hoo", "f"), 1, "ves"),
    (("sis",), 2, "es"),
    (_stems(_GREEK_ON, "a"), 0, ""),
    (_stems(_GREEK_ON, "on"), 2, "a"),
    (_stems(_LATIN_UM, "a"), 0, ""),
    (_stems(_LATIN_UM, "um"), 2, "a"),
    (("hero", "ato", "gro"), 0, "es"),
    (("seraph", "cherub"), 0, "im"),
    (("seraphim", "cherubim"), 0, ""),
    (_stems("alumn alg vertebr", "a"), 0, "e"),
    (_stems("alumn alg vertebr", "ae"), 0, ""),
    (_stems(_LATIN_US, "us"), 2, "i"),
    (_stems(_LATIN_US, "i"), 0, ""),
)


def _swapped_ending(noun):
    for suffixes, drop, extra in _SWAPS:
        if noun.endswith(suffixes):
            return noun[:len(noun) - drop] + extra
    return None


def _follows(noun, suffix, allowed=None, barred=""):
    """True if noun ends in suffix and the letter before it qualifies."""
    if len(noun) <= len(suffix) or not noun.endswith(suffix):
        return False
    before = noun[-len(suffix) - 1]
    return before not in barred and (allowed is None or before in allowed)


def _is_invariant(noun):
    return (noun in _FROZEN
            or noun.endswith(_INVARIANT_TAILS)
            or _follows(noun, "ese", barred=_VOWELS))


def _compound(noun):
    """Endings where a whole final element changes."""
    if noun.endswith(("man", "men")):
        return noun[:-3] + "men"
    if noun.endswith("eaux"):
        return noun
    if noun.endswith("child"):
        return noun + "ren"
    if noun.endswith("children"):
        return noun
    if noun.endswith(("person", "people")):
        return noun[:-4] + "ople"
    return None


def _mouse_or_louse(noun):
    """mouse, titmouse and louse, only where they begin a word."""
    for tail in ("ice", "ouse"):
        if not noun.endswith(tail):
            continue
        onset = noun[:-len(tail)]
        for head in ("titm", "m", "l"):
            if onset.endswith(head):
                earlier = onset[:-len(head)]
                if not earlier or earlier[-1] not in _WORD_CHARS:
                    return onset + "ice"
    return None


def _index_word(noun):
    """matrix, index and their relatives."""
    if noun.endswith(_endings(
            ("matr", "cod", "mur", "sil", "vert", "ind", "append"),
            ("ix", "ex"))):
        return noun[:-2] + "ices"
    return None


def _hissing(noun):
    if noun.endswith(("x", "ch", "ss", "sh", "zz")):
        return noun + "es"
    return None


def _y_word(noun):
    if noun.endswith("ey"):
        stem = noun[:-2]
        if (len(stem) >= 3 and stem[-1] in "ln" and stem[-2] in "ieo"
                and stem[-3] not in "ch"):
            return stem + "ies"
    if noun.endswith("quy") or _follows(noun, "y", barred="aeiouy"):
        return noun[:-1] + "ies"
    return None


def _sibilant_or_default(noun):
    if (_follows(noun, "ias", barred="l")
            or _follows(noun, "las", allowed=_VOWELS)
            or _follows(noun, "as", allowed="ejzr")
            or noun.endswith(("iam", "uam"))):
        return noun
    if noun.endswith(("emu", "enu")):
        return noun + "s"
    if noun.endswith(("emus", "enus")):
        return noun
    if (noun.endswith(("alias", "tlas", "tmas", "gas", "ris"))
            or _follows(noun, "us", barred="aou")):
        return noun + "es"
    if noun.endswith(("axis", "testis")):
        return noun[:-2] + "es"
    if noun.endswith("s") or not noun[-1].isascii():
        return noun
    return noun + "s"


_STEPS = (
    _compound,
    _mouse_or_louse,
    _index_word,
    _hissing,
    _y_word,
    _swapped_ending,
    _sibilant_or_default,
)


def pluralize(word):
    """Return the plural of a lower-case English noun."""
    if word in _FROZEN:
        return word
    if word in _SPECIAL:
        return _SPECIAL[word]
    if not word or _is_invariant(word):
        return word
    for step in _STEPS:
        result = step(word)
        if result is not None:
            return result
