"""English noun pluralization, meant to behave like plural() of npm "pluralize".

It follows that package's behaviour, including its odd results
("german" -> "germen", "virus" -> "viri"), rather than a dictionary.
"""

import re

__all__ = ["pluralize"]

# Words that never change.
_UNCOUNTABLE = frozenset("""
    adulthood advice agenda aid aircraft alcohol ammo analytics anime athletics
    audio bison blood bream buffalo butter carp cash chassis chess clothing cod
    commerce cooperation corps debris diabetes digestion elk energy equipment
    excretion expertise firmware flounder fun gallows garbage graffiti hardware
    headquarters health herpes highjinks homework housework information jeans
    justice kudos labour literature machinery mackerel mail manga media mews
    moose mud music news only personnel pike plankton pliers police pollution
    premises rain research rice salmon scissors series sewage shambles shrimp
    software staff swine tennis traffic transportation trout tuna wealth welfare
    whiting wildebeest wildlife you
""".split())

# Whole words with a plural of their own.
_IRREGULAR = dict(pair.split(":") for pair in """
    i:we me:us he:they she:they them:them myself:ourselves
    yourself:yourselves itself:themselves herself:themselves
    himself:themselves themself:themselves is:are was:were has:have
    this:these that:those my:our its:their his:their her:their thou:you
    echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes
    torpedo:torpedoes genus:genera viscus:viscera stigma:stigmata
    stoma:stomata dogma:dogmata lemma:lemmata schema:schemata
    anathema:anathemata ox:oxen axe:axes die:dice yes:yeses foot:feet
    eave:eaves goose:geese tooth:teeth quiz:quizzes human:humans
    proof:proofs carve:carves valve:valves looey:looies thief:thieves
    groove:grooves pickaxe:pickaxes passerby:passersby canvas:canvases
""".split())
_IRREGULAR_PLURALS = frozenset(_IRREGULAR.values())

# (ending, replacement); the first ending that matches wins.
_ENDINGS = [
    (re.compile("(?:" + pattern + r")\Z", re.IGNORECASE | re.ASCII), replacement)
    for pattern, replacement in [
        # unchanged
        (r"pok[eé]mon|[^aeiou]ese|deer|fish|measles|o[iu]s|pox|sheep|eaux",
         r"\g<0>"),
        # old vowel-change and -en plurals
        (r"m[ae]n", "men"),
        (r"(child)(?:ren)?", r"\1ren"),
        (r"(pe)(?:rson|ople)", r"\1ople"),
        (r"\b((?:tit)?m|l)(?:ice|ouse)", r"\1ice"),
        # sibilants, -y, -f
        (r"(matr|cod|mur|sil|vert|ind|append)(?:ix|ex)", r"\1ices"),
        (r"x|ch|ss|sh|zz", r"\g<0>es"),
        (r"([^ch][ieo][ln])ey", r"\1ies"),
        (r"([^aeiouy]|qu)y", r"\1ies"),
        (r"(kni|wi|li)fe", r"\1ves"),
        (r"(ar|l|ea|eo|oa|hoo)f", r"\1ves"),
        # Greek, Latin and Hebrew
        (r"sis", "ses"),
        (r"(apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|organ"
         r"|prolegomen|hedr|automat)(?:a|on)", r"\1a"),
        (r"(agend|addend|millenni|dat|extrem|bacteri|desiderat|strat"
         r"|candelabr|errat|ov|symposi|curricul|quor)(?:a|um)", r"\1a"),
        (r"(?:her|at|gr)o", r"\g<0>es"),
        (r"(seraph|cherub)(?:im)?", r"\1im"),
        (r"(alumn|alg|vertebr)(?:a|ae)", r"\1ae"),
        (r"(alumn|syllab|vir|radi|nucle|fung|cact|stimul|termin|bacill|foc"
         r"|uter|loc|strat)(?:us|i)", r"\1i"),
        # words in -s, -u, -am
        (r"[^l]ias|[aeiou]las|[ejzr]as|[iu]am", r"\g<0>"),
        (r"(e[mn]u)s?", r"\1s"),
        (r"alias|[^aou]us|t[lm]as|gas|ris", r"\g<0>es"),
        (r"(ax|test)is", r"\1es"),
        # a last letter outside ASCII is left alone
        (r"[^\x00-\x7f]", r"\g<0>"),
        # everything else gets one -s
        (r"s?", "s"),
    ]
]


def _like(model, text):
    """Give text the letter case of model."""
    if model == model.lower():
        return text.lower()
    if model == model.upper():
        return text.upper()
    if model[:1] == model[:1].upper():
        return text[:1].upper() + text[1:].lower()
    return text.lower()


def pluralize(word):
    """Return the plural of an English singular noun."""
    key = word.lower()
    if not key or key in _UNCOUNTABLE or key in _IRREGULAR_PLURALS:
        return word
    if key in _IRREGULAR:
        return _like(word, _IRREGULAR[key])
    for pattern, replacement in _ENDINGS:
        match = pattern.search(word)
        if match:
            model = match.group() or word[-1]
            return word[:match.start()] + _like(model, match.expand(replacement))
    return word
