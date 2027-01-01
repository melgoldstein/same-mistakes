"""Plural forms of lower-case English nouns.

A Python port of the pluralization part of pluralize 8.0.0: the word lists and
spelling rules come from that library, so its licence notice follows.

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

# Words with a plural of their own, written as singular:plural.
_SPECIAL = dict(
    item.split(":")
    for item in """
    i:we me:us he:they she:they them:them thou:you
    myself:ourselves yourself:yourselves themself:themselves
    itself:themselves herself:themselves himself:themselves
    is:are was:were has:have this:these that:those yes:yeses
    echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes
    torpedo:torpedoes genus:genera viscus:viscera
    stigma:stigmata stoma:stomata dogma:dogmata lemma:lemmata
    schema:schemata anathema:anathemata
    ox:oxen axe:axes die:dice foot:feet goose:geese tooth:teeth
    eave:eaves quiz:quizzes human:humans proof:proofs carve:carves
    valve:valves looey:looies thief:thieves groove:grooves
    pickaxe:pickaxes passerby:passersby
    """.split()
)

# Words that come back as they are: existing special plurals and mass nouns.
# "thou" is listed above only as a singular, so "you" is covered here.
_FROZEN = (set(_SPECIAL.values()) - {"you"}) | set(
    """
    adulthood advice agenda aid aircraft alcohol ammo analytics anime
    athletics audio bison blood bream buffalo butter carp cash chassis chess
    clothing cod commerce cooperation corps debris diabetes digestion elk
    energy equipment excretion expertise firmware flounder fun gallows
    garbage graffiti hardware headquarters health herpes highjinks homework
    housework information jeans justice kudos labour literature machinery
    mackerel mail manga media mews moose mud music news only personnel pike
    plankton pliers police pollution premises rain research rice salmon
    scissors series sewage shambles shrimp software species staff swine
    tennis traffic transportation trout tuna wealth welfare whiting
    wildebeest wildlife you
    """.split()
)

_LATIN_US = (
    "(?:alumn|syllab|vir|radi|nucle|fung|cact|stimul|termin|bacill|foc|uter"
    "|loc|strat)"
)
_LATIN_UM = (
    "(?:agend|addend|millenni|dat|extrem|bacteri|desiderat|strat|candelabr"
    "|errat|ov|symposi|curricul|automat|quor)"
)
_GREEK_ON = (
    "(?:apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|organ"
    "|prolegomen|hedr|automat)"
)

# (ending, letters to drop, letters to add). The first ending that fits wins,
# so the order matters.
_ENDINGS = tuple(
    (re.compile("(?:" + ending + r")\Z", re.ASCII), drop, add)
    for ending, drop, add in (
        # never changed
        ("sheep|deer|fish|pox|measles|o[iu]s|pok[eé]mon|[^aeiou]ese", 0, ""),
        # people, animals, French loans
        ("m[ae]n", 3, "men"),
        ("eaux|children|people", 0, ""),
        ("child", 0, "ren"),
        ("person", 4, "ople"),
        (r"\b(?:titm|m|l)ice", 0, ""),
        (r"\b(?:titm|m|l)ouse", 4, "ice"),
        ("(?:matr|cod|mur|sil|vert|ind|append)(?:ix|ex)", 2, "ices"),
        # ordinary English spelling
        ("x|ch|ss|sh|zz", 0, "es"),
        ("[^ch][ieo][ln]ey", 2, "ies"),
        ("(?:[^aeiouy]|qu)y", 1, "ies"),
        ("(?:kni|wi|li)fe", 2, "ves"),
        ("(?:ar|l|ea|eo|oa|hoo)f", 1, "ves"),
        ("sis", 2, "es"),
        # Greek and Latin
        (_GREEK_ON + "a", 0, ""),
        (_GREEK_ON + "on", 2, "a"),
        (_LATIN_UM + "a", 0, ""),
        (_LATIN_UM + "um", 2, "a"),
        ("(?:her|at|gr)o", 0, "es"),
        ("(?:seraph|cherub)im", 0, ""),
        ("seraph|cherub", 0, "im"),
        ("(?:alumn|alg|vertebr)ae", 0, ""),
        ("(?:alumn|alg|vertebr)a", 0, "e"),
        (_LATIN_US + "i", 0, ""),
        (_LATIN_US + "us", 2, "i"),
        # sibilants and leftovers
        ("[^l]ias|[aeiou]las|[ejzr]as|[iu]am", 0, ""),
        ("e[mn]us", 0, ""),
        ("e[mn]u", 0, "s"),
        ("alias|[^aou]us|t[lm]as|gas|ris", 0, "es"),
        ("(?:ax|test)is", 2, "es"),
        (r"s|[^\x00-\x7f]", 0, ""),
    )
)


def pluralize(word):
    """Return the plural of a lower-case English noun."""
    if word in _FROZEN:
        return word
    if word in _SPECIAL:
        return _SPECIAL[word]
    if not word:
        return word
    for pattern, drop, add in _ENDINGS:
        if pattern.search(word):
            return word[: len(word) - drop] + add
    return word + "s"
