"""English noun pluralisation, a stand-in for ``pluralize.plural(word)``
of the npm package "pluralize".

The aim is to match that package, not to be ideal English, so its known
oddities are kept on purpose ("lens" -> "lens", "waltz" -> "waltzs",
"specimen" -> "specimen", "virus" -> "viri", "german" -> "germen").
"""

import re

__all__ = ["pluralize"]

# Whole words with a fixed plural. These win over everything else.
_IRREGULAR = dict(pair.split(":") for pair in """
    i:we me:us he:they she:they them:them
    myself:ourselves yourself:yourselves itself:themselves
    herself:themselves himself:themselves themself:themselves
    is:are was:were has:have this:these that:those
    my:our its:their his:their her:their
    echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes
    torpedo:torpedoes
    genus:genera viscus:viscera
    stigma:stigmata stoma:stomata dogma:dogmata lemma:lemmata
    schema:schemata anathema:anathemata
    ox:oxen axe:axes die:dice yes:yeses foot:feet eave:eaves goose:geese
    tooth:teeth quiz:quizzes human:humans proof:proofs carve:carves
    valve:valves looey:looies thief:thieves groove:grooves
    pickaxe:pickaxes passerby:passersby canvas:canvases
    thou:you
""".split())

# The plurals above are recognised as already plural.
_ALREADY_PLURAL = frozenset(_IRREGULAR.values())

# Whole words that never change.
_UNCOUNTABLE = frozenset("""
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
""".split())

# (word ending, replacement), most specific first: the first match decides.
_RULES = [(re.compile("(?:%s)\\Z" % ending, re.I | re.A), new)
          for ending, new in (
    # endings that never change
    (r"pok[e\u00e9]mon|[^aeiou]ese|deer|fish|measles|o[iu]s|pox|sheep", r"\g<0>"),
    # native irregular endings
    (r"m[ae]n", "men"),
    (r"eaux", r"\g<0>"),
    (r"(child)(?:ren)?", r"\1ren"),
    (r"(pe)(?:rson|ople)", r"\1ople"),
    (r"\b((?:tit)?m|l)(?:ouse|ice)", r"\1ice"),
    # -ix / -ex, then sibilants
    (r"(matr|cod|mur|sil|vert|ind|append)(?:ix|ex)", r"\1ices"),
    (r"x|ch|ss|sh|zz", r"\g<0>es"),
    # -y and -f(e)
    (r"([^ch][ieo][ln])ey", r"\1ies"),
    (r"([^aeiouy]|qu)y", r"\1ies"),
    (r"(kni|wi|li)fe", r"\1ves"),
    (r"(ar|l|ea|eo|oa|hoo)f", r"\1ves"),
    # Greek and Latin
    (r"sis", "ses"),
    (r"(apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|organ"
     r"|prolegomen|hedr|automat)(?:a|on)", r"\1a"),
    (r"(agend|addend|millenni|dat|extrem|bacteri|desiderat|strat|candelabr"
     r"|errat|ov|symposi|curricul|quor)(?:a|um)", r"\1a"),
    (r"(?:her|at|gr)o", r"\g<0>es"),
    (r"(seraph|cherub)(?:im)?", r"\1im"),
    (r"(alumn|alg|vertebr)(?:a|ae)", r"\1ae"),
    (r"(alumn|syllab|vir|radi|nucle|fung|cact|stimul|termin|bacill|foc|uter"
     r"|loc|strat)(?:us|i)", r"\1i"),
    # remaining words in -s
    (r"[^l]ias|[aeiou]las|[ejzr]as|[iu]am", r"\g<0>"),
    (r"alias|[^aou]us|t[lm]as|gas|ris", r"\g<0>es"),
    (r"(ax|test)is", r"\1es"),
    # a final non-ASCII letter blocks the ending; a final s stays single
    (r"[^\x00-\x7f]|s", r"\g<0>"),
)]


def _match_case(source, result):
    """Give result the letter case pattern of source."""
    if source == result or source == source.lower():
        return result
    if source == source.upper():
        return result.upper()
    if source[0] == source[0].upper():
        return result[0].upper() + result[1:].lower()
    return result.lower()


def pluralize(word):
    """Return the plural of the English noun ``word``."""
    lower = word.lower()
    if not word or lower in _ALREADY_PLURAL:
        return word
    if lower in _IRREGULAR:
        return _match_case(word, _IRREGULAR[lower])
    if lower in _UNCOUNTABLE:
        return word
    for pattern, new in _RULES:
        match = pattern.search(word)
        if match:
            ending = match.group(0)
            return word[:match.start()] + _match_case(ending, match.expand(new))
    return word + ("S" if len(word) > 1 and word.isupper() else "s")
