"""English noun pluralisation using plain string-ending checks.

Behaves like plural() of the JavaScript package pluralize 8.0.0 for lower-case
words. The word lists and spelling rules are derived from that package:

    Copyright (c) 2013 Blake Embrey (hello@blakeembrey.com), MIT License

    Permission is hereby granted, free of charge, to any person obtaining a copy
    of this software and associated documentation files (the "Software"), to
    deal in the Software without restriction, including without limitation the
    rights to use, copy, modify, merge, publish, distribute, sublicense, and/or
    sell copies of the Software, and to permit persons to whom the Software is
    furnished to do so, subject to the following conditions:

    The above copyright notice and this permission notice shall be included in
    all copies or substantial portions of the Software.

    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
    FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
    AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
    FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
    DEALINGS IN THE SOFTWARE.
"""
import string

_VOWELS = frozenset("aeiou")
_WORD_CHARS = frozenset(string.ascii_letters + string.digits + "_")

# singular:plural
_SPECIAL = dict(pair.split(":") for pair in """
i:we me:us he:they she:they them:them myself:ourselves yourself:yourselves
itself:themselves herself:themselves himself:themselves themself:themselves
is:are was:were has:have this:these that:those
echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes torpedo:torpedoes
genus:genera viscus:viscera
stigma:stigmata stoma:stomata dogma:dogmata lemma:lemmata schema:schemata
anathema:anathemata
ox:oxen axe:axes die:dice yes:yeses foot:feet eave:eaves goose:geese
tooth:teeth quiz:quizzes human:humans proof:proofs carve:carves valve:valves
looey:looies thief:thieves groove:grooves pickaxe:pickaxes passerby:passersby
""".split())
_ALREADY_PLURAL = frozenset(_SPECIAL.values())

_INVARIANT = frozenset("""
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

_INVARIANT_TAILS = tuple(
    "sheep pox ois ous measles fish deer pokemon pokémon".split())


def _stems(text):
    return tuple(text.split())


# (stems, endings that may follow a stem, ending of the plural);
# the first row that fits wins.
_LEARNED = (
    (_stems("apheli hyperbat periheli asyndet noumen phenomen criteri organ "
            "prolegomen hedr automat"), ("a", "on"), "a"),
    (_stems("agend addend millenni dat extrem bacteri desiderat strat "
            "candelabr errat ov symposi curricul automat quor"),
     ("a", "um"), "a"),
    (_stems("her at gr"), ("o",), "oes"),
    (_stems("seraph cherub"), ("", "im"), "im"),
    (_stems("alumn alg vertebr"), ("a", "ae"), "ae"),
    (_stems("alumn syllab vir radi nucle fung cact stimul termin bacill foc "
            "uter loc strat"), ("us", "i"), "i"),
)


def _is_mouse_like(head):
    """True if head is 'm', 'l' or 'titm' standing at the start of a word."""
    for onset in ("titm", "m", "l"):
        if head.endswith(onset):
            before = head[:-len(onset)]
            if not before or before[-1] not in _WORD_CHARS:
                return True
    return False


def _irregular_shapes(w):
    """Endings that are decided before the y, f and Latin patterns."""
    if w == "thou":
        return "you"
    if w.endswith(("man", "men")):
        return w[:-2] + "en"
    if w.endswith(("eaux", "children", "people")):
        return w
    if w.endswith("child"):
        return w + "ren"
    if w.endswith("person"):
        return w[:-4] + "ople"
    for tail in ("ice", "ouse"):
        if w.endswith(tail) and _is_mouse_like(w[:-len(tail)]):
            return w[:-len(tail)] + "ice"
    if w.endswith(("ix", "ex")) and w[:-2].endswith(
            _stems("matr cod mur sil vert ind append")):
        return w[:-2] + "ices"
    if w.endswith(("x", "ch", "ss", "sh", "zz")):
        return w + "es"
    return None


def _y_f_and_sis(w):
    if (len(w) >= 5 and w.endswith("ey") and w[-3] in "ln"
            and w[-4] in "ieo" and w[-5] not in "ch"):
        return w[:-2] + "ies"
    if len(w) >= 2 and w[-1] == "y":
        if w[-2] not in "aeiouy" or w[-3:-1] == "qu":
            return w[:-1] + "ies"
    if w.endswith(("knife", "wife", "life")):
        return w[:-2] + "ves"
    if w.endswith(("arf", "lf", "eaf", "eof", "oaf", "hoof")):
        return w[:-1] + "ves"
    if w.endswith("sis"):
        return w[:-3] + "ses"
    return None


def _classical(w):
    for stems, endings, new_ending in _LEARNED:
        for ending in endings:
            if w.endswith(ending):
                stem = w[:len(w) - len(ending)]
                if stem.endswith(stems):
                    return stem + new_ending
    return None


def _sibilants_and_default(w):
    # Words that look as though they are plural already.
    if w.endswith("ias") and len(w) >= 4 and w[-4] != "l":
        return w
    if w.endswith("las") and len(w) >= 4 and w[-4] in _VOWELS:
        return w
    if w.endswith(("eas", "jas", "zas", "ras", "iam", "uam", "emus", "enus")):
        return w
    if w.endswith(("emu", "enu")):
        return w + "s"
    if w.endswith(("alias", "tlas", "tmas", "gas", "ris")):
        return w + "es"
    if len(w) >= 3 and w.endswith("us") and w[-3] not in "aou":
        return w + "es"
    if w.endswith(("axis", "testis")):
        return w[:-2] + "es"
    if ord(w[-1]) > 127 or w.endswith("s"):
        return w
    return w + "s"


def pluralize(word):
    """Return the plural of a lower-case English noun."""
    if word in _ALREADY_PLURAL:
        return word
    if word in _SPECIAL:
        return _SPECIAL[word]
    if not word or word in _INVARIANT or word.endswith(_INVARIANT_TAILS):
        return word
    if len(word) >= 4 and word.endswith("ese") and word[-4] not in _VOWELS:
        return word
    for step in (_irregular_shapes, _y_f_and_sis, _classical):
        result = step(word)
        if result is not None:
            return result
    return _sibilants_and_default(word)
