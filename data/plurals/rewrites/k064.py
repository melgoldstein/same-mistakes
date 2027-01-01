"""Pluralization of English nouns.

pluralize(word) takes a lower-case English noun in the singular and returns
its plural. Resolution order:

  1. uncountable nouns                  -> unchanged
  2. explicit irregular/special forms   -> table lookup
  3. multi-word nouns                   -> inflect the head noun
  4. suffix rules                       -> sibilant, consonant+y, -o, -is,
                                           -us, -um, -a, -eau, -man, ...
  5. default                            -> add "s"

Standard library only.
"""

import re

# Nouns with no plural in ordinary use (or a collective/mass sense).
_UNCOUNTABLE = frozenset("""
    advice air bison blood bread butter cattle chess clothing coal cotton
    deer equipment evidence feedback fish fun furniture gear gold grass
    happiness hardware homework honey ice info information jewelry knowledge
    luggage luck mathematics means meat milk money moose music news offspring
    oxygen paper patience physics police pollution rain research rice salt
    sand scenery sheep silver snow software soup spaghetti species staff sugar
    swine traffic water weather wheat wildlife wood wealth
    economics politics athletics linguistics statistics tennis golf
    aircraft headquarters mail bonsai sushi
""".split())

# Irregular, suppletive, and special-case plurals.
_IRREGULAR = {
    # Core irregulars
    "man": "men", "woman": "women", "child": "children", "person": "people",
    "foot": "feet", "tooth": "teeth", "goose": "geese", "mouse": "mice",
    "louse": "lice", "ox": "oxen", "die": "dice", "cow": "cows",
    "brother": "brothers", "penny": "pennies",
    # Words where the singular is -f / -fe and the plural is -ves
    "calf": "calves", "half": "halves", "self": "selves", "elf": "elves",
    "shelf": "shelves", "wolf": "wolves", "leaf": "leaves", "loaf": "loaves",
    "sheaf": "sheaves", "thief": "thieves", "wife": "wives", "knife": "knives",
    "life": "lives", "midwife": "midwives", "housewife": "housewives",
    "scarf": "scarves", "dwarf": "dwarfs", "hoof": "hooves", "wharf": "wharves",
    "turf": "turfs", "staff": "staffs",
    # -ch pronounced /k/
    "monarch": "monarchs", "patriarch": "patriarchs", "matriarch": "matriarchs",
    "oligarch": "oligarchs", "stomach": "stomachs", "epoch": "epochs",
    "eunuch": "eunuchs", "tech": "techs",
    # -z doubling
    "quiz": "quizzes", "fez": "fezzes", "whiz": "whizzes",
    # -o with -es (common native words and a few others)
    "hero": "heroes", "echo": "echoes", "veto": "vetoes", "potato": "potatoes",
    "tomato": "tomatoes", "torpedo": "torpedoes", "embargo": "embargoes",
    "cargo": "cargoes", "volcano": "volcanoes", "mosquito": "mosquitoes",
    "tornado": "tornadoes", "buffalo": "buffaloes", "domino": "dominoes",
    "mango": "mangoes", "motto": "mottoes", "grotto": "grottoes",
    "innuendo": "innuendoes", "zero": "zeros",
    # -o that are loanwords or clippings: -s (also listed for clarity)
    "photo": "photos", "piano": "pianos", "solo": "solos", "memo": "memos",
    "auto": "autos", "zoo": "zoos", "kilo": "kilos", "logo": "logos",
    "radio": "radios", "studio": "studios", "video": "videos", "disco": "discos",
    "ego": "egos", "tempo": "tempos", "taco": "tacos", "avocado": "avocados",
    "banjo": "banjos", "casino": "casinos", "patio": "patios",
    "portfolio": "portfolios", "rodeo": "rodeos", "stereo": "stereos",
    "silo": "silos", "trio": "trios", "duo": "duos", "kangaroo": "kangaroos",
    "bingo": "bingos", "cello": "cellos", "dynamo": "dynamos", "ghetto": "ghettos",
    "tuxedo": "tuxedos", "lasso": "lassos", "fiasco": "fiascos", "halo": "halos",
    "cameo": "cameos", "hippo": "hippos", "inferno": "infernos", "pimento": "pimentos",
    "avocado": "avocados",
    # -ix / -ex / -ex Latin or Greek
    "appendix": "appendices", "index": "indexes", "matrix": "matrices",
    "vertex": "vertices", "apex": "apices", "helix": "helices", "vortex": "vortices",
    "codex": "codices", "latex": "latexes", "complex": "complexes",
    # -is -> -es (Greek -sis -> -ses) that do not follow the regular rule
    "iris": "irises", "ibis": "ibises", "penis": "penises", "chassis": "chassis",
    "tennis": "tennis", "bis": "bis", "pelvis": "pelves",
    "criterion": "criteria", "phenomenon": "phenomena", "automaton": "automata",
    "polyhedron": "polyhedra",
    # -us: Latin second declension or unusual forms
    "cactus": "cacti", "fungus": "fungi", "radius": "radii", "nucleus": "nuclei",
    "stimulus": "stimuli", "syllabus": "syllabi", "focus": "foci",
    "alumnus": "alumni", "alumna": "alumnae", "octopus": "octopuses",
    "hippopotamus": "hippopotamuses", "terminus": "termini", "genus": "genera",
    "corpus": "corpora", "opus": "opera", "virus": "viruses", "bonus": "bonuses",
    "campus": "campuses", "census": "censuses", "chorus": "choruses",
    "circus": "circuses", "bus": "buses", "status": "statuses",
    "prospectus": "prospectuses", "apparatus": "apparatuses", "walrus": "walruses",
    "lotus": "lotuses", "genius": "geniuses", "sinus": "sinuses",
    # -um -> -a (Latin/Greek neuter)
    "medium": "media", "datum": "data", "bacterium": "bacteria",
    "curriculum": "curricula", "memorandum": "memoranda",
    "millennium": "millennia", "stratum": "strata", "erratum": "errata",
    "addendum": "addenda", "referendum": "referenda", "maximum": "maxima",
    "minimum": "minima", "spectrum": "spectra", "quantum": "quanta",
    "forum": "forums", "ultimatum": "ultimatums", "candelabrum": "candelabra",
    "museum": "museums", "stadium": "stadiums", "album": "albums",
    # -a Latin/Greek
    "formula": "formulas", "antenna": "antennas", "larva": "larvae",
    "nebula": "nebulae", "vertebra": "vertebrae", "alga": "algae",
    "amoeba": "amoebae", "vita": "vitae", "persona": "personae",
    "stigma": "stigmata", "schema": "schemata", "lemma": "lemmata",
    "dogma": "dogmas", "drama": "dramas", "aroma": "aromas", "diva": "divas",
    # -eau / -eu
    "beau": "beaux", "bureau": "bureaux", "chateau": "chateaux",
    "plateau": "plateaux", "tableau": "tableaux", "gateau": "gateaux",
    "trousseau": "trousseaux", "milieu": "milieux",
    # -sis (Greek) are handled by the -is rule, these are exceptions
    "ellipsis": "ellipses", "oasis": "oases", "parenthesis": "parentheses",
    "synopsis": "synopses", "metamorphosis": "metamorphoses",
    "neurosis": "neuroses", "psychosis": "psychoses",
    "hypothesis": "hypotheses", "emphasis": "emphases",
    # Frequently seen foreign/quirky forms
    "cherub": "cherubim", "seraph": "seraphim", "graffito": "graffiti",
    "libretto": "libretti", "virtuoso": "virtuosi", "soprano": "sopranos",
    "alto": "altos", "tempo": "tempos", "gymnasium": "gymnasiums",
    "sanatorium": "sanatoriums", "aquarium": "aquariums", "podium": "podiums",
    "sanctum": "sanctums", "premium": "premiums",
    "mongoose": "mongooses", "moose": "moose", "shrimp": "shrimp",
    "cuckoo": "cuckoos", "hertz": "hertz", "bass": "basses",
    "quay": "quays", "pease": "peas", "dingo": "dingoes",
}

# Suffix -man compounds that are not "men" (human, roman, shaman, ...).
_MAN_NO_CHANGE = frozenset({
    "human", "german", "roman", "shaman", "talisman", "caiman", "cayman",
    "ottoman", "norman", "mammon", "dolman",
})

# Modifier nouns whose plural precedes a prepositional phrase or noun head
# ("mother-in-law", "passer-by").
_PREP_SPLIT = re.compile(
    r"^(?P<head>[a-z]+)(?P<sep>[- ])(?P<prep>of|in|at|by|on|out|over|under|for|to|from|with)(?:(?P=sep)(?P<rest>.+))?$"
)

_VOWELS = frozenset("aeiou")
_SIBILANT_ENDINGS = ("s", "x", "z", "ch", "sh")


def _pluralize_word(word):
    """Pluralize a single lower-case token with no spaces or hyphens."""
    if word in _UNCOUNTABLE:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]

    # Compounds ending in a word that has its own irregular plural
    # (snowman -> snowmen, brainchild -> brainchildren, dormouse -> dormice).
    for suffix, replacement in (("woman", "women"), ("man", "men"),
                                ("child", "children"), ("foot", "feet"),
                                ("tooth", "teeth"), ("mouse", "mice")):
        if word.endswith(suffix) and len(word) > len(suffix):
            if suffix == "man" and word in _MAN_NO_CHANGE:
                break
            return word[: -len(suffix)] + replacement
    # Greek -sis -> -ses (crisis -> crises, analysis -> analyses). Must come
    # before the sibilant rule, since "-is" ends in "s".
    if word.endswith("sis") and len(word) > 4:
        return word[:-2] + "es"

    # Latin/Greek -is -> -es (axis -> axes, pelvis -> pelves).
    if word.endswith("is") and len(word) > 3:
        return word[:-2] + "es"

    if word.endswith(_SIBILANT_ENDINGS):
        return word + "es"

    if word.endswith("y") and len(word) > 1:
        if word[-2] not in _VOWELS:
            return word[:-1] + "ies"
        return word + "s"

    if word.endswith("eau"):
        return word + "x"

    # -us: most English nouns take -uses.
    if word.endswith("us") and len(word) > 3:
        return word + "es"

    return word + "s"


def _pluralize_multiword(phrase):
    """Pluralize a hyphenated or space-separated noun phrase."""
    # "mother-in-law", "passer-by", "man of war"
    match = _PREP_SPLIT.match(phrase)
    # With a single hyphen only "passer-by"-type forms count; "add-on" and
    # "stand-in" pluralize their last element.
    if match and (match.group("rest") is not None or match.group("prep") == "by"):
        head = _pluralize_word(match.group("head"))
        sep = match.group("sep")
        rest = match.group("rest")
        tail = f"{sep}{match.group('prep')}"
        if rest is not None:
            tail += f"{sep}{rest}"
        return head + tail
    # Default: the last element is the head noun ("bus driver" -> "bus drivers").
    parts = re.split(r"([- ])", phrase)
    parts[-1] = _pluralize_word(parts[-1])
    return "".join(parts)


def pluralize(word):
    """Return the plural form of a lower-case English singular noun."""
    if not isinstance(word, str):
        raise TypeError("pluralize expects a str")
    word = word.strip()
    if not word:
        return word
    if " " in word or "-" in word:
        return _pluralize_multiword(word)
    return _pluralize_word(word)


if __name__ == "__main__":
    import sys

    for arg in sys.argv[1:]:
        print(pluralize(arg))
