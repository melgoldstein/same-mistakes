"""English noun pluralization, meant to behave like pluralize.plural() (npm).

pluralize(word) takes a lower-case singular noun and returns its plural.
Some results are odd English ("german" -> "germen", "waltz" -> "waltzs");
they are deliberate, because the npm package is believed to return the same.
"""
import re

__all__ = ["pluralize"]

# Whole words that never change.
_UNCHANGED = frozenset("""
adulthood advice agenda aid aircraft alcohol ammo analytics anime athletics
audio bison blood bream buffalo butter carp cash chassis chess clothing cod
commerce cooperation corps debris diabetes digestion elk energy equipment
excretion expertise firmware flounder fun gallows garbage graffiti hardware
headquarters health herpes highjinks homework housework information jeans
justice kudos labour literature machinery mackerel mail manga media mews
moose mud music news only personnel pike plankton pliers police pollution
premises rain research rice salmon scissors series sewage shambles shrimp
software species staff swine tennis traffic transportation trout tuna wealth
welfare whiting wildebeest wildlife you
""".split())

# Whole words with their own plural (compounds are not covered: only an
# exact match counts).
_IRREGULAR = dict(pair.split(":") for pair in """
i:we me:us he:they she:they them:them myself:ourselves yourself:yourselves
itself:themselves herself:themselves himself:themselves themself:themselves
is:are was:were has:have this:these that:those my:our its:their his:their
her:their thou:you
echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes torpedo:torpedoes
genus:genera viscus:viscera
stigma:stigmata stoma:stomata dogma:dogmata lemma:lemmata schema:schemata
anathema:anathemata
ox:oxen axe:axes die:dice yes:yeses foot:feet eave:eaves goose:geese
tooth:teeth quiz:quizzes human:humans proof:proofs carve:carves valve:valves
looey:looies thief:thieves groove:grooves pickaxe:pickaxes
passerby:passersby canvas:canvases
""".split())
_IRREGULAR_PLURALS = frozenset(_IRREGULAR.values())

# (ending, replacement); the first ending that matches decides.
_ENDINGS = [(re.compile("(?:%s)\\Z" % ending, re.ASCII), repl) for ending, repl in [
    # endings that never change
    (r"pok[eé]mon|[^aeiou]ese|deer|fish|measles|o[iu]s|pox|sheep|eaux", r"\g<0>"),
    # old Germanic plurals and person/people
    (r"m[ae]n", "men"),
    (r"(child)(?:ren)?", r"\1ren"),
    (r"pe(?:rson|ople)", "people"),
    (r"\b((?:tit)?m|l)(?:ouse|ice)", r"\1ice"),
    # -ix/-ex, sibilants, -y, -f
    (r"(matr|cod|mur|sil|vert|ind|append)(?:ix|ex)", r"\1ices"),
    (r"x|ch|ss|sh|zz", r"\g<0>es"),
    (r"([^ch][ieo][ln])ey", r"\1ies"),
    (r"([^aeiouy]|qu)y", r"\1ies"),
    (r"(kni|wi|li)fe", r"\1ves"),
    (r"(ar|l|ea|eo|oa|hoo)f", r"\1ves"),
    # Greek, Latin and Hebrew
    (r"sis", "ses"),
    (r"(apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|organ"
     r"|prolegomen|hedr|automat)(?:on|a)", r"\1a"),
    (r"(agend|addend|millenni|dat|extrem|bacteri|desiderat|strat|candelabr"
     r"|errat|ov|symposi|curricul|quor)(?:um|a)", r"\1a"),
    (r"(?:her|at|gr)o", r"\g<0>es"),
    (r"(seraph|cherub)(?:im)?", r"\1im"),
    (r"(alumn|alg|vertebr)(?:ae|a)", r"\1ae"),
    (r"(alumn|syllab|vir|radi|nucle|fung|cact|stimul|termin|bacill|foc|uter"
     r"|loc|strat)(?:us|i)", r"\1i"),
    # remaining words in -s, -am, -u
    (r"[^l]ias|[aeiou]las|[ejzr]as|[iu]am", r"\g<0>"),
    (r"(e[mn]u)s?", r"\1s"),
    (r"alias|[^aou]us|t[lm]as|gas|ris", r"\g<0>es"),
    (r"(ax|test)is", r"\1es"),
    # a final non-ASCII letter: no change
    (r"[^\x00-\x7f]", r"\g<0>"),
    # default: end in exactly the "s" that is there, or add one
    (r"s", "s"),
]]


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word or word in _UNCHANGED or word in _IRREGULAR_PLURALS:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    for pattern, replacement in _ENDINGS:
        if pattern.search(word):
            return pattern.sub(replacement, word, count=1)
    return word + "s"
