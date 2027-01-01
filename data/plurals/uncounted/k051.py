"""English noun pluralization, a stand-in for the npm ``pluralize.plural``."""

import re

__all__ = ["pluralize"]

# Whole words whose plural does not follow the suffix rules below.
_IRREGULAR = dict(pair.split(":") for pair in """
i:we me:us he:they she:they them:them
myself:ourselves yourself:yourselves itself:themselves herself:themselves
himself:themselves themself:themselves
is:are was:were has:have this:these that:those
my:our its:their his:their her:their
echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes torpedo:torpedoes
genus:genera viscus:viscera
stigma:stigmata stoma:stomata dogma:dogmata lemma:lemmata schema:schemata
anathema:anathemata
ox:oxen axe:axes die:dice yes:yeses foot:feet eave:eaves goose:geese
tooth:teeth quiz:quizzes human:humans proof:proofs carve:carves valve:valves
looey:looies thief:thieves groove:grooves pickaxe:pickaxes
passerby:passersby canvas:canvases
""".split())

# Words that are already irregular plurals stay as they are.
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
staff swine tennis traffic transportation trout tuna wealth welfare whiting
wildebeest wildlife you
""".split())

# (pattern, replacement), from the most specific to the most general.
# The first pattern that matches wins.
_RULES = [(re.compile(pattern), replacement) for pattern, replacement in (
    # Endings that never change.
    (r"(?:pok[eé]mon|[^aeiou]ese|deer|fish|measles|o[iu]s|pox|sheep)$", r"\g<0>"),
    (r"^thou$", "you"),
    (r"m[ae]n$", "men"),
    (r"eaux$", r"\g<0>"),
    (r"child(?:ren)?$", "children"),
    (r"pe(?:rson|ople)$", "people"),
    (r"\b((?:tit)?m|l)(?:ice|ouse)$", r"\1ice"),
    (r"(matr|cod|mur|sil|vert|ind|append)(?:ix|ex)$", r"\1ices"),
    (r"(x|ch|ss|sh|zz)$", r"\1es"),
    (r"([^ch][ieo][ln])ey$", r"\1ies"),
    (r"([^aeiouy]|qu)y$", r"\1ies"),
    (r"(kni|wi|li)fe$", r"\1ves"),
    (r"(ar|l|ea|eo|oa|hoo)f$", r"\1ves"),
    (r"sis$", "ses"),
    # Greek and Latin endings.
    (r"(apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|organ"
     r"|prolegomen|hedr|automat)(?:a|on)$", r"\1a"),
    (r"(agend|addend|millenni|dat|extrem|bacteri|desiderat|strat|candelabr"
     r"|errat|ov|symposi|curricul|automat|quor)(?:a|um)$", r"\1a"),
    (r"(her|at|gr)o$", r"\1oes"),
    (r"(seraph|cherub)(?:im)?$", r"\1im"),
    (r"(alumn|alg|vertebr)(?:a|ae)$", r"\1ae"),
    (r"(alumn|syllab|vir|radi|nucle|fung|cact|stimul|termin|bacill|foc|uter"
     r"|loc|strat)(?:us|i)$", r"\1i"),
    # Words in -s and -m.
    (r"([^l]ias|[aeiou]las|[ejzr]as|[iu]am)$", r"\1"),
    (r"(e[mn]u)s?$", r"\1s"),
    (r"(alias|[^aou]us|t[lm]as|gas|ris)$", r"\1es"),
    (r"(ax|test)is$", r"\1es"),
    (r"([^aeiou]ese)$", r"\1"),
    # Non-ASCII last letter: leave the word alone.
    (r"[^\x00-\x7f]$", r"\g<0>"),
    # Default.
    (r"s?$", "s"),
)]


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if not word or word in _IRREGULAR_PLURALS or word in _UNCOUNTABLE:
        return word
    for pattern, replacement in _RULES:
        if pattern.search(word):
            return pattern.sub(replacement, word, count=1)
    return word
