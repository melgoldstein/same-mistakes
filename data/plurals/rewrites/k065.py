"""Standard-library-only English noun pluralizer.

Drop-in replacement for pluralize.plural(word) from the npm "pluralize" package:

    from new_plural import pluralize
    pluralize("cat")    -> "cats"
    pluralize("box")    -> "boxes"

The input is expected to be a singular English noun in lower case. The rule
set is written from scratch and follows the general shape of the npm package
(uncountables, irregulars, then suffix rules), but it is not a line-by-line
port and does not reproduce every edge case of that package.
"""

import re

# Nouns that do not change between singular and plural.
_UNCOUNTABLE = {
    "advice", "aircraft", "bison", "butter", "cash", "clothing", "data",
    "deer", "education", "electricity", "equipment", "evidence", "feedback",
    "fish", "flour", "furniture", "gold", "hardware", "health", "help",
    "information", "jeans", "knowledge", "luggage", "money", "moose",
    "music", "news", "police", "pants", "rice", "salmon", "scissors",
    "series", "sheep", "software", "species", "sand", "shorts", "traffic",
    "trousers", "trout", "water", "weather", "wheat", "work", "wood",
    "bread", "homework", "milk", "oxygen", "paper", "sugar", "tea",
}

# Irregular singular -> plural pairs.
_IRREGULAR = {
    "child": "children",
    "codex": "codices",
    "criterion": "criteria",
    "datum": "data",
    "die": "dice",
    "foot": "feet",
    "goose": "geese",
    "index": "indexes",
    "louse": "lice",
    "man": "men",
    "month": "months",
    "mouse": "mice",
    "ox": "oxen",
    "penis": "penises",
    "person": "people",
    "phenomenon": "phenomena",
    "sex": "sexes",
    "tooth": "teeth",
    "woman": "women",
    "cow": "cows",
    "move": "moves",
    "zombie": "zombies",
    "passerby": "passersby",
    "mythos": "mythoi",
    "genus": "genera",
    "corpus": "corpora",
    "opus": "opera",
    "vertex": "vertices",
    "vortex": "vortices",
    "matrix": "matrices",
    "appendix": "appendices",
    "helix": "helices",
    "apex": "apices",
    "cherub": "cherubim",
    "seraph": "seraphim",
    "graffito": "graffiti",
    "larva": "larvae",
    "alga": "algae",
    "formula": "formulae",
    "antenna": "antennae",
    "nebula": "nebulae",
    "alumnus": "alumni",
    "fungus": "fungi",
    "stimulus": "stimuli",
    "syllabus": "syllabi",
    "radius": "radii",
    "nucleus": "nuclei",
    "cactus": "cacti",
    "octopus": "octopuses",
    "virus": "viruses",
    "alias": "aliases",
    "status": "statuses",
    "analysis": "analyses",
    "basis": "bases",
    "crisis": "crises",
    "thesis": "theses",
    "diagnosis": "diagnoses",
    "hypothesis": "hypotheses",
    "axis": "axes",
    "test": "tests",
    "testis": "testes",
    "medium": "media",
    "memorandum": "memoranda",
    "bacterium": "bacteria",
    "curriculum": "curricula",
    "millennium": "millennia",
    "spectrum": "spectra",
    "stratum": "strata",
    "erratum": "errata",
    "quantum": "quanta",
    "stadium": "stadiums",
    "museum": "museums",
    "aquarium": "aquariums",
    "auditorium": "auditoriums",
    "podium": "podiums",
    "gymnasium": "gymnasiums",
    "sanatorium": "sanatoriums",
    "hero": "heroes",
    "echo": "echoes",
    "veto": "vetoes",
    "torpedo": "torpedoes",
    "volcano": "volcanoes",
    "tornado": "tornadoes",
    "mosquito": "mosquitoes",
    "domino": "dominoes",
    "potato": "potatoes",
    "tomato": "tomatoes",
    "buffalo": "buffaloes",
    "cargo": "cargoes",
    "embargo": "embargoes",
    "dingo": "dingoes",
    "motto": "mottoes",
    "no": "noes",
    "go": "goes",
    "bus": "buses",
    "quiz": "quizzes",
    "fez": "fezzes",
    "human": "humans",
    "ottoman": "ottomans",
    "roman": "romans",
    "german": "germans",
    "shaman": "shamans",
    "talisman": "talismans",
    "caiman": "caimans",
    "walleye": "walleyes",
}

# Words ending in "man" that are regular (-mans) rather than -men.
_MAN_EXCEPTIONS = {
    "human", "ottoman", "roman", "german", "shaman", "talisman", "caiman",
    "norman", "mountaineman",
}

# -f / -fe words that take a regular "-s" plural rather than "-ves".
_F_EXCEPTIONS = {
    "roof", "belief", "chef", "chief", "proof", "reef", "cliff", "gulf",
    "safe", "handkerchief", "staff", "spoof", "motif", "dwarf_", "kerchief",
    "serf_", "brief", "fief", "hoof_", "coif", "mischief", "grief", "relief",
    "thief_", "puff", "bluff", "cuff", "muff", "scarf_", "beef",
}

# Irregular -f/-fe words that use -ves (checked before the generic rule).
_F_VES = {
    "knife": "knives", "wife": "wives", "life": "lives", "wolf": "wolves",
    "leaf": "leaves", "loaf": "loaves", "half": "halves", "calf": "calves",
    "elf": "elves", "self": "selves", "shelf": "shelves", "thief": "thieves",
    "sheaf": "sheaves", "wharf": "wharves", "scarf": "scarves",
    "hoof": "hooves", "dwarf": "dwarves", "kerchief": "kerchiefs_",
}

# Ordered suffix rules: first match wins. Each is (pattern, replacement).
_RULES = [
    (r"(quiz)$", r"\1zes"),
    (r"^(ox)$", r"\1en"),
    (r"(matr|vert|ind)(ix|ex)$", r"\1ices"),
    (r"(x|ch|ss|sh|z)$", r"\1es"),
    (r"([^aeiouy]|qu)y$", r"\1ies"),
    (r"(hive)$", r"\1s"),
    (r"sis$", "ses"),
    (r"(alias|status)$", r"\1es"),
    (r"(ax|test|cris|bas|thes|hypoth)is$", r"\1es"),
    (r"(octop|vir)us$", r"\1uses"),
    (r"(alumn|syllab|fung|cact|stimul|nucle|radi)us$", r"\1i"),
    (r"(bu)s$", r"\1ses"),
    (r"(buffal|tomat|potat)o$", r"\1oes"),
    (r"o$", "os"),
    (r"$", "s"),
]


def _restore_case(template, word):
    """Return word with the letter case pattern of template (cheap version)."""
    if template.isupper() and len(template) > 1:
        return word.upper()
    if template[:1].isupper():
        return word[:1].upper() + word[1:]
    return word


def _pluralize_token(word):
    """Pluralize a single lower-case token (no spaces or hyphens)."""
    if not word:
        return word
    if word in _UNCOUNTABLE:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    # Already a known plural form; leave it alone.
    if word in _IRREGULAR.values():
        return word

    # -man -> -men, unless it is a regular -man noun.
    if word.endswith("man") and word not in _MAN_EXCEPTIONS:
        return word[:-3] + "men"

    # -f / -fe -> -ves, with regular exceptions.
    if word in _F_VES:
        return _F_VES[word].rstrip("_")
    if word not in _F_EXCEPTIONS:
        m = re.search(r"(?:([^f])fe|([lr])f)$", word)
        if m:
            return word[: m.start()] + (m.group(1) or m.group(2)) + "ves"

    # -um -> -a only for the handful of Latin/Greek nouns in _IRREGULAR above
    # (handled by the table); other -um words are regular (-ums).

    for pattern, replacement in _RULES:
        if re.search(pattern, word):
            return re.sub(pattern, replacement, word)
    return word + "s"


def pluralize(word):
    """Return the plural form of a lower-case English singular noun.

    Multi-word inputs are handled in a few common shapes:
      "mother-in-law"  -> "mothers-in-law"  (head noun before -in-/-of-/...)
      "attorney general" -> "attorneys general"
      "box car"        -> "box cars"        (last word otherwise)
    """
    if not word:
        return word

    # Head-noun compounds: "X of Y", "X-in-law", "X-on-Y", etc.
    m = re.match(r"^([a-z]+)((?:[-\s])(?:in|of|on|at|by|to)\b.*)$", word)
    if m:
        return _pluralize_token(m.group(1)) + m.group(2)

    # Post-positive modifiers: "attorney general" -> "attorneys general".
    m = re.match(r"^([a-z]+)(\s+(?:general|major|minor|elect|proper|at-large))$", word)
    if m:
        return _pluralize_token(m.group(1)) + m.group(2)

    # Generic compounds: pluralize only the last word.
    parts = re.split(r"([\s-]+)", word)
    last = parts[-1] if parts else word
    if last and last not in ("", " ", "-"):
        parts[-1] = _pluralize_token(last)
    return "".join(parts)


if __name__ == "__main__":
    samples = {
        "cat": "cats", "dog": "dogs", "box": "boxes", "church": "churches",
        "city": "cities", "day": "days", "key": "keys", "bus": "buses",
        "knife": "knives", "wolf": "wolves", "roof": "roofs", "leaf": "leaves",
        "man": "men", "woman": "women", "child": "children", "person": "people",
        "tooth": "teeth", "mouse": "mice", "goose": "geese", "foot": "feet",
        "sheep": "sheep", "fish": "fish", "deer": "deer", "species": "species",
        "information": "information", "equipment": "equipment",
        "hero": "heroes", "potato": "potatoes", "tomato": "tomatoes",
        "photo": "photos", "piano": "pianos", "analysis": "analyses",
        "crisis": "crises", "axis": "axes", "quiz": "quizzes", "fez": "fezzes",
        "buzz": "buzzes", "class": "classes", "wish": "wishes", "match": "matches",
        "alias": "aliases", "status": "statuses", "virus": "viruses",
        "octopus": "octopuses", "fungus": "fungi", "cactus": "cacti",
        "bacterium": "bacteria", "criterion": "criteria", "datum": "data",
        "phenomenon": "phenomena", "index": "indexes", "matrix": "matrices",
        "vertex": "vertices", "human": "humans", "ottoman": "ottomans",
        "chief": "chiefs", "belief": "beliefs", "gulf": "gulfs",
        "dwarf": "dwarves", "hoof": "hooves", "wife": "wives",
        "museum": "museums", "stadium": "stadiums", "zombie": "zombies",
        "mother-in-law": "mothers-in-law", "passerby": "passersby",
        "attorney general": "attorneys general", "box car": "box cars",
        "boy": "boys", "toy": "toys", "hobby": "hobbies", "monkey": "monkeys",
        "bush": "bushes", "fox": "foxes", "buffalo": "buffaloes",
        "" : "",
    }
    failures = 0
    for singular, expected in samples.items():
        got = pluralize(singular)
        if got != expected:
            failures += 1
            print(f"MISMATCH {singular!r}: got {got!r}, expected {expected!r}")
    print(f"{len(samples) - failures}/{len(samples)} checks passed")
