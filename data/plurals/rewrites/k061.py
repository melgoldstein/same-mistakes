"""English noun pluralizer built on an ordered table of suffix rules.

Lookup order for a lower-case word:
  1. words whose plural is itself an irregular form (returned unchanged)
  2. irregular singulars (mapped to their plural)
  3. uncountable words (returned unchanged)
  4. suffix rules, most recently declared first; the first hit wins
  5. otherwise the word is returned unchanged
"""

import re

_FLAGS = re.IGNORECASE | re.ASCII
_SLOT = re.compile(r"\$(\d{1,2})")

_IRREGULAR_PAIRS = """
I we|me us|he they|she they|them them|myself ourselves|yourself yourselves
itself themselves|herself themselves|himself themselves|themself themselves
is are|was were|has have|this these|that those
echo echoes|dingo dingoes|volcano volcanoes|tornado tornadoes|torpedo torpedoes
genus genera|viscus viscera
stigma stigmata|stoma stomata|dogma dogmata|lemma lemmata|schema schemata
anathema anathemata
ox oxen|axe axes|die dice|yes yeses|foot feet|eave eaves|goose geese
tooth teeth|quiz quizzes|human humans|proof proofs|carve carves|valve valves
looey looies|thief thieves|groove grooves|pickaxe pickaxes|passerby passersby
"""

_UNCOUNTABLE_WORDS = frozenset("""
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

# Suffix rules in declaration order. Patterns are matched with re.search and
# anchored with \Z (JavaScript-style end of string). "$n" in a template is
# replaced by group n of the match ("$0" is the whole match).
_SUFFIX_RULES = [
    (r"s?\Z", "s"),
    (r"[^\x00-\x7f]\Z", "$0"),
    (r"([^aeiou]ese)\Z", "$1"),
    (r"(ax|test)is\Z", "$1es"),
    (r"(alias|[^aou]us|t[lm]as|gas|ris)\Z", "$1es"),
    (r"(e[mn]u)s?\Z", "$1s"),
    (r"([^l]ias|[aeiou]las|[ejzr]as|[iu]am)\Z", "$1"),
    (r"(alumn|syllab|vir|radi|nucle|fung|cact|stimul|termin|bacill|foc|uter|loc|strat)(?:us|i)\Z", "$1i"),
    (r"(alumn|alg|vertebr)(?:a|ae)\Z", "$1ae"),
    (r"(seraph|cherub)(?:im)?\Z", "$1im"),
    (r"(her|at|gr)o\Z", "$1oes"),
    (r"(agend|addend|millenni|dat|extrem|bacteri|desiderat|strat|candelabr|errat|ov|symposi|curricul|automat|quor)(?:a|um)\Z", "$1a"),
    (r"(apheli|hyperbat|periheli|asyndet|noumen|phenomen|criteri|organ|prolegomen|hedr|automat)(?:a|on)\Z", "$1a"),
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
    (r"\Athou\Z", "you"),
]

# Words that are never inflected, expressed as patterns. They are tried
# before every suffix rule because they were registered after them.
_FROZEN_PATTERNS = [
    r"pok[e\u00e9]mon\Z",
    r"[^aeiou]ese\Z",
    r"deer\Z",
    r"fish\Z",
    r"measles\Z",
    r"o[iu]s\Z",
    r"pox\Z",
    r"sheep\Z",
]


def _build_irregulars():
    to_plural = {}
    to_single = {}
    for entry in _IRREGULAR_PAIRS.replace("\n", "|").split("|"):
        entry = entry.strip()
        if not entry:
            continue
        single, plural = (part.lower() for part in entry.split())
        to_plural[single] = plural
        to_single[plural] = single
    return to_plural, to_single


def _compile_chain():
    frozen = [(re.compile(src, _FLAGS), "$0") for src in _FROZEN_PATTERNS]
    suffix = [(re.compile(src, _FLAGS), tpl) for src, tpl in _SUFFIX_RULES]
    # Checked from the end of the declaration list backwards.
    return list(reversed(frozen)) + list(reversed(suffix))


_SINGULAR_TO_PLURAL, _PLURAL_TO_SINGULAR = _build_irregulars()
_CHAIN = _compile_chain()


def _expand(template, captures):
    def pick(found):
        slot = int(found.group(1))
        if slot < len(captures) and captures[slot]:
            return captures[slot]
        return ""

    return _SLOT.sub(pick, template)


def _match_case(source, token):
    if source == token:
        return token
    if source == source.lower():
        return token.lower()
    if source == source.upper():
        return token.upper()
    if source[:1] == source[:1].upper():
        return token[:1].upper() + token[1:].lower()
    return token.lower()


def _apply(word, pattern, template):
    hit = pattern.search(word)
    if hit is None:
        return word
    captures = [hit.group(0)] + list(hit.groups())
    text = _expand(template, captures)
    if hit.group(0) == "":
        source = word[hit.start() - 1]
    else:
        source = hit.group(0)
    return word[: hit.start()] + _match_case(source, text) + word[hit.end():]


def pluralize(word):
    if word in _PLURAL_TO_SINGULAR:
        return _match_case(word, word)
    if word in _SINGULAR_TO_PLURAL:
        return _match_case(word, _SINGULAR_TO_PLURAL[word])
    if not word or word in _UNCOUNTABLE_WORDS:
        return word
    for pattern, template in _CHAIN:
        if pattern.search(word):
            return _apply(word, pattern, template)
    return word
