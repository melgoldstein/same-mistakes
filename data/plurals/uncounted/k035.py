"""Plural forms of lower-case English nouns.

The word lists and spelling rules are derived from pluralize 8.0.0,
Copyright (c) 2013 Blake Embrey (hello@blakeembrey.com), MIT License:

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

# Words with a plural of their own, written as singular=plural.
_SPECIAL_PAIRS = """
i=we me=us he=they she=they them=them is=are was=were has=have this=these
that=those myself=ourselves yourself=yourselves itself=themselves
herself=themselves himself=themselves themself=themselves
echo=echoes dingo=dingoes volcano=volcanoes tornado=tornadoes
torpedo=torpedoes genus=genera viscus=viscera
stigma=stigmata stoma=stomata dogma=dogmata lemma=lemmata schema=schemata
anathema=anathemata ox=oxen axe=axes die=dice yes=yeses foot=feet eave=eaves
goose=geese tooth=teeth quiz=quizzes human=humans proof=proofs carve=carves
valve=valves looey=looies thief=thieves groove=grooves pickaxe=pickaxes
passerby=passersby
"""

_PLURAL_OF = dict(item.split("=") for item in _SPECIAL_PAIRS.split())
_ALREADY_PLURAL = frozenset(_PLURAL_OF.values())

_INVARIABLE = frozenset("""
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


def _step(ending, drop=0, attach=""):
    """One spelling rule: if the ending fits, cut `drop` letters, add `attach`."""
    return re.compile("(?:" + ending + r")\Z", re.ASCII), drop, attach


# Tried from top to bottom; the first ending that fits decides.
_STEPS = (
    # Endings that never change.
    _step("pok[eé]mon|[^aeiou]ese|deer|fish|measles|o[iu]s|pox|sheep"),
    _step("^thou", 4, "you"),
    # man, child, person, mouse, louse
    _step("m[ae]n", 2, "en"),
    _step("eaux|children"),
    _step("child", 0, "ren"),
    _step("people"),
    _step("person", 4, "ople"),
    _step(r"\b(?:(?:tit)?m|l)ouse", 4, "ice"),
    _step(r"\b(?:(?:tit)?m|l)ice"),
    # Latin -ix and -ex, then hissing sounds.
    _step("(?:matr|cod|mur|sil|vert|ind|append)(?:ix|ex)", 2, "ices"),
    _step("x|ch|ss|sh|zz", 0, "es"),
    # -y
    _step("[^ch][ieo][ln]ey", 2, "ies"),
    _step("(?:[^aeiouy]|qu)y", 1, "ies"),
    # -f and -fe
    _step("(?:kni|wi|li)fe", 2, "ves"),
    _step("(?:ar|l|ea|eo|oa|hoo)f", 1, "ves"),
    # Greek and Latin endings.
    _step("sis", 3, "ses"),
    _step("(?:apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|organ"
          "|prolegomen|hedr|automat)on", 2, "a"),
    _step("(?:apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|organ"
          "|prolegomen|hedr|automat)a"),
    _step("(?:agend|addend|millenni|dat|extrem|bacteri|desiderat|strat"
          "|candelabr|errat|ov|symposi|curricul|automat|quor)um", 2, "a"),
    _step("(?:agend|addend|millenni|dat|extrem|bacteri|desiderat|strat"
          "|candelabr|errat|ov|symposi|curricul|automat|quor)a"),
    _step("(?:her|at|gr)o", 0, "es"),
    _step("seraphim|cherubim"),
    _step("seraph|cherub", 0, "im"),
    _step("(?:alumn|alg|vertebr)ae"),
    _step("(?:alumn|alg|vertebr)a", 0, "e"),
    _step("(?:alumn|syllab|vir|radi|nucle|fung|cact|stimul|termin|bacill|foc"
          "|uter|loc|strat)us", 2, "i"),
    _step("(?:alumn|syllab|vir|radi|nucle|fung|cact|stimul|termin|bacill|foc"
          "|uter|loc|strat)i"),
    # Words in -s and -m.
    _step("[^l]ias|[aeiou]las|[ejzr]as|[iu]am"),
    _step("e[mn]us"),
    _step("e[mn]u", 0, "s"),
    _step("alias|[^aou]us|t[lm]as|gas|ris", 0, "es"),
    _step("(?:ax|test)is", 2, "es"),
)


def pluralize(word):
    """Return the plural of a lower-case English noun."""
    if word in _ALREADY_PLURAL:
        return word
    if word in _PLURAL_OF:
        return _PLURAL_OF[word]
    if not word or word in _INVARIABLE:
        return word

    for pattern, drop, attach in _STEPS:
        if pattern.search(word):
            return word[:len(word) - drop] + attach

    # Nothing special: leave non-ASCII endings, otherwise finish with one "s".
    if not word[-1].isascii() or word.endswith("s"):
        return word
    return word + "s"
