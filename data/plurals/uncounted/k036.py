"""English noun pluralisation.

pluralize(word) takes a singular, lower-case English noun and returns its
plural.  Lookup goes from specific to general:

1. compounds: "mother-in-law", "court martial", "passer-by", "yes-man"
2. whole-word tables: unchanged nouns, irregulars, Latin and Greek nouns
3. endings that carry their irregular plural into compounds: "-man", "-wolf"
4. ordinary spelling rules

Where a noun has two accepted plurals, the tables aim for the more usual one.
"""

import re


def _table(text):
    """Parse 'singular plural' pairs separated by commas."""
    return dict(pair.split() for pair in text.split(","))


def _swap(cut, add, words):
    """Map each word to itself with its last `cut` letters replaced by `add`."""
    return {word: word[:-cut] + add for word in words.split()}


_UNCHANGED = frozenset("""
    sheep deer reindeer moose elk bison swine cattle grouse caribou salmon trout
    cod squid shrimp carp tuna mackerel pike plaice halibut haddock bream
    aircraft spacecraft hovercraft watercraft rotorcraft offspring
    series miniseries species subspecies means headquarters barracks gallows
    crossroads innings kudos sweepstakes shambles molasses measles mumps rabies
    diabetes scabies billiards news congeries bellows biceps triceps
    quadriceps forceps chassis corps rendezvous patois chamois bourgeois debris
    precis pas prix roux undersigned jackanapes cat-o'-nine-tails
    scissors trousers pants jeans shorts glasses sunglasses spectacles goggles
    tweezers pliers shears binoculars pyjamas pajamas clothes tongs leggings
    tights knickers overalls dungarees thanks alms amends doldrums remains
    yen yuan baht won rand renminbi quid hertz siemens samurai sashimi sushi
    zucchini pierogi people police dice data
    information equipment furniture luggage baggage cutlery machinery software
    hardware jewelry jewellery homework housework advice rice knowledge traffic
    vermin livestock poultry shrapnel
""".split())

_IRREGULAR = {
    # Old English, and one-off spellings
    **_table("""
        ox oxen, die dice, person people, brainchild brainchildren,
        chairperson chairpersons, hoof hooves, scarf scarves, wharf wharves,
        dwarf dwarves, lowlife lowlifes, manservant menservants,
        passerby passersby, hanger-on hangers-on, chili chilies,
        chilli chillies, why whys, zloty zlotys, flyby flybys,
        standby standbys, layby laybys, bigfoot bigfoots, hotfoot hotfoots,
        crowfoot crowfoots, bluetooth bluetooths, money moneys
    """),
    # Latin and Greek nouns that follow no large pattern
    **_table("""
        genus genera, subgenus subgenera, corpus corpora, opus opera,
        viscus viscera, stigma stigmata, stoma stomata, stemma stemmata,
        foramen foramina, numen numina, nomen nomina, cognomen cognomina,
        calyx calyces, larynx larynges, pharynx pharynges, coccyx coccyges,
        meninx meninges, phalanx phalanges, syrinx syringes,
        testis testes, naris nares, pubis pubes, ephemeris ephemerides,
        apsis apsides, glans glandes, cyclops cyclopes, topos topoi,
        kouros kouroi, kore korai, omphalos omphaloi, polis poleis,
        murex murices, vas vasa
    """),
    # Borrowings from living languages
    **_table("""
        bijou bijoux, madame mesdames, monsieur messieurs,
        paparazzo paparazzi, graffito graffiti, panino panini,
        biscotto biscotti, mafioso mafiosi, castrato castrati, putto putti,
        cognoscente cognoscenti, carabiniere carabinieri, timpano timpani,
        literato literati, illuminato illuminati, lira lire,
        seraph seraphim, kibbutz kibbutzim, moshav moshavim, goy goyim,
        lied lieder, wunderkind wunderkinder, mensch menschen, krone kroner,
        krona kronor, lev leva, stotinka stotinki, inuk inuit,
        fellah fellahin, mujahid mujahideen, talib taliban,
        jinni jinn, djinni djinn
    """),
    **_swap(2, "i", """
        alumnus cactus fungus nucleus nucleolus stimulus radius focus locus
        syllabus terminus bacillus lactobacillus thesaurus uterus esophagus
        oesophagus sarcophagus calculus colossus gladiolus hippocampus incubus
        succubus magus nimbus papyrus tumulus cumulus stratus cirrus torus
        thrombus embolus bronchus homunculus meniscus modulus narcissus tarsus
        metatarsus carpus metacarpus humerus villus coccus sulcus gyrus obelus
        acinus annulus rhizopus hypothalamus thalamus ramus fundus
        umbilicus tophus canthus malleolus limbus nevus naevus
    """),
    **_swap(2, "a", """
        bacterium datum medium curriculum memorandum stratum substratum
        superstratum erratum addendum ovum symposium millennium spectrum
        momentum quantum candelabrum desideratum corrigendum compendium
        consortium equilibrium honorarium maximum minimum optimum extremum
        effluvium labium cilium flagellum atrium paramecium phylum subphylum
        septum mycelium sporangium epithelium endothelium dictum residuum
        simulacrum sacrum ileum ilium ischium colloquium tympanum velum
        vivarium herbarium scriptorium marsupium operculum reticulum speculum
        vinculum infundibulum diverticulum pudendum antrum hilum labrum
        agendum continuum perineum peritoneum periosteum
        endometrium myocardium pericardium gynoecium androecium archegonium
        antheridium basidium conidium plasmodium cerebrum capitulum acetabulum
        frenulum frustum ostium
        criterion phenomenon automaton ganglion mitochondrion
        prokaryon taxon noumenon asyndeton parhelion perihelion aphelion
        organon
    """),
    **_swap(1, "ae", """
        alga larva alumna antenna nebula vertebra supernova nova pupa lacuna
        lamina minutia fibula tibia patella scapula ulna papilla maxilla axilla
        areola bursa trachea fossa fovea seta stria hypha macula lamella chela
        hetaera exuvia vesicula cypsela ala zoea
    """),
    **_swap(2, "ices", """
        index appendix matrix vertex vortex codex cortex helix radix
        directrix cicatrix executrix administratrix testatrix aviatrix caudex
        bisectrix generatrix
    """),
    **_swap(1, "oes", """
        potato tomato hero echo veto torpedo embargo negro mosquito mango
        tornado volcano buffalo domino cargo motto go no grotto mulatto
        desperado dingo jingo calico bastinado peccadillo fresco portico
        farrago virago dado supercargo superhero antihero
    """),
}

# Phrases whose head noun comes first, with the adjective after it.
_HEAD_FIRST = {
    "general": """attorney solicitor governor secretary postmaster consul
        director surgeon inspector auditor""",
    "martial": "court",
    "public": "notary",
    "laureate": "poet",
    "superior": "mother",
    "errant": "knight",
    "elect": "president governor mayor",
    "designate": "ambassador minister secretary",
    "apparent": "heir",
    "presumptive": "heir",
    "emeritus": "professor",
    "vitae": "curriculum",
    "royal": "battle princess astronomer",
    "regent": "queen prince",
    "consort": "queen prince",
    "d'etat": "coup",
    "simple": "fee",
    "prix": "grand",
}
_LINKS = frozenset("in of de at du upon".split())
_PARTICLES = frozenset("by on up in out".split())
# These look like head-first compounds but take the plural at the end.
_SOLID = frozenset("""
    jack-in-the-box jack-in-the-pulpit stick-in-the-mud stay-at-home
    will-o'-the-wisp out-of-towner
""".split())

# Full words in -man that are not compounds of "man".
_NOT_MAN = frozenset("""
    human superhuman subhuman nonhuman german roman norman shaman talisman
    ottoman caiman cayman brahman mussulman turkoman turcoman hetman ataman
    desman dolman daman toman leman saman
""".split())

# (ending, plural ending, words that only look like they have the ending)
_ENDINGS = [
    ("woman", "women", ()),
    ("man", "men", _NOT_MAN),
    ("child", "children", ()),
    ("person", "people", ()),
    ("foot", "feet", ()),
    ("tooth", "teeth", ()),
    ("goose", "geese", ("mongoose",)),
    ("mouse", "mice", ()),
    ("louse", "lice", ("blouse", "overblouse")),
    ("wife", "wives", ()),
    ("knife", "knives", ()),
    ("life", "lives", ()),
    ("leaf", "leaves", ()),
    ("loaf", "loaves", ()),
    ("sheaf", "sheaves", ()),
    ("thief", "thieves", ()),
    ("half", "halves", ()),
    ("calf", "calves", ()),
    ("elf", "elves", ("pelf", "delf")),
    ("wolf", "wolves", ()),
    ("fish", "fish", ()),
    ("works", "works", ()),
    ("hertz", "hertz", ()),
    ("ics", "ics", ()),
    ("ese", "ese", ("cheese", "headcheese", "diocese", "archdiocese")),
    ("coccus", "cocci", ()),
    ("bacterium", "bacteria", ()),
    ("phenomenon", "phenomena", ()),
    ("hedron", "hedra", ()),
    ("zoon", "zoa", ()),
    ("eau", "eaux", ("bureau", "plateau", "portmanteau")),
    ("sis", "ses", ("sis", "cassis", "missis")),
    ("xis", "xes", ()),
    ("quiz", "quizzes", ()),
    ("whiz", "whizzes", ()),
    ("wiz", "wizzes", ()),
    ("fez", "fezzes", ()),
    ("biz", "bizzes", ()),
]

# Final "ch" pronounced as k, which takes a plain "s".
_HARD_CH = re.compile(
    r"(stomach|[gilnrtx]arch|epoch|eunuch|loch|tech|czech|conch|psych|ptych"
    r"|synch|mach|cromlech|pibroch|broch|moloch|pentateuch)$"
)
_SOFT_ARCH = ("starch", "larch", "cornstarch")


def _by_rule(word):
    """Apply the ordinary spelling rules."""
    if word.endswith("ch"):
        hard = _HARD_CH.search(word) and word not in _SOFT_ARCH
        return word + ("s" if hard else "es")
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"
    if re.search(r"([^aeiou]|qu)y$", word) and len(word) > 1:
        return word[:-1] + "ies"
    return word + "s"


def _single(word):
    """Pluralise a word that has no spaces or hyphens to consider."""
    if word in _UNCHANGED:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    for ending, plural, exceptions in _ENDINGS:
        if word.endswith(ending) and word not in exceptions:
            return word[: -len(ending)] + plural
    return _by_rule(word)


def _compound(word):
    """Pluralise a hyphenated or spaced compound at its head."""
    parts = re.split(r"([ -])", word)
    first, last = parts[0], parts[-1]
    rest = "".join(parts[1:])
    names = parts[::2]

    if word not in _SOLID:
        head_first = (
            # mother-in-law, man of war, coup de grace
            (len(names) > 2 and names[1] in _LINKS)
            # attorney general
            or (len(names) == 2 and first in _HEAD_FIRST.get(last, "").split())
            # runner-up, passer-by
            or (len(names) == 2 and last in _PARTICLES
                and first.endswith("er") and first != "over")
        )
        if head_first:
            return _single(first) + rest
    if word == "still life":
        return "still lifes"
    if last in _PARTICLES:  # lay-by, stand-by, check-in
        return word + "s"
    if first in ("man", "woman") and last in ("servant", "doctor"):
        first = _single(first)
        return first + parts[1] + _single(last)
    return "".join(parts[:-1]) + _single(last)


def pluralize(word):
    """Return the plural of a singular, lower-case English noun."""
    if not word:
        return word
    if word in _UNCHANGED or word in _IRREGULAR:
        return _single(word)
    if " " in word or "-" in word:
        return _compound(word)
    return _single(word)
