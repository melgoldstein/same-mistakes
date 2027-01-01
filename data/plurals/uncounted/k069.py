"""English noun plurals, looked up through a table of word endings.

The vocabulary and the precedence of the endings follow the JavaScript package
"pluralize" 8.0.0 by Blake Embrey (MIT licence); the code is organised afresh.

How it works: whole words with a fixed answer live in ``FIXED``. Everything
else is decided by its ending. ``GROUPS`` lists endings by descending priority,
and ``_build_index`` unfolds them into a dictionary keyed by the literal ending,
so a lookup only slices the tails off the word and keeps the best-ranked hit.

Input is expected in lower case.
"""

from typing import Callable, NamedTuple, Optional

VOWELS = frozenset("aeiou")
WORD_CHARS = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_")


# --- whole words -----------------------------------------------------------

# singular>plural; the plural side is also accepted as input and kept.
_PAIRS = """
    i>we me>us he>they she>they them>them this>these that>those
    is>are was>were has>have
    myself>ourselves yourself>yourselves themself>themselves
    itself>themselves herself>themselves himself>themselves
    ox>oxen die>dice foot>feet tooth>teeth goose>geese thief>thieves
    genus>genera viscus>viscera passerby>passersby looey>looies
    quiz>quizzes yes>yeses axe>axes pickaxe>pickaxes
    eave>eaves carve>carves valve>valves groove>grooves
    human>humans proof>proofs
    echo>echoes dingo>dingoes volcano>volcanoes tornado>tornadoes torpedo>torpedoes
    stigma>stigmata stoma>stomata dogma>dogmata
    lemma>lemmata schema>schemata anathema>anathemata
"""

_INVARIABLE = """
    aircraft bison bream buffalo carp cod elk flounder mackerel moose pike salmon
    shrimp swine trout tuna whiting wildebeest wildlife plankton

    chassis corps debris diabetes gallows headquarters herpes highjinks jeans kudos
    mews news pliers premises scissors series shambles species tennis
    analytics athletics chess

    blood butter rice alcohol ammo cash clothing equipment garbage hardware firmware
    software machinery mail mud rain sewage traffic

    agenda anime audio graffiti literature manga media music

    adulthood advice aid commerce cooperation digestion energy excretion expertise
    fun health homework housework information justice labour pollution research
    transportation wealth welfare

    personnel police staff only you
"""


def _build_fixed() -> dict[str, str]:
    pairs = [entry.split(">") for entry in _PAIRS.split()]
    answers = {word: word for word in _INVARIABLE.split()}
    answers.update(pairs)
    # A form that is already plural outranks a singular of the same spelling.
    answers.update((many, many) for _, many in pairs)
    return answers


FIXED = _build_fixed()


# --- endings ---------------------------------------------------------------

Guard = Callable[[str], bool]


def _after_other_than(letters: str) -> Guard:
    """The text before the ending must exist and not finish in these letters."""
    return lambda head: head != "" and head[-1] not in letters


def _at_word_start(head: str) -> bool:
    return head == "" or head[-1] not in WORD_CHARS


class Group(NamedTuple):
    stems: str                     # blank-separated; "-" is the empty stem
    old: str                       # what may follow the stem; "-" is nothing
    new: Optional[str]             # what follows it in the plural; None: no change
    guard: Optional[Guard] = None  # extra condition on the text before the stem


def _cross(left: str, right: str) -> str:
    return " ".join(a + b for a in left for b in right.split())


GROUPS = (
    # Nouns that never change.
    Group("sheep deer fish pox measles ois ous pokemon pokémon", "-", None),
    Group("ese", "-", None, _after_other_than("aeiou")),
    # Old English leftovers.
    Group("m", "an en", "en"),
    Group("child", "- ren", "ren"),
    Group("pe", "rson ople", "ople"),
    Group("m titm l", "ouse ice", "ice", _at_word_start),
    # Sibilants, -y and -f.
    Group("eaux", "-", None),
    Group("append cod ind matr mur sil vert", "ex ix", "ices"),
    Group("ch sh ss x zz", "-", "es"),
    Group(_cross("eio", "l n"), "ey", "ies", _after_other_than("ch")),
    Group("qu", "y", "ies"),
    Group("-", "y", "ies", _after_other_than("aeiouy")),
    Group("kni li wi", "fe", "ves"),
    Group("ar ea eo hoo l oa", "f", "ves"),
    # Greek, Latin and Hebrew.
    Group("s", "is", "es"),
    Group(
        "apheli asyndet automat criteri hedr hyperbat noumen organ periheli"
        " phenomen prolegomen",
        "on a",
        "a",
    ),
    Group(
        "addend agend automat bacteri candelabr curricul dat desiderat errat"
        " extrem millenni ov quor strat symposi",
        "um a",
        "a",
    ),
    Group("at gr her", "o", "oes"),
    Group("cherub seraph", "- im", "im"),
    Group("alg alumn vertebr", "a ae", "ae"),
    Group(
        "alumn bacill cact foc fung loc nucle radi stimul strat syllab termin"
        " uter vir",
        "us i",
        "i",
    ),
    # Remaining words in -s and -am.
    Group("ias", "-", None, _after_other_than("l")),
    Group(_cross("aeiou", "las") + " eas jas ras zas iam uam", "-", None),
    Group("emu enu", "- s", "s"),
    Group("alias gas ris tlas tmas", "-", "es"),
    Group("us", "-", "es", _after_other_than("aou")),
    Group("ax test", "is", "es"),
)


class Ending(NamedTuple):
    rank: int
    plural: str
    guard: Optional[Guard]


def _build_index() -> dict[str, list[Ending]]:
    def parts(text: str) -> list[str]:
        return ["" if part == "-" else part for part in text.split()]

    index: dict[str, list[Ending]] = {}
    for rank, group in enumerate(GROUPS):
        for stem in parts(group.stems):
            for old in parts(group.old):
                tail = stem + old
                plural = tail if group.new is None else stem + group.new
                index.setdefault(tail, []).append(Ending(rank, plural, group.guard))
    return index


_INDEX = _build_index()
_LONGEST = max(map(len, _INDEX))


def _by_ending(word: str) -> Optional[str]:
    best_rank, best = len(GROUPS), None
    for cut in range(max(0, len(word) - _LONGEST), len(word)):
        head = word[:cut]
        for ending in _INDEX.get(word[cut:], ()):
            if ending.rank < best_rank and (ending.guard is None or ending.guard(head)):
                best_rank, best = ending.rank, head + ending.plural
    return best


def pluralize(word: str) -> str:
    """Return the plural of a lower-case English noun."""
    if not word:
        return word
    # "thou" gives way to "you" only as a complete word.
    answer = "you" if word == "thou" else FIXED.get(word) or _by_ending(word)
    if answer is not None:
        return answer
    if word[-1] == "s" or not word[-1].isascii():
        return word
    return word + "s"
