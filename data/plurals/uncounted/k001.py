"""English noun plurals for lower-case input.

Python rewrite of the plural() function of pluralize 8.0.0.

The MIT License (MIT)

Copyright (c) 2013 Blake Embrey (hello@blakeembrey.com)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
import re

# Words whose plural has to be looked up, written as "singular:plural".
_SPECIAL = dict(entry.split(":") for entry in """
i:we me:us he:they she:they them:them this:these that:those is:are was:were
has:have myself:ourselves yourself:yourselves itself:themselves
herself:themselves himself:themselves themself:themselves
ox:oxen die:dice yes:yeses quiz:quizzes passerby:passersby looey:looies
foot:feet goose:geese tooth:teeth thief:thieves genus:genera viscus:viscera
axe:axes pickaxe:pickaxes eave:eaves carve:carves valve:valves groove:grooves
human:humans proof:proofs
echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes
torpedo:torpedoes
stigma:stigmata stoma:stomata dogma:dogmata lemma:lemmata schema:schemata
anathema:anathemata
""".split())

# Words that are returned as they came: mass nouns and known plurals.
_FROZEN = frozenset("""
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
""".split()) | frozenset(_SPECIAL.values())

_VOWELS = "aeiou"


def _stems(text, *tails):
    """Join every stem in text with every tail."""
    return tuple(stem + tail for stem in text.split() for tail in tails)


_INVARIANT_TAILS = (
    "deer", "fish", "sheep", "pox", "measles", "ois", "ous",
    "pokemon", "pokémon", "eaux",
)
_MOUSE_LIKE = re.compile(r"\b(titm|m|l)(?:ice|ouse)\Z", re.ASCII)
_TO_ICES = _stems("matr cod mur sil vert ind append", "ix", "ex")
_HISSING = ("x", "ch", "ss", "sh", "zz")
_F_TAILS = _stems("ar l ea eo oa hoo", "f")
_FE_TAILS = _stems("kni wi li", "fe")
_NEUTER = {
    "um": _stems(
        "agend addend millenni dat extrem bacteri desiderat strat candelabr "
        "errat ov symposi curricul automat quor", "um"),
    "on": _stems(
        "apheli hyperbat periheli asyndet noumen phenomen criteri organ "
        "prolegomen hedr automat", "on"),
}
_ALREADY_A = _stems(
    "agend addend millenni dat extrem bacteri desiderat strat candelabr "
    "errat ov symposi curricul automat quor apheli hyperbat periheli asyndet "
    "noumen phenomen criteri organ prolegomen hedr", "a")
_LATIN_US = _stems(
    "alumn syllab vir radi nucle fung cact stimul termin bacill foc uter loc "
    "strat", "us", "i")


def _before(word, tail_length):
    """Letter just in front of a tail, or an empty string if there is none."""
    return word[-tail_length - 1:-tail_length]


def _is_invariant(word):
    if word.endswith(_INVARIANT_TAILS):
        return True
    # "chinese", "japanese" and the like
    return word.endswith("ese") and _before(word, 3) not in ("", *_VOWELS)


def _keeps_form_in_as(word):
    letter = _before(word, 3)
    if word.endswith("ias"):
        return letter not in ("", "l")
    if word.endswith("las"):
        return letter != "" and letter in _VOWELS
    return word.endswith(("eas", "jas", "zas", "ras", "iam", "uam"))


def _germanic(word):
    """Changed vowels and old-style endings."""
    if word.endswith(("man", "men")):
        return word[:-3] + "men"
    if word.endswith("children"):
        return word
    if word.endswith("child"):
        return word + "ren"
    if word.endswith(("person", "people")):
        return word[:-4] + "ople"
    found = _MOUSE_LIKE.search(word)
    if found:
        return word[:found.end(1)] + "ice"
    return None


def _spelling(word):
    """Ordinary English spelling adjustments."""
    if word.endswith(_TO_ICES):
        return word[:-2] + "ices"
    if word.endswith(_HISSING):
        return word + "es"

    # "journey" stays regular, "money" does not
    if (len(word) >= 5 and word.endswith("ey") and word[-3] in "ln"
            and word[-4] in "ieo" and word[-5] not in "ch"):
        return word[:-2] + "ies"
    if word.endswith("y"):
        if word.endswith("quy") or _before(word, 1) not in ("", *_VOWELS, "y"):
            return word[:-1] + "ies"

    if word.endswith(_FE_TAILS):
        return word[:-2] + "ves"
    if word.endswith(_F_TAILS):
        return word[:-1] + "ves"
    return None


def _classical(word):
    """Latin and Greek endings."""
    if word.endswith("sis"):
        return word[:-3] + "ses"
    for ending, group in _NEUTER.items():
        if word.endswith(group):
            return word[:-len(ending)] + "a"
    if word.endswith(_ALREADY_A):
        return word
    if word.endswith(("hero", "ato", "gro")):
        return word + "es"
    if word.endswith(("seraph", "cherub")):
        return word + "im"
    if word.endswith(("seraphim", "cherubim")):
        return word
    if word.endswith(("alumna", "alga", "vertebra")):
        return word + "e"
    if word.endswith(("alumnae", "algae", "vertebrae")):
        return word
    if word.endswith(_LATIN_US):
        return word[:-2 if word.endswith("us") else -1] + "i"
    return None


def _sibilant(word):
    """Endings built around a final s."""
    if _keeps_form_in_as(word):
        return word
    if word.endswith(("emu", "enu")):
        return word + "s"
    if word.endswith(("emus", "enus")):
        return word
    if word.endswith(("alias", "tlas", "tmas", "gas", "ris")):
        return word + "es"
    if word.endswith("us") and _before(word, 2) not in ("", "a", "o", "u"):
        return word + "es"
    if word.endswith(("axis", "testis")):
        return word[:-2] + "es"
    return None


def pluralize(word):
    """Return the plural of a lower-case English noun."""
    if word in _SPECIAL:
        return _SPECIAL[word]
    if not word or word in _FROZEN or _is_invariant(word):
        return word
    if word == "thou":
        return "you"

    for family in (_germanic, _spelling, _classical, _sibilant):
        result = family(word)
        if result is not None:
            return result

    if word.endswith("s") or not word[-1].isascii():
        return word
    return word + "s"
