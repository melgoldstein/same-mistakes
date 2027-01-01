"""English noun pluralisation by longest-ending lookup.

The word rules are derived from inflection 0.6.1 (a Python port of the Ruby on
Rails inflector), Copyright (c) 2012-2026 Janne Vanhala, MIT License:

Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of
the Software, and to permit persons to whom the Software is furnished to do so,
subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

# Marks the front of a word, so that an ending can demand a position.
_START = "^"

_INVARIANT = frozenset(
    "diabetes equipment fish information jeans money pasta rice series "
    "sheep species".split()
)

# Each entry reads "old>new": a word finishing in "old" has it swapped for "new".
# The longest entry that fits is the one applied.
_SWAPS = """
    person>people people>people man>men men>men human>humans humans>humans
    child>children children>children sex>sexes sexes>sexes move>moves
    moves>moves cow>kine kine>kine zombie>zombies zombies>zombies
    goose>geese geese>geese mongoose>mongooses mongooses>mongooses
    foot>feet feet>feet

    quiz>quizzes ^ox>^oxen ^oxen>^oxen mouse>mice mice>mice louse>lice
    lice>lice passerby>passersby passersby>passersby

    matrix>matrices matrex>matrices vertix>vertices vertex>vertices
    indix>indices index>indices

    x>xes ch>ches ss>sses sh>shes

    y>ies ^y>^ys ay>ays ey>eys iy>iys oy>oys uy>uys yy>yys quy>quies

    hive>hives lf>lves rf>rves fe>ves ^fe>^fes ffe>ffes

    sis>ses ^axis>^axes ^testis>^testes

    ta>ta ia>ia tum>ta ium>ia

    buffalo>buffaloes potato>potatoes tomato>tomatoes

    bus>buses alias>aliases status>statuses bias>biases atlas>atlases
    ^gas>^gases _gas>_gases

    octopus>octopi octopi>octopi virus>viri viri>viri

    s>s
"""

_ENDINGS = dict(item.split(">") for item in _SWAPS.split())
_WIDEST = max(map(len, _ENDINGS))


def _swap_ending(noun):
    marked = _START + noun
    for size in range(min(_WIDEST, len(marked)), 0, -1):
        head, tail = marked[:-size], marked[-size:]
        if tail in _ENDINGS:
            return (head + _ENDINGS[tail]).removeprefix(_START)
    return noun + "s"


def pluralize(word):
    """Give the plural of a lower-case English noun."""
    unchanged = not word or word in _INVARIANT
    return word if unchanged else _swap_ending(word)
