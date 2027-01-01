"""English noun pluralisation.

pluralize(word) takes a lower-case singular noun and returns its plural.

A word goes through these stages, and the first one with an answer wins:

1. whole-word table (irregular, foreign and unchanging nouns);
2. multi-word and hyphenated nouns: find the head noun and pluralise that;
3. the longest table entry the word ends with ("cyanobacterium" -> "bacterium");
4. productive classes ("-man", "-fish", "-sis", "-hedron", ...);
5. ordinary spelling rules.

Where usage is divided (cactuses/cacti), the tables pick one common form.
"""

import re

__all__ = ["pluralize"]


# --------------------------------------------------------------------------
# Tables
# --------------------------------------------------------------------------

def _pairs(text):
    """Parse 'singular:plural singular:plural ...'."""
    return dict(item.split(":") for item in text.split())


def _swap(old, new, text):
    """Map each listed word to itself with the ending `old` changed to `new`."""
    table = {}
    for word in text.split():
        if not word.endswith(old):
            raise ValueError(f"{word!r} does not end in {old!r}")
        table[word] = word[:len(word) - len(old)] + new
    return table


# Nouns with one form for both numbers, and mass or plural-only nouns.
_UNCHANGED = """
    sheep deer moose swine bison elk caribou grouse fish cod trout salmon
    shrimp halibut haddock plaice tuna squid bass seabass carp mackerel
    wildfowl waterfowl plankton krill cattle vermin poultry livestock
    offspring species series means crossroads headquarters barracks gallows
    corps chassis rendezvous patois sweepstakes kudos shambles innings
    bourgeois chamois precis debris mews bellows glacis undies
    biceps triceps quadriceps forceps
    scissors trousers pants jeans shorts slacks tights knickers breeches
    leggings overalls dungarees glasses eyeglasses sunglasses spectacles
    goggles binoculars tongs pliers tweezers shears clippers pincers pajamas
    pyjamas clothes thanks news alms amends remains surroundings belongings
    riches premises proceeds outskirts smithereens doldrums
    measles mumps rabies diabetes herpes shingles rickets
    billiards tiddlywinks
    aircraft spacecraft hovercraft watercraft rotorcraft seacraft
    antiaircraft landcraft
    hertz baht yen yuan renminbi won quid
    swiss sioux iroquois inuit
    information equipment furniture luggage baggage advice evidence homework
    housework music money rice traffic weather wildlife knowledge software
    hardware firmware malware electricity jewelry jewellery garbage
    machinery mankind humankind womankind police people children feet teeth
    dice mice lice geese men women oxen
    vis-a-vis bric-a-brac cat-o'-nine-tails
"""

_IRREGULAR = """
    child:children person:people ox:oxen die:dice foot:feet tooth:teeth
    goose:geese mongoose:mongooses mouse:mice louse:lice woodlouse:woodlice
    booklouse:booklice blouse:blouses man:men woman:women
    manservant:menservants womanservant:womenservants passerby:passersby
    brother:brothers sixpence:sixpences tenderfoot:tenderfoots
    bigfoot:bigfoots lowlife:lowlifes
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    gentilhomme:gentilshommes
    quiz:quizzes whiz:whizzes biz:bizzes fez:fezzes coz:cozzes swiz:swizzes
    sis:sises cassis:cassises
    standby:standbys flyby:flybys layby:laybys zloty:zlotys bialy:bialys
    poly:polys goodby:goodbys
    elf:elves self:selves shelf:shelves wolf:wolves calf:calves half:halves
    leaf:leaves loaf:loaves sheaf:sheaves thief:thieves knife:knives
    life:lives wife:wives hoof:hooves scarf:scarves wharf:wharves
    dwarf:dwarves

    genus:genera corpus:corpora viscus:viscera glomus:glomera ulcus:ulcera
    vas:vasa caput:capita rex:reges glans:glandes
    foramen:foramina numen:numina nomen:nomina cognomen:cognomens
    stoma:stomata stigma:stigmata zygoma:zygomata
    testis:testes naris:nares ephemeris:ephemerides
    epididymis:epididymides aphis:aphides cantharis:cantharides
    apsis:apsides pyxis:pyxides polis:poleis unguis:ungues
    larynx:larynges pharynx:pharynges phalanx:phalanges meninx:meninges
    syrinx:syringes coccyx:coccyges calyx:calyces calix:calices
    hallux:halluces
    kouros:kouroi topos:topoi pithos:pithoi logos:logoi
    kibbutz:kibbutzim moshav:moshavim goy:goyim midrash:midrashim
    hasid:hasidim chasid:chasidim ashkenazi:ashkenazim sephardi:sephardim
    mujahid:mujahideen fedayee:fedayeen jinni:jinn djinni:djinn inuk:inuit

    graffito:graffiti paparazzo:paparazzi castrato:castrati
    literato:literati biscotto:biscotti panino:panini mafioso:mafiosi
    spaghetto:spaghetti illuminato:illuminati timpano:timpani
    gnocco:gnocchi raviolo:ravioli scudo:scudi soldo:soldi putto:putti
    palazzo:palazzi amoretto:amoretti lazzarone:lazzaroni
    cognoscente:cognoscenti carabiniere:carabinieri
    condottiere:condottieri conversazione:conversazioni
    cicerone:ciceroni signore:signori

    cul-de-sac:culs-de-sac billet-doux:billets-doux
    fleur-de-lis:fleurs-de-lis fleur-de-lys:fleurs-de-lys
    pied-a-terre:pieds-a-terre tete-a-tete:tete-a-tetes
    jack-in-the-box:jack-in-the-boxes jack-in-the-pulpit:jack-in-the-pulpits
    stick-in-the-mud:stick-in-the-muds love-in-a-mist:love-in-a-mists
    free-for-all:free-for-alls four-in-hand:four-in-hands
    one-on-one:one-on-ones good-for-nothing:good-for-nothings
    will-o'-the-wisp:will-o'-the-wisps jack-o'-lantern:jack-o'-lanterns
    man-child:men-children johnny-come-lately:johnny-come-latelies
"""

# Phrases that do not follow the head-noun logic below.
_PHRASES = {
    "faux pas": "faux pas",
    "still life": "still lifes",
    "bossa nova": "bossa novas",
    "femme fatale": "femmes fatales",
    "enfant terrible": "enfants terribles",
    "agent provocateur": "agents provocateurs",
    "bete noire": "betes noires",
    "bête noire": "bêtes noires",
    "cause celebre": "causes celebres",
    "cause célèbre": "causes célèbres",
    "eminence grise": "eminences grises",
    "éminence grise": "éminences grises",
    "bon vivant": "bons vivants",
    "bon mot": "bons mots",
    "grand prix": "grands prix",
    "chaise longue": "chaises longues",
    "nouveau riche": "nouveaux riches",
    "coup d'etat": "coups d'etat",
    "coup d'état": "coups d'état",
    "objet d'art": "objets d'art",
    "raison d'etre": "raisons d'etre",
    "raison d'être": "raisons d'être",
    "charge d'affaires": "charges d'affaires",
    "chargé d'affaires": "chargés d'affaires",
    "vena cava": "venae cavae",
    "vas deferens": "vasa deferentia",
    "hapax legomenon": "hapax legomena",
    "curriculum vitae": "curricula vitae",
    "locum tenens": "locum tenentes",
    "terminus ante quem": "termini ante quem",
    "magnum opus": "magnum opuses",
    "prima donna": "prima donnas",
    "lingua franca": "lingua francas",
    "gentleman farmer": "gentlemen farmers",
}

_US_I = """
    cactus fungus nucleus stimulus alumnus radius syllabus focus locus
    bacillus terminus thesaurus uterus esophagus oesophagus sarcophagus
    gladiolus calculus hippocampus humerus modulus cumulus torus tumulus
    villus thrombus embolus nimbus magus bronchus papyrus annulus homunculus
    incubus succubus emeritus colossus narcissus thalamus hypothalamus
    coccus denarius sestertius aureus solidus talus malleus tarsus
    metatarsus carpus metacarpus meniscus discobolus umbilicus
    nucleolus glomerulus canaliculus canthus hilus limbus fundus ramus sulcus
    gyrus rectus acinus alveolus tophus cirrus stratus
    altocumulus stratocumulus cumulonimbus obolus uncus tragus naevus nevus
    calamus thallus globus bolus nidus loculus utriculus sacculus fasciculus
    tubulus cuniculus
"""

_UM_A = """
    bacterium medium datum curriculum addendum erratum stratum memorandum
    ovum spectrum millennium symposium compendium consortium equilibrium
    candelabrum desideratum quantum maximum minimum optimum momentum phylum
    septum labium atrium effluvium flagellum cilium corrigendum agendum
    mycelium paramecium pudendum simulacrum honorarium dictum perineum
    peritoneum sacrum ileum ilium ischium cecum caecum duodenum velum antrum
    sputum hilum  cerebrum tympanum scutum sternum cranium
    omentum mesenterium imperium colloquium extremum supremum infimum
    continuum arcanum exemplum dolium ostium gonium principium
    pericarpium triclinium rhizobium  trapezium
    planum jugum capitulum labrum indicium marsupium scholium
"""

_ON_A = """
    phenomenon criterion automaton ganglion mitochondrion organon taxon
    noumenon prolegomenon asyndeton polysyndeton anacoluthon parhelion
    perihelion aphelion hyperbaton legomenon paralipomenon
"""

_A_AE = """
    alga larva alumna vertebra nebula antenna nova supernova minutia lacuna
    pupa ulna tibia fibula scapula patella papilla maxilla axilla trachea
    areola fossa bursa lamina hypha fascia macula ampulla medusa tessera ala
    seta stria trabecula cochlea lamella radula pinna costa chaeta bulla
    cloaca ruga sequela exuvia blastula gastrula vibrissa spirochaeta
    stipula squama valvula zoaea zoea coxa palea
    chela planula scopula vesicula vena faecula morula
    glossa
"""

_X_CES = """
    index:indices appendix:appendices matrix:matrices vertex:vertices
    vortex:vortices cortex:cortices codex:codices helix:helices
    cervix:cervices radix:radices caudex:caudices varix:varices
    murex:murices spadix:spadices fornix:fornices haruspex:haruspices
    auspex:auspices pontifex:pontifices pollex:pollices
    anthrax:anthraces
"""

_EAU_EAUX = """
    chateau château tableau gateau gâteau trousseau bandeau flambeau rouleau
    bateau morceau fabliau noyau jeu eau
"""

_O_OES = """
    potato tomato hero superhero antihero echo veto torpedo embargo mosquito
    tornado volcano mango buffalo cargo domino negro mulatto dingo no go
    motto desperado jingo fresco grotto portico calico bastinado peccadillo
    farrago virago vertigo
"""

# -man words that are not compounds of "man".
_MAN_REGULAR = set("""
    german roman norman ottoman shaman talisman caiman cayman brahman
    dragoman desman ataman hetman mussulman turcoman turkoman ceriman saman
    soman toman leman panaman pullman walkman atman hanuman musselman
    firman
""".split())

# "ch" pronounced /k/ outside the patterns matched in _HARD_CH.
_HARD_CH_WORDS = set("""
    stomach eunuch mach reich pentateuch cromlech czech tech biotech fintech
    edtech hightech bach almanach conch
""".split())

# -arch words with the soft "ch"; every other one is Greek "ruler".
_SOFT_ARCH = ("search", "march", "starch", "larch", "parch", "overarch",
              "inarch")
_HARD_CH = re.compile(r"(arch|tych|[^o]och)$")


def _build_table():
    table = {word: word for word in _UNCHANGED.split()}
    table.update(_pairs(_IRREGULAR))
    table.update(_pairs(_X_CES))
    table.update(_swap("us", "i", _US_I))
    table.update(_swap("um", "a", _UM_A))
    table.update(_swap("on", "a", _ON_A))
    table.update(_swap("a", "ae", _A_AE))
    table.update(_swap("", "x", _EAU_EAUX))
    table.update(_swap("", "es", _O_OES))
    return table


_TABLE = _build_table()

# Table entries that are also trusted as the tail of a longer closed word.
# Short ones, and a few that hide inside unrelated words, are left out.
_NOT_TAILS = {
    "money", "music", "pants", "means", "riches", "mumps", "focus",
    "glasses", "remains", "shorts",
    "quantum", "costa", "medium", "medusa", "people", "geese", "teeth",
    "women", "children", "coccus", "logos", "topos", "polis", "torus",
    "talus", "bolus", "ramus", "glossa", "stoma", "velum",
    "vermin", "tights", "jeans", "squid", "cassis",
    "bellows", "thanks", "globus", "chela", "palea", "limbus", "madame",
    "gonium", "ostium", "canthus", "planum", "antrum", "dolium", "soldo", "rickets",
}
_TAIL_EXTRAS = {"wolf", "calf", "half", "leaf", "loaf", "life", "wife",
                "self", "hoof", "foot"}
_TAILS = {word for word in _TABLE
          if word.isalpha() and word not in _NOT_TAILS
          and (len(word) >= 5 or word in _TAIL_EXTRAS)}
_LONGEST_TAIL = max(map(len, _TAILS))


# --------------------------------------------------------------------------
# Compounds written with spaces or hyphens
# --------------------------------------------------------------------------

_LINKS = {"in", "of", "at", "to", "de", "du", "des", "on", "about", "for",
          "without", "with", "from", "under", "over", "by", "à", "and"}
_VERBS_IN_ER = {"cover", "power", "order", "water", "over", "tear"}
_PARTICLES = {"up", "by", "on", "in", "off", "out", "down", "over", "through",
              "away", "back", "around", "about", "to"}
_TRAILING_ADJECTIVES = {"general", "laureate", "apparent", "presumptive",
                        "martial", "errant", "emeritus", "elect", "politic",
                        "royal", "regnant", "designate", "templar",
                        "extraordinary", "plenipotentiary", "immemorial",
                        "manqué", "manque"}
# In these ranks "general" is the noun: "major generals".
_GENERAL_RANKS = {"major", "brigadier", "lieutenant", "colonel", "captain",
                  "army", "four-star", "five-star"}


def _pluralize_compound(word):
    parts = re.split(r"([ -])", word)       # words at even positions
    words = parts[::2]
    if not all(words):
        return _pluralize_simple(word)
    head = len(words) - 1
    first, last = words[0], words[-1]

    if last in _PARTICLES:
        # runner-up -> runners-up, but close-up -> close-ups
        if len(words) == 2 and first.endswith("er") and first not in _VERBS_IN_ER:
            head = 0
        else:
            return word + "s"
    elif last in _TRAILING_ADJECTIVES:
        if not (last == "general" and words[-2] in _GENERAL_RANKS):
            head -= 1
    elif words[-2:] in (["notary", "public"], ["sergeant", "major"]):
        head -= 1
    else:
        # The head stands before the first linking word: "man of war".
        for position in range(1, len(words) - 1):
            if words[position] in _LINKS:
                if words[position] != "and":
                    head = position - 1
                break

    parts[2 * head] = pluralize(words[head])
    # "woman doctor" -> "women doctors"
    if len(words) == 2 and head == 1 and " " in parts and first == "woman":
        parts[0] = "women"
    return "".join(parts)


# --------------------------------------------------------------------------
# Single words
# --------------------------------------------------------------------------

def _from_tail(word):
    """Plural through the longest known noun that ends the word, or None."""
    for size in range(min(len(word) - 1, _LONGEST_TAIL), 3, -1):
        tail = word[-size:]
        if tail in _TAILS:
            return word[:-size] + _TABLE[tail]
    return None


# (pattern, replacement) for word classes with a regular foreign plural.
_CLASSES = [(re.compile(pattern), replacement) for pattern, replacement in (
    (r"(?<=.)(fish|deer)$", r"\1"),
    (r"(?<=[a-z]{2})ics$", "ics"),
    (r"(?<=.)works$", "works"),
    (r"(?<![eb])(?<!dioc)(?<=..)ese$", "ese"),      # japanese; not diocese
    (r"(?<=cocc)us$", "i"),
    (r"(?<=[a-z]hedr)on$", "a"),
    (r"(?<=zo)on$", "a"),
    (r"(?<=ang)ium$", "ia"),
    (r"(?<=[a-z]{2}id)ium$", "ia"),
    (r"(?<=theli)um$", "a"),
    (r"(?<=cardi)um$", "a"),
    (r"(?<=metri)um$", "a"),
    (r"(?<=pseudopodi)um$", "a"),
    (r"(?<=chondri)um$", "a"),
    (r"(?<=c)ulum$", "ula"),
    (r"(?<=stern)um$", "a"),
    (r"(?<=[a-z]{2}tr)ix$", "ices"),
    (r"(?<=[a-z])itis$", "itides"),
    (r"(?<=[^s]s)is$", "es"),                       # crisis, analysis
    (r"(?<=x)is$", "es"),                           # axis, praxis
)]
_CLASS_EXCEPTIONS = {"iridium", "rubidium", "presidium", "praesidium",
                     "gazoon", "manganese"}


def _regular(word):
    if word.endswith("ch"):
        hard = word in _HARD_CH_WORDS or (
            _HARD_CH.search(word) and word != "arch"
            and not word.endswith(_SOFT_ARCH))
        return word + ("s" if hard else "es")
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"
    if re.search(r"([^aeiou]|qu)y$", word):
        return word[:-1] + "ies"
    return word + "s"


def _pluralize_simple(word):
    if len(word) == 1 and word.isalpha():
        return word + "'s"
    if word.endswith("human") or word in _MAN_REGULAR:
        return word + "s"
    if word.endswith("man") and len(word) > 3:
        return word[:-2] + "en"
    plural = _from_tail(word)
    if plural is not None:
        return plural
    if word not in _CLASS_EXCEPTIONS:
        for pattern, replacement in _CLASSES:
            if pattern.search(word):
                return pattern.sub(replacement, word)
    return _regular(word)


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word:
        return word
    if word in _PHRASES:
        return _PHRASES[word]
    if word in _TABLE:
        return _TABLE[word]
    if " " in word or "-" in word:
        return _pluralize_compound(word)
    return _pluralize_simple(word)
