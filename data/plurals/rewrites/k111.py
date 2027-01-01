"""English noun pluralization.

pluralize(word) takes a singular, lower-case noun and returns its plural.

Lookup order: phrases and hyphenated compounds, whole-word tables, families of
compounds that share an irregular last part (firewoman, wisdom tooth), Latin
and Greek endings, then ordinary spelling rules. Where English allows two
plurals, the tables aim for the one more common in general use.
"""

import re


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# --- Nouns whose plural equals the singular --------------------------------

_UNCHANGED = _words("""
    sheep deer moose elk bison swine grouse salmon trout cod carp pike bass
    squid shrimp plaice halibut mackerel haddock hake turbot tuna krill
    offspring series species means news headquarters barracks gallows
    crossroads innings shambles kudos bellows rabies herpes diabetes measles
    mumps rickets shingles molasses billiards dominoes corps chassis
    rendezvous patois bourgeois chamois precis debris pince-nez sweepstakes
    vis-a-vis cat-o'-nine-tails biceps triceps quadriceps forceps undies
    scissors trousers pants jeans shorts glasses sunglasses eyeglasses
    pliers tweezers binoculars pajamas pyjamas tights goggles clothes thanks
    tongs shears leggings knickers overalls dungarees slacks briefs panties
    boxers spectacles remains riches surroundings outskirts premises
    proceeds belongings earnings savings congratulations alms amends annals
    dregs swiss sioux iroquois samurai bonsai sashimi sushi haiku kanji
    hertz hundredweight dice pence cattle people police poultry livestock
    vermin sperm plankton wildlife fish aircraft spacecraft hovercraft
    watercraft rotorcraft seacraft woodcraft information equipment furniture
    luggage baggage rice evidence software hardware firmware malware spyware
    freeware shareware homework housework advice knowledge machinery jewelry
    jewellery music traffic luck feedback electricity mud garbage gold
    silver butter bread happiness chaos research progress
""")

# Endings that make a noun invariant.
_UNCHANGED_ENDINGS = ("fish", "sheep", "deer", "works", "ics")

_DEMONYMS_ESE = _words("""
    chinese japanese portuguese vietnamese burmese siamese lebanese sudanese
    senegalese taiwanese maltese congolese nepalese cantonese javanese
    balinese sinhalese milanese viennese pekingese pekinese genoese timorese
    togolese gabonese guyanese beninese bhutanese rwandese surinamese
    faroese legalese journalese officialese
""")

# --- Whole words with a plural of their own --------------------------------

_IRREGULAR = _pairs("""
    die:dice ox:oxen penny:pennies person:people money:monies
    brother:brothers this:these that:those
    i:we he:they she:they it:they me:us him:them
    myself:ourselves yourself:yourselves himself:themselves
    herself:themselves itself:themselves oneself:oneselves
    is:are was:were has:have
    passerby:passersby hanger-on:hangers-on higher-up:higher-ups
    quiz:quizzes whiz:whizzes wiz:wizzes biz:bizzes fez:fezzes
    swiz:swizzes squiz:squizzes
    halfpenny:halfpennies sis:sises pyxis:pyxides cyclops:cyclopes vita:vitae
    manservant:menservants sergeant-major:sergeants-major
    sixpence:sixpences twopence:twopences
    corpus:corpora genus:genera viscus:viscera opus:opuses
    ephemeris:ephemerides testis:testes iris:irises
    arthritis:arthritides
    stigma:stigmata stoma:stomata schema:schemata
    dogma:dogmas lemma:lemmas trauma:traumas enema:enemas
    chateau:chateaux tableau:tableaux gateau:gateaux beau:beaux
    trousseau:trousseaux bandeau:bandeaux rondeau:rondeaux
    flambeau:flambeaux
    graffito:graffiti paparazzo:paparazzi castrato:castrati
    literato:literati mafioso:mafiosi panino:panini biscotto:biscotti
    cognoscente:cognoscenti illuminato:illuminati raviolo:ravioli
    kibbutz:kibbutzim goy:goyim lied:lieder seraph:seraphim
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    starets:startsy eisteddfod:eisteddfodau krona:kronor krone:kroner
    ovum:ova sou:sous zloty:zlotys penni:pennia lev:leva
    incubus:incubi succubus:succubi
    larynx:larynges pharynx:pharynges phalanx:phalanges
    meninx:meninges coccyx:coccyges
    lowlife:lowlifes still-life:still-lifes
    drachma:drachmas do:dos dry:drys poly:polys
    layby:laybys standby:standbys flyby:flybys
    talus:tali os:ossa
    gumma:gummas octopus:octopuses platypus:platypuses
    fleur-de-lis:fleurs-de-lis cul-de-sac:cul-de-sacs
    aide-de-camp:aides-de-camp court-martial:courts-martial
    bon-vivant:bons-vivants
    bete-noire:betes-noires agent-provocateur:agents-provocateurs
    femme-fatale:femmes-fatales nouveau-riche:nouveaux-riches
    cause-celebre:causes-celebres enfant-terrible:enfants-terribles
    objet-d'art:objets-d'art coup-d'etat:coups-d'etat
    coup-d'état:coups-d'état coup-de-grace:coups-de-grace
    faux-pas:faux-pas hors-d'oeuvre:hors-d'oeuvres
    curriculum-vitae:curricula-vitae magnum-opus:magnum-opuses
    prima-donna:prima-donnas
    modus-operandi:modi-operandi
    alter-ego:alter-egos lapsus:lapsus
    château:châteaux gâteau:gâteaux
""")

# --- Compounds built on an irregular last part -----------------------------

# last part -> (its plural, words that end the same way but are regular)
_FAMILIES = {
    "man": ("men", _words("""
    human nonhuman superhuman subhuman german roman shaman talisman ottoman
    caiman cayman norman brahman brahmin mussulman ataman hetman dragoman
    toman turcoman turkoman desman daman saman ceriman firman hanuman oman
    walkman
""")),
    "child": ("children", _words("fairchild rothschild")),
    "foot": ("feet", _words("bigfoot tenderfoot hotfoot crowfoot")),
    "tooth": ("teeth", _words("bluetooth")),
    "goose": ("geese", _words("mongoose wayzgoose")),
    "mouse": ("mice", frozenset()),
    "leaf": ("leaves", frozenset()),
    "loaf": ("loaves", frozenset()),
    "knife": ("knives", frozenset()),
    "wife": ("wives", frozenset()),
    "life": ("lives", frozenset()),
    "wolf": ("wolves", frozenset()),
    "calf": ("calves", frozenset()),
    "half": ("halves", frozenset()),
    "shelf": ("shelves", frozenset()),
    "self": ("selves", frozenset()),
    "thief": ("thieves", frozenset()),
    "sheaf": ("sheaves", frozenset()),
    "hoof": ("hooves", frozenset()),
    "scarf": ("scarves", frozenset()),
    "wharf": ("wharves", frozenset()),
    "dwarf": ("dwarves", frozenset()),
    "salesperson": ("salespeople", frozenset()),
    "tradesperson": ("tradespeople", frozenset()),
    "businessperson": ("businesspeople", frozenset()),
    "sportsperson": ("sportspeople", frozenset()),
    "townsperson": ("townspeople", frozenset()),
    "layperson": ("laypeople", frozenset()),
    "craftsperson": ("craftspeople", frozenset()),
}

# These endings are too short or too common to match inside any word.
_IRREGULAR.update(_pairs("""
    elf:elves louse:lice woodlouse:woodlice booklouse:booklice
    muskox:muskoxen
"""))

# --- Latin and Greek nouns that keep a classical plural --------------------

_US_TO_I = _words("""
    alumnus cactus fungus nucleus radius stimulus syllabus bacillus locus
    terminus streptococcus staphylococcus pneumococcus papyrus narcissus
    gonococcus meningococcus enterococcus coccus diplococcus tumulus cumulus
    stratus cirrus emeritus colossus homunculus sarcophagus esophagus
    oesophagus magus modulus torus annulus gladiolus hippocampus thallus
    villus humerus uterus bronchus embolus thrombus calculus denarius
    sestertius umbilicus acinus sulcus gyrus nidus fundus hilus ramus rectus
    strobilus lactobacillus obolus aureus solidus canaliculus nucleolus
    astragalus malleolus alveolus tophus trochilus polypus tarsus metatarsus
    carpus metacarpus nevus naevus meniscus hypothalamus thalamus famulus
    tribulus
""")

_UM_TO_A = _words("""
    bacterium datum medium erratum addendum corrigendum agendum stratum
    substratum ovum curriculum memorandum symposium millennium consortium
    equilibrium disequilibrium atrium cranium crematorium honorarium
    spectrum quantum desideratum phylum subphylum labium trivium quadrivium
    effluvium epithelium endothelium mesothelium endometrium myocardium
    pericardium epicardium endocardium perineum ischium ilium bacteridium
    sporangium gametangium antheridium archegonium basidium conidium
    mycelium hymenium flagellum cilium ostium operculum capitulum reticulum
    diverticulum septum scutum sputum speculum vexillum labrum pilum ovulum
    frenulum acetabulum coagulum infundibulum tuberculum sacrum momentum
    candelabrum simulacrum maximum minimum extremum infimum supremum
    colloquium cinerarium columbarium sudatorium scriptorium scholium
    triclinium impluvium compluvium paramecium plasmodium puparium herbarium
    residuum continuum triduum mediastinum manubrium principium spatium
    aecium pycnidium perithecium ascogonium oogonium synangium brachium
    hypochondrium xiphisternum epigastrium haustellum oppidum castrum
    denticulum vasculum vinculum pudendum interstitium neuroepithelium
""")

_ON_TO_A = _words("""
    criterion phenomenon epiphenomenon automaton ganglion mitochondrion
    taxon noumenon prolegomenon organon spermatozoon protozoon metazoon
    entozoon epizoon hyperbaton asyndeton polysyndeton anacoluthon
    perihelion aphelion parhelion hapteron etymon ephemeron sporozoon
    bryozoon anthozoon hydrozoon acroterion
""")

_A_TO_AE = _words("""
    alga larva alumna vertebra nebula antenna pupa lacuna nova supernova
    hypernova hypha papilla lamina bursa minutia medusa chela trachea
    scapula patella ulna axilla maxilla areola amphora fovea macula exedra
    fossa tessera exuvia zoea planula gastrula blastula pinna ala bulla
    petechia striola stria faecula cloaca lorica nympha radula trabecula
    theca spatha ruga lunula palea cypsela microalga macroalga
""")

_X_TO_ICES = _pairs("""
    index:indices appendix:appendices matrix:matrices vertex:vertices
    vortex:vortices codex:codices cortex:cortices helix:helices
    apex:apices cervix:cervices radix:radices calyx:calyces
    cicatrix:cicatrices dominatrix:dominatrices directrix:directrices
    varix:varices calix:calices caudex:caudices pontifex:pontifices
    simplex:simplices subindex:subindices neocortex:neocortices
    submatrix:submatrices executrix:executrices testatrix:testatrices
    bisectrix:bisectrices generatrix:generatrices murex:murices
    pollex:pollices hallux:halluces
    aviatrix:aviatrices silex:silices fornix:fornices
""")

_CLASSICAL = dict(_X_TO_ICES)
_CLASSICAL.update((w, w[:-2] + "i") for w in _US_TO_I)
_CLASSICAL.update((w, w[:-2] + "a") for w in _UM_TO_A | _ON_TO_A)
_CLASSICAL.update((w, w + "e") for w in _A_TO_AE)

# Prefixes that may precede a tabled classical noun: subphylum, multi-index.
_PREFIX = re.compile(
    r"^(?:sub|super|supra|infra|inter|intra|extra|micro|macro|mega|mini|multi|"
    r"meta|anti|proto|pseudo|semi|hemi|bi|tri|poly|mono|non|pre|post|para|"
    r"peri|endo|exo|neo|ultra|hyper|hypo|archaeo|nano|bio|eu|co|counter)-?")

# --- Ordinary spelling rules: words that go against the grain --------------

_O_TAKES_ES = _words("""
    potato tomato hero superhero antihero echo veto torpedo embargo mosquito
    buffalo domino volcano tornado mango cargo motto mulatto innuendo
    desperado go no undergo forego dado lingo dingo jingo bastinado farrago
    grotto fresco peccadillo portico calico vertigo bravado stucco negro
    virago supercargo outgo reecho supervolcano
""")

# "ch" pronounced /k/ takes a bare -s.
_HARD_CH = _words("""
    stomach eunuch epoch loch mach czech tech biotech fintech edtech
    nanotech pibroch sumach conch triptych diptych polyptych cromlech
    pentateuch bach moloch coronach pentastich hemistich distich tristich
    clarsach sassenach broch och
""")
_SOFT_ARCH = ("search", "march", "starch", "larch")

# --- Phrases ---------------------------------------------------------------

_LINKS = _words("""
    of in at de du des to on for with from by under over without about
    against d' à al
""")
# Compounds with a link word that still take the plural at the very end.
_END_PLURAL = re.compile(
    r"^(?:.*-in-the-box|stick-in-the-mud|.*-in-a-mist|out-of-.*|"
    r"up-to-.*|good-for-nothing|hand-to-.*|face-to-.*|one-on-one|"
    r"(?:head|back|end|start)-to-.*|"
    r"toe-to-.*|pick-me-up|"
    r"in-.*|by-.*|on-.*|over-.*|under-.*|de-.*|to-.*|at-.*|for-.*|du-.*)$")

_ADJECTIVES_AFTER = _words("""
    general martial apparent presumptive laureate public elect designate
    emeritus royal errant regnant militant politic extraordinary
    plenipotentiary immemorial
""")
_HEADS_BEFORE_ADJECTIVE = _words("""
    attorney solicitor secretary governor inspector surgeon postmaster
    adjutant auditor consul director comptroller procurator advocate court
    heir poet notary president mayor bishop chairman senator minister
    professor princess prince battle knight queen church body ambassador
    envoy time astronomer sum
""")


def _match_separators(plural, original):
    """Give the hyphen-joined plural the separators the caller used."""
    if " " not in original:
        return plural
    seps = iter(re.findall(r"[ -]", original))
    return re.sub(r"-", lambda _: next(seps, "-"), plural)


def _phrase(word):
    """Pluralize a noun written with spaces or hyphens."""
    key = word.replace(" ", "-")
    if key in _IRREGULAR:
        return _match_separators(_IRREGULAR[key], word)
    if key in _UNCHANGED:
        return word

    parts = re.split(r"([ -])", word)
    names = parts[::2]
    if "" in names:
        head, tail = parts[:-1], parts[-1]
        return "".join(head) + (pluralize(tail) if tail else "")

    position = len(names) - 1
    if names[-2:] == ["still", "life"]:
        return word + "s"
    if not _END_PLURAL.match(key):
        link = next((i for i, n in enumerate(names)
                     if i and i < len(names) - 1 and n in _LINKS), None)
        if key.endswith("-in-law") or link:
            position = len(names) - 3 if key.endswith("-in-law") else link - 1
        elif len(names) == 2 and names[1] in ("by", "on", "up", "in", "out"):
            # an agent noun: runner-up, looker-on; but close-up, sit-in
            if names[0].endswith("er") and names[0] not in ("over", "after"):
                position = 0
            else:
                return word + "s"
        elif names[-1] in _ADJECTIVES_AFTER and (
                names[-2] in _HEADS_BEFORE_ADJECTIVE):
            position = len(names) - 2
    if position and names[0] == "woman" and names[1] not in (
            "eater", "hater", "hour", "child"):
        names[0] = pluralize(names[0])        # women doctors
    names[position] = pluralize(names[position])
    parts[::2] = names
    return "".join(parts)


def _family(word):
    for ending, (plural, regular) in _FAMILIES.items():
        if word.endswith(ending) and word not in regular:
            return word[:-len(ending)] + plural
    return None


def _classical(word):
    if word in _CLASSICAL:
        return _CLASSICAL[word]
    prefix = _PREFIX.match(word)
    if prefix and word[prefix.end():] in _CLASSICAL:
        return word[:prefix.end()] + _CLASSICAL[word[prefix.end():]]
    if word.endswith("hedron"):
        return word[:-2] + "a"
    if word.endswith(("sis", "xis")):          # analysis, axis
        return word[:-2] + "es"
    return None


def _regular(word):
    if word.endswith("y"):
        if word.endswith("quy") or (len(word) > 1 and word[-2] not in "aeiou"):
            return word[:-1] + "ies"
        return word + "s"
    if word.endswith("ch"):
        hard = word in _HARD_CH or (
            word.endswith("arch") and word != "arch"
            and not word.endswith(_SOFT_ARCH))
        return word + ("s" if hard else "es")
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"
    if word in _O_TAKES_ES:
        return word + "es"
    return word + "s"


def pluralize(word):
    """Return the plural of a singular, lower-case English noun."""
    if not word:
        return word
    if len(word) == 1 and word != "i":
        return word + "'s"
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED or word in _DEMONYMS_ESE:
        return word
    if " " in word or "-" in word:
        return _phrase(word)
    if word.endswith(_UNCHANGED_ENDINGS):
        return word
    return _family(word) or _classical(word) or _regular(word)
