# English plural forms of lower-case nouns.
#
# A Python re-implementation of the plural() function of pluralize 8.0.0.
# The word lists and spelling patterns come from that library, which is
# distributed under the MIT License:
#
# Copyright (c) 2013 Blake Embrey (hello@blakeembrey.com)
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.

import re


def _special_forms():
    """Map each singular with a fixed plural to that plural."""
    table = {}

    # Plural is the singular followed by a fixed tail.
    by_tail = {
        "s": "axe eave human proof carve valve groove pickaxe",
        "es": "echo dingo volcano tornado torpedo yes",
        "ta": "stigma stoma dogma lemma schema anathema",
    }
    for tail, words in by_tail.items():
        for word in words.split():
            table[word] = word + tail

    # Everything else, written as singular:plural.
    pairs = (
        "i:we me:us he:they she:they them:them myself:ourselves "
        "yourself:yourselves itself:themselves herself:themselves "
        "himself:themselves themself:themselves is:are was:were has:have "
        "this:these that:those genus:genera viscus:viscera ox:oxen die:dice "
        "foot:feet goose:geese tooth:teeth quiz:quizzes looey:looies "
        "thief:thieves passerby:passersby"
    )
    table.update(item.split(":") for item in pairs.split())
    return table


SPECIAL = _special_forms()
ALREADY_PLURAL = frozenset(SPECIAL.values())

INVARIABLE = frozenset("""
    adulthood advice agenda aid aircraft alcohol ammo analytics anime
    athletics audio bison blood bream buffalo butter carp cash chassis chess
    clothing cod commerce cooperation corps debris diabetes digestion elk
    energy equipment excretion expertise firmware flounder fun gallows garbage
    graffiti hardware headquarters health herpes highjinks homework housework
    information jeans justice kudos labour literature machinery mackerel mail
    manga media mews moose mud music news only personnel pike plankton pliers
    police pollution premises rain research rice salmon scissors series sewage
    shambles shrimp software species staff swine tennis traffic transportation
    trout tuna wealth welfare whiting wildebeest wildlife you
""".split())

_LATIN_US = ("(?:alumn|syllab|vir|radi|nucle|fung|cact|stimul|termin|bacill|"
             "foc|uter|loc|strat)")
_LATIN_UM = ("(?:agend|addend|millenni|dat|extrem|bacteri|desiderat|strat|"
             "candelabr|errat|ov|symposi|curricul|automat|quor)")
_GREEK_ON = ("(?:apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|"
             "organ|prolegomen|hedr|automat)")
_FEMININE = "(?:alumn|alg|vertebr)"
_ANGELS = "(?:seraph|cherub)"
_MOUSE = r"\b(?:(?:tit)?m|l)"

# (ending, letters to drop, letters to add). The first ending that fits wins,
# so the order of this table matters.
_ENDINGS = [
    (re.compile("(?:" + pattern + r")\Z", re.ASCII), drop, add)
    for pattern, drop, add in (
        # Words that stay as they are.
        ("pok[eé]mon|[^aeiou]ese|deer|fish|measles|o[iu]s|pox|sheep", 0, ""),
        # Changes near the end of the word.
        ("^thou", 4, "you"),
        ("m[ae]n", 3, "men"),
        ("eaux|children|people", 0, ""),
        ("child", 0, "ren"),
        ("person", 4, "ople"),
        (_MOUSE + "ice", 0, ""),
        (_MOUSE + "ouse", 4, "ice"),
        ("(?:matr|cod|mur|sil|vert|ind|append)(?:ix|ex)", 2, "ices"),
        ("x|ch|ss|sh|zz", 0, "es"),
        ("[^ch][ieo][ln]ey", 2, "ies"),
        ("(?:[^aeiouy]|qu)y", 1, "ies"),
        ("(?:kni|wi|li)fe", 2, "ves"),
        ("(?:ar|l|ea|eo|oa|hoo)f", 1, "ves"),
        ("sis", 2, "es"),
        # Latin, Greek and Hebrew loans.
        (_GREEK_ON + "on", 2, "a"),
        (_GREEK_ON + "a", 0, ""),
        (_LATIN_UM + "um", 2, "a"),
        (_LATIN_UM + "a", 0, ""),
        ("(?:her|at|gr)o", 0, "es"),
        (_ANGELS + "im", 0, ""),
        (_ANGELS, 0, "im"),
        (_FEMININE + "ae", 0, ""),
        (_FEMININE + "a", 0, "e"),
        (_LATIN_US + "us", 2, "i"),
        (_LATIN_US + "i", 0, ""),
        # Sibilants and their exceptions.
        ("[^l]ias|[aeiou]las|[ejzr]as|[iu]am|e[mn]us", 0, ""),
        ("e[mn]u", 0, "s"),
        ("alias|[^aou]us|t[lm]as|gas|ris", 0, "es"),
        ("(?:ax|test)is", 2, "es"),
        # A final letter outside ASCII, or an s that is already there.
        (r"[^\x00-\x7f]|s", 0, ""),
    )
]


def pluralize(word):
    """Return the plural of an English noun given in lower case."""
    if word in ALREADY_PLURAL:
        return word
    if word in SPECIAL:
        return SPECIAL[word]
    if not word or word in INVARIABLE:
        return word
    for ending, drop, add in _ENDINGS:
        if ending.search(word):
            return word[:len(word) - drop] + add
    return word + "s"
