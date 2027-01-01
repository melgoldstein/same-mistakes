"""English noun plurals, looked up by word ending.

The longest known ending of a word decides its plural; there are no regular
expressions and no rule order to maintain.

The spelling rules reproduce the behaviour of inflection 0.6.1
(copyright (c) 2012-2026 by Janne Vanhala, MIT license).
"""
from os.path import commonprefix

# Nouns matched as a whole, never as the tail of a longer word.
_WHOLE_WORDS = dict(
    ox="oxen", oxen="oxen", axis="axes", testis="testes", gas="gases",
)
_WHOLE_WORDS.update((noun, noun) for noun in (
    "diabetes equipment fish information jeans money "
    "pasta rice series sheep species"
).split())

# "ending>plural ending"; an entry without ">" is a plural already.
_ENDING_SPEC = """
    person>people man>men human>humans child>children cow>kine
    goose>geese mongoose>mongooses foot>feet
    people men children kine geese feet

    mouse>mice louse>lice mice lice
    quiz>quizzes passerby>passersby passersby
    matrix>matrices matrex>matrices vertix>vertices vertex>vertices
    indix>indices index>indices
    octopus>octopi virus>viri octopi viri
    buffalo>buffaloes potato>potatoes tomato>tomatoes
    alias>aliases status>statuses bias>biases atlas>atlases _gas>_gases

    x>xes ch>ches sh>shes ss>sses bus>buses sis>ses s
    lf>lves rf>rves tum>ta ium>ia ta ia
"""


def _compile_endings(spec):
    """Map each ending to (letters to drop, letters to append)."""
    edits = {}
    for entry in spec.split():
        before, _, after = entry.partition(">")
        after = after or before
        shared = len(commonprefix([before, after]))
        edits[before] = (len(before) - shared, after[shared:])
    return edits


_EDITS = _compile_endings(_ENDING_SPEC)
_LONGEST = max(map(len, _EDITS))


def _edit_for(noun):
    """Choose the (drop, append) edit for a lower-case noun."""
    for size in range(min(_LONGEST, len(noun)), 0, -1):
        found = _EDITS.get(noun[-size:])
        if found:
            return found

    # Endings that depend on the letter in front of them.
    if noun.endswith("y") and len(noun) > 1:
        if noun[-2] not in "aeiouy" or noun.endswith("quy"):
            return 1, "ies"
    elif noun.endswith("fe") and len(noun) > 2 and noun[-3] != "f":
        return 2, "ves"
    return 0, "s"


def pluralize(word):
    """Give the plural of an English noun; plurals come back unchanged.

    >>> [pluralize(w) for w in ("city", "wolf", "woman", "sheep", "boxes")]
    ['cities', 'wolves', 'women', 'sheep', 'boxes']
    """
    if not word:
        return ""
    noun = word.lower()
    if noun in _WHOLE_WORDS:
        return word[0] + _WHOLE_WORDS[noun][1:]
    drop, append = _edit_for(noun)
    return word[:len(word) - drop] + append
