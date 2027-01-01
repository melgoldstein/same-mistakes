"""English pluralisation that aims to match ``pluralize.plural`` (npm).

The goal is compatibility, not perfect English: the npm package's known
oddities (virus -> viri, waltz -> waltzs, money -> monies) are kept on purpose.
"""
import re

__all__ = ["pluralize"]

_IRREGULAR = dict(pair.split(":") for pair in """
i:we me:us he:they she:they them:them myself:ourselves yourself:yourselves
itself:themselves herself:themselves himself:themselves themself:themselves
is:are was:were has:have this:these that:those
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

_UNCOUNTABLE = frozenset("""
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

# (ending, replacement), most specific first; the first match wins.
# The replacement stands in for the matched ending; \1 is the part kept.
_RULES = [(re.compile("(?:%s)\\Z" % ending, re.I | re.A), new) for ending, new in (
    # Unchanged in the plural
    (r"(pok[eé]mon|[^aeiou]ese|deer|fish|measles|o[iu]s|pox|sheep)", r"\1"),
    (r"^thou", "you"),
    # Old Germanic and French forms
    (r"m[ae]n", "men"),
    (r"(eaux)", r"\1"),
    (r"(child)(?:ren)?", r"\1ren"),
    (r"(pe)(?:rson|ople)", r"\1ople"),
    (r"\b((?:tit)?m|l)(?:ice|ouse)", r"\1ice"),
    # Sibilants, -y and -f
    (r"(matr|cod|mur|sil|vert|ind|append)(?:ix|ex)", r"\1ices"),
    (r"(x|ch|ss|sh|zz)", r"\1es"),
    (r"([^ch][ieo][ln])ey", r"\1ies"),
    (r"([^aeiouy]|qu)y", r"\1ies"),
    (r"(kni|wi|li)fe", r"\1ves"),
    (r"(ar|l|ea|eo|oa|hoo)f", r"\1ves"),
    # Greek, Latin and Hebrew
    (r"sis", "ses"),
    (r"(apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|organ"
     r"|prolegomen|hedr|automat)(?:a|on)", r"\1a"),
    (r"(agend|addend|millenni|dat|extrem|bacteri|desiderat|strat|candelabr"
     r"|errat|ov|symposi|curricul|automat|quor)(?:a|um)", r"\1a"),
    (r"(her|at|gr)o", r"\1oes"),
    (r"(seraph|cherub)(?:im)?", r"\1im"),
    (r"(alumn|alg|vertebr)(?:a|ae)", r"\1ae"),
    (r"(alumn|syllab|vir|radi|nucle|fung|cact|stimul|termin|bacill|foc|uter"
     r"|loc|strat)(?:us|i)", r"\1i"),
    # Endings in -s
    (r"([^l]ias|[aeiou]las|[ejzr]as|[iu]am)", r"\1"),
    (r"(e[mn]u)s?", r"\1s"),
    (r"(alias|[^aou]us|t[lm]as|gas|ris)", r"\1es"),
    (r"(ax|test)is", r"\1es"),
    (r"([^\x00-\x7f])", r"\1"),
    (r"s?", "s"),
)]


def _match_case(model, text):
    """Give text the letter case of model."""
    if model == text:
        return text
    if model == model.lower():
        return text.lower()
    if model == model.upper():
        return text.upper()
    if model[0] == model[0].upper():
        return text[0].upper() + text[1:].lower()
    return text.lower()


def pluralize(word):
    """Return the plural of the English noun ``word``."""
    key = word.lower()
    if key in _IRREGULAR_PLURALS:
        return _match_case(word, key)
    if key in _IRREGULAR:
        return _match_case(word, _IRREGULAR[key])
    if not word or key in _UNCOUNTABLE:
        return word
    for pattern, new in _RULES:
        m = pattern.search(word)
        if m:
            model = m.group() or word[-1]
            return word[:m.start()] + _match_case(model, m.expand(new))
    return word
