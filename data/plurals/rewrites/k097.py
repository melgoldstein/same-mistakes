"""English plurals for lower-case nouns.

A Python rewrite of the plural() function of pluralize 8.0.0. The word lists
and spelling rules come from that library, so its MIT notice is kept:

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

# Whole words with their own plural, written as "singular:plural".
_SPECIAL = dict(item.split(":") for item in """
    i:we me:us he:they she:they them:them is:are was:were has:have
    this:these that:those myself:ourselves yourself:yourselves
    itself:themselves herself:themselves himself:themselves
    themself:themselves ox:oxen axe:axes pickaxe:pickaxes die:dice
    yes:yeses quiz:quizzes foot:feet tooth:teeth goose:geese eave:eaves
    carve:carves valve:valves groove:grooves thief:thieves proof:proofs
    human:humans looey:looies passerby:passersby echo:echoes dingo:dingoes
    volcano:volcanoes tornado:tornadoes torpedo:torpedoes genus:genera
    viscus:viscera stigma:stigmata stoma:stomata dogma:dogmata
    lemma:lemmata schema:schemata anathema:anathemata
""".split())

# Words that come back untouched: finished plurals and mass nouns.
_FIXED = frozenset(_SPECIAL.values()) | frozenset("""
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

_LATIN_I = ("alumn|syllab|vir|radi|nucle|fung|cact|stimul|termin|bacill|foc|"
            "uter|loc|strat")
_LATIN_A = ("agend|addend|millenni|dat|extrem|bacteri|desiderat|strat|"
            "candelabr|errat|ov|symposi|curricul|automat|quor")
_GREEK_A = ("apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|organ|"
            "prolegomen|hedr|automat")


def _ending(before, old, new):
    """One spelling change: after `before`, a final `old` turns into `new`."""
    return re.compile(rf"(?:{before})(?P<old>{old})\Z", re.ASCII), new


def _keep(before):
    return _ending(before, "", "")


# Tried from top to bottom; the first pattern that fits decides.
_CHANGES = (
    # families of words that do not change
    _keep("sheep|pox|o[iu]s|measles|fish|deer|[^aeiou]ese|pok[eé]mon"),
    # people and animals
    _ending(r"\A", "thou", "you"),
    _ending("m", "[ae]n", "en"),
    _keep("eaux"),
    _ending("child", "(?:ren)?", "ren"),
    _ending("pe", "rson|ople", "ople"),
    _ending(r"\b(?:(?:tit)?m|l)", "ice|ouse", "ice"),
    # general sound and spelling shifts
    _ending("matr|cod|mur|sil|vert|ind|append", "ix|ex", "ices"),
    _ending("x|ch|ss|sh|zz", "", "es"),
    _ending("[^ch][ieo][ln]", "ey", "ies"),
    _ending("[^aeiouy]|qu", "y", "ies"),
    _ending("kni|wi|li", "fe", "ves"),
    _ending("ar|l|ea|eo|oa|hoo", "f", "ves"),
    # classical forms
    _ending("s", "is", "es"),
    _ending(_GREEK_A, "a|on", "a"),
    _ending(_LATIN_A, "a|um", "a"),
    _ending("her|at|gr", "o", "oes"),
    _ending("seraph|cherub", "(?:im)?", "im"),
    _ending("alumn|alg|vertebr", "ae?", "ae"),
    _ending(_LATIN_I, "us|i", "i"),
    # endings in s and m
    _keep("[^l]ias|[aeiou]las|[ejzr]as|[iu]am"),
    _ending("e[mn]u", "s?", "s"),
    _ending("alias|[^aou]us|t[lm]as|gas|ris", "", "es"),
    _ending("ax|test", "is", "es"),
    # anything left that ends outside ASCII, or already in s
    _keep(r"[^\x00-\x7f]|s"),
)


def pluralize(word):
    """Return the plural of a lower-case English noun."""
    if word in _SPECIAL:
        # "them" is both key and value and maps to itself.
        return word if word in _FIXED else _SPECIAL[word]
    if not word or word in _FIXED:
        return word
    for pattern, new in _CHANGES:
        found = pattern.search(word)
        if found:
            return word[:found.start("old")] + new
    return word + "s"
