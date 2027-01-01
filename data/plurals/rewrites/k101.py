"""Pluralize English nouns (singular, lower case) using the standard library only."""

import re


def _words(text):
    return frozenset(text.split())


# Words whose plural cannot be derived from a rule.
_IRREGULAR = {
    "person": "people", "child": "children", "ox": "oxen", "foot": "feet",
    "tooth": "teeth", "goose": "geese", "mouse": "mice", "louse": "lice",
    "dormouse": "dormice", "titmouse": "titmice", "woodlouse": "woodlice",
    "die": "dice", "penny": "pennies", "brother-in-arms": "brothers-in-arms",
    "grandchild": "grandchildren", "schoolchild": "schoolchildren",
    "stepchild": "stepchildren", "godchild": "godchildren",
    "brainchild": "brainchildren",
    # Latin, Greek and other foreign plurals
    "alumnus": "alumni", "alumna": "alumnae", "bacillus": "bacilli",
    "bronchus": "bronchi", "cactus": "cacti", "fungus": "fungi",
    "locus": "loci", "nucleus": "nuclei", "radius": "radii",
    "stimulus": "stimuli", "syllabus": "syllabi", "terminus": "termini",
    "thesaurus": "thesauri", "calculus": "calculi", "embolus": "emboli",
    "meniscus": "menisci", "sarcophagus": "sarcophagi", "oesophagus": "oesophagi",
    "esophagus": "esophagi", "tarsus": "tarsi", "uterus": "uteri",
    "villus": "villi", "coccus": "cocci", "streptococcus": "streptococci",
    "staphylococcus": "staphylococci", "magus": "magi", "gladiolus": "gladioli",
    "genus": "genera", "opus": "opera", "corpus": "corpora",
    "viscus": "viscera",
    "larva": "larvae", "antenna": "antennae", "vertebra": "vertebrae",
    "nebula": "nebulae", "pupa": "pupae", "alga": "algae",
    "supernova": "supernovae", "nova": "novae", "tibia": "tibiae",
    "fibula": "fibulae", "scapula": "scapulae", "patella": "patellae",
    "papilla": "papillae", "lamina": "laminae", "persona": "personas",
    "datum": "data", "bacterium": "bacteria", "curriculum": "curricula",
    "memorandum": "memoranda", "millennium": "millennia",
    "addendum": "addenda", "erratum": "errata", "ovum": "ova",
    "stratum": "strata", "quantum": "quanta", "spectrum": "spectra",
    "symposium": "symposia", "corrigendum": "corrigenda",
    "desideratum": "desiderata", "septum": "septa", "ileum": "ilea",
    "atrium": "atria", "bacculum": "baccula", "cilium": "cilia",
    "flagellum": "flagella", "mycelium": "mycelia", "labium": "labia",
    "phylum": "phyla", "criterion": "criteria", "phenomenon": "phenomena",
    "automaton": "automata", "ganglion": "ganglia",
    "mitochondrion": "mitochondria", "noumenon": "noumena",
    "polyhedron": "polyhedra", "tetrahedron": "tetrahedra",
    "index": "indices", "appendix": "appendices", "matrix": "matrices",
    "vertex": "vertices", "vortex": "vortices", "apex": "apices",
    "cortex": "cortices", "helix": "helices", "codex": "codices",
    "latex": "latices", "cervix": "cervices", "radix": "radices",
    "calyx": "calyces", "larynx": "larynges", "pharynx": "pharynges",
    "phalanx": "phalanges", "thorax": "thoraces",
    "axis": "axes", "stigma": "stigmata", "stoma": "stomata",
    "schema": "schemata", "lemma": "lemmas",
    "cherub": "cherubim", "seraph": "seraphim", "kibbutz": "kibbutzim",
    "tempo": "tempos", "virtuoso": "virtuosos", "libretto": "libretti",
    "paparazzo": "paparazzi", "graffito": "graffiti",
    "beau": "beaux", "bureau": "bureaus", "tableau": "tableaux",
    "chateau": "chateaux", "château": "châteaux", "plateau": "plateaus",
    "trousseau": "trousseaux", "bijou": "bijoux",
    "monsieur": "messieurs", "madame": "mesdames",
    "mademoiselle": "mesdemoiselles",
    "quiz": "quizzes", "whiz": "whizzes", "fez": "fezzes", "gas": "gases",
    "yes": "yeses", "bus": "buses", "plus": "pluses", "pus": "puses",
    # Compounds whose head is not at the end
    "passerby": "passersby", "looker-on": "lookers-on",
    "hanger-on": "hangers-on", "runner-up": "runners-up",
    "passer-by": "passers-by", "court-martial": "courts-martial",
    "attorney general": "attorneys general",
    "notary public": "notaries public", "poet laureate": "poets laureate",
    "heir apparent": "heirs apparent", "surgeon general": "surgeons general",
    "secretary-general": "secretaries-general",
    "postmaster general": "postmasters general",
    # Compounds that look irregular but are not
    "bigfoot": "bigfoots", "tenderfoot": "tenderfoots",
    "flatfoot": "flatfoots", "sabertooth": "sabertooths",
    "sabretooth": "sabretooths", "lowlife": "lowlifes",
    "still life": "still lifes", "still-life": "still-lifes",
    "muskox": "muskoxen", "aurochs": "aurochs", "praxis": "praxes",
    "protozoon": "protozoa", "spermatozoon": "spermatozoa",
    "minutia": "minutiae", "djinni": "djinn",
}

# Same form in singular and plural, including mass nouns.
_UNCHANGED = _words("""
    sheep deer moose bison swine elk caribou reindeer salmon trout cod
    halibut mackerel pike carp tuna bass haddock hake plaice whitebait squid
    shrimp aircraft spacecraft hovercraft watercraft craftwork series species
    means headquarters crossroads barracks gallows chassis corps debris
    rendezvous precis bourgeois faux pas offspring quid yen yuan won baht
    rand samurai sushi sake information equipment furniture luggage baggage
    advice knowledge rice money news music homework housework evidence
    traffic software hardware firmware malware freeware shareware middleware
    scissors trousers jeans pants shorts pliers tweezers binoculars
    spectacles pyjamas pajamas clothes thanks cattle police mathematics
    physics economics politics athletics gymnastics measles mumps rabies
    shingles diabetes billiards innings insignia kudos feedback livestock
    wheat hertz kilohertz megahertz gigahertz bellows chinese
""")

# Endings that are unchanged wherever they appear at the end of a word.
_UNCHANGED_SUFFIXES = (
    "sheep", "deer", "fish", "craft", "ware", "works", "pox", "ese",
)
# Words ending that way which do take a plural.
_NOT_UNCHANGED = {
    "cheese": "cheeses", "obese": "obeses", "geese": "geese",
    "diocese": "dioceses", "manganese": "manganeses", "these": "these",
}

# -man words that simply add s.
_MAN_S = _words("""
    human german roman shaman ottoman caiman cayman dragoman leman
    norman mussulman pullman walkman talisman superhuman subhuman nonhuman
    prehuman brahman doberman firman hetman atman desman
""")

_F_TO_VES = _words("""
    calf half knife leaf life loaf self sheaf shelf thief wife wolf elf
""")
_F_COMPOUND = (
    "knife", "wife", "life", "leaf", "loaf", "shelf", "wolf", "calf", "half",
    "thief", "self",
)

_O_ES = _words("""
    potato tomato hero echo embargo veto torpedo buffalo mosquito volcano
    tornado cargo domino mango motto go no do dingo innuendo desperado
    peccadillo mulatto negro vertigo superhero antihero
""")

# -ch pronounced "k".
_HARD_CH = _words("""
    stomach monarch patriarch matriarch oligarch anarch epoch loch eunuch
    conch psych tech hierarch autarch heptarch tetrarch pibroch sassenach
""")

# Words that merely end in the letters of an irregular noun.
_FAKE_HEADS = _words("mongoose")


def _match_compound_irregular(word):
    if word in _FAKE_HEADS:
        return None
    if word.endswith("man"):
        if word in _MAN_S:
            return word + "s"
        return word[:-3] + "men"
    for head in ("child", "foot", "tooth", "goose"):
        if word.endswith(head):
            return word[: -len(head)] + _IRREGULAR[head]
    for head in ("dormouse", "titmouse", "woodlouse"):
        if word.endswith(head):
            return word[: -len(head)] + _IRREGULAR[head]
    if word.endswith(("mouse", "louse")) and word != "blouse":
        return word[:-4] + "ice"
    if word.endswith("person"):
        return word + "s"
    return None


def pluralize(word):
    """Return the plural of the English noun `word`."""
    if not word:
        return word

    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word

    # Phrases and hyphenated compounds.
    m = re.match(r"^(.+?)([- ])(in[- ]law|in[- ]chief|at[- ]law|of[- ].+|"
                 r"in[- ]waiting|"
                 r"in[- ]aid|at[- ]arms|de[- ]camp|by[- ]marriage)$", word)
    if m:
        head, sep, tail = m.groups()
        return pluralize(head) + sep + tail
    m = re.match(r"^(.*[- ])([^- ]+)$", word)
    if m:
        return m.group(1) + pluralize(m.group(2))

    if word in _NOT_UNCHANGED:
        return _NOT_UNCHANGED[word]
    if word.endswith(_UNCHANGED_SUFFIXES):
        return word

    if word.endswith("person"):
        stem = word[:-6]
        return stem + ("people" if stem in ("sales", "business", "spokes",
                                            "lay", "towns") else "persons")
    compound = _match_compound_irregular(word)
    if compound:
        return compound

    if word.endswith("ful"):
        return word + "s"

    # f / fe
    if word in _F_TO_VES or word.endswith(_F_COMPOUND):
        if word.endswith("fe"):
            return word[:-2] + "ves"
        if word.endswith("f") and not word.endswith("belief"):
            return word[:-1] + "ves"
    if word in ("scarf", "hoof", "wharf", "dwarf"):
        return {"scarf": "scarves", "hoof": "hooves",
                "wharf": "wharves", "dwarf": "dwarfs"}[word]

    # y
    if word.endswith("y"):
        if len(word) > 1 and (word[-2] not in "aeiou" or word.endswith("quy")):
            return word[:-1] + "ies"
        return word + "s"

    # o
    if word.endswith("o"):
        return word + ("es" if word in _O_ES or word.endswith("potato") else "s")

    # sibilants
    if word.endswith("sis"):
        return word[:-2] + "es"
    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"

    return word + "s"
