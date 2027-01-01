"""English noun plurals for lower-case words.

A Python rewrite of the plural() function of pluralize 8.0.0; the word lists
and spelling patterns come from that library, used under the MIT License:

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
import re

# singular:plural pairs that no spelling pattern covers
_SPECIAL_FORMS = dict(entry.split(":") for entry in """
    i:we me:us he:they she:they them:them myself:ourselves
    yourself:yourselves itself:themselves herself:themselves
    himself:themselves themself:themselves is:are was:were has:have
    this:these that:those
    echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes
    torpedo:torpedoes genus:genera viscus:viscera
    stigma:stigmata stoma:stomata dogma:dogmata lemma:lemmata
    schema:schemata anathema:anathemata
    ox:oxen axe:axes die:dice yes:yeses foot:feet eave:eaves goose:geese
    tooth:teeth quiz:quizzes human:humans proof:proofs carve:carves
    valve:valves looey:looies thief:thieves groove:grooves
    pickaxe:pickaxes passerby:passersby
""".split())

_ALREADY_PLURAL = frozenset(_SPECIAL_FORMS.values())

_INVARIANT = frozenset("""
    adulthood advice agenda aid aircraft alcohol ammo analytics anime
    athletics audio bison blood bream buffalo butter carp cash chassis chess
    clothing cod commerce cooperation corps debris diabetes digestion elk
    energy equipment excretion expertise firmware flounder fun gallows
    garbage graffiti hardware headquarters health herpes highjinks homework
    housework information jeans justice kudos labour literature machinery
    mackerel mail media mews moose music mud manga news only personnel pike
    plankton pliers police pollution premises rain research rice salmon
    scissors series sewage shambles shrimp software species staff swine
    tennis traffic transportation trout tuna wealth welfare whiting
    wildebeest wildlife you
""".split())

_LATIN_US = ("alumn|syllab|vir|radi|nucle|fung|cact|stimul|termin|bacill|"
             "foc|uter|loc|strat")
_LATIN_UM = ("agend|addend|millenni|dat|extrem|bacteri|desiderat|strat|"
             "candelabr|errat|ov|symposi|curricul|automat|quor")
_GREEK_ON = ("apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|"
             "organ|prolegomen|hedr|automat")

# Each row: (how the word ends, letters to remove, letters to attach).
# Rows are tried from the top; the first one that fits decides.
_ENDINGS = tuple(
    (re.compile(f"(?:{ending})\\Z", re.ASCII), cut, tail)
    for ending, cut, tail in (
        # words that do not change
        (r"sheep|pox|o[iu]s|measles|fish|deer|[^aeiou]ese|pok[eé]mon", 0, ""),
        # people, animals and a few odd ones
        (r"^thou", 4, "you"),
        (r"m[ae]n", 3, "men"),
        (r"eaux|children|people", 0, ""),
        (r"child", 0, "ren"),
        (r"person", 4, "ople"),
        (r"\b(?:titm|m|l)ouse", 4, "ice"),
        (r"\b(?:titm|m|l)ice", 0, ""),
        # -ix / -ex
        (r"(?:matr|cod|mur|sil|vert|ind|append)(?:ix|ex)", 2, "ices"),
        # hissing sounds
        (r"x|ch|ss|sh|zz", 0, "es"),
        # -y
        (r"[^ch][ieo][ln]ey", 2, "ies"),
        (r"(?:[^aeiouy]|qu)y", 1, "ies"),
        # -f / -fe
        (r"(?:kni|wi|li)fe", 2, "ves"),
        (r"(?:ar|l|ea|eo|oa|hoo)f", 1, "ves"),
        # classical endings
        (r"sis", 2, "es"),
        (rf"(?:{_GREEK_ON})on", 2, "a"),
        (rf"(?:{_GREEK_ON})a", 0, ""),
        (rf"(?:{_LATIN_UM})um", 2, "a"),
        (rf"(?:{_LATIN_UM})a", 0, ""),
        (r"(?:her|at|gr)o", 0, "es"),
        (r"(?:seraph|cherub)im", 0, ""),
        (r"seraph|cherub", 0, "im"),
        (r"(?:alumn|alg|vertebr)ae", 0, ""),
        (r"(?:alumn|alg|vertebr)a", 0, "e"),
        (rf"(?:{_LATIN_US})us", 2, "i"),
        (rf"(?:{_LATIN_US})i", 0, ""),
        # -s and relatives
        (r"[^l]ias|[aeiou]las|[ejzr]as|[iu]am", 0, ""),
        (r"e[mn]us", 0, ""),
        (r"e[mn]u", 0, "s"),
        (r"(?:ax|test)is", 2, "es"),
        (r"alias|[^aou]us|t[lm]as|gas|ris", 0, "es"),
        # everything else
        (r"s|[^\x00-\x7f]", 0, ""),
    )
)


def pluralize(word: str) -> str:
    """Return the plural of a lower-case English noun."""
    if not word or word in _ALREADY_PLURAL:
        return word
    if word in _SPECIAL_FORMS:
        return _SPECIAL_FORMS[word]
    if word in _INVARIANT:
        return word
    for ending, cut, tail in _ENDINGS:
        if ending.search(word):
            return word[:len(word) - cut] + tail
    return word + "s"
