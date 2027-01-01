"""Stand-in for pluralize.plural(word) from the npm package "pluralize".

Written from memory of the package's behaviour, not from its source files.
Input is a singular English noun in lower case.
"""
import re

__all__ = ["pluralize"]

# Whole-word exceptions: singular -> plural.
_IRREGULAR = dict(pair.split(":") for pair in """
i:we me:us he:they she:they them:them myself:ourselves yourself:yourselves
itself:themselves herself:themselves himself:themselves themself:themselves
is:are was:were has:have this:these that:those my:our its:their his:their
her:their
echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes torpedo:torpedoes
genus:genera viscus:viscera
stigma:stigmata stoma:stomata dogma:dogmata lemma:lemmata schema:schemata
anathema:anathemata
ox:oxen axe:axes die:dice yes:yeses foot:feet eave:eaves goose:geese
tooth:teeth quiz:quizzes human:humans proof:proofs carve:carves valve:valves
looey:looies thief:thieves groove:grooves pickaxe:pickaxes passerby:passersby
canvas:canvases
""".split())

# Words that are already plural forms of the exceptions stay as they are.
_IRREGULAR_PLURALS = frozenset(_IRREGULAR.values())

_UNCOUNTABLE = frozenset("""
adulthood advice agenda aid aircraft alcohol ammo analytics anime athletics
audio bison blood bream buffalo butter carp cash chassis chess clothing cod
commerce cooperation corps debris diabetes digestion elk energy equipment
excretion expertise firmware flounder fun gallows garbage graffiti hardware
headquarters health herpes highjinks homework housework information jeans
justice kudos labour literature machinery mackerel mail media mews moose music
mud manga news only personnel pike plankton pliers police pollution premises
rain research rice salmon scissors series sewage shambles shrimp software
species staff swine tennis traffic transportation trout tuna wealth welfare
whiting wildebeest wildlife you
""".split())

# (pattern, replacement), from the most general to the most specific.
# The LAST pattern that matches wins.
_RULES = [
    (r"s?$", r"s"),
    (r"[^\x00-\x7f]$", r"\g<0>"),
    (r"([^aeiou]ese)$", r"\1"),
    (r"(ax|test)is$", r"\1es"),
    (r"(alias|[^aou]us|t[lm]as|gas|ris)$", r"\1es"),
    (r"(e[mn]u)s?$", r"\1s"),
    (r"([^l]ias|[aeiou]las|[ejzr]as|[iu]am)$", r"\1"),
    (r"(alumn|syllab|vir|radi|nucle|fung|cact|stimul|termin|bacill|foc|uter"
     r"|loc|strat)(?:us|i)$", r"\1i"),
    (r"(alumn|alg|vertebr)(?:a|ae)$", r"\1ae"),
    (r"(seraph|cherub)(?:im)?$", r"\1im"),
    (r"(her|at|gr)o$", r"\1oes"),
    (r"(agend|addend|millenni|dat|extrem|bacteri|desiderat|strat|candelabr"
     r"|errat|ov|symposi|curricul|automat|quor)(?:a|um)$", r"\1a"),
    (r"(apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|organ"
     r"|prolegomen|hedr|automat)(?:a|on)$", r"\1a"),
    (r"sis$", r"ses"),
    (r"(?:(kni|wi|li)fe|(ar|l|ea|eo|oa|hoo)f)$", r"\1\2ves"),
    (r"([^aeiouy]|qu)y$", r"\1ies"),
    (r"([^ch][ieo][ln])ey$", r"\1ies"),
    (r"(x|ch|ss|sh|zz)$", r"\1es"),
    (r"(matr|cod|mur|sil|vert|ind|append)(?:ix|ex)$", r"\1ices"),
    (r"\b((?:tit)?m|l)(?:ice|ouse)$", r"\1ice"),
    (r"(pe)(?:rson|ople)$", r"\1ople"),
    (r"(child)(?:ren)?$", r"\1ren"),
    (r"eaux$", r"\g<0>"),
    (r"m[ae]n$", r"men"),
    (r"^thou$", r"you"),
    # Endings that never change.
    (r"pok[e\u00e9]mon$", r"\g<0>"),
    (r"[^aeiou]ese$", r"\g<0>"),
    (r"deer$", r"\g<0>"),
    (r"fish$", r"\g<0>"),
    (r"measles$", r"\g<0>"),
    (r"o[iu]s$", r"\g<0>"),
    (r"pox$", r"\g<0>"),
    (r"sheep$", r"\g<0>"),
]

# re.ASCII gives \b the same meaning as in JavaScript.
_COMPILED = [(re.compile(p, re.ASCII), r) for p, r in reversed(_RULES)]


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if word in _IRREGULAR_PLURALS:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if not word or word in _UNCOUNTABLE:
        return word
    for pattern, replacement in _COMPILED:
        if pattern.search(word):
            return pattern.sub(replacement, word, count=1)
    return word
