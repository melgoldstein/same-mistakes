"""English noun plurals by ending lookup.

    >>> pluralize("wolf")
    'wolves'

Every known ending is expanded once, at import, into the ENDINGS dictionary.
To pluralize, all tails of the word are looked up there and the entry from the
earliest tier wins; within one tier the longest tail wins. Input is expected in
lower case.

The word lists and the behaviour are derived from the JavaScript library
"pluralize" 8.0.0, whose licence notice follows.

The MIT License (MIT). Copyright (c) 2013 Blake Embrey (hello@blakeembrey.com)

Permission is hereby granted, free of charge, to any person obtaining a
copy of this software and associated documentation files (the "Software"),
to deal in the Software without restriction, including without limitation
the rights to use, copy, modify, merge, publish, distribute, sublicense,
and/or sell copies of the Software, and to permit persons to whom the
Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included
in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS
OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN
NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE
USE OR OTHER DEALINGS IN THE SOFTWARE.
"""

from typing import Callable, NamedTuple, Optional

__all__ = ["pluralize"]

# ---------------------------------------------------------------- whole words

_PAIRS = """
    i:we me:us he:they she:they them:them thou:you this:these that:those
    myself:ourselves yourself:yourselves itself:themselves herself:themselves
    himself:themselves themself:themselves is:are was:were has:have
    echo:echoes dingo:dingoes volcano:volcanoes tornado:tornadoes
    torpedo:torpedoes genus:genera viscus:viscera stigma:stigmata
    stoma:stomata dogma:dogmata lemma:lemmata schema:schemata
    anathema:anathemata ox:oxen axe:axes pickaxe:pickaxes die:dice yes:yeses
    foot:feet tooth:teeth goose:geese eave:eaves carve:carves valve:valves
    groove:grooves quiz:quizzes human:humans proof:proofs looey:looies
    thief:thieves passerby:passersby
"""

_INVARIANT = """
    aircraft bison bream buffalo carp cod elk flounder mackerel moose pike
    salmon shrimp swine trout tuna whiting wildebeest wildlife plankton
    adulthood advice agenda aid alcohol ammo analytics anime athletics audio
    blood butter cash chassis chess clothing commerce cooperation corps debris
    diabetes digestion energy equipment excretion expertise firmware fun
    gallows garbage graffiti hardware headquarters health herpes highjinks
    homework housework information jeans justice kudos labour literature
    machinery mail manga media mews mud music news only personnel pliers
    police pollution premises rain research rice scissors series sewage
    shambles software species staff tennis traffic transportation wealth
    welfare you
"""


def _whole_words() -> dict[str, str]:
    table = dict(pair.split(":") for pair in _PAIRS.split())
    for finished in [*table.values(), *_INVARIANT.split()]:
        table[finished] = finished
    return table


WHOLE_WORDS = _whole_words()

# -------------------------------------------------------------------- endings

# A guard sees the character in front of the ending ("" at the word's start).
Guard = Callable[[str], bool]


class Ending(NamedTuple):
    tier: int
    drop: int  # how many characters to cut off
    add: str
    guard: Optional[Guard]


def _other_than(letters: str) -> Guard:
    return lambda before: before != "" and before not in letters


def _word_start(before: str) -> bool:
    return not (before == "_" or (before.isascii() and before.isalnum()))


ENDINGS: dict[str, list[Ending]] = {}


def _tier(number: int, stems: str, tails: str, add: str = "",
          guard: Optional[Guard] = None) -> None:
    """Register each stem+tail; "-" stands for an empty stem or tail."""
    for stem in stems.split():
        for tail in tails.split():
            stem_text, tail_text = stem.strip("-"), tail.strip("-")
            ENDINGS.setdefault(stem_text + tail_text, []).append(
                Ending(number, len(tail_text), add, guard))


# Nouns that stay as they are.
_tier(0, "sheep pox ois ous measles fish deer pokemon pokémon", "-")
_tier(0, "ese", "-", guard=_other_than("aeiou"))
# Old Germanic plurals, and French ones that are already formed.
_tier(1, "m", "an en", "en")
_tier(1, "eaux", "-")
_tier(1, "child", "- ren", "ren")
_tier(1, "pe", "rson ople", "ople")
_tier(1, "m titm l", "ouse ice", "ice", _word_start)
# Sibilants; the Latin -ix/-ex group goes first.
_tier(2, "matr cod mur sil vert ind append", "ix ex", "ices")
_tier(3, "x ch ss sh zz", "-", "es")
# -y and -f.
_tier(4, "il in el en ol on", "ey", "ies", _other_than("ch"))
_tier(4, "-", "y", "ies", _other_than("aeiouy"))
_tier(4, "qu", "y", "ies")
_tier(4, "kni wi li", "fe", "ves")
_tier(4, "ar l ea eo oa hoo", "f", "ves")
# Greek and Latin.
_tier(5, "-", "sis", "ses")
_tier(6, "apheli hyperbat periheli asyndet noumen phenomen criteri organ "
         "prolegomen hedr automat", "on a", "a")
_tier(6, "agend addend millenni dat extrem bacteri desiderat strat candelabr "
         "errat ov symposi curricul automat quor", "um a", "a")
_tier(7, "her at gr", "o", "oes")
_tier(7, "seraph cherub", "- im", "im")
_tier(7, "alumn alg vertebr", "a ae", "ae")
_tier(7, "alumn syllab vir radi nucle fung cact stimul termin bacill foc uter "
         "loc strat", "us i", "i")
# Remaining words in -s and -m.
_tier(8, "ias", "-", guard=_other_than("l"))
_tier(8, "alas elas ilas olas ulas eas jas zas ras iam uam", "-")
_tier(9, "emu enu", "- s", "s")
_tier(10, "alias tlas tmas gas ris", "-", "es")
_tier(10, "us", "-", "es", _other_than("aou"))
_tier(10, "ax test", "is", "es")

_LONGEST = max(map(len, ENDINGS))


def _best_ending(word: str) -> Optional[Ending]:
    best = None
    for start in range(max(0, len(word) - _LONGEST), len(word)):
        for entry in ENDINGS.get(word[start:], ()):
            if best is not None and entry.tier >= best.tier:
                continue
            if entry.guard is None or entry.guard(word[start - 1:start]):
                best = entry
    return best


def pluralize(word: str) -> str:
    """Return the plural of a lower-case English noun."""
    if not word:
        return word
    if word in WHOLE_WORDS:
        return WHOLE_WORDS[word]
    ending = _best_ending(word)
    if ending is not None:
        return word[:len(word) - ending.drop] + ending.add
    if word.endswith("s") or not word[-1].isascii():
        return word
    return word + "s"
