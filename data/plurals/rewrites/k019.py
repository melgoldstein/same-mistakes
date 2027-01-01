"""English noun pluralisation by longest-ending lookup.

Behaviour follows the noun rules of inflection 0.6.1
(MIT License, copyright Janne Vanhala).
"""

# Words that are decided only when they make up the entire input.
_EXACT = {
    name: name
    for name in (
        "equipment fish information jeans money pasta rice "
        "series sheep species diabetes oxen"
    ).split()
}
_EXACT.update({"": "", "ox": "oxen", "gas": "gases", "axis": "axes", "testis": "testes"})


def _build_endings():
    """Map each recognised word ending to the text that takes its place."""
    table = {}

    # Both the singular and the plural ending lead to the plural.
    irregular = (
        "person:people man:men human:humans child:children sex:sexes "
        "move:moves cow:kine zombie:zombies goose:geese "
        "mongoose:mongooses foot:feet mouse:mice louse:lice "
        "passerby:passersby octopus:octopi virus:viri"
    )
    for pair in irregular.split():
        one, many = pair.split(":")
        table[one] = table[many] = many

    # Endings that stay as they are.
    for ending in ("s", "ia", "ta"):
        table[ending] = ending

    # Endings that simply gain "es".
    for ending in "x ch ss sh alias status bias atlas _gas bus".split():
        table[ending] = ending + "es"

    for stem in ("matr", "vert", "ind"):
        for tail in ("ix", "ex"):
            table[stem + tail] = stem + "ices"

    for stem in ("buffal", "potat", "tomat"):
        table[stem + "o"] = stem + "oes"

    table.update(
        quiz="quizzes",
        quy="quies",
        lf="lves",
        rf="rves",
        sis="ses",
        tum="ta",
        ium="ia",
    )
    return table


_ENDINGS = _build_endings()


def pluralize(word):
    """Give the plural of a lower-case English noun."""
    if word in _EXACT:
        return _EXACT[word]

    # Cut points run left to right, so the longest ending is found first.
    for cut in range(len(word)):
        swap = _ENDINGS.get(word[cut:])
        if swap is not None:
            return word[:cut] + swap

    # Two patterns depend on which letter comes before the ending.
    if len(word) > 1 and word.endswith("y") and word[-2] not in "aeiouy":
        return word[:-1] + "ies"
    if len(word) > 2 and word.endswith("fe") and word[-3] != "f":
        return word[:-2] + "ves"

    return word + "s"
