"""Pluralize English nouns.

    >>> pluralize("city")
    'cities'
    >>> pluralize("mother-in-law")
    'mothers-in-law'

Lookup goes from specific to general: multi-part nouns, listed words,
compounds that end in a listed word, and finally spelling rules. Where English
allows several plurals, the module returns one common, dictionary-listed form.
"""

import re

__all__ = ["pluralize"]


def _table(text):
    """Parse 'singular:plural' pairs separated by whitespace."""
    return dict(pair.split(":") for pair in text.split())


def _swap(ending, replacement, text):
    """Map each listed word to itself with its ending replaced."""
    return {w: w[: len(w) - len(ending)] + replacement for w in text.split()}


# --- Nouns whose plural equals the singular --------------------------------

_UNCHANGED = frozenset("""
    sheep deer fish moose elk bison swine cattle poultry grouse quail caribou
    salmon trout cod carp pike bass tuna mackerel halibut herring haddock
    plaice perch squid shrimp plankton krill offspring wildfowl waterfowl
    aircraft spacecraft hovercraft watercraft rotorcraft seacraft
    series species means headquarters barracks gallows crossroads innings
    shambles bellows mews kudos biceps triceps quadriceps forceps
    corps chassis debris rendezvous patois bourgeois precis glacis chamois
    pince-nez coreopsis sassafras congeries caries facies rabies scabies
    herpes diabetes mumps measles rickets shingles
    scissors trousers pants jeans shorts slacks tights knickers overalls
    dungarees leggings pajamas pyjamas breeches glasses spectacles sunglasses
    goggles binoculars tweezers pliers shears tongs pincers clippers secateurs
    clothes thanks alms amends dregs doldrums remains surroundings outskirts
    premises proceeds riches odds news billiards darts dominoes oats
    japanese chinese portuguese vietnamese lebanese maltese burmese taiwanese
    congolese senegalese sudanese nepalese siamese javanese balinese
    cantonese viennese milanese genoese sinhalese bhutanese guyanese
    togolese gabonese beninese timorese pekingese swiss
    iroquois sioux inuit maori
    samurai yen yuan renminbi baht rand won ringgit hertz kilohertz megahertz
    gigahertz siemens horsepower counsel
    information furniture equipment luggage baggage advice homework housework
    knowledge evidence money rice software hardware firmware malware
    machinery scenery stationery jewelry jewellery traffic luck
    music garbage rubbish butter bread sunshine lightning wildlife
    feedback progress research weather mankind
    police people clergy vermin dice data media graffiti
    folk kinsfolk womenfolk menfolk livestock
""".split())

# Any word with one of these endings is unchanged too.
_UNCHANGED_TAILS = ("fish", "sheep", "deer", "series", "species")

# Fields of study: physics, mathematics.
_ICS = re.compile(r"[a-z]{2,}ics$")


# --- Irregular plurals -----------------------------------------------------

_IRREGULAR = _table("""
    man:men woman:women child:children person:people ox:oxen muskox:muskoxen
    foot:feet tooth:teeth goose:geese mouse:mice louse:lice die:dice
    manservant:menservants womanservant:womenservants
    penny:pennies halfpenny:halfpennies
    passerby:passersby standby:standbys layby:laybys flyby:flybys
    hanger-on:hangers-on higher-up:higher-ups
    why:whys zloty:zlotys
    this:these that:those

    quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes biz:bizzes coz:cozzes
    showbiz:showbizzes squiz:squizzes

    corpus:corpora genus:genera subgenus:subgenera viscus:viscera crus:crura
    foramen:foramina numen:numina nomen:nomina cognomen:cognomens
    praenomen:praenomina mens:menses cyclops:cyclopes
    iris:irises ephemeris:ephemerides epididymis:epididymides
    aphis:aphides apsis:apsides cantharis:cantharides ascaris:ascarides
    pyxis:pyxides sis:sises pubis:pubes naris:nares testis:testes
    larynx:larynges pharynx:pharynges phalanx:phalanges meninx:meninges
    coccyx:coccyges calyx:calyces

    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    bijou:bijoux bureau:bureaus plateau:plateaus beau:beaus
    portmanteau:portmanteaus
    kibbutz:kibbutzim moshav:moshavim goy:goyim seraph:seraphim
    midrash:midrashim mitzvah:mitzvot hasid:hasidim chasid:chasidim
    lied:lieder inuk:inuit talib:taliban mujahid:mujahideen
    fedayee:fedayeen fellah:fellahin jinni:jinn djinni:djinn
    krone:kroner krona:kronor lev:leva loti:maloti penni:pennia
    markka:markkaa schilling:schillings

    paparazzo:paparazzi graffito:graffiti sgraffito:sgraffiti
    castrato:castrati mafioso:mafiosi literato:literati
    illuminato:illuminati cognoscente:cognoscenti condottiere:condottieri
    carabiniere:carabinieri putto:putti panino:panini biscotto:biscotti
    cannolo:cannoli raviolo:ravioli timpano:timpani scudo:scudi soldo:soldi
    centesimo:centesimi

    stoma:stomata stigma:stigmata

    cul-de-sac:cul-de-sacs fleur-de-lis:fleurs-de-lis
    hors-d'oeuvre:hors-d'oeuvres jack-in-the-box:jack-in-the-boxes
    jack-in-the-pulpit:jack-in-the-pulpits
    jack-o'-lantern:jack-o'-lanterns will-o'-the-wisp:will-o'-the-wisps
    will-o-the-wisp:will-o-the-wisps
    table-d'hote:tables-d'hote pied-a-terre:pieds-a-terre
    agent-provocateur:agents-provocateurs
    enfant-terrible:enfants-terribles
    bete-noire:betes-noires cause-celebre:causes-celebres
    nouveau-riche:nouveaux-riches femme-fatale:femmes-fatales
    faux-pas:faux-pas film-noir:films-noirs
    stick-in-the-mud:sticks-in-the-mud
    tam-o'-shanter:tam-o'-shanters
    son-of-a-bitch:sons-of-bitches out-of-towner:out-of-towners man-about-town:men-about-town
    up-and-comer:up-and-comers cat-o'-nine-tails:cat-o'-nine-tails
    still-life:still-lifes also-ran:also-rans
    lowlife:lowlifes low-life:low-lifes
""")

# Latin and Greek nouns that keep their original plural in ordinary use.
_CLASSICAL = {
    **_swap("us", "i", """
        alumnus cactus fungus nucleus stimulus radius locus focus syllabus
        bacillus terminus thesaurus uterus humerus esophagus oesophagus
        sarcophagus coccus tumulus cumulus stratus calculus modulus torus
        gladiolus narcissus papyrus colossus incubus succubus magus villus
        thrombus embolus bronchus meniscus thalamus hypothalamus stylus
        annulus tarsus metatarsus carpus metacarpus obelus nevus naevus sulcus
        gyrus hilus ramus malleus acinus alveolus
        canaliculus fasciculus homunculus nucleolus tophus umbilicus sorus
        thallus strobilus limbus fundus discobolus denarius
        aureus tribulus sestertius solidus cirrus nimbus emeritus
        literatus lituus
    """),
    **_swap("um", "a", """
        addendum bacterium datum erratum medium memorandum ovum stratum
        symposium curriculum millennium desideratum corrigendum agendum
        candelabrum spectrum maximum minimum optimum extremum quantum momentum
        consortium honorarium crematorium atrium compendium equilibrium
        septum phylum labium sputum residuum flagellum cilium effluvium
        epithelium endothelium mesothelium mycelium pericardium endocardium
        simulacrum speculum velum paramecium operculum reticulum sporangium
        gametangium antheridium archegonium basidium conidium prothallium
        pudendum dictum sacrum ischium ilium ovulum frustum
        infundibulum acetabulum diverticulum tuberculum capitulum hilum
        scutum labrum cerebrum definiendum explanandum
        quinquennium triennium biennium decennium
        puparium pygidium scholium principium collegium imperium
    """),
    **_swap("on", "a", """
        criterion phenomenon automaton ganglion mitochondrion taxon noumenon
        prolegomenon spermatozoon protozoon entozoon metazoon hyperbaton
        asyndeton polysyndeton organon parhelion perihelion aphelion
        ephemeron encephalon anacoluthon
    """),
    **_swap("a", "ae", """
        alga alumna larva vertebra antenna nebula lacuna pupa papilla nova
        supernova minutia ulna tibia fibula scapula patella maxilla axilla
        areola bursa macula seta stria fovea fossa ruga concha lamina lamella
        pinna plica tessera exuvia chela trachea ala alula cypsela
        hypha nympha squama vibrissa ampulla bulla cochlea
        trochlea fascia blastula gastrula morula planula radula
        zoea exedra
    """),
    **_swap("ex", "ices", """
        index vertex vortex codex cortex simplex caudex pontifex murex apex
        neocortex
    """),
    **_swap("ix", "ices", """
        appendix matrix helix radix cicatrix directrix dominatrix executrix
        fornix varix calix cervix
    """),
}

_LISTED = {**_CLASSICAL, **_IRREGULAR}


# --- Heads that keep their irregular plural inside closed compounds --------
# (ending, plural ending, whole words that only look like such compounds)

_HEADS = [
    ("woman", "women", ()),
    ("man", "men", """
        human german roman norman ottoman shaman talisman caiman cayman
        brahman mussulman musselman turcoman turkoman desman dolman ataman
        hetman toman firman pullman leman daman hanuman walkman dragoman
        superhuman subhuman nonhuman prehuman posthuman protohuman
        saman soman
        """.split()),
    ("child", "children", ()),
    ("person", "people", ()),
    ("foot", "feet", ("bigfoot", "crowfoot", "hotfoot")),
    ("tooth", "teeth", ("bluetooth",)),
    ("goose", "geese", ("mongoose",)),
    ("mouse", "mice", ()),
    ("louse", "lice", ("blouse", "overblouse")),
    ("wife", "wives", ()),
    ("life", "lives", ()),
    ("knife", "knives", ()),
    ("shelf", "shelves", ()),
    ("self", "selves", ()),
    ("wolf", "wolves", ()),
    ("calf", "calves", ()),
    ("half", "halves", ()),
    ("leaf", "leaves", ()),
    ("sheaf", "sheaves", ()),
    ("loaf", "loaves", ()),
    ("thief", "thieves", ()),
    ("hoof", "hooves", ("behoof",)),
    ("scarf", "scarves", ()),
    ("wharf", "wharves", ()),
    ("dwarf", "dwarves", ()),
    ("hedron", "hedra", ()),
    ("zoon", "zoa", ()),
    ("coccus", "cocci", ()),
]

# Classical words long enough to be recognised after a prefix: substratum ...
_CLASSICAL_TAILS = sorted((w for w in _CLASSICAL if len(w) >= 6),
                          key=len, reverse=True)


# --- Word lists used by the spelling rules ---------------------------------

_OES = frozenset("""
    potato tomato hero superhero antihero echo veto torpedo embargo mosquito
    volcano supervolcano tornado domino mango buffalo cargo negro jingo lingo
    dingo go no mulatto motto grotto innuendo desperado portico fresco calico
    peccadillo farrago virago bastinado jo forego undergo
    outgo
""".split())

# "ch" pronounced /k/ takes a plain "s".
_HARD_CH = re.compile(
    r"(?:stomach|epoch|eunuch|loch|broch|[a-z]*tech|czech|mach|bach|cromlech|"
    r"pibroch|moloch|almanach|sassenach|pentateuch|[a-z]+stich|[a-z]+tych|"
    r"(?:mon|patri|matri|olig|tetr|hier|ex|an|squire|hept|ethn|top|"
    r"hipp|nav|phyl|tri|poly|end|mes)arch)$")

# "-xis" that is Greek, as in axis; "-sis" is handled generally.
_XIS = re.compile(r"[a-z]*xis$")


# --- Multi-part nouns ------------------------------------------------------

# A linking word after the first noun: that noun is the head.
_LINKS = frozenset("of in at de du des la to for with from about".split())
_AGENT_PARTICLES = frozenset("by on up in out off".split())

# Adjectives that follow their noun.
_POSTPOSED = {
    "general": "attorney solicitor secretary governor postmaster surgeon "
               "auditor inspector adjutant paymaster comptroller consul "
               "director quartermaster procurator vicar receiver advocate",
    "martial": "court", "public": "notary", "laureate": "poet",
    "apparent": "heir", "presumptive": "heir", "politic": "body",
    "royal": "battle", "errant": "knight", "regent": "queen prince",
    "total": "sum", "major": "sergeant drum", "simple": "fee",
    "emeritus": "professor", "incarnate": "devil",
}
_POSTPOSED = {k: frozenset(v.split()) for k, v in _POSTPOSED.items()}
_ANY_HEAD = frozenset(("elect", "designate", "manque"))


def _pluralize_parts(word):
    """Handle nouns written with hyphens or spaces."""
    canonical = word.replace(" ", "-")
    if canonical in _IRREGULAR:
        plural = _IRREGULAR[canonical]
        return plural.replace("-", " ") if " " in word else plural

    pieces = re.split(r"([- ]+)", word)
    first, rest, last = pieces[0], "".join(pieces[1:]), pieces[-1]
    words = pieces[::2]

    if first and last:
        head_first = (
            (len(words) > 2 and (words[1] in _LINKS or words[1][:2] == "d'")
             and _is_probable_head(first))
            or (len(words) == 2 and (
                last in _ANY_HEAD
                or last[:2] == "d'"
                or first in _POSTPOSED.get(last, ())
                or (last in _AGENT_PARTICLES and first.endswith("er"))))
        )
        if head_first:
            return pluralize(first) + rest
        if len(words) == 2 and first in ("man", "woman") and last in (
                "servant", "doctor", "driver", "friend", "priest", "writer"):
            if first == "woman" or last == "servant":
                return pluralize(first) + pieces[1] + pluralize(last)
        # A particle at the end is not a noun: lay-bys.
        if last == "by":
            return word + "s"
    if not last:
        return word
    return "".join(pieces[:-1]) + pluralize(last)


def _is_probable_head(first):
    """False for verbs and adjectives that open phrases like good-for-nothing."""
    return first not in {
        "good", "ready", "stay", "up", "down", "out", "back", "free",
        "forget", "merry", "pick", "face", "head", "one", "two", "do",
        "drive", "sit", "all", "jack", "cul", "well", "over", "know", "run",
    }


# --- Closed single words ---------------------------------------------------

def _pluralize_compound(word):
    """Return the plural of a closed compound with a known head, or None."""
    for tail, plural, lookalikes in _HEADS:
        if word.endswith(tail) and word not in lookalikes:
            return word[: -len(tail)] + plural
    for tail in _CLASSICAL_TAILS:
        if word.endswith(tail):
            return word[: -len(tail)] + _CLASSICAL[tail]
    return None


def _pluralize_by_spelling(word):
    if len(word) == 1:
        return word + "'s"
    if word.endswith("y"):
        if word[-2] not in "aeiou" or word.endswith("quy"):
            return word[:-1] + "ies"
        return word + "s"
    if word == "elf":
        return "elves"
    if word.endswith("eau"):
        return word + "x"
    if word.endswith("trix"):
        return word[:-1] + "ces"
    if word.endswith("itis") and len(word) > 6:
        return word[:-1] + "des"
    if word.endswith("sis") or _XIS.match(word):
        return word[:-2] + "es"
    if word.endswith("ch"):
        return word + ("s" if _HARD_CH.match(word) else "es")
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"
    if word in _OES:
        return word + "es"
    return word + "s"


def pluralize(word):
    """Return the plural of a singular, lower-case English noun."""
    if not word or word in _UNCHANGED:
        return word
    if word in _LISTED:
        return _LISTED[word]
    if "-" in word or " " in word:
        return _pluralize_parts(word)
    if word.endswith(_UNCHANGED_TAILS) or _ICS.match(word):
        return word
    return _pluralize_compound(word) or _pluralize_by_spelling(word)
