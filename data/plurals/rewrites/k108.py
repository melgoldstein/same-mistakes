"""English pluralization, a stand-in for pluralize.plural() of the npm package.

Written from scratch and modelled on the behaviour of that package as
remembered; it has not been compared with the original.
"""
import re

__all__ = ["pluralize"]

# singular -> plural, for whole words only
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

_IRREGULAR_PLURALS = frozenset(_IRREGULAR.values())

# words that do not change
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

_UNCOUNTABLE_PATTERNS = (
    r"pok[eé]mon", r"[^aeiou]ese", r"deer", r"fish", r"measles",
    r"o[iu]s", r"pox", r"sheep",
)

# (pattern, replacement), from general to specific: the last match wins.
# Every pattern is anchored at the end of the word.
_RULES = (
    (r"s?", r"s"),
    (r"([^\x00-\x7f])", r"\1"),
    (r"([^aeiou]ese)", r"\1"),
    (r"(ax|test)is", r"\1es"),
    (r"(alias|[^aou]us|t[lm]as|gas|ris)", r"\1es"),
    (r"(e[mn]u)s?", r"\1s"),
    (r"([^l]ias|[aeiou]las|[ejzr]as|[iu]am)", r"\1"),
    (r"(alumn|syllab|vir|radi|nucle|fung|cact|stimul|termin|bacill|foc|uter"
     r"|loc|strat)(?:us|i)", r"\1i"),
    (r"(alumn|alg|vertebr)(?:a|ae)", r"\1ae"),
    (r"(seraph|cherub)(?:im)?", r"\1im"),
    (r"(her|at|gr)o", r"\1oes"),
    (r"(agend|addend|millenni|dat|extrem|bacteri|desiderat|strat|candelabr"
     r"|errat|ov|symposi|curricul|automat|quor)(?:a|um)", r"\1a"),
    (r"(apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|organ"
     r"|prolegomen|hedr|automat)(?:a|on)", r"\1a"),
    (r"sis", r"ses"),
    (r"(?:(kni|wi|li)fe|(ar|l|ea|eo|oa|hoo)f)", r"\1\2ves"),
    (r"([^aeiouy]|qu)y", r"\1ies"),
    (r"([^ch][ieo][ln])ey", r"\1ies"),
    (r"(x|ch|ss|sh|zz)", r"\1es"),
    (r"(matr|cod|mur|sil|vert|ind|append)(?:ix|ex)", r"\1ices"),
    (r"\b((?:tit)?m|l)(?:ice|ouse)", r"\1ice"),
    (r"(pe)(?:rson|ople)", r"\1ople"),
    (r"(child)(?:ren)?", r"\1ren"),
    (r"(eaux)", r"\1"),
    (r"m[ae]n", r"men"),
)

# \Z rather than $, which in Python also matches before a final newline.
# re.ASCII gives \b the meaning it has in JavaScript.
_COMPILED_RULES = tuple(
    (re.compile(pattern + r"\Z", re.ASCII), replacement)
    for pattern, replacement in reversed(_RULES)
)
_UNCOUNTABLE_RE = re.compile(r"(?:%s)\Z" % "|".join(_UNCOUNTABLE_PATTERNS))


def pluralize(word):
    """Return the plural of a lower-case English noun."""
    if word in _IRREGULAR_PLURALS:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if not word or word in _UNCOUNTABLE or _UNCOUNTABLE_RE.search(word):
        return word
    if word == "thou":
        return "you"
    for pattern, replacement in _COMPILED_RULES:
        # count=1: "s?" would otherwise match a second time at the very end
        result, found = pattern.subn(replacement, word, count=1)
        if found:
            return result
    return word
