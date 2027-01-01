"""Plural forms of English nouns. Where usage is split, the commoner form wins."""

import re


def _words(text):
    return frozenset(text.split())


# Plural is the same as the singular.
_UNCHANGED = _words("""
    sheep deer moose bison elk swine cod trout salmon bass pike carp tuna
    mackerel halibut haddock herring shrimp squid plankton krill bream flounder
    whitebait grouse quail wildebeest reindeer offspring
    series species means headquarters barracks crossroads gallows shambles
    innings corps chassis debris rendezvous bourgeois patois faux-pas
    apropos precis pince-nez
    scissors pliers tweezers trousers pants jeans shorts pajamas pyjamas
    binoculars spectacles goggles tongs clothes thanks alms remains
    news mathematics physics economics politics athletics gymnastics
    linguistics measles mumps rabies diabetes herpes rickets shingles
    information equipment furniture luggage baggage advice knowledge evidence
    rice music software hardware firmware feedback homework housework traffic
    pollution sewage garbage rubbish machinery scenery jewelry jewellery
    aircraft spacecraft hovercraft watercraft
    sushi samurai sioux swiss
    chinese japanese portuguese vietnamese lebanese sudanese maltese burmese
    taiwanese congolese senegalese nepalese siamese milanese viennese
""")

# Whole words that no rule below would get right.
_IRREGULAR = {
    "person": "people", "man": "men", "human": "humans", "ox": "oxen",
    "die": "dice", "penny": "pennies", "cow": "cows",
    "foot": "feet", "tooth": "teeth", "goose": "geese",
    "mouse": "mice", "louse": "lice",
    "pro": "pros", "this": "these", "that": "those",
    "i": "we", "he": "they", "she": "they", "it": "they",
    "genus": "genera", "corpus": "corpora", "opus": "opuses",
    "viscus": "viscera",
    "stigma": "stigmas", "schema": "schemas",
    "criterion": "criteria", "phenomenon": "phenomena",
    "automaton": "automata", "noumenon": "noumena",
    "prolegomenon": "prolegomena", "hyperbaton": "hyperbata",
    "asyndeton": "asyndeta",
    "aphelion": "aphelia", "perihelion": "perihelia",
    "tableau": "tableaux", "beau": "beaux", "bureau": "bureaus",
    "chateau": "chateaux", "plateau": "plateaus", "gateau": "gateaux",
    "trousseau": "trousseaux",
    "monsieur": "messieurs", "madame": "mesdames",
    "mademoiselle": "mesdemoiselles",
    "cherub": "cherubim", "seraph": "seraphim", "kibbutz": "kibbutzim",
    "quiz": "quizzes", "whiz": "whizzes", "fez": "fezzes", "swiz": "swizzes",
    "gas": "gases", "yes": "yeses",
    "passerby": "passersby",
}

# Latin and Greek nouns that keep their foreign plural, grouped by ending.
# Each entry is (ending to drop, ending to add, words).
_CLASSICAL = [
    ("us", "i", _words("""
        alumnus bacillus bronchus cactus calculus coccus fungus locus nucleus
        radius stimulus syllabus terminus thesaurus uterus narcissus tumulus
        sarcophagus oesophagus esophagus homunculus magus
        streptococcus staphylococcus""")),
    ("a", "ae", _words("""
        alga alumna larva vertebra nebula pupa antenna
        patella scapula tibia fibula papilla""")),
    ("um", "a", _words("""
        addendum agendum bacterium corrigendum curriculum datum desideratum
        erratum extremum memorandum millennium ovum quantum septum spectrum
        stratum symposium candelabrum atrium labium ilium sacrum""")),
    ("ex", "ices", _words("codex cortex vertex vortex apex murex silex pontifex")),
    ("ix", "ices", _words("appendix matrix cervix helix radix directrix executrix")),
    ("a", "ata", _words("stoma lemma anathema")),
    ("is", "es", _words("axis testis praxis")),
]
_FOREIGN = {
    word: word[: -len(drop)] + add
    for drop, add, group in _CLASSICAL
    for word in group
}

# Nouns in -man that are not compounds of "man".
_MAN_TAKES_S = _words("""
    german roman shaman talisman ottoman caiman cayman dolman firman
    hetman leman brahman superhuman subhuman nonhuman prehuman ataman norman walkman pitman atman
    desman hanuman liman
""")

_O_TAKES_ES = _words("""
    potato tomato hero echo veto embargo torpedo volcano tornado mosquito
    buffalo domino cargo mango go no dingo desperado innuendo
    haggado superhero antihero
""")

# Nouns in -f/-fe that change to -ves; the longer ones also end compounds.
_VES_EXACT = _words("elf calf half loaf leaf life self hoof scarf")
_VES_SUFFIX = ("knife", "wife", "shelf", "wolf", "thief", "leaf", "loaf")
_VES_COMPOUND = {
    "himself": "themselves", "herself": "themselves", "itself": "themselves",
    "myself": "ourselves", "yourself": "yourselves", "oneself": "oneselves",
    "behalf": "behalves", "mooncalf": "mooncalves", "afterlife": "afterlives",
    "ourself": "ourselves",
}

# "ch" sounded as "k" takes a bare s.
_HARD_CH = _words("""
    stomach monarch epoch loch patriarch matriarch oligarch anarch eunuch
    conch triptych diptych hierarch tetrarch heptarch mach
""")

# Words ending like an irregular one that are in fact regular.
_REGULAR = _words("""
    mongoose bigfoot tenderfoot sabertooth sabretooth blouse spouse
    chief chef
""")

# Compounds that end in an irregular noun.
_COMPOUND_TAILS = (
    ("child", "children"),
    ("tooth", "teeth"),
    ("foot", "feet"),
    ("goose", "geese"),
    ("person", "people"),
    ("dormouse", "dormice"),
    ("titmouse", "titmice"),
    ("shrewmouse", "shrewmice"),
    ("flittermouse", "flittermice"),
    ("woodlouse", "woodlice"),
    ("booklouse", "booklice"),
)

# In "attorney general" and the like the first part carries the plural.
_HEAD_FIRST = _words("""
    attorney_general surgeon_general solicitor_general postmaster_general
    secretary_general governor_general consul_general court_martial
    notary_public heir_apparent heir_presumptive poet_laureate knight_errant
    passer_by hanger_on looker_on runner_up
""")
_LINKS = _words("in of at on by to de en")


def _phrase(word):
    """Pluralize a noun written with hyphens or spaces."""
    pieces = re.split(r"([- ]+)", word)
    names = pieces[::2]
    head = len(pieces) - 1
    if word == "persona non grata":
        return "personae non gratae"
    if "_".join(names) in _HEAD_FIRST:
        head = 0
    elif len(names) > 2:
        for i in range(1, len(names) - 1):
            if names[i] in _LINKS:
                head = 2 * (i - 1)
                break
    elif len(names) == 2 and names[1] in ("in", "on", "by"):
        # "stand-in" pluralizes at the end; agent nouns in -er do not.
        if names[0].endswith("er"):
            head = 0
    pieces[head] = pluralize(pieces[head])
    return "".join(pieces)


def pluralize(word):
    """Return the plural of a singular, lower-case English noun."""
    if not word:
        return word
    if word in _UNCHANGED:
        return word
    if "-" in word or " " in word:
        return _phrase(word)
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _FOREIGN:
        return _FOREIGN[word]
    if word in _VES_COMPOUND:
        return _VES_COMPOUND[word]

    if word.endswith(("fish", "sheep", "deer", "craft", "pox")):
        return word
    if word not in _REGULAR:
        for tail, plural in _COMPOUND_TAILS:
            if word.endswith(tail):
                return word[: -len(tail)] + plural
        if word.endswith("man") and word not in _MAN_TAKES_S:
            return word[:-3] + "men"
        if word in _VES_EXACT or word.endswith(_VES_SUFFIX):
            stem = word[:-2] if word.endswith("fe") else word[:-1]
            return stem + "ves"

    if word.endswith("sis"):
        return word[:-2] + "es"
    if word.endswith("z"):
        return word + "es"
    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith(("s", "x", "sh")):
        return word + "es"
    if word.endswith("y"):
        if len(word) > 1 and (word[-2] not in "aeiou" or word.endswith("quy")):
            return word[:-1] + "ies"
        return word + "s"
    if word in _O_TAKES_ES:
        return word + "es"
    return word + "s"
