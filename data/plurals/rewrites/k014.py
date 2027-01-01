"""English noun pluralisation.

    >>> pluralize("city")
    'cities'
    >>> pluralize("mother-in-law")
    'mothers-in-law'

A word is resolved in this order: phrases and hyphenated compounds, whole-word
irregulars, invariable nouns, irregular final elements ("snowman"), productive
Latin/Greek endings, and finally the regular spelling rules. Where English
allows several plurals, the one judged most usual today is returned.
"""

__all__ = ["pluralize"]


def _pairs(text):
    """Parse 'singular:plural singular:plural ...' into a dict."""
    return dict(item.split(":") for item in text.split())


def _swap(old, new, text):
    """Map every word in text to itself with the ending old replaced by new."""
    table = {}
    for word in text.split():
        assert word.endswith(old), word
        table[word] = word[: -len(old)] + new
    return table


# --- Whole-word irregulars -------------------------------------------------

_IRREGULAR = {
    **_pairs("""
        ox:oxen muskox:muskoxen die:dice person:people penny:pennies
        passerby:passersby manservant:menservants womanservant:womenservants
        quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes biz:bizzes
        chili:chilies chilli:chillies kohlrabi:kohlrabies
        standby:standbys layby:laybys flyby:flybys
        elf:elves louse:lice woodlouse:woodlice booklouse:booklice
        lowlife:lowlifes tenderfoot:tenderfoots bigfoot:bigfoots
        hotfoot:hotfoots goosefoot:goosefoots crowfoot:crowfoots
        coltsfoot:coltsfoots pussyfoot:pussyfoots mongoose:mongooses
        genus:genera corpus:corpora viscus:viscera crus:crura
        foramen:foramina numen:numina nomen:nomina vas:vasa caput:capita
        glans:glandes mons:montes pons:pontes dens:dentes ens:entia
        testis:testes axis:axes pubis:pubes ephemeris:ephemerides
        iris:irises cyclops:cyclopes epididymis:epididymides
        larynx:larynges pharynx:pharynges phalanx:phalanges
        meninx:meninges coccyx:coccyges calyx:calyces
        stigma:stigmata stoma:stomata
        seraph:seraphim cherub:cherubim kibbutz:kibbutzim goy:goyim
        moshav:moshavim fellah:fellahin mujahid:mujahideen
        jinni:jinn djinni:djinn inuk:inuit
        monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
        lied:lieder krone:kroner leu:lei lev:leva
        kouros:kouroi kore:korai topos:topoi blin:blini
        cognoscente:cognoscenti condottiere:condottieri
    """),
    **_swap("o", "i", """
        graffito paparazzo mafioso castrato literato putto tifoso soldo
        palazzo panino raviolo biscotto illuminato
    """),
    **_swap("o", "oes", """
        potato tomato hero superhero antihero echo veto torpedo embargo
        mosquito mango volcano tornado buffalo domino cargo negro mulatto go
        no lingo jingo dingo desperado fresco grotto portico peccadillo
        bastinado calico virago farrago vertigo supercargo undergo outgo
    """),
    **_swap("us", "i", """
        alumnus cactus focus fungus nucleus radius stimulus locus bacillus
        syllabus terminus nimbus cumulus stratus cirrus tumulus calculus
        incubus succubus magus torus uterus esophagus oesophagus sarcophagus
        colossus gladiolus papyrus modulus annulus homunculus humerus villus
        tarsus metatarsus carpus metacarpus meniscus narcissus denarius
        acinus alveolus bronchus canthus embolus thrombus malleus nevus
        naevus sulcus gyrus talus thallus obolus stylus emeritus tophus
        nucleolus globulus cumulonimbus cirrocumulus stratocumulus
        altocumulus hypothalamus thalamus ramus fundus umbilicus
        lupinus aureus solidus sestertius canaliculus fasciculus funiculus
        glomerulus limbus nautilus oculus famulus
        volvulus anulus aspergillus lactobacillus
    """),
    **_swap("um", "a", """
        addendum agendum bacterium candelabrum corrigendum curriculum datum
        desideratum dictum effluvium equilibrium erratum honorarium maximum
        medium memorandum millennium minimum momentum optimum ovum phylum
        quantum spectrum stratum symposium consortium atrium trivium labium
        ilium ischium septum scutum cilium flagellum operculum reticulum
        velum vexillum antrum sacrum dorsum duodenum jejunum ileum epithelium
        endothelium mesothelium sporangium mycelium basidium antheridium
        archegonium perineum plectrum simulacrum speculum infundibulum
        capitulum coagulum pericardium endocardium myocardium endometrium
        myometrium periosteum mesenterium hypogeum continuum extremum
        infimum supremum residuum arboretum pudendum triduum
        ostium pilum aspergillum haustellum labrum cerebrum hilum exemplum
        principium scholium sudarium stadiolum frenulum notum
        perichondrium conidium pygidium
    """),
    **_swap("on", "a", """
        criterion phenomenon automaton ganglion organon prolegomenon
        noumenon hyperbaton parhelion aphelion perihelion taxon etymon
        ephemeron rhyton mitochondrion chondrion spermatozoon protozoon
        metazoon entozoon epizoon bryozoon anacoluthon
    """),
    **_swap("a", "ae", """
        alga larva pupa alumna vertebra antenna nebula lacuna nova supernova
        patella fibula tibia scapula papilla maxilla axilla areola trachea
        lamina lamella macula fistula bursa fossa exuvia minutia ala chela
        hypha stria seta trabecula trochlea ulna sequela umbra penumbra costa
        concha cloaca petechia ampulla facula radula medusa planula zoea
        tessera vita mandibula notochorda caruncula cypsela scolia fascia
        fovea fimbria ligula
    """),
    **_swap("ex", "ices", """
        index vertex vortex cortex codex apex caudex pontifex murex cimex
        subindex
    """),
    **_swap("ix", "ices", "appendix helix radix cicatrix calix varix fornix"),
    **_swap("eau", "eaux", """
        eau tableau chateau gateau trousseau bandeau rondeau flambeau
        chapeau manteau rouleau
    """),
}

# --- Invariable nouns ------------------------------------------------------

_INVARIABLE = frozenset("""
    moose bison elk caribou grouse quail squid shrimp krill plankton salmon
    trout cod carp pike tuna halibut mackerel haddock plaice hake turbot
    offspring cattle vermin livestock poultry kine
    aircraft spacecraft hovercraft watercraft rotorcraft seacraft
    airfreight
    series miniseries species subspecies means gallows headquarters
    crossroads barracks innings shambles kudos news measles mumps rabies
    rickets shingles diabetes scabies herpes caries billiards dominoes
    biceps triceps quadriceps forceps
    scissors pants trousers jeans shorts tights leggings knickers panties
    pyjamas pajamas overalls dungarees slacks breeches briefs boxers glasses
    spectacles sunglasses goggles binoculars pliers tweezers tongs shears
    clippers clothes thanks congratulations remains outskirts surroundings
    belongings earnings savings proceeds riches alms amends odds
    regards suds dregs doldrums genitals premises valuables whereabouts
    chassis corps rendezvous chamois bourgeois petitbourgeois patois precis
    sioux iroquois swiss debris chablis bordeaux
    yen yuan baht rand renminbi won ringgit satang sen lux siemens
    samurai sushi inuit
    pox smallpox chickenpox cowpox pas
    information equipment furniture luggage baggage money rice advice
    knowledge homework housework paperwork teamwork schoolwork groundwork
    traffic garbage rubbish trash jewelry jewellery machinery scenery
    electricity music luck fun happiness evidence
    progress research weather mail feedback footage gossip
    applause courage patience wildlife sewage nausea health
    chess golf tennis rugby cash
    people police folk mankind humankind womankind
    data media bacteria graffiti spaghetti macaroni ravioli dice
    chaos pathos asparagus broccoli kung-fu vis-a-vis
    cat-o'-nine-tails
""".split())

# Final elements that make a compound invariable, with counter-examples.
_INVARIABLE_ENDINGS = {
    "fish": (),
    "sheep": (),
    "deer": (),
    "swine": (),
    "moose": (),
    "ese": ("eese", "diocese", "these"),
    "ics": (),
    "hertz": (),
    "ware": ("beware", "unaware"),
    "wear": ("swear",),
    "works": (),
}

# --- Irregular final elements ----------------------------------------------

_REGULAR_MAN = frozenset("""
    human superhuman subhuman nonhuman german roman norman ottoman shaman
    talisman caiman cayman hetman ataman desman brahman mussulman turkoman
    turcoman toman dolman saman soman ceriman dragoman leman pullman walkman
    landamman hanuman
""".split())

_FINAL_ELEMENTS = (
    ("man", "men"),
    ("person", "people"),
    ("child", "children"),
    ("foot", "feet"),
    ("tooth", "teeth"),
    ("goose", "geese"),
    ("mouse", "mice"),
    ("wife", "wives"),
    ("life", "lives"),
    ("knife", "knives"),
    ("leaf", "leaves"),
    ("sheaf", "sheaves"),
    ("loaf", "loaves"),
    ("thief", "thieves"),
    ("half", "halves"),
    ("calf", "calves"),
    ("self", "selves"),
    ("shelf", "shelves"),
    ("wolf", "wolves"),
    ("hoof", "hooves"),
    ("scarf", "scarves"),
    ("wharf", "wharves"),
    ("dwarf", "dwarves"),
    # Productive classical endings.
    ("coccus", "cocci"),
    ("hedron", "hedra"),
    ("ennium", "ennia"),
    ("angium", "angia"),
    ("trix", "trices"),
)

_PREFIXES = """
    sub super micro macro multi meta anti hyper hypo pre post co over under
    epi pseudo neo proto bio inter intra non ultra mini mega mid semi counter
    ex step grand great
""".split()

# --- Regular spelling ------------------------------------------------------

# Final "ch" pronounced /k/ (or /x/): plain -s. "arch" compounds that sound
# like "arch" itself ("research", "larch") are not affected.
_HARD_CH = ("stomach", "monarch", "patriarch", "matriarch", "oligarch",
            "hierarch", "tetrarch", "exarch", "heresiarch", "squirearch",
            "epoch", "loch", "eunuch", "conch", "tech", "czech", "mach",
            "ptych", "pibroch", "moloch", "cromlech", "bach", "pentateuch",
            "sassenach", "broch", "tribrach", "ethnarch", "gastrotrich",
            "nomarch", "eparch")

# --- Phrases ---------------------------------------------------------------

_PHRASES = {
    "still life": "still lifes",
    "bon mot": "bons mots",
    "bon vivant": "bons vivants",
    "agent provocateur": "agents provocateurs",
    "femme fatale": "femmes fatales",
    "enfant terrible": "enfants terribles",
    "bete noire": "betes noires",
    "cause celebre": "causes celebres",
    "nouveau riche": "nouveaux riches",
    "idiot savant": "idiot savants",
    "faux pas": "faux pas",
    "hors d'oeuvre": "hors d'oeuvres",
    "carte blanche": "cartes blanches",
    "grand prix": "grands prix",
    "roman a clef": "romans a clef",
    "curriculum vitae": "curricula vitae",
    "persona non grata": "personae non gratae",
    "modus operandi": "modi operandi",
    "modus vivendi": "modi vivendi",
    "homo sapiens": "homo sapiens",
    "no no": "no nos",
    "go go": "go gos",
    "hanger on": "hangers on",
    "looker on": "lookers on",
    "runner up": "runners up",
    "passer by": "passers by",
    "stander by": "standers by",
    "stand by": "stand bys",
    "lay by": "lay bys",
    "fly by": "fly bys",
    "summing up": "summings up",
    "listener in": "listeners in",
    "time out": "time outs",
}

# "X in law", "X at arms": the head noun X comes first.
_HEAD_FIRST_TAILS = frozenset("""
    in-law in-chief in-waiting in-arms in-residence in-one in-charge
    in-command at-arms at-law at-large to-be
""".split())

# Nouns followed by an adjective: "attorneys general", "presidents-elect".
_POSTPOSITIVE = frozenset("""
    elect laureate errant apparent emeritus designate plenipotentiary martial
    extraordinaire regnant presumptive
""".split())
_POSTPOSITIVE_PAIRS = {
    "general": frozenset("attorney solicitor surgeon postmaster secretary "
                         "governor consul inspector auditor director "
                         "comptroller receiver paymaster advocate "
                         "procurator".split()),
    "royal": frozenset(["battle", "princess", "astronomer"]),
    "public": frozenset(["notary"]),
    "politic": frozenset(["body"]),
    "temporal": frozenset(["lord"]),
    "spiritual": frozenset(["lord"]),
}


def _head_is_first(parts):
    """Tell whether a multi-part noun is inflected on its first part."""
    first, rest = parts[0], parts[1:]
    if first == "out":                       # out-of-towner
        return False
    if len(parts) > 2 and rest[0] in ("of", "de", "du", "des"):
        return True
    if rest[0].startswith(("d'", "d\u2019")):  # coup d'etat
        return True
    if "-".join(rest) in _HEAD_FIRST_TAILS:
        return True
    if len(rest) == 1:
        return (rest[0] in _POSTPOSITIVE
                or first in _POSTPOSITIVE_PAIRS.get(rest[0], ()))
    return False


def _compound(word):
    """Pluralise a noun written with spaces and/or hyphens."""
    parts = word.replace("-", " ").split(" ")
    phrase = _PHRASES.get(" ".join(parts))
    if phrase is not None:
        # Restore the separators of the input.
        separators = [c for c in word if c in " -"]
        pieces = phrase.split(" ")
        return pieces[0] + "".join(s + p for s, p
                                   in zip(separators, pieces[1:]))
    if not all(parts):
        return _simple(word)
    if _head_is_first(parts):
        return _simple(parts[0]) + word[len(parts[0]):]
    # The last two parts may themselves be head-first: "assistant attorney
    # general". Otherwise the last part is inflected: "ice cream".
    if len(parts) > 2 and _head_is_first(parts[-2:]):
        cut = len(word) - len(parts[-1]) - 1
        return pluralize(word[:cut]) + word[cut:]
    cut = len(word) - len(parts[-1])
    return word[:cut] + _simple(parts[-1])


def _is_invariable(word):
    if word in _INVARIABLE:
        return True
    return any(word.endswith(ending) and not word.endswith(exceptions)
               for ending, exceptions in _INVARIABLE_ENDINGS.items())


def _final_element(word):
    """Handle compounds such as 'snowman' or 'bookshelf'; else None."""
    if word in _REGULAR_MAN:
        return None
    for singular, plural in _FINAL_ELEMENTS:
        if word.endswith(singular):
            return word[: -len(singular)] + plural
    return None


def _classical(word):
    """Handle the open-ended Greek class in -sis/-xis/-itis; else None."""
    if word.endswith("itis") and len(word) > 5:
        return word[:-2] + "ides"
    if word.endswith(("sis", "xis")) and len(word) > 4:
        return word[:-2] + "es"
    return None


def _regular(word):
    if word.endswith("y") and word[-2:-1] not in ("", *"aeiou"):
        return word[:-1] + "ies"
    if word.endswith("quy"):
        return word[:-1] + "ies"
    if word.endswith("ch"):
        return word + ("s" if word.endswith(_HARD_CH) else "es")
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"
    return word + "s"


def _simple(word):
    """Pluralise a noun written as one solid word."""
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if _is_invariable(word):
        return word
    for prefix in _PREFIXES:
        rest = word[len(prefix):]
        if len(rest) > 3 and word.startswith(prefix) and rest in _IRREGULAR:
            return prefix + _IRREGULAR[rest]
    return _final_element(word) or _classical(word) or _regular(word)


def pluralize(word):
    """Return the plural of a lower-case, singular English noun."""
    if not word:
        return word
    if " " in word or "-" in word:
        if word in _INVARIABLE:
            return word
        return _compound(word)
    return _simple(word)
