"""English noun plurals by longest-ending lookup.

Every known ending sits in one table together with what takes its place. The
longest ending that fits a noun decides, so table order carries no meaning.
A leading "^" ties an entry to the start of the noun, i.e. to the whole word.

The behaviour follows the pluralizer of inflection 0.6.1
(Janne Vanhala, MIT license).
"""

_START = "^"


def _build_table():
    table = {}

    # Endings that stay as they are.
    for ending in (
        "s ia ta mice lice octopi viri passersby "
        "people men children kine geese feet "
        "^oxen ^equipment ^fish ^information ^money ^pasta ^rice ^sheep"
    ).split():
        table[ending] = ending

    # Endings that something is added to.
    for suffix, endings in {
        "s": "ay ey iy oy uy yy ^y ffe ^fe human mongoose",
        "es": "x ch sh ss bus alias bias atlas status ^gas _gas "
              "buffalo potato tomato",
        "zes": "quiz",
        "en": "^ox",
        "ren": "child",
    }.items():
        for ending in endings.split():
            table[ending] = ending + suffix

    # Endings that are swapped for another one.
    for swap in (
        "y>ies quy>quies lf>lves rf>rves fe>ves sis>ses ium>ia tum>ta "
        "mouse>mice louse>lice octopus>octopi virus>viri "
        "matrix>matrices matrex>matrices vertix>vertices vertex>vertices "
        "indix>indices index>indices ^axis>^axes ^testis>^testes "
        "passerby>passersby person>people man>men cow>kine goose>geese "
        "foot>feet"
    ).split():
        before, after = swap.split(">")
        table[before] = after

    return table


_ENDINGS = _build_table()
_LONGEST = max(map(len, _ENDINGS))


def pluralize(noun):
    """Give the plural of a lower-case English noun ("" stays "")."""
    if not noun:
        return noun
    anchored = _START + noun
    for size in range(min(_LONGEST, len(anchored)), 0, -1):
        new_ending = _ENDINGS.get(anchored[-size:])
        if new_ending is not None:
            return (anchored[:-size] + new_ending)[len(_START):]
    return noun + "s"
