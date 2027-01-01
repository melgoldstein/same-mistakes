"""Standard-library English noun pluralizer.

Rules are tried most-recently-registered first. Exact-match tables
(irregular pairs, uncountable words) short-circuit the rule scan.
"""

import re

_RE_FLAGS = re.IGNORECASE | re.ASCII

# Irregular (singular, plural) pairs, lowercase.
_IRREGULAR_PAIRS = (
    ("I", "we"), ("me", "us"), ("he", "they"), ("she", "they"), ("them", "them"),
    ("myself", "ourselves"), ("yourself", "yourselves"), ("itself", "themselves"),
    ("herself", "themselves"), ("himself", "themselves"), ("themself", "themselves"),
    ("is", "are"), ("was", "were"), ("has", "have"), ("this", "these"), ("that", "those"),
    ("echo", "echoes"), ("dingo", "dingoes"), ("volcano", "volcanoes"),
    ("tornado", "tornadoes"), ("torpedo", "torpedoes"),
    ("genus", "genera"), ("viscus", "viscera"),
    ("stigma", "stigmata"), ("stoma", "stomata"), ("dogma", "dogmata"),
    ("lemma", "lemmata"), ("schema", "schemata"), ("anathema", "anathemata"),
    ("ox", "oxen"), ("axe", "axes"), ("die", "dice"), ("yes", "yeses"),
    ("foot", "feet"), ("eave", "eaves"), ("goose", "geese"), ("tooth", "teeth"),
    ("quiz", "quizzes"), ("human", "humans"), ("proof", "proofs"),
    ("carve", "carves"), ("valve", "valves"), ("looey", "looies"),
    ("thief", "thieves"), ("groove", "grooves"), ("pickaxe", "pickaxes"),
    ("passerby", "passersby"),
)

# Ordered plural rules: (pattern, template). Template uses $0..$n.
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

# Uncountable words that are matched by exact lowercase token.
_FROZEN_WORDS = frozenset((
    "adulthood", "advice", "agenda", "aid", "aircraft", "alcohol", "ammo",
    "analytics", "anime", "athletics", "audio", "bison", "blood", "bream",
    "buffalo", "butter", "carp", "cash", "chassis", "chess", "clothing", "cod",
    "commerce", "cooperation", "corps", "debris", "diabetes", "digestion", "elk",
    "energy", "equipment", "excretion", "expertise", "firmware", "flounder", "fun",
    "gallows", "garbage", "graffiti", "hardware", "headquarters", "health",
    "herpes", "highjinks", "homework", "housework", "information", "jeans",
    "justice", "kudos", "labour", "literature", "machinery", "mackerel", "mail",
    "media", "mews", "moose", "music", "mud", "manga", "news", "only", "personnel",
    "pike", "plankton", "pliers", "police", "pollution", "premises", "rain",
    "research", "rice", "salmon", "scissors", "series", "sewage", "shambles",
    "shrimp", "software", "species", "staff", "swine", "tennis", "traffic",
    "transportation", "trout", "tuna", "wealth", "welfare", "whiting",
    "wildebeest", "wildlife", "you",
))

# Uncountable patterns; each is appended as a rule that keeps the word as-is.
_FROZEN_PATTERNS = (
    r"pok[eé]mon\Z",
    r"[^aeiou]ese\Z",
    r"deer\Z",
    r"fish\Z",
    r"measles\Z",
    r"o[iu]s\Z",
    r"pox\Z",
    r"sheep\Z",
)

_PLACEHOLDER = re.compile(r"\$(\d{1,2})")


def _fill_template(template, pieces):
    """Expand $n placeholders from pieces[0] (whole match) and groups."""
    def lookup(found):
        slot = int(found.group(1))
        if slot < len(pieces) and pieces[slot]:
            return pieces[slot]
        return ""
    return _PLACEHOLDER.sub(lookup, template)


def _follow_case(sample, token):
    """Return token shaped like sample's casing."""
    if sample == token:
        return token
    if sample == sample.lower():
        return token.lower()
    if sample == sample.upper():
        return token.upper()
    if sample[0] == sample[0].upper():
        return token[:1].upper() + token[1:].lower()
    return token.lower()


class _NounEngine:
    def __init__(self):
        self._swap_to_plural = {}
        self._plural_to_swap = {}
        for singular, plural in _IRREGULAR_PAIRS:
            self._swap_to_plural[singular.lower()] = plural.lower()
            self._plural_to_swap[plural.lower()] = singular.lower()

        self._rules = [
            (re.compile(pattern, _RE_FLAGS), template)
            for pattern, template in _PLURAL_RULE_TABLE
        ]
        self._rules.extend(
            (re.compile(pattern, _RE_FLAGS), "$0") for pattern in _FROZEN_PATTERNS
        )

    def _rewrite(self, word, token):
        if not token or token in _FROZEN_WORDS:
            return word
        for pattern, template in reversed(self._rules):
            hit = pattern.search(word)
            if hit is None:
                continue
            whole = hit.group(0)
            pieces = [whole] + [grp if grp is not None else "" for grp in hit.groups()]
            produced = _fill_template(template, pieces)
            if whole == "":
                anchor = word[hit.start() - 1]
            else:
                anchor = whole
            return word[:hit.start()] + _follow_case(anchor, produced) + word[hit.end():]
        return word

    def plural(self, word):
        token = word.lower()
        if token in self._plural_to_swap:
            return _follow_case(word, token)
        if token in self._swap_to_plural:
            return _follow_case(word, self._swap_to_plural[token])
        return self._rewrite(word, token)


_engine = _NounEngine()


def pluralize(word):
    """Return the plural form of an English noun."""
    return _engine.plural(word)
