"""English noun pluralisation.

pluralize(word) takes a lower-case singular noun and returns its plural.

The word goes through these stages, and the first one that applies wins:

1. phrases     - "mother-in-law", "attorney general", "coup d'etat"
2. exact words - words whose plural must be known by heart
3. families    - endings shared by compounds: "-man", "-child", "-fish"
4. loanwords   - listed Latin, Greek, French and Italian words
5. spelling    - the regular rules for -s, -es and -ies

Where dictionaries accept two plurals, the more usual one is returned.
"""

import re


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# --- 1. Phrases -----------------------------------------------------------

_FIXED_PHRASES = {
    "agent provocateur": "agents provocateurs",
    "body politic": "bodies politic",
    "bon mot": "bons mots",
    "bon vivant": "bons vivants",
    "cafe au lait": "cafes au lait",
    "chaise longue": "chaises longues",
    "chef d'oeuvre": "chefs d'oeuvre",
    "cause celebre": "causes celebres",
    "coup d'etat": "coups d'etat",
    "coup d'état": "coups d'état",
    "cul de sac": "cul de sacs",
    "curriculum vitae": "curricula vitae",
    "enfant terrible": "enfants terribles",
    "fait accompli": "faits accomplis",
    "faux pas": "faux pas",
    "femme fatale": "femmes fatales",
    "force majeure": "forces majeures",
    "grand prix": "grands prix",
    "idee fixe": "idees fixes",
    "jack in the box": "jack in the boxes",
    "stick in the mud": "stick in the muds",
    "johnny come lately": "johnny come latelies",
    "lily of the valley": "lilies of the valley",
    "modus operandi": "modi operandi",
    "modus vivendi": "modi vivendi",
    "nouveau riche": "nouveaux riches",
    "objet d'art": "objets d'art",
    "persona non grata": "personae non gratae",
    "petit four": "petits fours",
    "pied a terre": "pieds a terre",
    "pied à terre": "pieds à terre",
    "pince nez": "pince nez",
    "professor emeritus": "professors emeriti",
    "roman a clef": "romans a clef",
    "roman à clef": "romans à clef",
    "still life": "still lifes",
    "vis a vis": "vis a vis",
    "trompe l'oeil": "trompe l'oeils",
}

# "X of Y": the first noun takes the plural.
_LINKS = _words("in of at about de du des")
# These come first in phrases that have no head noun ("out-of-towner").
_NOT_HEADS = _words("out stay up down over back")
# "runner-up", "hanger-on": only after an agent noun ("close-ups" is regular).
_PARTICLES = _words("up on by in out off down")
_NOT_AGENTS = _words("cover power order over under")

# Adjectives placed after their noun, and the nouns they follow (None = any).
_POSTPOSITIVE = {
    "general": _words(
        "attorney solicitor postmaster secretary surgeon governor paymaster "
        "director auditor advocate adjutant inspector consul comptroller "
        "quartermaster receiver procurator"
    ),
    "martial": _words("court"),
    "public": _words("notary"),
    "royal": _words("battle princess prince"),
    "royale": _words("battle"),
    "errant": _words("knight"),
    "major": _words("sergeant"),
    "apparent": _words("heir"),
    "presumptive": _words("heir"),
    "laureate": None,
    "elect": None,
    "designate": None,
    "extraordinaire": None,
}


def _phrase(word):
    """Plural of a hyphenated or spaced phrase."""
    tokens = re.split(r"([ -])", word)
    parts, gaps = tokens[::2], tokens[1::2]

    fixed = _FIXED_PHRASES.get(" ".join(parts))
    if fixed:
        new_parts = fixed.split(" ")
        if len(new_parts) == len(parts):
            return _join(new_parts, gaps)

    if _head_comes_first(parts):
        target = 0
    elif parts[-1] in _POSTPOSITIVE and len(parts) > 1:
        nouns = _POSTPOSITIVE[parts[-1]]
        target = len(parts) - 1
        if nouns is None or parts[-2] in nouns:
            target -= 1
    else:
        target = len(parts) - 1

    if parts[target] == "by":                       # lay-by, fly-by
        parts[target] = "bys"
    elif parts[target]:
        parts[target] = _single(parts[target])
    return _join(parts, gaps)


def _head_comes_first(parts):
    if parts[0] in _NOT_HEADS or not parts[0]:
        return False
    if len(parts) > 2 and (parts[1] in _LINKS or parts[-2:] == ["to", "be"]):
        return True
    return (
        len(parts) == 2
        and parts[1] in _PARTICLES
        and parts[0].endswith(("er", "or"))
        and parts[0] not in _NOT_AGENTS
    )


def _join(parts, gaps):
    return "".join(p + g for p, g in zip(parts, gaps + [""]))


# --- 2. Exact words -------------------------------------------------------

_UNCHANGED = _words(
    """
    moose bison swine elk cod tuna mackerel halibut haddock pike carp bass
    perch plaice turbot trout salmon squid shrimp grouse caribou plankton
    offspring cattle police people vermin livestock poultry folk kin
    corps chassis rendezvous patois bourgeois precis précis debris chamois
    sassenach kudos pathos samurai haiku sushi yen yuan baht won rand renminbi
    ringgit lux siemens hertz swiss iroquois sioux
    means headquarters crossroads barracks gallows shambles doldrums alms
    amends innings sweepstakes news links whereabouts smithereens
    scissors shears trousers pants shorts jeans tights leggings pyjamas
    pajamas knickers overalls dungarees slacks briefs glasses spectacles
    goggles binoculars tweezers pliers tongs pincers clippers suspenders
    clothes thanks riches remains surroundings belongings proceeds goods
    earnings savings premises outskirts congratulations measles mumps rabies
    rickets billiards darts dominoes dice data graffiti
    biceps triceps quadriceps forceps herpes scabies caries kinfolk
    """
)

_IRREGULAR = _pairs(
    """
    ox:oxen muskox:muskoxen die:dice goose:geese louse:lice mouse:mice
    quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes biz:bizzes
    no:noes go:goes yes:yeses passerby:passersby manservant:menservants
    genus:genera subgenus:subgenera corpus:corpora opus:opuses
    viscus:viscera ephemeris:ephemerides testis:testes incus:incudes
    glans:glandes mons:montes pons:pontes cyclops:cyclopes
    iris:irises sis:sises
    stigma:stigmata stoma:stomata
    larynx:larynges pharynx:pharynges phalanx:phalanxes meninx:meninges
    coccyx:coccyges calyx:calyces calix:calices
    mythos:mythoi topos:topoi kouros:kouroi logos:logoi
    seraph:seraphim cherub:cherubim kibbutz:kibbutzim goy:goyim
    mitzvah:mitzvot fellah:fellahin mujahid:mujahideen
    jinni:jinn djinni:djinn genie:genies
    lied:lieder krone:kroner krona:kronor lira:lire lev:leva
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    insigne:insignia cognoscente:cognoscenti carabiniere:carabinieri
    condottiere:condottieri bijou:bijoux
    zloty:zlotys poly:polys standby:standbys flyby:flybys layby:laybys
    lowlife:lowlifes sabretooth:sabretooths sabertooth:sabertooths
    bluetooth:bluetooths
    """
)

# --- 3. Families of compounds --------------------------------------------

# (ending, plural ending, words that only look like members)
_FAMILIES = [
    ("man", "men", _words(
        """human superhuman subhuman nonhuman prehuman inhuman german roman
        norman shaman talisman ottoman caiman cayman brahman mussulman
        hetman ataman dolman desman toman leman turcoman turkoman pullman
        ramen daman saman zaman oman yataghan""")),
    ("child", "children", ()),
    ("person", "people", ()),
    ("tooth", "teeth", ()),
    ("foot", "feet", _words("bigfoot tenderfoot hotfoot pussyfoot crowfoot")),
    ("goose", "geese", _words("mongoose")),
    ("mouse", "mice", ()),
    ("louse", "lice", _words("blouse overblouse")),
    ("knife", "knives", ()),
    ("wife", "wives", ()),
    ("life", "lives", ()),
    ("leaf", "leaves", ()),
    ("sheaf", "sheaves", ()),
    ("loaf", "loaves", ()),
    ("thief", "thieves", ()),
    ("wolf", "wolves", ()),
    ("calf", "calves", ()),
    ("half", "halves", ()),
    ("shelf", "shelves", ()),
    ("self", "selves", ()),
    ("scarf", "scarves", ()),
    ("wharf", "wharves", ()),
    ("dwarf", "dwarves", ()),
    ("hoof", "hooves", _words("behoof")),
    ("fish", "fish", ()),
    ("sheep", "sheep", ()),
    ("deer", "deer", ()),
    ("series", "series", ()),
    ("species", "species", ()),
    ("hertz", "hertz", ()),
    ("works", "works", ()),
    ("ics", "ics", ()),
    ("craft", "craft", _words(
        "craft handicraft witchcraft woodcraft stagecraft needlecraft "
        "statecraft priestcraft")),
    ("zoon", "zoa", ()),
    ("hedron", "hedra", ()),
    ("coccus", "cocci", ()),
]


def _family(word):
    if word == "elf":
        return "elves"
    for ending, plural, exceptions in _FAMILIES:
        if word.endswith(ending) and word not in exceptions:
            return word[: -len(ending)] + plural
    return None


# --- 4. Loanwords ---------------------------------------------------------

# (singular ending, plural ending, words). Listed words of six letters or
# more also cover their prefixed forms: "nucleus" covers "micronucleus".
_LOANWORDS = [
    ("us", "i", _words(
        """alumnus cactus fungus nucleus stimulus radius focus locus syllabus
        terminus bacillus incubus succubus magus papyrus colossus modulus
        calculus tumulus cumulus stratus cirrus gladiolus narcissus
        hippocampus esophagus oesophagus sarcophagus homunculus nimbus torus
        villus humerus alveolus bronchus meniscus thrombus embolus annulus
        tarsus carpus talus malleus thalamus canthus fundus ramus sulcus
        gyrus nevus naevus tophus acinus glomerulus canaliculus cumulonimbus
        emeritus thesaurus uterus hypothalamus umbilicus rhonchus obolus
        denarius sestertius aureus solidus tragus limbus
        nidus polypus lapillus denticulus cuniculus strobilus""")),
    ("um", "a", _words(
        """bacterium datum metadatum medium addendum erratum ovum stratum
        curriculum memorandum symposium millennium spectrum maximum minimum
        optimum extremum quantum momentum compendium consortium honorarium
        desideratum corrigendum cilium flagellum atrium candelabrum phylum
        septum paramecium labium labrum cerebellum ileum ilium ischium
        endometrium myocardium pericardium epithelium endothelium sporangium
        infusorium scholium principium novum sacrum capitulum operculum
        reticulum speculum vexillum tympanum mycelium ostium hilum
        infundibulum residuum continuum bronchium gonidium antheridium
        archegonium basidium conidium prothallium agendum definiendum
        explanandum trivium quadrivium rostrum effluvium simulacrum""")),
    ("on", "a", _words(
        """criterion phenomenon automaton ganglion mitochondrion taxon
        noumenon prolegomenon legomenon organon etymon anacoluthon
        perihelion aphelion""")),
    ("a", "ae", _words(
        """alga larva vertebra alumna antenna nebula nova supernova hypernova
        minutia pupa papilla lamina fibula tibia scapula hypha lacuna ulna
        patella maxilla areola axilla trachea bursa cochlea fovea medulla
        amygdala lamella macula nympha fimbria exuvia seta chaeta trabecula
        tunica venula bulla scala ala uvula mandibula costa concha
        faecula cloaca fossa gemma radula rugula ruga
        spica stria striga vena vesica zoea zona theca spicula lingula
        lunula cupula""")),
    ("ex", "ices", _words(
        "vertex vortex index codex cortex apex murex caudex pontifex "
        "pollex culex subindex vibex cimex")),
    ("ix", "ices", _words(
        "matrix appendix helix radix cicatrix dominatrix directrix "
        "executrix testatrix aviatrix administratrix varix mediatrix "
        "generatrix bisectrix separatrix")),
    ("o", "i", _words(
        "graffito paparazzo mafioso biscotto panino raviolo timpano castrato "
        "literato palazzo illuminato pentito cicisbeo putto "
        "cannolo sgraffito")),
    ("eau", "eaux", _words(
        "beau chateau château tableau gateau gâteau bateau trousseau chapeau "
        "rondeau bandeau morceau flambeau rouleau manteau fricandeau")),
    ("o", "oes", _words(
        """potato tomato hero superhero antihero echo veto torpedo embargo
        mosquito mango volcano tornado buffalo cargo domino negro mulatto
        desperado grotto peccadillo portico virago lingo bastinado jingo
        dingo fresco hobo farrago bravado motto supercargo stucco bilbo
        reecho manito dado innuendo""")),
]


def _loanword(word):
    for ending, plural, members in _LOANWORDS:
        if not word.endswith(ending):
            continue
        for start in range(len(word) - len(ending)):
            tail = word[start:]
            if tail in members and (start == 0 or len(tail) >= 6):
                return word[: -len(ending)] + plural
    return None


# --- 5. Spelling ----------------------------------------------------------

# "-ch" pronounced /k/ takes a plain -s.
_HARD_CH = re.compile(
    r"(stomach|epoch|eunuch|loch|tech|czech|mach|conch|ptych|teuch|pibroch|"
    r"broch|almanach|sumach|bach|"
    r"(mon|patri|matri|olig|hier|tetr|ex|heresi|ethn|squire|an|nom|ep)arch)$"
)
_NOT_ESE = re.compile(r"(eese|diocese|these)$")
_GREEK_IS = re.compile(r"([aeiouylprnkct]sis|xis)$")


def _regular(word):
    if _GREEK_IS.search(word):                      # analysis, axis
        return word[:-2] + "es"
    if word.endswith("ese") and len(word) > 5 and not _NOT_ESE.search(word):
        return word                                 # japanese
    if word.endswith("ch"):
        return word + ("s" if _HARD_CH.search(word) else "es")
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"
    if word.endswith("quy"):                        # soliloquy
        return word[:-1] + "ies"
    if word.endswith("y") and len(word) > 1 and word[-2] not in "aeiou":
        return word[:-1] + "ies"
    return word + "s"


def _single(word):
    if word in _UNCHANGED:
        return word
    return (
        _IRREGULAR.get(word)
        or _family(word)
        or _loanword(word)
        or _regular(word)
    )


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word:
        return word
    if " " in word or "-" in word:
        return _phrase(word)
    return _single(word)
