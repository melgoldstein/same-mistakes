"""Pluralize English nouns given in lower-case singular form.

Standard library only. Public API: pluralize(word) -> str.

Resolution order:
  1. Blank input is returned unchanged.
  2. Invariant nouns (sheep, series, news, ...) are returned as-is.
  3. Irregular whole words (man -> men, datum -> data, ...) come from a table.
  4. Hyphenated and space-separated compounds inflect only the head word
     (mother-in-law -> mothers-in-law, runner-up -> runners-up,
     computer mouse -> computer mice).
  5. Compound endings with irregular plurals (-man, -woman, -child, -foot,
     -tooth, -mouse) are handled by suffix.
  6. Regular spelling rules keyed on the final letters, with small lists for
     the exceptions the spelling rules get wrong.
"""

__all__ = ["pluralize"]

_INVARIANT = {
    "sheep", "deer", "fish", "moose", "bison", "salmon", "trout", "aircraft",
    "offspring", "species", "series", "news", "information", "equipment",
    "software", "hardware", "furniture", "luggage", "baggage", "money", "rice",
    "advice", "evidence", "knowledge", "research", "traffic", "feedback",
    "progress", "homework", "jewelry", "cattle", "police", "gallows", "forceps",
    "scissors", "pants", "trousers", "glasses", "clothes", "headquarters",
    "mathematics", "physics", "economics", "athletics", "graffiti", "sushi",
    "chess", "tennis", "swine", "elk", "chassis", "corps", "bass",
    "ethics", "politics", "statistics", "tactics",
}

# Endings that make the whole word invariant (e.g. "reindeer", "aircraft").
_INVARIANT_SUFFIXES = ("fish", "sheep", "deer", "craft", "species", "series")

_WHOLE = {
    # Irregular native English nouns.
    "man": "men",
    "woman": "women",
    "child": "children",
    "person": "people",
    "foot": "feet",
    "tooth": "teeth",
    "goose": "geese",
    "mouse": "mice",
    "louse": "lice",
    "ox": "oxen",
    "die": "dice",
    "brother": "brothers",
    "passerby": "passersby",
    # Latin and Greek -us, -um, -on, -a, -is, -ix, -ex, -is endings.
    "cactus": "cacti",
    "focus": "foci",
    "fungus": "fungi",
    "alumnus": "alumni",
    "alumna": "alumnae",
    "locus": "loci",
    "nucleus": "nuclei",
    "radius": "radii",
    "stimulus": "stimuli",
    "syllabus": "syllabi",
    "genus": "genera",
    "corpus": "corpora",
    "opus": "opera",
    "datum": "data",
    "bacterium": "bacteria",
    "curriculum": "curricula",
    "memorandum": "memoranda",
    "millennium": "millennia",
    "medium": "media",
    "stratum": "strata",
    "spectrum": "spectra",
    "maximum": "maxima",
    "minimum": "minima",
    "symposium": "symposia",
    "sanatorium": "sanatoria",
    "crematorium": "crematoria",
    "emporium": "emporia",
    "quantum": "quanta",
    "erratum": "errata",
    "ovum": "ova",
    "serum": "sera",
    "criterion": "criteria",
    "phenomenon": "phenomena",
    "automaton": "automata",
    "polyhedron": "polyhedra",
    "ganglion": "ganglia",
    "stigma": "stigmata",
    "dogma": "dogmata",
    "schema": "schemata",
    "lemma": "lemmata",
    "stoma": "stomata",
    "matrix": "matrices",
    "vertex": "vertices",
    "appendix": "appendices",
    "apex": "apices",
    "helix": "helices",
    "vortex": "vortices",
    "cortex": "cortices",
    "codex": "codices",
    "hippopotamus": "hippopotami",
    "larva": "larvae",
    "bureau": "bureaus",
    "thesaurus": "thesauri",
    "hypothesis": "hypotheses",
    "analysis": "analyses",
    "crisis": "crises",
    "thesis": "theses",
    "axis": "axes",
    "oasis": "oases",
    "basis": "bases",
    "diagnosis": "diagnoses",
    "emphasis": "emphases",
    "synopsis": "synopses",
    "parenthesis": "parentheses",
    "synthesis": "syntheses",
    "ellipsis": "ellipses",
    "prognosis": "prognoses",
}

# Words ending in -ch with a hard /k/ sound: they take plain -s.
_HARD_CH = {"stomach", "monarch", "patriarch", "matriarch", "oligarch",
            "tetrarch", "eunuch", "epoch", "loch", "larch", "anarch",
            "hierarch"}

# Single-z words that double the z before -es.
_Z_DOUBLE = {"quiz", "whiz", "fez", "biz"}

# Nouns ending in -o that take -es (the rest take -s: photo, piano, zoo).
_O_ES_ENDINGS = ("hero", "potato", "tomato", "echo", "veto", "torpedo",
                 "embargo", "volcano", "mosquito", "tornado", "cargo",
                 "buffalo", "domino", "motto", "grotto",
                 "innuendo", "mango", "dingo", "manifesto")

# -f / -fe words that change to -ves (the rest take -s: roof, chief, belief).
_F_VES_ENDINGS = ("leaf", "loaf", "thief", "sheaf", "shelf", "self", "elf",
                  "half", "calf", "wolf", "knife", "wife", "life", "scarf",
                  "hoof", "dwarf", "wharf")

# Words that are not "man" compounds despite ending in "man".
_NOT_MAN = ("human", "shaman", "talisman", "caiman", "ottoman", "german",
            "roman", "norman", "brahman", "dolman")

# Separators between a head noun and a prepositional tail.
_CONNECTORS = ("-in-", "-of-", "-at-", "-by-", "-on-", "-to-", "-for-",
               "-with-", " of ", " in ", " at ", " by ", " on ", " to ",
               " for ", " with ")

# Particles that follow the head in compounds like runner-up, stand-in.
_PARTICLES = {"up", "by", "over", "down"}


def pluralize(word):
    """Return the plural of an English noun given in lower-case singular form."""
    if not isinstance(word, str):
        raise TypeError("word must be a str")
    w = word.strip()
    if not w:
        return w

    if w in _INVARIANT or w.endswith(_INVARIANT_SUFFIXES):
        return w
    if w in _WHOLE:
        return _WHOLE[w]

    # Compounds: inflect the head word only.
    for sep in _CONNECTORS:
        idx = w.find(sep)
        if idx > 0:
            return pluralize(w[:idx]) + w[idx:]
    for sep in ("-", " "):
        if sep in w:
            parts = w.split(sep)
            if len(parts) > 1 and parts[-1] in _PARTICLES:
                idx = 0
            else:
                idx = len(parts) - 1
            parts[idx] = pluralize(parts[idx])
            return sep.join(parts)

    # Compound endings with irregular plurals.
    if w.endswith("woman"):
        return w[:-5] + "women"
    if w.endswith("man") and not w.endswith(_NOT_MAN):
        return w[:-3] + "men"
    if w.endswith("child"):
        return w[:-5] + "children"
    if w.endswith("foot"):
        return w[:-4] + "feet"
    if w.endswith("tooth"):
        return w[:-5] + "teeth"
    if w.endswith("mouse"):
        return w[:-5] + "mice"

    # Regular spelling rules.
    if w.endswith("sis") and len(w) > 3:
        return w[:-2] + "es"            # -sis -> -ses (not in table)
    if w.endswith(_O_ES_ENDINGS):
        return w + "es"
    if w.endswith("y") and len(w) > 1 and w[-2] not in "aeiou":
        return w[:-1] + "ies"
    if w in _Z_DOUBLE:
        return w + "zes"
    if w.endswith(_F_VES_ENDINGS):
        stem = w[:-2] if w.endswith("fe") else w[:-1]
        return stem + "ves"
    if w.endswith("ch") and w in _HARD_CH:
        return w + "s"
    if w.endswith(("s", "x", "z", "ch", "sh")):
        return w + "es"
    return w + "s"
