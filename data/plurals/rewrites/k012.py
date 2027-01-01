"""English pluralization of nouns, a stand-in for pluralize.plural(word) from npm."""
import re

__all__ = ["pluralize"]

# Whole-word irregular forms: singular -> plural.
_IRREGULAR = dict(pair.split(":") for pair in """
i:we me:us he:they she:they them:them myself:ourselves yourself:yourselves
itself:themselves herself:themselves himself:themselves themself:themselves
is:are was:were has:have this:these that:those my:our its:their his:their
her:their echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes
torpedo:torpedoes genus:genera viscus:viscera stigma:stigmata stoma:stomata
dogma:dogmata lemma:lemmata schema:schemata anathema:anathemata ox:oxen
axe:axes die:dice yes:yeses foot:feet eave:eaves goose:geese tooth:teeth
quiz:quizzes human:humans proof:proofs carve:carves valve:valves looey:looies
thief:thieves groove:grooves pickaxe:pickaxes passerby:passersby canvas:canvases
""".split())

_IRREGULAR_PLURALS = frozenset(_IRREGULAR.values())

# Words whose plural is the same as the singular.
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

# (pattern, replacement), most specific first; the first match wins.
# A replacement of None means the word does not change.
_RULES = [(re.compile(pattern, re.IGNORECASE), repl) for pattern, repl in [
    # invariant endings
    (r"pok[eé]mon$", None),
    (r"[^aeiou]ese$", None),
    (r"deer$", None),
    (r"fish$", None),
    (r"measles$", None),
    (r"o[iu]s$", None),
    (r"pox$", None),
    (r"sheep$", None),
    # special cases
    (r"^thou$", "you"),
    (r"m[ae]n$", "men"),
    (r"eaux$", None),
    (r"(child)(?:ren)?$", r"\1ren"),
    (r"(pe)(?:rson|ople)$", r"\1ople"),
    (r"\b((?:tit)?m|l)(?:ice|ouse)$", r"\1ice"),
    (r"(matr|cod|mur|sil|vert|ind|append)(?:ix|ex)$", r"\1ices"),
    (r"(x|ch|ss|sh|zz)$", r"\1es"),
    (r"([^ch][ieo][ln])ey$", r"\1ies"),
    (r"([^aeiou]|qu)y$", r"\1ies"),
    (r"(?:(kni|wi|li)fe|(ar|l|ea|eo|oa|hoo)f)$", r"\1\2ves"),
    (r"sis$", "ses"),
    (r"(apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|organ|"
     r"prolegomen|hedr|automat)(?:a|on)$", r"\1a"),
    (r"(agend|addend|millenni|dat|extrem|bacteri|desiderat|strat|candelabr|"
     r"errat|ov|symposi|curricul|quor)(?:a|um)$", r"\1a"),
    (r"(her|at|gr)o$", r"\1oes"),
    (r"(alumn|alg|vertebr)(?:a|ae)$", r"\1ae"),
    (r"(cod|mur|sil|vert|ind)ices$", r"\1ices"),
    (r"(alumn|syllab|vir|radi|nucle|fung|cact|stimul|termin|bacill|foc|uter|"
     r"loc|strat)(?:us|i)$", r"\1i"),
    (r"(seraph|cherub)(?:im)?$", r"\1im"),
    (r"(e[mn]u)s?$", r"\1s"),
    (r"([^l]ias|[aeiou]las|[ejzr]as|[iu]am)$", r"\1"),
    (r"(alias|[^aou]us|t[lm]as|gas|ris)$", r"\1es"),
    (r"(ax|test)is$", r"\1es"),
    (r"([^aeiou]ese)$", r"\1"),
    (r"s$", "s"),
    # default
    (r"$", "s"),
]]


def pluralize(word):
    """Return the plural of an English noun given in the singular."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _IRREGULAR_PLURALS or word in _UNCOUNTABLE:
        return word
    for pattern, repl in _RULES:
        match = pattern.search(word)
        if match:
            if repl is None:
                return word
            return word[:match.start()] + match.expand(repl) + word[match.end():]
    return word
