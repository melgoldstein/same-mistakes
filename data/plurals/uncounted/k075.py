"""English noun plurals: pluralize(word) for words written in lower case.

The behaviour and the word data come from the JavaScript library
pluralize 8.0.0; this is an independent arrangement of it in Python.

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

import re

# singular:plural
_SPECIAL_FORMS = dict(entry.split(":") for entry in """
    i:we me:us he:they she:they them:them
    myself:ourselves yourself:yourselves itself:themselves
    herself:themselves himself:themselves themself:themselves
    is:are was:were has:have this:these that:those thou:you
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

_MASS_NOUNS = frozenset("""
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
_GREEK_ON = ("apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|organ|"
             "prolegomen|hedr|automat")

# Tried from top to bottom; the first pattern found decides.
# (pattern, letters to drop from the end, letters to attach)
_ENDINGS = [
    # Endings that never change.
    (r"(?:sheep|pox|o[iu]s|measles|fish|deer|pok[eé]mon)\Z", 0, ""),
    (r"[^aeiou]ese\Z", 0, ""),

    (r"m[ae]n\Z", 3, "men"),
    (r"(?:eaux|children|people)\Z", 0, ""),
    (r"child\Z", 0, "ren"),
    (r"person\Z", 4, "ople"),
    (r"\b(?:titm|m|l)ouse\Z", 4, "ice"),
    (r"\b(?:titm|m|l)ice\Z", 0, ""),
    (r"(?:matr|cod|mur|sil|vert|ind|append)[ie]x\Z", 2, "ices"),
    (r"(?:x|ch|ss|sh|zz)\Z", 0, "es"),
    (r"[^ch][ieo][ln]ey\Z", 2, "ies"),
    (r"(?:[^aeiouy]|qu)y\Z", 1, "ies"),
    (r"(?:kni|wi|li)fe\Z", 2, "ves"),
    (r"(?:ar|l|ea|eo|oa|hoo)f\Z", 1, "ves"),
    (r"sis\Z", 3, "ses"),

    # Classical borrowings.
    (rf"(?:{_GREEK_ON})on\Z", 2, "a"),
    (rf"(?:{_GREEK_ON})a\Z", 0, ""),
    (rf"(?:{_LATIN_UM})um\Z", 2, "a"),
    (rf"(?:{_LATIN_UM})a\Z", 0, ""),

    (r"(?:her|at|gr)o\Z", 0, "es"),
    (r"(?:seraph|cherub)im\Z", 0, ""),
    (r"(?:seraph|cherub)\Z", 0, "im"),
    (r"(?:alumn|alg|vertebr)a\Z", 0, "e"),
    (r"(?:alumn|alg|vertebr)ae\Z", 0, ""),
    (rf"(?:{_LATIN_US})us\Z", 2, "i"),
    (rf"(?:{_LATIN_US})i\Z", 0, ""),

    (r"(?:[^l]ias|[aeiou]las|[ejzr]as|[iu]am)\Z", 0, ""),
    (r"e[mn]us\Z", 0, ""),
    (r"e[mn]u\Z", 0, "s"),
    (r"(?:alias|[^aou]us|t[lm]as|gas|ris)\Z", 0, "es"),
    (r"(?:ax|test)is\Z", 2, "es"),

    # Anything ending outside ASCII stays; so does a final "s".
    (r"[^\x00-\x7f]\Z", 0, ""),
    (r"s\Z", 0, ""),
]

_COMPILED = [(re.compile(rx, re.ASCII), drop, tail) for rx, drop, tail in _ENDINGS]


def pluralize(word):
    """Return the plural of a lower-case English noun."""
    if not word or word in _ALREADY_PLURAL:
        return word
    if word in _SPECIAL_FORMS:
        return _SPECIAL_FORMS[word]
    if word in _MASS_NOUNS:
        return word
    for pattern, drop, tail in _COMPILED:
        if pattern.search(word):
            return word[:len(word) - drop] + tail
    return word + "s"
