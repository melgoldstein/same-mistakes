"""Plurals of English nouns.

pluralize(word) takes a singular noun in lower case and returns its plural.
Where English allows two plurals, the one usual in general modern writing wins.

Lookup order: compound phrases, whole-word tables, compound endings,
spelling rules.
"""

__all__ = ["pluralize"]


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Words whose plural is the same as the singular.
_UNCHANGED = _words("""
    sheep deer fish moose bison elk swine cod trout salmon bass pike carp
    bream halibut mackerel haddock hake pollock tuna shrimp squid plankton
    krill grouse quail reindeer caribou wildebeest mullet turbot sturgeon
    species series means headquarters barracks crossroads gallows
    shambles kennels innings chassis corps debris rendezvous bourgeois
    faux-pas patois chamois precis apropos
    aircraft spacecraft hovercraft watercraft craftsmanship offspring
    scissors pliers tweezers trousers jeans pants shorts pajamas pyjamas
    glasses binoculars tongs shears clothes goods thanks
    news mathematics physics economics politics athletics gymnastics
    tennis measles mumps rabies herpes diabetes rickets shingles
    information equipment furniture luggage baggage advice knowledge rice
    money software hardware firmware homework housework evidence research
    machinery scenery jewelry jewellery sewage traffic music pollution
    feedback metadata police cattle poultry livestock vermin personnel
    sushi sake samurai ninja yen yuan won baht rand ringgit
    renminbi hertz siemens lux swiss
""")

# Words that no general rule gets right.
_IRREGULAR = _pairs("""
    man:men woman:women child:children person:people foot:feet tooth:teeth
    goose:geese mouse:mice louse:lice dormouse:dormice ox:oxen die:dice
    penny:pennies brother:brothers sow:sows cow:cows

    quiz:quizzes whiz:whizzes fez:fezzes gas:gases
    yes:yeses bus:buses plus:pluses minus:minuses pus:puses
    lens:lenses atlas:atlases canvas:canvases alias:aliases bias:biases
    iris:irises pelvis:pelvises metropolis:metropolises
    clitoris:clitorises glottis:glottises epiglottis:epiglottises
    ibis:ibises mantis:mantises trellis:trellises
    pancreas:pancreases christmas:christmases

    leaf:leaves loaf:loaves thief:thieves wolf:wolves calf:calves
    half:halves self:selves shelf:shelves elf:elves knife:knives
    life:lives wife:wives midwife:midwives scarf:scarves hoof:hooves
    sheaf:sheaves

    potato:potatoes tomato:tomatoes hero:heroes echo:echoes veto:vetoes
    torpedo:torpedoes embargo:embargoes buffalo:buffaloes
    mosquito:mosquitoes volcano:volcanoes tornado:tornadoes
    domino:dominoes mango:mangoes cargo:cargoes go:goes no:noes
    do:dos dingo:dingoes innuendo:innuendoes
    motto:mottoes desperado:desperadoes outgo:outgoes
    superhero:superheroes antihero:antiheroes

    analysis:analyses axis:axes basis:bases crisis:crises
    diagnosis:diagnoses thesis:theses hypothesis:hypotheses
    parenthesis:parentheses synthesis:syntheses synopsis:synopses
    prognosis:prognoses oasis:oases ellipsis:ellipses emphasis:emphases
    nemesis:nemeses neurosis:neuroses psychosis:psychoses
    antithesis:antitheses prosthesis:prostheses metamorphosis:metamorphoses
    testis:testes amanuensis:amanuenses catharsis:catharses
    paralysis:paralyses catalysis:catalyses dialysis:dialyses
    electrolysis:electrolyses cirrhosis:cirrhoses scoliosis:scolioses
    fibrosis:fibroses necrosis:necroses stenosis:stenoses
    thrombosis:thromboses symbiosis:symbioses osmosis:osmoses
    meiosis:meioses mitosis:mitoses genesis:geneses

    criterion:criteria phenomenon:phenomena automaton:automata
    polyhedron:polyhedra noumenon:noumena prolegomenon:prolegomena
    aphelion:aphelia perihelion:perihelia

    bacterium:bacteria datum:data erratum:errata addendum:addenda
    ovum:ova stratum:strata substratum:substrata curriculum:curricula
    memorandum:memoranda millennium:millennia spectrum:spectra
    symposium:symposia desideratum:desiderata corrigendum:corrigenda
    quantum:quanta candelabrum:candelabra ileum:ilea labium:labia
    septum:septa atrium:atria cilium:cilia flagellum:flagella
    diverticulum:diverticula acetabulum:acetabula sacrum:sacra

    alumnus:alumni stimulus:stimuli fungus:fungi nucleus:nuclei
    radius:radii syllabus:syllabi cactus:cacti bacillus:bacilli
    locus:loci focus:focuses terminus:termini bronchus:bronchi
    thesaurus:thesauri magus:magi tarsus:tarsi carpus:carpi
    meniscus:menisci calculus:calculi embolus:emboli thrombus:thrombi
    sarcophagus:sarcophagi oesophagus:oesophagi esophagus:esophagi
    coccus:cocci streptococcus:streptococci
    staphylococcus:staphylococci gladiolus:gladioli
    genus:genera corpus:corpora opus:opuses viscus:viscera

    larva:larvae alumna:alumnae alga:algae vertebra:vertebrae
    pupa:pupae nebula:nebulae supernova:supernovae antenna:antennae
    persona:personas formula:formulas

    index:indices appendix:appendices matrix:matrices vertex:vertices
    vortex:vortices apex:apices cortex:cortices codex:codices
    helix:helices cervix:cervices radix:radices
    executrix:executrices dominatrix:dominatrices

    stigma:stigmas stoma:stomata schema:schemas lemma:lemmas
    cherub:cherubim seraph:seraphim kibbutz:kibbutzim
    tableau:tableaux plateau:plateaus beau:beaux bureau:bureaus
    chateau:chateaux gateau:gateaux trousseau:trousseaux

    madame:mesdames monsieur:messieurs mademoiselle:mesdemoiselles
    mr:messrs mrs:mesdames

    manservant:menservants ganglion:ganglia mitochondrion:mitochondria
    uterus:uteri villus:villi alveolus:alveoli talus:tali
    graffito:graffiti paparazzo:paparazzi
    tenderfoot:tenderfoots lowlife:lowlifes sabertooth:sabertooths
    still-life:still-lifes

    this:these that:those
    i:we he:they she:they it:they

    human:humans german:germans roman:romans shaman:shamans
    talisman:talismans caiman:caimans ottoman:ottomans
    walkman:walkmans dragoman:dragomans ataman:atamans
    cayman:caymans hetman:hetmans leman:lemans
    mongoose:mongooses
    stomach:stomachs epoch:epochs monarch:monarchs patriarch:patriarchs
    matriarch:matriarchs oligarch:oligarchs anarch:anarchs
    loch:lochs eunuch:eunuchs conch:conchs tech:techs
""")

# Compounds ending in one of these inflect like the final element.
# The value is the shortest prefix that makes the ending safe to apply.
_COMPOUND_ENDINGS = (
    ("woman", "women"),
    ("man", "men"),
    ("grandchild", "grandchildren"),
    ("child", "children"),
    ("person", "people"),
    ("foot", "feet"),
    ("tooth", "teeth"),
    ("goose", "geese"),
    ("mouse", "mice"),
    ("louse", "lice"),
    ("knife", "knives"),
    ("wife", "wives"),
    ("life", "lives"),
    ("leaf", "leaves"),
    ("loaf", "loaves"),
    ("shelf", "shelves"),
    ("self", "selves"),
    ("half", "halves"),
    ("wolf", "wolves"),
    ("thief", "thieves"),
    ("fish", "fish"),
    ("sheep", "sheep"),
    ("deer", "deer"),
    ("craft", "craft"),
    ("hertz", "hertz"),
    ("works", "works"),
    ("ware", "ware"),
    ("pox", "pox"),
    ("itis", "itides"),
)

# Words that merely happen to end like a compound above, and their compounds.
_NOT_COMPOUND = _words("""
    human german roman shaman talisman caiman cayman ottoman dragoman
    ataman hetman leman walkman mongoose norman pullman brahman doberman
""")

# Prefixed forms of the irregular words that the ending table leaves out.
_PREFIXED = ("basis", "analysis", "thesis", "bacterium", "penny")

_JOINERS = ("-in-", "-of-", "-at-", "-on-", "-to-", "-by-", "-de-",
            "-en-")
_PARTICLES = _words("by on up in out off over down away back")
# Titles in which the first word carries the plural.
_HEAD_FIRST = _words("""
    attorney-general solicitor-general postmaster-general
    secretary-general surgeon-general court-martial notary-public
    poet-laureate heir-apparent heir-presumptive knight-errant
    governor-general consul-general
""")


def _phrase(word):
    """Pluralize a spaced or hyphenated compound."""
    hyphenated = word.replace(" ", "-")
    sep = " " if " " in word else "-"
    parts = word.split(sep)

    if hyphenated in _IRREGULAR:
        return _IRREGULAR[hyphenated].replace("-", sep)
    if hyphenated in _HEAD_FIRST:
        return sep.join([pluralize(parts[0])] + parts[1:])

    # mother-in-law, editor in chief, man-of-war
    for joiner in _JOINERS:
        at = hyphenated.find(joiner)
        if at > 0:
            return pluralize(word[:at]) + word[at:]

    # passer-by, hanger-on, runner-up
    if (len(parts) == 2 and parts[1] in _PARTICLES
            and parts[0].endswith(("er", "or"))):
        return pluralize(parts[0]) + sep + parts[1]

    return sep.join(parts[:-1] + [pluralize(parts[-1])])


def _by_rule(word):
    """Apply ordinary spelling rules."""
    # Nationalities: chinese, portuguese, burmese, congolese.
    if word.endswith(("nese", "uese", "mese", "lese", "maltese", "faroese")):
        return word

    # Latin and Greek endings that are regular enough to generalise.
    if word.endswith("sis") and len(word) > 4:
        return word[:-2] + "es"
    if word.endswith("xis"):
        return word[:-2] + "es"

    if word.endswith(("s", "x", "z", "ch", "sh")):
        return word + "es"

    if word.endswith("y"):
        consonant_before = len(word) > 1 and word[-2] not in "aeiou"
        if consonant_before or word.endswith("quy"):
            return word[:-1] + "ies"

    return word + "s"


def pluralize(word):
    """Return the plural of an English singular noun given in lower case."""
    if not word:
        return word

    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word

    if " " in word or "-" in word:
        return _phrase(word)

    # A single letter or a numeral takes an apostrophe: a's, 7's.
    if len(word) == 1:
        return word + "'s"

    # passerby, hangeron
    if word in ("passerby", "hangeron"):
        return word[:-2] + "s" + word[-2:]

    # spoonful, cupful
    if word.endswith("ful"):
        return word + "s"

    if not word.endswith(tuple(_NOT_COMPOUND)):
        for ending, plural in _COMPOUND_ENDINGS:
            if word.endswith(ending) and len(word) > len(ending):
                return word[:-len(ending)] + plural
        for ending in _PREFIXED:
            if word.endswith(ending):
                prefix = word[:-len(ending)]
                return prefix + _IRREGULAR[ending]

    return _by_rule(word)
