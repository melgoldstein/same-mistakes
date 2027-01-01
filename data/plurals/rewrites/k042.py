"""English plural forms for lowercase nouns, driven by an ordered rule table.

Public entry point: pluralize(word) -> str
"""

import re

_MATCH_FLAGS = re.ASCII | re.IGNORECASE
_SLOT_PATTERN = re.compile(r"\$(\d{1,2})")

# (singular, plural) pairs that bypass the regular rules.
_IRREGULAR_PAIRS = (
    # Pronouns and short function words.
    ("I", "we"),
    ("me", "us"),
    ("he", "they"),
    ("she", "they"),
    ("them", "them"),
    ("myself", "ourselves"),
    ("yourself", "yourselves"),
    ("itself", "themselves"),
    ("herself", "themselves"),
    ("himself", "themselves"),
    ("themself", "themselves"),
    ("is", "are"),
    ("was", "were"),
    ("has", "have"),
    ("this", "these"),
    ("that", "those"),
    # Ending in a consonant plus "o".
    ("echo", "echoes"),
    ("dingo", "dingoes"),
    ("volcano", "volcanoes"),
    ("tornado", "tornadoes"),
    ("torpedo", "torpedoes"),
    # Ending in "us".
    ("genus", "genera"),
    ("viscus", "viscera"),
    # Ending in "ma".
    ("stigma", "stigmata"),
    ("stoma", "stomata"),
    ("dogma", "dogmata"),
    ("lemma", "lemmata"),
    ("schema", "schemata"),
    ("anathema", "anathemata"),
    # Everything else.
    ("ox", "oxen"),
    ("axe", "axes"),
    ("die", "dice"),
    ("yes", "yeses"),
    ("foot", "feet"),
    ("eave", "eaves"),
    ("goose", "geese"),
    ("tooth", "teeth"),
    ("quiz", "quizzes"),
    ("human", "humans"),
    ("proof", "proofs"),
    ("carve", "carves"),
    ("valve", "valves"),
    ("looey", "looies"),
    ("thief", "thieves"),
    ("groove", "grooves"),
    ("pickaxe", "pickaxes"),
    ("passerby", "passersby"),
)

# Ordered (pattern, replacement) pairs. Later entries win, so this table is
# scanned from the bottom up. Patterns are anchored with \Z (JS "$" semantics).
_PLURAL_RULE_TABLE = (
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

# Words that never change, matched as whole tokens.
_UNCOUNTABLE_LITERALS = (
    "adulthood", "advice", "agenda", "aid", "aircraft", "alcohol", "ammo",
    "analytics", "anime", "athletics", "audio", "bison", "blood", "bream",
    "buffalo", "butter", "carp", "cash", "chassis", "chess", "clothing", "cod",
    "commerce", "cooperation", "corps", "debris", "diabetes", "digestion", "elk",
    "energy", "equipment", "excretion", "expertise", "firmware", "flounder",
    "fun", "gallows", "garbage", "graffiti", "hardware", "headquarters", "health",
    "herpes", "highjinks", "homework", "housework", "information", "jeans",
    "justice", "kudos", "labour", "literature", "machinery", "mackerel", "mail",
    "media", "mews", "moose", "music", "mud", "manga", "news", "only",
    "personnel", "pike", "plankton", "pliers", "police", "pollution", "premises",
    "rain", "research", "rice", "salmon", "scissors", "series", "sewage",
    "shambles", "shrimp", "software", "species", "staff", "swine", "tennis",
    "traffic", "transportation", "trout", "tuna", "wealth", "welfare", "whiting",
    "wildebeest", "wildlife", "you",
)

# Words matched by suffix or shape. Each one leaves the word untouched.
_UNCOUNTABLE_PATTERNS = (
    r"pok[e\u00e9]mon\Z",
    r"[^aeiou]ese\Z",
    r"deer\Z",
    r"fish\Z",
    r"measles\Z",
    r"o[iu]s\Z",
    r"pox\Z",
    r"sheep\Z",
)


def _fill_slot(captured, slot):
    """Return capture group `slot` as text, or "" when absent or empty."""
    if slot < len(captured) and captured[slot]:
        return captured[slot]
    return ""


class PluralEngine:
    """Compiles the rule data once and answers plural queries."""

    def __init__(self, pairs, rule_table, literals, patterns):
        self._swap_to_plural = {}
        self._already_plural = set()
        for singular, plural in pairs:
            self._swap_to_plural[singular.lower()] = plural.lower()
            self._already_plural.add(plural.lower())
        self._frozen = frozenset(word.lower() for word in literals)
        self._ruleset = [(re.compile(src, _MATCH_FLAGS), repl) for src, repl in rule_table]
        self._ruleset.extend(
            (re.compile(src, _MATCH_FLAGS), "$0") for src in patterns
        )

    def pluralize(self, word):
        key = word.lower()
        if key in self._already_plural:
            return key
        if key in self._swap_to_plural:
            return self._swap_to_plural[key]
        if not key or key in self._frozen:
            return word
        for pattern, repl in reversed(self._ruleset):
            if pattern.search(word):
                return self._rewrite(word, pattern, repl)
        return word

    @staticmethod
    def _rewrite(word, pattern, repl):
        hit = pattern.search(word)
        captured = (hit.group(0),) + hit.groups()
        filled = _SLOT_PATTERN.sub(
            lambda m: _fill_slot(captured, int(m.group(1))), repl
        )
        return word[: hit.start()] + filled + word[hit.end():]


_ENGINE = PluralEngine(
    _IRREGULAR_PAIRS,
    _PLURAL_RULE_TABLE,
    _UNCOUNTABLE_LITERALS,
    _UNCOUNTABLE_PATTERNS,
)


def pluralize(word):
    """Return the plural form of a lowercase English noun."""
    return _ENGINE.pluralize(word)
