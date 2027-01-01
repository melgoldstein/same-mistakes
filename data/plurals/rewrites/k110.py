"""Table-driven English noun pluralizer.

Public entry point: pluralize(word) -> plural form of a lower-case noun.

The engine keeps three lookup tables (irregular forward, irregular reverse,
and uncountable tokens) plus an ordered list of (pattern, template) pairs.
Patterns are tried from the most recently registered one backwards, and the
first pattern that matches decides the result.
"""

import re

_REGEX_FLAGS = re.ASCII | re.IGNORECASE
_TEMPLATE_SLOT = re.compile(r"\$(\d{1,2})")

# (singular, plural) pairs. Registration order matters for the reverse table:
# a later pair with the same plural overrides an earlier one ("they" -> "she").
_IRREGULAR_PAIRS = (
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
    ("echo", "echoes"),
    ("dingo", "dingoes"),
    ("volcano", "volcanoes"),
    ("tornado", "tornadoes"),
    ("torpedo", "torpedoes"),
    ("genus", "genera"),
    ("viscus", "viscera"),
    ("stigma", "stigmata"),
    ("stoma", "stomata"),
    ("dogma", "dogmata"),
    ("lemma", "lemmata"),
    ("schema", "schemata"),
    ("anathema", "anathemata"),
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

# Ordered plural rules. Each entry: (regex source, replacement template).
# Written so that \Z stands for end-of-input (the Python equivalent of JS $).
_PLURAL_SPECS = (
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
)

# Literal rule that is appended after the list above.
_LITERAL_PLURAL_RULES = (
    (r"^thou\Z", "you"),
)

# Words that never change. Stored lower-case.
_UNCOUNTABLE_WORDS = (
    "adulthood", "advice", "agenda", "aid", "aircraft", "alcohol", "ammo",
    "analytics", "anime", "athletics", "audio", "bison", "blood", "bream",
    "buffalo", "butter", "carp", "cash", "chassis", "chess", "clothing", "cod",
    "commerce", "cooperation", "corps", "debris", "diabetes", "digestion", "elk",
    "energy", "equipment", "excretion", "expertise", "firmware", "flounder",
    "fun", "gallows", "garbage", "graffiti", "hardware", "headquarters",
    "health", "herpes", "highjinks", "homework", "housework", "information",
    "jeans", "justice", "kudos", "labour", "literature", "machinery", "mackerel",
    "mail", "media", "mews", "moose", "music", "mud", "manga", "news", "only",
    "personnel", "pike", "plankton", "pliers", "police", "pollution", "premises",
    "rain", "research", "rice", "salmon", "scissors", "series", "sewage",
    "shambles", "shrimp", "software", "species", "staff", "swine", "tennis",
    "traffic", "transportation", "trout", "tuna", "wealth", "welfare", "whiting",
    "wildebeest", "wildlife", "you",
)

# Uncountable patterns. Each is also registered as a plural and singular rule
# that maps the match to itself.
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


def _match_case(sample, token):
    """Return token re-cased to follow the style of sample."""
    if sample == token:
        return token
    if sample == sample.lower():
        return token.lower()
    if sample == sample.upper():
        return token.upper()
    if sample[:1] == sample[:1].upper():
        return token[:1].upper() + token[1:].lower()
    return token.lower()


def _expand(template, slots):
    """Fill $N references from slots; missing or falsy values become ''."""

    def pick(found):
        position = int(found.group(1))
        value = slots[position] if position < len(slots) else None
        return str(value) if value else ""

    return _TEMPLATE_SLOT.sub(pick, template)


class _NounEngine:
    def __init__(self):
        self._forward = {}
        self._reverse = {}
        for singular, plural in _IRREGULAR_PAIRS:
            self._forward[singular.lower()] = plural.lower()
            self._reverse[plural.lower()] = singular.lower()

        self._uncountable = frozenset(_UNCOUNTABLE_WORDS)

        rules = [self._build(src, tpl) for src, tpl in _PLURAL_SPECS]
        rules += [self._build(src, tpl) for src, tpl in _LITERAL_PLURAL_RULES]
        rules += [self._build(src, "$0") for src in _UNCOUNTABLE_PATTERNS]
        self._plural_rules = rules

    @staticmethod
    def _build(source, template):
        return re.compile(source, _REGEX_FLAGS), template

    def _apply(self, token, word, rules):
        if not token or token in self._uncountable:
            return word
        for pattern, template in reversed(rules):
            if pattern.search(word):
                return self._substitute(word, pattern, template)
        return word

    @staticmethod
    def _substitute(word, pattern, template):
        found = pattern.search(word)
        start, end = found.span()
        slots = [found.group(0), *found.groups(), start, word]
        text = _expand(template, slots)
        if found.group(0) == "":
            # Empty matches take their case from the character before them.
            anchor = word[start - 1] if start > 0 else ""
            text = _match_case(anchor, text)
        else:
            text = _match_case(found.group(0), text)
        return word[:start] + text + word[end:]

    def pluralize_word(self, word):
        token = word.lower()
        if token in self._reverse:
            return _match_case(word, token)
        if token in self._forward:
            return _match_case(word, self._forward[token])
        return self._apply(token, word, self._plural_rules)


_ENGINE = _NounEngine()


def pluralize(word):
    """Return the plural form of a lower-case English noun."""
    return _ENGINE.pluralize_word(word)
