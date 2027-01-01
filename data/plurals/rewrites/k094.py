"""English pluralization modelled on the behaviour of npm "pluralize" plural().

Lookup order: known plurals, whole-word irregulars, invariant words, then
suffix rules (most specific first).  Quirks of the original are kept on
purpose, e.g. waltz -> waltzs, german -> germen, virus -> viri, lens -> lens.
"""

import re

_IRREGULAR = dict(pair.split(":") for pair in """
    i:we me:us he:they she:they them:them myself:ourselves
    yourself:yourselves itself:themselves herself:themselves
    himself:themselves themself:themselves is:are was:were has:have
    this:these that:those thou:you
    echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes
    torpedo:torpedoes
    genus:genera viscus:viscera
    stigma:stigmata stoma:stomata dogma:dogmata lemma:lemmata
    schema:schemata anathema:anathemata
    ox:oxen axe:axes die:dice yes:yeses foot:feet eave:eaves goose:geese
    tooth:teeth quiz:quizzes human:humans proof:proofs carve:carves
    valve:valves looey:looies thief:thieves groove:grooves
    pickaxe:pickaxes passerby:passersby canvas:canvases
""".split())

_KNOWN_PLURALS = frozenset(_IRREGULAR.values())

_INVARIANT = frozenset("""
    adulthood advice agenda aid aircraft alcohol ammo analytics anime
    athletics audio bison blood bream buffalo butter carp cash chassis chess
    clothing cod commerce cooperation corps debris diabetes digestion elk
    energy equipment excretion expertise firmware flounder fun gallows
    garbage graffiti hardware headquarters health herpes highjinks homework
    housework information jeans justice kudos labour literature machinery
    mackerel mail manga media mews moose mud music news only personnel pike
    plankton pliers police pollution premises rain research rice salmon
    scissors series sewage shambles shrimp software staff swine tennis
    traffic transportation trout tuna wealth welfare whiting wildebeest
    wildlife you
""".split())

# (what the word ends with, the part of it to drop, what to add instead).
# The first matching line wins.
_SUFFIX_RULES = [
    (re.compile("(?:%s)\\Z" % context), re.compile("(?:%s)\\Z" % drop), add)
    for context, drop, add in (
        # Unchanged families.
        ("pok[eé]mon|[^aeiou]ese|deer|fish|measles|o[iu]s|pox|sheep|eaux",
         "", ""),
        # Old English leftovers.
        ("m[ae]n", "[ae]n", "en"),
        ("children", "", ""),
        ("child", "", "ren"),
        ("people", "", ""),
        ("person", "rson", "ople"),
        (r"\b(?:m|titm|l)(?:ouse|ice)", "ouse|ice", "ice"),
        # Sibilants, after the Latin -ix/-ex nouns.
        ("(?:append|cod|ind|matr|mur|sil|vert)[ei]x", "[ei]x", "ices"),
        ("x|ch|sh|ss|zz", "", "es"),
        # -y and -ey.
        ("[^ch][eio][ln]ey", "ey", "ies"),
        ("(?:[^aeiouy]|qu)y", "y", "ies"),
        # -f and -fe.
        ("(?:kni|li|wi)fe", "fe", "ves"),
        ("(?:ar|l|ea|eo|oa|hoo)f", "f", "ves"),
        # Greek, Latin and Hebrew.
        ("sis", "is", "es"),
        ("(?:apheli|asyndet|automat|criteri|hedr|hyperbat|noumen|organ"
         "|periheli|phenomen|prolegomen)(?:on|a)", "on|a", "a"),
        ("(?:addend|agend|automat|bacteri|candelabr|curricul|dat|desiderat"
         "|errat|extrem|millenni|ov|quor|strat|symposi)(?:um|a)",
         "um|a", "a"),
        ("(?:at|gr|her)o", "", "es"),
        ("cherub|seraph", "", "im"),
        ("(?:alg|alumn|vertebr)a", "", "e"),
        ("(?:alumn|bacill|cact|foc|fung|loc|nucle|radi|stimul|strat|syllab"
         "|termin|uter|vir)us", "us", "i"),
        # Remaining -s words and look-alikes.
        ("[^l]ias|[aeiou]las|[ejrz]as|[iu]am", "", ""),
        ("e[mn]us", "", ""),
        ("alias|[^aou]us|t[lm]as|gas|ris", "", "es"),
        ("(?:ax|test)is", "is", "es"),
        (r"s|[^\x00-\x7f]", "", ""),
        # Everything else.
        ("", "", "s"),
    )
]


def _match_case(source, target):
    """Give target the letter case of source."""
    if source == source.lower():
        return target
    if source == source.upper():
        return target.upper()
    if source[0].isupper():
        return target[0].upper() + target[1:]
    return target


def pluralize(word):
    """Return the plural of an English noun given in the singular."""
    key = word.lower()
    if not key or key in _KNOWN_PLURALS:
        return word
    if key in _IRREGULAR:
        return _match_case(word, _IRREGULAR[key])
    if key in _INVARIANT:
        return word
    for context, drop, add in _SUFFIX_RULES:
        if context.search(key):
            stem = word[:drop.search(key).start()]
            shout = len(word) > 1 and word == word.upper() != key
            return stem + (add.upper() if shout else add)
    return word
