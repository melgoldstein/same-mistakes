"""English noun pluralizer built from a small table of rules.

Public entry point: pluralize(word) -> str, for lower-case English nouns.
Only the standard library is used.
"""

import re

_PATTERN_FLAGS = re.IGNORECASE | re.ASCII

# Latin and Greek stem groups that show up in more than one rule.
_LATIN_US_STEMS = (
    "alumn|syllab|vir|radi|nucle|fung|cact|stimul|termin|bacill|foc|uter|loc|strat"
)
_LATIN_UM_STEMS = (
    "agend|addend|millenni|dat|extrem|bacteri|desiderat|strat|candelabr|errat|"
    "ov|symposi|curricul|automat|quor"
)
_GREEK_ON_STEMS = (
    "apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|organ|"
    "prolegomen|hedr|automat"
)

# Words whose plural is not reachable by suffix rules.
# Each entry is (singular, plural).
_IRREGULAR_PAIRS = (
    ("i", "we"), ("me", "us"), ("he", "they"), ("she", "they"),
    ("them", "them"), ("myself", "ourselves"), ("yourself", "yourselves"),
    ("itself", "themselves"), ("herself", "themselves"),
    ("himself", "themselves"), ("themself", "themselves"),
    ("is", "are"), ("was", "were"), ("has", "have"),
    ("this", "these"), ("that", "those"),
    ("echo", "echoes"), ("dingo", "dingoes"), ("volcano", "volcanoes"),
    ("tornado", "tornadoes"), ("torpedo", "torpedoes"),
    ("genus", "genera"), ("viscus", "viscera"),
    ("stigma", "stigmata"), ("stoma", "stomata"), ("dogma", "dogmata"),
    ("lemma", "lemmata"), ("schema", "schemata"), ("anathema", "anathemata"),
    ("ox", "oxen"), ("axe", "axes"), ("die", "dice"), ("yes", "yeses"),
    ("foot", "feet"), ("eave", "eaves"), ("goose", "geese"),
    ("tooth", "teeth"), ("quiz", "quizzes"), ("human", "humans"),
    ("proof", "proofs"), ("carve", "carves"), ("valve", "valves"),
    ("looey", "looies"), ("thief", "thieves"), ("groove", "grooves"),
    ("pickaxe", "pickaxes"), ("passerby", "passersby"),
)

_SINGULAR_TO_PLURAL = {single: plural for single, plural in _IRREGULAR_PAIRS}
_ALREADY_PLURAL = frozenset(plural for _, plural in _IRREGULAR_PAIRS)

# Plural rules as (pattern, template). Later entries take priority over
# earlier ones, so the table is scanned from the end.
_PLURAL_RULES = (
    (r"s?\Z", "s"),
    (r"[^\x00-\x7f]\Z", "$0"),
    (r"([^aeiou]ese)\Z", "$1"),
    (r"(ax|test)is\Z", "$1es"),
    (r"(alias|[^aou]us|t[lm]as|gas|ris)\Z", "$1es"),
    (r"(e[mn]u)s?\Z", "$1s"),
    (r"([^l]ias|[aeiou]las|[ejzr]as|[iu]am)\Z", "$1"),
    (r"(" + _LATIN_US_STEMS + r")(?:us|i)\Z", "$1i"),
    (r"(alumn|alg|vertebr)(?:a|ae)\Z", "$1ae"),
    (r"(seraph|cherub)(?:im)?\Z", "$1im"),
    (r"(her|at|gr)o\Z", "$1oes"),
    (r"(" + _LATIN_UM_STEMS + r")(?:a|um)\Z", "$1a"),
    (r"(" + _GREEK_ON_STEMS + r")(?:a|on)\Z", "$1a"),
    (r"sis\Z", "ses"),
    (r"(?:(kni|wi|li)fe|(ar|l|ea|eo|oa|hoo)f)\Z", "$1$2ves"),
    (r"([^aeiouy]|qu)y\Z", "$1ies"),
    (r"([^ch][ieo][ln])ey\Z", "$1ies"),
    (r"(x|ch|ss|sh|zz)\Z", "$1es"),
    (r"(matr|cod|mur|sil|vert|ind|append)(?:ix|ex)\Z", "$1ices"),
    (r"\b((?:tit)?m|l)(?:ice|ouse)\Z", "$1ice"),
    (r"(pe)(?:rson|ople)\Z", "$1ople"),
    (r"(child)(?:ren)?\Z", "$1ren"),
    (r"eaux\Z", "$0"),
    (r"m[ae]n\Z", "men"),
    (r"^thou\Z", "you"),
)

# Words and patterns that never change. Any match leaves the word as is.
_UNCOUNTABLE_WORDS = frozenset(
    """
    adulthood advice agenda aid aircraft alcohol ammo analytics anime
    athletics audio bison blood bream buffalo butter carp cash chassis chess
    clothing cod commerce cooperation corps debris diabetes digestion elk
    energy equipment excretion expertise firmware flounder fun gallows
    garbage graffiti hardware headquarters health herpes highjinks homework
    housework information jeans justice kudos labour literature machinery
    mackerel mail media mews moose music mud manga news only personnel pike
    plankton pliers police pollution premises rain research rice salmon
    scissors series sewage shambles shrimp software species staff swine
    tennis traffic transportation trout tuna wealth welfare whiting
    wildebeest wildlife you
    """.split()
)

_UNCOUNTABLE_PATTERNS = tuple(
    re.compile(p, _PATTERN_FLAGS)
    for p in (
        r"pok[eé]mon\Z",
        r"[^aeiou]ese\Z",   # chinese, japanese
        r"deer\Z",          # deer, reindeer
        r"fish\Z",          # fish, blowfish, angelfish
        r"measles\Z",
        r"o[iu]s\Z",        # carnivorous
        r"pox\Z",           # chickpox, smallpox
        r"sheep\Z",
    )
)

_COMPILED_RULES = tuple(
    (re.compile(pattern, _PATTERN_FLAGS), template)
    for pattern, template in _PLURAL_RULES
)

_TEMPLATE_REF = re.compile(r"\$(\d{1,2})")


def _fill_template(template, captured):
    """Expand $N references from captured groups; missing groups become ''."""

    def substitute(ref):
        index = int(ref.group(1))
        if index < len(captured) and captured[index]:
            return captured[index]
        return ""

    return _TEMPLATE_REF.sub(substitute, template)


def _rewrite_once(word, compiled, template):
    """Replace the first match of compiled in word, or return None."""
    hit = compiled.search(word)
    if hit is None:
        return None
    captured = (hit.group(0),) + hit.groups()
    replacement = _fill_template(template, captured)
    return word[:hit.start()] + replacement + word[hit.end():]


def _is_uncountable(word):
    if word in _UNCOUNTABLE_WORDS:
        return True
    return any(pattern.search(word) for pattern in _UNCOUNTABLE_PATTERNS)


def pluralize(word):
    """Return the plural form of a lower-case English noun."""
    if word in _ALREADY_PLURAL:
        return word
    if word in _SINGULAR_TO_PLURAL:
        return _SINGULAR_TO_PLURAL[word]
    if not word or _is_uncountable(word):
        return word

    for compiled, template in reversed(_COMPILED_RULES):
        rewritten = _rewrite_once(word, compiled, template)
        if rewritten is not None:
            return rewritten
    return word


if __name__ == "__main__":
    import sys

    for arg in sys.argv[1:]:
        print(pluralize(arg))
