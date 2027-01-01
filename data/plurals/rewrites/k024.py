"""Return the plural form of a singular English noun.

Lookup order for a single word:
  1. uncountable nouns (returned unchanged)
  2. irregular nouns (explicit table)
  3. suffix rules (-man, -f/-fe, -ch/-sh/-s/-x/-z, -sis, -y, -o, -us, -ex/-ix,
     -a, -um, -on, -eau, default -s)

Compounds written with hyphens or spaces are handled by pluralizing the
head word (e.g. "mother-in-law" -> "mothers-in-law", "passer-by" ->
"passers-by", "attorney general" -> "attorneys general").
"""

_UNCOUNTABLE = {
    "sheep", "fish", "deer", "moose", "bison", "salmon", "trout", "swine",
    "cattle", "aircraft", "spacecraft", "offspring", "series", "species",
    "news", "information", "software", "hardware", "equipment", "rice",
    "money", "advice", "furniture", "luggage", "baggage", "music", "weather",
    "traffic", "evidence", "knowledge", "feedback", "homework", "research",
    "sand", "water", "milk", "police", "mathematics", "physics", "economics",
    "politics", "athletics", "sugar", "pollution",
}

_IRREGULAR = {
    # people and body parts
    "woman": "women", "child": "children", "person": "people",
    "tooth": "teeth", "foot": "feet", "goose": "geese", "mouse": "mice",
    "louse": "lice", "ox": "oxen", "die": "dice",
    # -f / -fe words that take -ves
    "leaf": "leaves", "loaf": "loaves", "sheaf": "sheaves", "thief": "thieves",
    "shelf": "shelves", "calf": "calves", "wolf": "wolves", "half": "halves",
    "self": "selves", "elf": "elves", "knife": "knives", "wife": "wives",
    "life": "lives", "wharf": "wharves", "hoof": "hooves", "dwarf": "dwarves",
    "scarf": "scarves",
    # Latin and Greek borrowings
    "datum": "data", "medium": "media", "bacterium": "bacteria",
    "criterion": "criteria", "phenomenon": "phenomena",
    "automaton": "automata", "alumnus": "alumni", "alumna": "alumnae",
    "cactus": "cacti", "focus": "foci", "fungus": "fungi",
    "nucleus": "nuclei", "radius": "radii", "stimulus": "stimuli",
    "syllabus": "syllabi", "terminus": "termini", "genus": "genera",
    "corpus": "corpora", "opus": "opera", "axis": "axes",
    "curriculum": "curricula", "memorandum": "memoranda",
    "millennium": "millennia", "spectrum": "spectra", "serum": "sera",
    "addendum": "addenda", "erratum": "errata", "ovum": "ova",
    "larva": "larvae", "vertebra": "vertebrae", "alga": "algae",
    "nebula": "nebulae", "lacuna": "lacunae",
    "appendix": "appendices", "index": "indexes", "vertex": "vertices",
    "matrix": "matrices", "helix": "helices", "codex": "codices",
    "plateau": "plateaux", "chateau": "chateaux", "tableau": "tableaux",
    "stadium": "stadiums", "aquarium": "aquariums",
}

# Words ending in -man whose plural keeps "-mans".
_MAN_EXCEPTIONS = {
    "human", "german", "roman", "shaman", "caiman", "talisman", "ottoman",
    "mormon",
}

# Words ending in "ch" pronounced /k/ take only -s.
_CH_HARD = {"stomach", "epoch", "monarch", "patriarch", "matriarch",
            "oligarch", "anarch", "tech", "stomach", "loch"}

# Words ending in -o that take -es (the rest take -s).
_O_ES = {
    "hero", "potato", "tomato", "echo", "veto", "torpedo", "embargo",
    "tornado", "volcano", "mosquito", "buffalo", "domino", "mango", "zero",
    "cargo", "innuendo", "motto", "desperado", "halo",
}

# Words ending in -z that double the z before -es.
_DOUBLE_Z = {"quiz", "whiz", "fez"}

_VOWELS = set("aeiou")


def _plural_word(w):
    """Pluralize a single, space- and hyphen-free word."""
    if w in _UNCOUNTABLE:
        return w
    if w in _IRREGULAR:
        return _IRREGULAR[w]

    # -man -> -men (chairman, postman, snowman), except listed exceptions.
    if w.endswith("man") and w not in _MAN_EXCEPTIONS:
        return w[:-3] + "men"

    if w.endswith("ch") and w not in _CH_HARD:
        return w + "es"
    if w.endswith(("sh", "x")):
        return w + "es"
    if w.endswith("z"):
        return w + ("zes" if w in _DOUBLE_Z else "es")
    if w.endswith("ss"):
        return w + "es"
    if w.endswith("sis"):          # -sis -> -ses (crisis, oasis, analysis)
        return w[:-2] + "es"
    if w.endswith("us"):           # bus, status, campus, octopus
        return w + "es"
    if w.endswith("s"):
        return w + "es"

    if w.endswith("y") and len(w) > 1:
        if w[-2] not in _VOWELS:   # city -> cities, but boy -> boys
            return w[:-1] + "ies"
        return w + "s"

    if w.endswith("o"):
        return w + ("es" if w in _O_ES else "s")

    if w.endswith(("ex", "ix")):   # prefix, complex, annex
        return w + "es"

    return w + "s"


def _pluralize_compound(w):
    """Handle hyphenated and multi-word phrases by pluralizing the head."""
    if "-" in w:
        parts = w.split("-")
        # mother-in-law, passer-by, attorney-general, court-martial
        if len(parts) > 1 and parts[1] in {"in", "by", "on", "at", "general",
                                           "of", "after", "martial"}:
            parts[0] = _plural_word(parts[0])
        else:
            parts[-1] = _plural_word(parts[-1])
        return "-".join(parts)
    if " of " in w:                # man of war -> men of war
        head, rest = w.split(" ", 1)
        return _plural_word(head) + " " + rest
    if " " in w:                   # attorney general -> attorney generals
        head, last = w.rsplit(" ", 1)
        return head + " " + _plural_word(last)
    return _plural_word(w)


def pluralize(word):
    """Return the plural of an English singular noun given in lower case."""
    if not isinstance(word, str):
        raise TypeError("pluralize() expects a str")
    w = word.strip()
    if not w:
        return w
    if w in _UNCOUNTABLE:
        return w
    return _pluralize_compound(w)
