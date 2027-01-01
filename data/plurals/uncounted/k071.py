"""English noun pluralisation for lower-case input.

Behaviour follows the inflector in inflection 0.6.1
(MIT license, copyright (c) 2012-2026 Janne Vanhala).

A word is first looked up as a whole.  Failing that, its longest listed
ending is swapped for the paired one.  Failing that too, it gains an "s".
"""


def _build_endings():
    table = {}

    def swap(pairs):
        for pair in pairs.split():
            old, new = pair.split(":")
            table[old] = new

    def keep(endings):
        table.update((ending, ending) for ending in endings.split())

    def extend(suffix, endings):
        table.update((ending, ending + suffix) for ending in endings.split())

    # Irregular nouns
    swap("foot:feet goose:geese cow:kine child:children man:men person:people")
    extend("s", "human mongoose")
    keep("feet geese kine children men people")

    # Sibilants and other endings that need "es"
    extend("es", "x ch ss sh alias status bias atlas _gas bus")
    extend("zes", "quiz")

    # A final "y" turns into "ies", except after a vowel or another "y"
    swap("y:ies quy:quies")
    extend("s", "ay ey iy oy uy yy")

    # "f" and "fe" turn into "ves"
    swap("lf:lves rf:rves fe:ves")
    extend("s", "ffe")

    # Latin and Greek forms
    swap("sis:ses ium:ia tum:ta octopus:octopi virus:viri")
    keep("ia ta octopi viri")
    for stem in ("matr", "vert", "ind"):
        swap(f"{stem}ix:{stem}ices {stem}ex:{stem}ices")

    # Everything else with its own form
    swap("mouse:mice louse:lice passerby:passersby")
    keep("mice lice passersby s")
    extend("es", "buffalo potato tomato")

    return table


_ENDINGS = _build_endings()

# Forms that apply only when they make up the entire word
_WHOLE_WORDS = {
    "ox": "oxen",
    "oxen": "oxen",
    "axis": "axes",
    "testis": "testes",
    "gas": "gases",
    "y": "ys",
    "fe": "fes",
}
_WHOLE_WORDS.update(
    (noun, noun)
    for noun in (
        "", "diabetes", "equipment", "fish", "information", "jeans",
        "money", "pasta", "rice", "series", "sheep", "species",
    )
)


def pluralize(word):
    """Give the plural of a noun written in lower case."""
    if word in _WHOLE_WORDS:
        return _WHOLE_WORDS[word]
    # Cutting from the left means the longest ending is tried first.
    for cut in range(len(word)):
        ending = word[cut:]
        if ending in _ENDINGS:
            return word[:cut] + _ENDINGS[ending]
    return word + "s"
