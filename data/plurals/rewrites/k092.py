"""Plural forms of lower-case English nouns.

The spelling behaviour and vocabulary come from the JavaScript library
"pluralize" 8.0.0, Copyright (c) 2013 Blake Embrey, MIT License.

A word is first looked up in the exceptions; if it is not there, the function
registered for its final letter decides how it changes.
"""

import string

__all__ = ["pluralize"]

_VOWELS = frozenset("aeiou")
_WORD_CHARS = frozenset(string.ascii_letters + string.digits + "_")


def _pairs(text):
    return dict(item.split(":") for item in text.split())


def _endings(stems, *tails):
    return tuple(stem + tail for stem in stems.split() for tail in tails)


# --- vocabulary -----------------------------------------------------------

_SPECIAL = _pairs("""
    i:we me:us he:they she:they them:them this:these that:those thou:you
    myself:ourselves yourself:yourselves itself:themselves
    herself:themselves himself:themselves themself:themselves
    is:are was:were has:have yes:yeses
    axe:axes pickaxe:pickaxes carve:carves valve:valves eave:eaves
    groove:grooves proof:proofs thief:thieves human:humans
    foot:feet tooth:teeth goose:geese ox:oxen die:dice quiz:quizzes
    looey:looies passerby:passersby
    dingo:dingoes echo:echoes tornado:tornadoes torpedo:torpedoes
    volcano:volcanoes
    genus:genera viscus:viscera
    anathema:anathemata dogma:dogmata lemma:lemmata schema:schemata
    stigma:stigmata stoma:stomata
""")

_INVARIANT = frozenset("""
    bison bream buffalo carp cod elk flounder mackerel moose pike salmon
    shrimp swine trout tuna whiting wildebeest wildlife aircraft
    fun blood butter rice alcohol plankton rain mud sewage garbage pollution
    adulthood health wealth welfare diabetes herpes digestion excretion
    advice aid information research expertise literature energy justice
    commerce cooperation labour homework housework police personnel staff
    equipment machinery hardware software firmware clothing jeans pliers
    scissors cash ammo mail traffic transportation
    agenda analytics anime athletics audio chess graffiti manga media music
    news tennis only you
    chassis corps debris gallows headquarters highjinks kudos mews premises
    series shambles species
""".split())

_LATIN_US = """alumn syllab vir radi nucle fung cact stimul termin bacill foc
    uter loc strat"""
_LATIN_UM = """agend addend millenni dat extrem bacteri desiderat strat
    candelabr errat ov symposi curricul automat quor"""
_GREEK_ON = """apheli hyperbat periheli asyndet noumen phenomen criteri organ
    prolegomen hedr automat"""
_LATIN_A = "alumn alg vertebr"
_LATIN_X = "matr cod mur sil vert ind append"

_ENDS_US = _endings(_LATIN_US, "us")
_ENDS_I = _endings(_LATIN_US, "i")
_ENDS_UM = _endings(_LATIN_UM, "um")
_ENDS_ON = _endings(_GREEK_ON, "on")
_ENDS_NEUTER_A = _endings(_LATIN_UM + " " + _GREEK_ON, "a")
_ENDS_FEMININE_A = _endings(_LATIN_A, "a")
_ENDS_FEMININE_AE = _endings(_LATIN_A, "ae")
_ENDS_IX_EX = _endings(_LATIN_X, "ix", "ex")

# --- one function per final letter ----------------------------------------

_BY_LETTER = {}


def _final(letter):
    def register(func):
        _BY_LETTER[letter] = func
        return func
    return register


@_final("a")
def _after_a(w):
    if w.endswith(_ENDS_NEUTER_A):
        return w
    return w + ("e" if w.endswith(_ENDS_FEMININE_A) else "s")


@_final("b")
def _after_b(w):
    return w + ("im" if w.endswith("cherub") else "s")


@_final("d")
def _after_d(w):
    return w + ("ren" if w.endswith("child") else "s")


@_final("e")
def _after_e(w):
    if w.endswith(("people",) + _ENDS_FEMININE_AE):
        return w
    if w[-3:] == "ese" and w[-4:-3] and w[-4] not in _VOWELS:
        return w
    if w.endswith(("knife", "wife", "life")):
        return w[:-2] + "ves"
    for tail in ("ouse", "ice"):
        if w.endswith(tail) and _is_rodent_stem(w[:-len(tail)]):
            return w[:-len(tail)] + "ice"
    return w + "s"


def _is_rodent_stem(stem):
    """True if the last whole word of stem is m, titm or l."""
    for start in ("titm", "m", "l"):
        if stem.endswith(start):
            before = stem[:-len(start)]
            if not before or before[-1] not in _WORD_CHARS:
                return True
    return False


@_final("f")
def _after_f(w):
    if w.endswith(("arf", "lf", "eaf", "eof", "oaf", "hoof")):
        return w[:-1] + "ves"
    return w + "s"


@_final("h")
def _after_h(w):
    if w.endswith("fish"):
        return w
    if w.endswith("seraph"):
        return w + "im"
    return w + ("es" if w[-2:] in ("ch", "sh") else "s")


@_final("i")
def _after_i(w):
    return w if w.endswith(_ENDS_I) else w + "s"


@_final("m")
def _after_m(w):
    if w.endswith(("iam", "uam", "seraphim", "cherubim")):
        return w
    return w[:-2] + "a" if w.endswith(_ENDS_UM) else w + "s"


@_final("n")
def _after_n(w):
    if w.endswith(("men", "children", "pokemon", "pok\u00e9mon")):
        return w
    if w.endswith("man"):
        return w[:-2] + "en"
    if w.endswith("person"):
        return w[:-4] + "ople"
    return w[:-2] + "a" if w.endswith(_ENDS_ON) else w + "s"


@_final("o")
def _after_o(w):
    return w + ("es" if w.endswith(("hero", "ato", "gro")) else "s")


@_final("p")
def _after_p(w):
    return w if w.endswith("sheep") else w + "s"


@_final("r")
def _after_r(w):
    return w if w.endswith("deer") else w + "s"


@_final("s")
def _after_s(w):
    if w.endswith("ss"):
        return w + "es"
    if w.endswith(("sis", "axis", "testis")):
        return w[:-2] + "es"
    if w.endswith(_ENDS_US):
        return w[:-2] + "i"
    if w.endswith("us"):
        settled = len(w) < 3 or w[-3] in "aou" or w[-4:] in ("emus", "enus")
        return w if settled else w + "es"
    if w.endswith(("alias", "tlas", "tmas", "gas", "ris")):
        return w + "es"
    return w


@_final("x")
def _after_x(w):
    if w.endswith(("pox", "eaux")):
        return w
    return w[:-2] + "ices" if w.endswith(_ENDS_IX_EX) else w + "es"


@_final("y")
def _after_y(w):
    if w.endswith("quy"):
        return w[:-1] + "ies"
    if w.endswith("ey"):
        # "money" and "kidney" differ: a vowel must precede the l or n, and the
        # letter before that vowel must not be c or h ("honey")
        shrinks = (len(w) > 4 and w[-3] in "ln" and w[-4] in "ieo"
                   and w[-5] not in "ch")
        return w[:-2] + "ies" if shrinks else w + "s"
    if len(w) > 1 and w[-2] not in "aeiouy":
        return w[:-1] + "ies"
    return w + "s"


@_final("z")
def _after_z(w):
    return w + ("es" if w.endswith("zz") else "s")


# --- public function ------------------------------------------------------

_SPECIAL_RESULTS = frozenset(_SPECIAL.values())


def pluralize(word):
    """Return the plural of a lower-case English noun."""
    if not word or word in _INVARIANT:
        return word
    # Forms that are already irregular plurals win over any other reading.
    if word in _SPECIAL_RESULTS:
        return word
    if word in _SPECIAL:
        return _SPECIAL[word]
    last = word[-1]
    if not last.isascii():
        return word
    handler = _BY_LETTER.get(last)
    return handler(word) if handler else word + "s"
