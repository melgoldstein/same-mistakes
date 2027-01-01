"""Plural forms of lower-case English nouns.

    >>> pluralize("city")
    'cities'

Exact words are looked up in one dictionary; every other word goes through
STEPS, where the first step that recognises the ending decides.

The vocabulary and the rules come from the JavaScript package "pluralize"
8.0.0, whose licence (MIT) asks for this notice to stay with them:

Copyright (c) 2013 Blake Embrey (hello@blakeembrey.com). Permission is hereby
granted, free of charge, to any person obtaining a copy of this software and
associated documentation files (the "Software"), to deal in the Software
without restriction, including without limitation the rights to use, copy,
modify, merge, publish, distribute, sublicense, and/or sell copies of the
Software, and to permit persons to whom the Software is furnished to do so,
subject to the following conditions: The above copyright notice and this
permission notice shall be included in all copies or substantial portions of
the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO
EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES
OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
DEALINGS IN THE SOFTWARE.
"""

__all__ = ["pluralize"]


# --- Whole words -----------------------------------------------------------

_INVARIANT = """
    adulthood advice agenda aid aircraft alcohol ammo analytics anime athletics
    audio bison blood bream buffalo butter carp cash chassis chess clothing cod
    commerce cooperation corps debris diabetes digestion elk energy equipment
    excretion expertise firmware flounder fun gallows garbage graffiti hardware
    headquarters health herpes highjinks homework housework information jeans
    justice kudos labour literature machinery mackerel mail manga media mews
    moose mud music news only personnel pike plankton pliers police pollution
    premises rain research rice salmon scissors series sewage shambles shrimp
    software species staff swine tennis traffic transportation trout tuna
    wealth welfare whiting wildebeest wildlife you
"""

_SUPPLETIVE = """
    i:we me:us he:they she:they them:them is:are was:were has:have this:these
    that:those myself:ourselves yourself:yourselves itself:themselves
    herself:themselves himself:themselves themself:themselves ox:oxen die:dice
    foot:feet goose:geese tooth:teeth quiz:quizzes looey:looies thief:thieves
    genus:genera viscus:viscera passerby:passersby
"""

_PLUS_S = "axe eave human proof carve valve groove pickaxe"
_PLUS_ES = "echo dingo volcano tornado torpedo yes"
_PLUS_TA = "stigma stoma dogma lemma schema anathema"


def _whole_words():
    pairs = dict(entry.split(":") for entry in _SUPPLETIVE.split())
    for group, tail in ((_PLUS_S, "s"), (_PLUS_ES, "es"), (_PLUS_TA, "ta")):
        pairs.update((noun, noun + tail) for noun in group.split())
    known = {noun: noun for noun in _INVARIANT.split()}
    known.update(pairs)
    # A form that is already plural stays as it is, and wins over the rest.
    known.update((form, form) for form in pairs.values())
    # "thou" only counts as a complete word, so it can live here as well.
    known["thou"] = "you"
    return known


_KNOWN = _whole_words()


# --- Endings ---------------------------------------------------------------
# A step takes a word and gives back its plural, or None to pass it on.

def _swap(stems, tails, plural_tail):
    """Step: a stem followed by one of the tails gets plural_tail instead."""
    cuts = [(stem + tail, len(tail)) for stem in stems.split() for tail in tails]

    def step(word):
        for ending, cut in cuts:
            if word.endswith(ending):
                return word[:len(word) - cut] + plural_tail
        return None

    return step


def _append(endings, extra=""):
    """Step: a word with one of the endings gets extra (nothing: unchanged)."""
    wanted = tuple(endings.split())
    return lambda word: word + extra if word.endswith(wanted) else None


def _before(word, ending, count=1):
    """The count characters in front of ending; "" if they are not there."""
    if not word.endswith(ending):
        return ""
    head = word[:len(word) - len(ending)]
    return head[-count:] if len(head) >= count else ""


def _nationality(word):
    lead = _before(word, "ese")
    return word if lead and lead not in "aeiou" else None


def _mouse_louse(word):
    for tail in ("ouse", "ice"):
        for onset in ("titm", "m", "l"):
            if word.endswith(onset + tail):
                lead = _before(word, onset + tail)
                # Only at the start of a word part: not "dormouse", "blouse".
                if not (lead.isascii() and lead.isalnum() or lead == "_"):
                    return word[:-len(tail)] + "ice"
    return None


def _final_y(word):
    trio = _before(word, "ey", 3)
    if trio and trio[0] not in "ch" and trio[1] in "ieo" and trio[2] in "ln":
        return word[:-2] + "ies"
    lead = _before(word, "y")
    if lead and lead not in "aeiouy" or word.endswith("quy"):
        return word[:-1] + "ies"
    return None


def _unchanged_as_am(word):
    lead = _before(word, "ias")
    if lead and lead != "l":
        return word
    return _VOWEL_LAS_AM(word)


_VOWEL_LAS_AM = _append("alas elas ilas olas ulas eas jas zas ras iam uam")


def _sibilant_us(word):
    lead = _before(word, "us")
    return word + "es" if lead and lead not in "aou" else None


def _regular(word):
    if word[-1] > "\x7f" or word[-1] == "s":
        return word
    return word + "s"


STEPS = (
    _append("sheep pox ois ous measles fish deer pokemon pok\u00e9mon"),
    _nationality,
    _swap("m", ("an", "en"), "en"),
    _append("eaux children"),
    _append("child", "ren"),
    _swap("pe", ("rson", "ople"), "ople"),
    _mouse_louse,
    _swap("append cod ind matr mur sil vert", ("ix", "ex"), "ices"),
    _append("x ch ss sh zz", "es"),
    _final_y,
    _swap("kni li wi", ("fe",), "ves"),
    _swap("ar ea eo hoo l oa", ("f",), "ves"),
    _swap("s", ("is",), "es"),
    _swap("apheli asyndet automat criteri hedr hyperbat noumen organ periheli "
          "phenomen prolegomen", ("a", "on"), "a"),
    _swap("addend agend automat bacteri candelabr curricul dat desiderat errat "
          "extrem millenni ov quor strat symposi", ("a", "um"), "a"),
    _append("hero ato gro", "es"),
    _append("seraphim cherubim"),
    _append("seraph cherub", "im"),
    _swap("alg alumn vertebr", ("ae", "a"), "ae"),
    _swap("alumn bacill cact foc fung loc nucle radi stimul strat syllab "
          "termin uter vir", ("us", "i"), "i"),
    _unchanged_as_am,
    _append("emus enus"),
    _append("emu enu", "s"),
    _append("alias tlas tmas gas ris", "es"),
    _sibilant_us,
    _swap("ax test", ("is",), "es"),
)


def pluralize(word):
    """Return the plural of word, an English noun in lower case."""
    if not word:
        return word
    if word in _KNOWN:
        return _KNOWN[word]
    for step in STEPS:
        plural = step(word)
        if plural is not None:
            return plural
    return _regular(word)
