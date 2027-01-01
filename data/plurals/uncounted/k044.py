"""English plurals for lower-case nouns.

The final letter of a noun selects a small handler, and the handler decides
from the letters before it how the ending changes.

The behaviour and the vocabulary are ported from the JavaScript package
"pluralize" 8.0.0, which is distributed under this licence (MIT):

Copyright (c) 2013 Blake Embrey (hello@blakeembrey.com). Permission is hereby
granted, free of charge, to any person obtaining a copy of this software and
associated documentation files (the "Software"), to deal in the Software
without restriction, including without limitation the rights to use, copy,
modify, merge, publish, distribute, sublicense, and/or sell copies of the
Software, and to permit persons to whom the Software is furnished to do so,
subject to the following conditions: The above copyright notice and this
permission notice shall be included in all copies or substantial portions of
the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO
EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES
OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
DEALINGS IN THE SOFTWARE.
"""

from string import ascii_letters, digits

__all__ = ["pluralize"]


def _pairs(text):
    return dict(entry.split(":") for entry in text.split())


def _endings(roots, *tails):
    return tuple(root + tail for root in roots.split() for tail in tails)


# Whole words with a plural of their own.
_SPECIAL = _pairs("""
    i:we me:us he:they she:they them:them this:these that:those thou:you
    is:are was:were has:have myself:ourselves yourself:yourselves
    itself:themselves herself:themselves himself:themselves
    themself:themselves
    ox:oxen foot:feet tooth:teeth goose:geese die:dice thief:thieves
    quiz:quizzes yes:yeses looey:looies passerby:passersby
    axe:axes pickaxe:pickaxes eave:eaves carve:carves valve:valves
    groove:grooves human:humans proof:proofs
    echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes
    torpedo:torpedoes genus:genera viscus:viscera
    stigma:stigmata stoma:stomata dogma:dogmata lemma:lemmata
    schema:schemata anathema:anathemata
""")

# Whole words that never change; the plurals above belong to them as well.
_FIXED = (frozenset(_SPECIAL.values()) - {"you"}) | frozenset("""
    aircraft bison bream buffalo carp cod elk flounder mackerel moose pike
    salmon shrimp swine trout tuna whiting wildebeest wildlife plankton
    adulthood advice agenda aid alcohol ammo blood butter cash clothing
    commerce cooperation digestion energy equipment excretion expertise fun
    garbage health homework housework information justice labour literature
    machinery mail mud personnel police pollution rain research rice sewage
    staff traffic transportation wealth welfare
    firmware hardware software
    analytics anime athletics audio chess graffiti manga media music news
    tennis
    chassis corps debris diabetes gallows headquarters herpes highjinks jeans
    kudos mews pliers premises scissors series shambles species
    only you
""".split())

_FIXED_TAILS = ("deer", "fish", "sheep", "pox", "measles", "ois", "ous",
                "pokemon", "pok\u00e9mon")

_LATIN_US = ("alumn bacill cact foc fung loc nucle radi stimul strat syllab "
             "termin uter vir")
_LATIN_UM = ("addend agend automat bacteri candelabr curricul dat desiderat "
             "errat extrem millenni ov quor strat symposi")
_GREEK_ON = ("apheli asyndet automat criteri hedr hyperbat noumen organ "
             "periheli phenomen prolegomen")

_US = _endings(_LATIN_US, "us")
_I = _endings(_LATIN_US, "i")
_UM = _endings(_LATIN_UM, "um")
_ON = _endings(_GREEK_ON, "on")
_NEUTER_A = _endings(_LATIN_UM + " " + _GREEK_ON, "a")
_FEMININE_A = _endings("alg alumn vertebr", "a")
_ICES = _endings("append cod ind matr mur sil vert", "ix", "ex")

_VOWELS = frozenset("aeiou")
_WORD_CHARS = frozenset(ascii_letters + digits + "_")


def _swap(noun, count, ending):
    """Drop the last count letters and attach ending."""
    return noun[:len(noun) - count] + ending


def _before(noun, tail):
    """The letter in front of tail, or '' if noun lacks tail or that letter."""
    return noun[-len(tail) - 1] if (
        len(noun) > len(tail) and noun.endswith(tail)) else ""


def _final_a(noun):
    if noun.endswith(_NEUTER_A):
        return noun
    return noun + ("e" if noun.endswith(_FEMININE_A) else "s")


def _final_b(noun):
    return noun + ("im" if noun.endswith("cherub") else "s")


def _final_d(noun):
    return noun + ("ren" if noun.endswith("child") else "s")


def _is_rodent_or_louse(noun, tail):
    for animal in ("titm", "m", "l"):
        if noun.endswith(animal + tail):
            # Only a word of its own counts: "field mouse", not "dormouse".
            if _before(noun, animal + tail) not in _WORD_CHARS:
                return True
    return False


def _final_e(noun):
    if noun.endswith(("people", "algae", "alumnae", "vertebrae")):
        return noun
    if _is_rodent_or_louse(noun, "ice"):
        return noun
    if _is_rodent_or_louse(noun, "ouse"):
        return _swap(noun, 4, "ice")
    if noun.endswith(("knife", "life", "wife")):
        return _swap(noun, 2, "ves")
    return noun + "s"


def _final_f(noun):
    if noun.endswith(("arf", "eaf", "eof", "hoof", "lf", "oaf")):
        return _swap(noun, 1, "ves")
    return noun + "s"


def _final_h(noun):
    if noun.endswith("seraph"):
        return noun + "im"
    return noun + ("es" if noun.endswith(("ch", "sh")) else "s")


def _final_i(noun):
    return noun if noun.endswith(_I) else noun + "s"


def _final_m(noun):
    if noun.endswith(_UM):
        return _swap(noun, 2, "a")
    if noun.endswith(("cherubim", "seraphim", "iam", "uam")):
        return noun
    return noun + "s"


def _final_n(noun):
    if noun.endswith(("man", "men")):
        return _swap(noun, 2, "en")
    if noun.endswith("children"):
        return noun
    if noun.endswith("person"):
        return _swap(noun, 4, "ople")
    return _swap(noun, 2, "a") if noun.endswith(_ON) else noun + "s"


def _final_o(noun):
    return noun + ("es" if noun.endswith(("ato", "gro", "hero")) else "s")


def _final_s(noun):
    if noun.endswith("ss"):
        return noun + "es"
    if noun.endswith(("sis", "axis", "testis")):
        return _swap(noun, 2, "es")
    if noun.endswith(_US):
        return _swap(noun, 2, "i")
    if noun.endswith(("emus", "enus")):
        return noun
    if noun.endswith(("alias", "gas", "ris", "tlas", "tmas")):
        return noun + "es"
    lead = _before(noun, "us")
    return noun + "es" if lead and lead not in "aou" else noun


def _final_x(noun):
    if noun.endswith("eaux"):
        return noun
    return _swap(noun, 2, "ices") if noun.endswith(_ICES) else noun + "es"


def _final_y(noun):
    stem = noun[:-1]
    if stem.endswith("e"):
        core = stem[-4:-1]
        if (len(core) == 3 and core[0] not in "ch"
                and core[1] in "eio" and core[2] in "ln"):
            return _swap(noun, 2, "ies")
        return noun + "s"
    if stem.endswith("qu") or (stem and stem[-1] not in "aeiouy"):
        return stem + "ies"
    return noun + "s"


def _final_z(noun):
    return noun + ("es" if noun.endswith("zz") else "s")


_BY_FINAL_LETTER = {
    "a": _final_a, "b": _final_b, "d": _final_d, "e": _final_e,
    "f": _final_f, "h": _final_h, "i": _final_i, "m": _final_m,
    "n": _final_n, "o": _final_o, "s": _final_s, "x": _final_x,
    "y": _final_y, "z": _final_z,
}


def pluralize(word):
    """Return the plural of an English noun given in lower case."""
    if not word or word in _FIXED:
        return word
    if word in _SPECIAL:
        return _SPECIAL[word]
    if word.endswith(_FIXED_TAILS):
        return word
    lead = _before(word, "ese")
    if lead and lead not in _VOWELS:
        return word
    if not word[-1].isascii():
        return word
    handler = _BY_FINAL_LETTER.get(word[-1])
    return handler(word) if handler else word + "s"
