"""Plural forms of English nouns (lower-case input).

The word is first looked up among fixed forms; otherwise its last letter picks
one small function that knows every ending with that letter.

The word lists and spelling rules derive from the JavaScript library
"pluralize" 8.0.0, which is distributed under these terms:

The MIT License (MIT). Copyright (c) 2013 Blake Embrey (hello@blakeembrey.com)

Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in the
Software without restriction, including without limitation the rights to use, copy,
modify, merge, publish, distribute, sublicense, and/or sell copies of the Software,
and to permit persons to whom the Software is furnished to do so, subject to the
following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A
PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT
HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF
CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE
OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
"""

__all__ = ["pluralize"]

_VOWELS = frozenset("aeiou")
_WORD_CHARS = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_")


def _endings(stems, *tails):
    """Every stem joined to every tail, as a tuple for str.endswith."""
    return tuple(stem + tail for stem in stems.split() for tail in tails)


# --- fixed forms -----------------------------------------------------------

_SPECIAL = dict(
    entry.split(":")
    for entry in """
    i:we me:us he:they she:they them:them thou:you this:these that:those
    is:are was:were has:have myself:ourselves yourself:yourselves
    itself:themselves herself:themselves himself:themselves themself:themselves
    ox:oxen foot:feet tooth:teeth goose:geese die:dice thief:thieves
    looey:looies passerby:passersby quiz:quizzes yes:yeses
    axe:axes pickaxe:pickaxes eave:eaves carve:carves valve:valves
    groove:grooves human:humans proof:proofs
    echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes torpedo:torpedoes
    genus:genera viscus:viscera
    stigma:stigmata stoma:stomata dogma:dogmata lemma:lemmata schema:schemata
    anathema:anathemata
    """.split()
)

_INVARIANT = frozenset(
    """
    aircraft bison bream buffalo carp cod elk flounder mackerel moose pike salmon
    shrimp swine trout tuna whiting wildebeest wildlife
    analytics athletics chassis chess corps debris diabetes gallows headquarters
    herpes highjinks jeans kudos mews news pliers premises scissors series
    shambles species tennis
    firmware hardware software homework housework literature research information
    adulthood advice agenda aid alcohol ammo anime audio blood butter cash
    clothing commerce cooperation digestion energy equipment excretion expertise
    fun garbage graffiti health justice labour machinery mail manga media mud
    music only personnel plankton police pollution rain rice sewage staff traffic
    transportation wealth welfare you
    """.split()
)

_FIXED = {
    **_SPECIAL,
    **{form: form for form in _INVARIANT},
    **{form: form for form in _SPECIAL.values()},
}

# --- classical stems -------------------------------------------------------

_UM_STEMS = (
    "agend addend millenni dat extrem bacteri desiderat strat candelabr errat "
    "ov symposi curricul automat quor"
)
_ON_STEMS = (
    "apheli hyperbat periheli asyndet noumen phenomen criteri organ prolegomen "
    "hedr automat"
)
_US_STEMS = (
    "alumn syllab vir radi nucle fung cact stimul termin bacill foc uter loc strat"
)

_LATIN_UM = _endings(_UM_STEMS, "um")
_GREEK_ON = _endings(_ON_STEMS, "on")
_NEUTER_A = _endings(_UM_STEMS + " " + _ON_STEMS, "a")
_LATIN_US = _endings(_US_STEMS, "us")
_LATIN_I = _endings(_US_STEMS, "i")
_LATIN_A = _endings("alumn alg vertebr", "a")
_LATIN_AE = _endings("alumn alg vertebr", "ae")
_LATIN_IX = _endings("matr cod mur sil vert ind append", "ix", "ex")


# --- one function per final letter -----------------------------------------


def _final_a(noun):
    if noun.endswith(_NEUTER_A):
        return noun
    return noun + ("e" if noun.endswith(_LATIN_A) else "s")


def _final_b(noun):
    return noun + ("im" if noun.endswith("cherub") else "s")


def _final_d(noun):
    return noun + ("ren" if noun.endswith("child") else "s")


def _final_e(noun):
    for rodent in ("titmouse", "mouse", "louse", "titmice", "mice", "lice"):
        # Only as a separate word: "field mouse", but not "dormouse".
        if noun.endswith(rodent) and noun[: -len(rodent)][-1:] not in _WORD_CHARS:
            return noun[:-4] + "ice" if rodent.endswith("ouse") else noun
    if noun.endswith(("knife", "wife", "life")):
        return noun[:-2] + "ves"
    if noun.endswith(("people",) + _LATIN_AE):
        return noun
    if noun.endswith("ese") and len(noun) > 3 and noun[-4] not in _VOWELS:
        return noun
    return noun + "s"


def _final_f(noun):
    if noun.endswith(("arf", "lf", "eaf", "eof", "oaf", "hoof")):
        return noun[:-1] + "ves"
    return noun + "s"


def _final_h(noun):
    if noun.endswith("fish"):
        return noun
    if noun.endswith("seraph"):
        return noun + "im"
    return noun + ("es" if noun.endswith(("ch", "sh")) else "s")


def _final_i(noun):
    return noun if noun.endswith(_LATIN_I) else noun + "s"


def _final_m(noun):
    if noun.endswith(_LATIN_UM):
        return noun[:-2] + "a"
    if noun.endswith(("iam", "uam", "seraphim", "cherubim")):
        return noun
    return noun + "s"


def _final_n(noun):
    if noun.endswith(("man", "men")):
        return noun[:-2] + "en"
    if noun.endswith("person"):
        return noun[:-4] + "ople"
    if noun.endswith(_GREEK_ON):
        return noun[:-2] + "a"
    if noun.endswith(("children", "pokemon", "pok\u00e9mon")):
        return noun
    return noun + "s"


def _final_o(noun):
    return noun + ("es" if noun.endswith(("hero", "ato", "gro")) else "s")


def _final_p(noun):
    return noun if noun.endswith("sheep") else noun + "s"


def _final_r(noun):
    return noun if noun.endswith("deer") else noun + "s"


def _final_s(noun):
    if noun.endswith(("sis", "axis", "testis")):
        return noun[:-2] + "es"
    if noun.endswith(_LATIN_US):
        return noun[:-2] + "i"
    if noun.endswith(("ss", "alias", "tlas", "tmas", "gas", "ris")):
        return noun + "es"
    if noun.endswith("us") and len(noun) > 2:
        plural_already = noun[-3] in "aou" or noun.endswith(("emus", "enus"))
        return noun if plural_already else noun + "es"
    return noun


def _final_x(noun):
    if noun.endswith(("pox", "eaux")):
        return noun
    if noun.endswith(_LATIN_IX):
        return noun[:-2] + "ices"
    return noun + "es"


def _final_y(noun):
    before = noun[-2:-1]
    if before and (before not in "aeiouy" or noun.endswith("quy")):
        return noun[:-1] + "ies"
    if before == "e" and len(noun) > 4:
        first, vowel, liquid = noun[-5:-2]
        if first not in "ch" and vowel in "ieo" and liquid in "ln":
            return noun[:-2] + "ies"
    return noun + "s"


def _final_z(noun):
    return noun + ("es" if noun.endswith("zz") else "s")


_BY_LAST_LETTER = {
    "a": _final_a, "b": _final_b, "d": _final_d, "e": _final_e, "f": _final_f,
    "h": _final_h, "i": _final_i, "m": _final_m, "n": _final_n, "o": _final_o,
    "p": _final_p, "r": _final_r, "s": _final_s, "x": _final_x, "y": _final_y,
    "z": _final_z,
}


def pluralize(word):
    """Return the plural of a lower-case English noun."""
    if not word:
        return word
    if word in _FIXED:
        return _FIXED[word]
    last = word[-1]
    if not last.isascii():
        return word
    handler = _BY_LAST_LETTER.get(last)
    return handler(word) if handler else word + "s"
