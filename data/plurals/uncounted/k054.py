"""English noun plurals by longest-known-ending lookup.

The spelling behaviour follows the pluralizer of the "inflection" package
(version 0.6.1, by Janne Vanhala, MIT licence); the code here is a rewrite.
"""

# Inputs handled only as a complete match (the empty string stays empty).
_WHOLE = {
    "": "",
    "ox": "oxen",
    "axis": "axes",
    "testis": "testes",
    "gas": "gases",
}
_WHOLE.update((noun, noun) for noun in (
    "oxen diabetes equipment fish information jeans money "
    "pasta rice series sheep species").split())

# "ending:N+tail" means: cut N letters off the noun, then append tail.
# "ending:0+" therefore leaves the noun alone.
_SPEC = """
    person:4+ople  people:0+    man:2+en       men:0+       human:0+s
    child:0+ren    children:0+  cow:3+kine     kine:0+
    foot:3+eet     feet:0+      goose:4+eese   geese:0+     mongoose:0+s
    mouse:4+ice    louse:4+ice  mice:0+        lice:0+
    passerby:2+sby passersby:0+ quiz:0+zes
    matrix:2+ices  vertix:2+ices  indix:2+ices
    matrex:2+ices  vertex:2+ices  index:2+ices
    x:0+es         ch:0+es      sh:0+es        ss:0+es
    lf:1+ves       rf:1+ves     fe:2+ves       ffe:0+s
    ta:0+          ia:0+        tum:2+a        ium:2+a
    buffalo:0+es   potato:0+es  tomato:0+es
    bus:0+es       alias:0+es   status:0+es    bias:0+es
    atlas:0+es     _gas:0+es
    octopus:2+i    virus:2+i    octopi:0+      viri:0+
    sis:2+es       s:0+
"""


def _compile(spec):
    table = {}
    for entry in spec.split():
        ending, _, action = entry.partition(":")
        cut, _, tail = action.partition("+")
        table[ending] = int(cut), tail
    return table


_ENDINGS = _compile(_SPEC)
_LONGEST = max(map(len, _ENDINGS))


def _edit_for(noun):
    """Find the (letters to cut, tail to add) pair for a noun."""
    for start in range(max(0, len(noun) - _LONGEST), len(noun)):
        edit = _ENDINGS.get(noun[start:])
        if edit is not None:
            # A bare "fe" has no letter before it and is not a knife/life noun.
            return (0, "s") if noun == "fe" else edit
    if noun.endswith("y") and len(noun) > 1:
        if noun.endswith("quy") or noun[-2] not in "aeiouy":
            return 1, "ies"
    return 0, "s"


def pluralize(word):
    """Give the plural of a lower-case English noun."""
    if word in _WHOLE:
        return _WHOLE[word]
    cut, tail = _edit_for(word)
    return word[:len(word) - cut] + tail
