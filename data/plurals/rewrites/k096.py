"""Plural forms for English nouns, driven by an ordered table of suffix rules.

Lookup order for a word:
  1. words whose plural is the word itself (irregular plurals),
  2. irregular singular-to-plural swaps,
  3. the suffix table, scanned from its last row to its first; a row marked
     as an identity row (or a word in the no-change list) leaves the word as is.
"""

import re

_CASE_FLAGS = re.ASCII | re.IGNORECASE
_REF_TOKEN = re.compile(r"\$(\d{1,2})")

# (singular, plural) pairs. Order matters only where a plural repeats.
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
    ("lemma", "lemmata"), ("schema", "schemata"),
    ("anathema", "anathemata"),
    ("ox", "oxen"), ("axe", "axes"), ("die", "dice"), ("yes", "yeses"),
    ("foot", "feet"), ("eave", "eaves"), ("goose", "geese"),
    ("tooth", "teeth"), ("quiz", "quizzes"), ("human", "humans"),
    ("proof", "proofs"), ("carve", "carves"), ("valve", "valves"),
    ("looey", "looies"), ("thief", "thieves"), ("groove", "grooves"),
    ("pickaxe", "pickaxes"), ("passerby", "passersby"),
)

_SWAP_TO_PLURAL = {}
for _single, _plural in _IRREGULAR_PAIRS:
    _SWAP_TO_PLURAL[_single] = _plural
_ALREADY_PLURAL = frozenset(_plural for _, _plural in _IRREGULAR_PAIRS)

# Words that never change.
_NO_CHANGE_WORDS = frozenset((
    "adulthood", "advice", "agenda", "aid", "aircraft", "alcohol", "ammo",
    "analytics", "anime", "athletics", "audio", "bison", "blood", "bream",
    "buffalo", "butter", "carp", "cash", "chassis", "chess", "clothing",
    "cod", "commerce", "cooperation", "corps", "debris", "diabetes",
    "digestion", "elk", "energy", "equipment", "excretion", "expertise",
    "firmware", "flounder", "fun", "gallows", "garbage", "graffiti",
    "hardware", "headquarters", "health", "herpes", "highjinks", "homework",
    "housework", "information", "jeans", "justice", "kudos", "labour",
    "literature", "machinery", "mackerel", "mail", "media", "mews", "moose",
    "music", "mud", "manga", "news", "only", "personnel", "pike", "plankton",
    "pliers", "police", "pollution", "premises", "rain", "research", "rice",
    "salmon", "scissors", "series", "sewage", "shambles", "shrimp",
    "software", "species", "staff", "swine", "tennis", "traffic",
    "transportation", "trout", "tuna", "wealth", "welfare", "whiting",
    "wildebeest", "wildlife", "you",
))

# Patterns that also mean "no change" (matched anywhere, searched not anchored).
_NO_CHANGE_PATTERNS = (
    r"pok[\u00e9e]mon\Z",
    r"[^aeiou]ese\Z",
    r"deer\Z",
    r"fish\Z",
    r"measles\Z",
    r"o[iu]s\Z",
    r"pox\Z",
    r"sheep\Z",
)

# (pattern, template). Templates use $0 for the whole match, $1.. for groups.
_SUFFIX_TABLE = (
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
    (r"^thou\Z", "you"),
)

_ROW_TABLE = [(re.compile(p, _CASE_FLAGS), t) for p, t in _SUFFIX_TABLE]
_ROW_TABLE += [(re.compile(p, _CASE_FLAGS), "$0") for p in _NO_CHANGE_PATTERNS]


def _expand(template, groups):
    def pick(ref):
        slot = int(ref.group(1))
        if slot < len(groups) and groups[slot]:
            return groups[slot]
        return ""
    return _REF_TOKEN.sub(pick, template)


def _carry_case(model, produced):
    if model == produced:
        return produced
    if model == model.lower():
        return produced.lower()
    if model == model.upper():
        return produced.upper()
    if model[0] == model[0].upper():
        return produced[:1].upper() + produced[1:].lower()
    return produced.lower()


def _rewrite(word, pattern, template):
    hit = pattern.search(word)
    groups = (hit.group(0),) + hit.groups()
    produced = _expand(template, groups)
    if hit.group(0) == "":
        piece = _carry_case(word[hit.start() - 1], produced)
    else:
        piece = _carry_case(hit.group(0), produced)
    return word[:hit.start()] + piece + word[hit.end():]


def _scan_rows(word, token):
    if not token or token in _NO_CHANGE_WORDS:
        return word
    for pattern, template in reversed(_ROW_TABLE):
        if pattern.search(word):
            return _rewrite(word, pattern, template)
    return word


def pluralize(word):
    token = word.lower()
    if token in _ALREADY_PLURAL:
        return _carry_case(word, token)
    if token in _SWAP_TO_PLURAL:
        return _carry_case(word, _SWAP_TO_PLURAL[token])
    return _scan_rows(word, token)
