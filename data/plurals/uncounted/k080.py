"""English noun pluralisation: pluralize(word) -> plural of a lower-case singular."""

import re


def _pairs(text):
    items = text.split()
    return dict(zip(items[::2], items[1::2]))


# Whole-word irregulars. They also apply to the last part of a hyphenated or
# spaced compound.
_IRREGULAR = _pairs("""
    person people ox oxen die dice brother brothers penny pennies
    child children man men woman women foot feet tooth teeth goose geese
    mouse mice louse lice
    cow cows kine kine beef beefs money monies
    quiz quizzes whiz whizzes wiz wizzes fez fezzes biz bizzes
    swiz swizzes showbiz showbizzes squiz squizzes
    gas gases yes yeses bus buses plus pluses
    genus genera opus opuses magnum-opus magnum-opuses corpus corpora
    viscus viscera ulcus ulcera
    genie genies genius geniuses
    soliloquy soliloquies colloquy colloquies obloquy obloquies
    passerby passersby passer-by passers-by hanger-on hangers-on
    runner-up runners-up looker-on lookers-on listener-in listeners-in
    summing-up summings-up dressing-down dressings-down
    attorney-general attorneys-general court-martial courts-martial
    notary-public notaries-public sergeant-major sergeants-major
    poet-laureate poets-laureate heir-apparent heirs-apparent
    bride-to-be brides-to-be mother-to-be mothers-to-be
    governor-general governors-general secretary-general secretaries-general
    postmaster-general postmasters-general solicitor-general solicitors-general
    surgeon-general surgeons-general
    astronomer-royal astronomers-royal knight-errant knights-errant
    president-elect presidents-elect
    man-of-war men-of-war jack-in-the-box jack-in-the-boxes
    will-o'-the-wisp will-o'-the-wisps
    forget-me-not forget-me-nots good-for-nothing good-for-nothings
    merry-go-round merry-go-rounds ne'er-do-well ne'er-do-wells
    jack-o'-lantern jack-o'-lanterns stick-in-the-mud stick-in-the-muds
    johnny-come-lately johnny-come-latelies
    cul-de-sac culs-de-sac aide-de-camp aides-de-camp
    coup-d'etat coups-d'etat hors-d'oeuvre hors-d'oeuvres
    tete-a-tete tete-a-tetes vis-a-vis vis-a-vis
    nouveau-riche nouveaux-riches bon-mot bons-mots faux-pas faux-pas
    grand-prix grands-prix agent-provocateur agents-provocateurs
    femme-fatale femmes-fatales
    manservant menservants womanservant womenservants
    this these that those
    seraph seraphim cherub cherubim kibbutz kibbutzim moshav moshavim
    goy goyim matzo matzos mitzvah mitzvahs sabra sabras
    paparazzo paparazzi graffito graffiti libretto librettos
    virtuoso virtuosos concerto concertos tempo tempos maestro maestros
    mafioso mafiosi literato literati castrato castrati cognoscente cognoscenti
    dilettante dilettantes condottiere condottieri carabiniere carabinieri
    timpano timpani spaghetto spaghetti raviolo ravioli zucchino zucchini
    panino panini biscotto biscotti cannolo cannoli gnocco gnocchi
    confetto confetti salami salamis lazzarone lazzaroni signore signori
    signora signore ripieno ripienos intaglio intaglios
    scudo scudi putto putti palazzo palazzi bravo bravos
    bureau bureaus beau beaux plateau plateaus tableau tableaux
    chateau chateaux gateau gateaux trousseau trousseaux
    portmanteau portmanteaus rondeau rondeaux flambeau flambeaux
    bandeau bandeaux batteau batteaux bateau bateaux fricandeau fricandeaux
    rouleau rouleaux morceau morceaux manteau manteaus nouveau nouveaux
    adieu adieus milieu milieus lieu lieus purlieu purlieus
    jeu jeux bijou bijoux
    monsieur messieurs madame mesdames mademoiselle mesdemoiselles
    lied lieder gestalt gestalten kaffeeklatsch kaffeeklatsches
    blintz blintzes wunderkind wunderkinder
    krone kroner krona kronor eyrir aurar lev leva stotinka stotinki
    markka markkaa penni pennia zloty zlotys lat lats litas litai
    kopek kopeks loti maloti sente lisente
    pfennig pfennigs
    fellah fellahin mujahid mujahideen talib taliban bedouin bedouin
    inuk inuit
    insigne insignia rhinoceros rhinoceroses
    octopus octopuses platypus platypuses
    os ora vas vasa mos mores
    ovum ova iris irises clitoris clitorises
    ephemeris ephemerides epididymis epididymides
    cantharis cantharides
    glottis glottises epiglottis epiglottises
    chrysalis chrysalises pelvis pelvises penis penises trellis trellises
    metropolis metropolises necropolis necropolises
    acropolis acropolises megalopolis megalopolises
    cosmopolis cosmopolises propolis propolises polis poleis
    proboscis proboscises tennis tennises cannabis cannabises
    marquis marquises portcullis portcullises
    mantis mantises brewis brewises ibis ibises
    clematis clematises amaryllis amaryllises arbutus arbutuses
    syphilis syphilises hibiscus hibiscuses
    dais daises orchis orchises loris lorises
    cutis cutes haggis haggises bis bises
    kris krises oasis oases tigris tigrises
    coreopsis coreopses aegis aegises
    rachis rachises tapis tapises
    metis metis verdigris verdigrises ambergris ambergrises
    mandamus mandamuses ignoramus ignoramuses
    stoma stomata stigma stigmata schema schemas soma somas
    lemma lemmas dogma dogmas trauma traumas enigma enigmas
    axis axes testis testes
    vortex vortices vertex vertices apex apexes cortex cortices codex codices
    index indices matrix matrices appendix appendices helix helices
    vertex vertices radix radices calyx calyces calix calices
    simplex simplices cervix cervices directrix directrices
    cicatrix cicatrices administratrix administratrices
    executrix executrices dominatrix dominatrices
    testatrix testatrices prosecutrix prosecutrices aviatrix aviatrices
    generatrix generatrices bisectrix bisectrices separatrix separatrices
    varix varices fornix fornices silex silexes ilex ilexes
    vertex vertices caudex caudices pontifex pontifices
    spadix spadices cimex cimices pollex pollices hallux halluces
    murex murices haruspex haruspices auspex auspices
    larynx larynges pharynx pharynges syrinx syringes
    phalanx phalanges meninx meninges sphinx sphinxes lynx lynxes
    coccyx coccyges salpinx salpinges
    crux cruxes
    vertebra vertebrae alumna alumnae larva larvae alga algae
    antenna antennae nebula nebulae formula formulas
    supernova supernovae nova novae minutia minutiae
    persona personas lacuna lacunae amoeba amoebae
    pupa pupae papilla papillae maxilla maxillae
    fibula fibulae tibia tibiae scapula scapulae
    patella patellae ulna ulnae bursa bursae
    fistula fistulae hydra hydras aorta aortas
    areola areolae trachea tracheae cornea corneas retina retinas
    uvula uvulae axilla axillae lamina laminae
    lamella lamellae fossa fossae fovea foveae
    macula maculae medulla medullae ampulla ampullae
    vesicula vesiculae tessera tesserae scintilla scintillas
    nympha nymphae exuvia exuviae
    fauna faunas flora floras hypha hyphae costa costae
    glossa glossae faecula faeculae pinna pinnae
    placenta placentas aura auras cicada cicadas
    vagina vaginas hernia hernias hyperbola hyperbolas parabola parabolas
    spatula spatulas
    zooea zoeae chaeta chaetae seta setae
    gemma gemmae ala alae bulla bullae
    spica spicae stria striae trabecula trabeculae
    planula planulae blastula blastulae gastrula gastrulae morula morulae
    aurora auroras penumbra penumbras umbra umbras
    lingua linguae mamma mammae tunica tunicae
    vena venae cava cavae nova novae
    radula radulae zona zonae
    exedra exedrae palea paleae ligula ligulae
    squama squamae ruga rugae plica plicae
    fascia fascias differentia differentiae
    echidna echidnas
    cyclops cyclopes biceps biceps triceps triceps quadriceps quadriceps
    forceps forceps atlas atlases
    sans-culotte sans-culottes
    pancreas pancreases canvas canvases alias aliases
    lens lenses cosmos cosmoses
    caddis caddises
    talisman talismans
    canto cantos
    roof roofs
    dwarf dwarfs hoof hooves scarf scarves wharf wharves
    staff staffs flagstaff flagstaffs tipstaff tipstaffs
    turf turfs kerchief kerchiefs handkerchief handkerchiefs
    neckerchief neckerchiefs
    beef beefs oaf oafs
    embryo embryos
    phenomenon phenomena criterion criteria automaton automata
    polyhedron polyhedra
    ganglion ganglia mitochondrion mitochondria
    noumenon noumena prolegomenon prolegomena
    asyndeton asyndeta polysyndeton polysyndeta hyperbaton hyperbata
    organon organa taxon taxa oxymoron oxymorons etymon etyma
    chiton chitons entozoon entozoa epizoon epizoa
    parhelion parhelia perihelion perihelia aphelion aphelia
    hapax hapaxes sympodion sympodia
    stamen stamens foramen foramina lumen lumens numen numina
    nomen nomina cognomen cognomens praenomen praenomina rumen rumens
    dictamen dictamens abdomen abdomens specimen specimens
    acumen acumens examen examens
    cerumen cerumens albumen albumens
    caput capita sinciput sincipita occiput occiputs
    starets startsy
    chou choux
    ay ayes aye ayes
    iamb iambs
    mongoose mongooses bigfoot bigfoots
    pince-nez pince-nez
    rendezvous rendezvous
    topaz topazes
    talus tali tarsus tarsi
    eisteddfod eisteddfodau
    pasha pashas
    hoopoe hoopoes
    canoe canoes shoe shoes
    blouse blouses
    chairperson chairpersons
    anathema anathemas
    ninja ninjas samurai samurai
    maximum maximums minimum minimums
    stand-by stand-bys standby standbys layby laybys lay-by lay-bys
    flyby flybys
    has-been has-beens
    alkali alkalis
    myself ourselves yourself yourselves himself themselves herself themselves
    itself themselves oneself oneselves
    lowlife lowlifes still-life still-lifes tenderfoot tenderfoots
    hotfoot hotfoots casanova casanovas bossa-nova bossa-novas
    archaeon archaea auto-da-fe autos-da-fe roman-a-clef romans-a-clef
    fleur-de-lis fleurs-de-lis equilibrium equilibria honorarium honoraria
    terminus termini
    denarius denarii sestertius sestertii
    vis vires
    magus magi
    agenda agendas
    stimulus stimuli
""")

_UNCHANGED = set("""
    sheep deer reindeer moose elk swine bison offspring series species
    shrimp trout salmon cod squid grouse plaice halibut mackerel
    pike tuna bream carp turbot haddock hake herring
    aircraft spacecraft hovercraft watercraft rotorcraft
    antiaircraft seacraft waterfowl wildfowl
    headquarters crossroads barracks gallows means innings shambles works
    gasworks waterworks steelworks ironworks brickworks glassworks fireworks
    saltworks clockworks
    scissors pants trousers shorts jeans tights pyjamas pajamas glasses
    spectacles binoculars pliers tweezers tongs shears clippers goggles
    leggings knickers breeches overalls dungarees slacks briefs
    thanks clothes news mathematics physics economics politics ethics
    athletics gymnastics linguistics statistics acoustics aerobics
    electronics genetics mechanics optics
    diabetes rabies measles mumps rickets herpes scabies caries shingles
    billiards darts dominoes draughts
    chassis corps patois precis bourgeois chamois sassafras
    rendezvous debris
    hertz siemens
    police cattle vermin livestock people poultry
    yen yuan won baht renminbi rand sen satang
    kudos ides bellows congeries superficies facies
    sweepstakes doldrums whereabouts amends alms remains odds
    smithereens tidings undies
    dice data media sushi sashimi
    information equipment furniture luggage baggage homework housework
    rice advice knowledge software hardware jewelry
    jewellery machinery scenery traffic evidence
    counsel
    mews bass blues japanese chinese portuguese vietnamese lebanese maltese
    sudanese taiwanese burmese nepalese senegalese congolese siamese swiss
    cat-o'-nine-tails
    sioux iroquois
    pantihose pantyhose
    legerdemain
    insignia
    aurochs
""".split())
_UNCHANGED_SUFFIX = ("sheep", "deer", "fish", "aircraft", "spacecraft",
                     "offspring", "species", "series", "shellfish")

# Words ending in -man that are not compounds of "man".
_MAN_REGULAR = set("""
    human superhuman subhuman nonhuman prehuman german roman norman ottoman
    shaman talisman caiman cayman ataman hetman mussulman brahman
    turcoman turkoman toman desman dolman dragoman hegman
    saman soman zaman leman daman ramen oman walkman
""".split())

_VES = {
    "calf": "calves", "half": "halves", "elf": "elves", "shelf": "shelves",
    "self": "selves", "wolf": "wolves", "leaf": "leaves",
    "sheaf": "sheaves", "loaf": "loaves", "thief": "thieves",
    "knife": "knives", "wife": "wives", "life": "lives",
    "hoof": "hooves", "scarf": "scarves", "wharf": "wharves",
}

# Irregular last elements of closed compounds (grandchild, eyetooth ...).
_COMPOUND = {
    "child": "children", "foot": "feet", "tooth": "teeth",
    "woman": "women", "goose": "geese", "mouse": "mice",
    "penny": "pennies", "person": "people", "quiz": "quizzes",
    "vertebra": "vertebrae", "larva": "larvae", "alga": "algae",
    "formula": "formulas", "nucleus": "nuclei",
    "phenomenon": "phenomena", "matrix": "matrices", "vertex": "vertices",
    "index": "indices", "cortex": "cortices", "genus": "genera",
    "nova": "novae", "stratum": "strata", "datum": "data",
    "automaton": "automata",
}
_LOUSE = {"woodlouse", "booklouse", "delouse"}

_OES = set("""
    potato tomato hero echo veto torpedo embargo mosquito mango volcano
    tornado buffalo domino negro cargo go no lingo mulatto desperado
    innuendo jingo motto superhero antihero farrago virago
    undergo peccadillo dado calico
    bastinado bilbo stucco fresco
    grotto portico
    fiasco outgo forego dingo
    bravado buffalo
    supervolcano stratovolcano
""".split())

_US_I = set("""
    cactus fungus nucleus radius stimulus alumnus syllabus locus
    bacillus incubus succubus
    magus cumulus stratus cirrus tumulus
    thrombus embolus bronchus humerus esophagus oesophagus
    sarcophagus modulus gladiolus torus
    streptococcus staphylococcus coccus meniscus colossus
    villus annulus acinus nucleolus
    homunculus canaliculus calculus famulus
    ramus sulcus gyrus hilus
    papyrus narcissus
    emeritus tarsus metatarsus talus malleus
    carpus metacarpus fundus naevus nevus
    aspergillus lactobacillus
    altocumulus cirrocumulus stratocumulus cumulonimbus cirrostratus
    altostratus nimbostratus
    denarius
    solidus aureus obolus modius
    discobolus tympanus
    strobilus loculus
    hypothalamus thalamus
    pileus uterus tophus
    solidus eponymus
    digitus
    pilus fasciculus funiculus cuniculus
    scirrhus
    lapillus
    stapedius
    euripus
    tragus
    anulus
    locus
    focus
""".split())

_UM_A = set("""
    bacterium datum addendum erratum stratum substratum ovum
    memorandum corrigendum desideratum curriculum
    symposium spectrum quantum millennium
    consortium
    candelabrum labium labrum
    septum
    epithelium endothelium mesothelium endometrium myocardium
    pericardium perineum
    flagellum cilium sporangium mycelium
    scholium effluvium
    arboretum
    phylum subphylum
    atrium ilium ischium
    dictum
    optimum extremum
    quinquennium triennium biennium
    decennium ramentum
    plectrum
    momentum pudendum agendum
    mycobacterium cyanobacterium
    archaebacterium eubacterium
    sputum
    omentum mentum
    frenum frenulum operculum reticulum
    diverticulum vinculum
    cingulum capitulum
    antheridium archegonium basidium conidium
    ascidium gametangium
    perithecium hymenium
    hypochondrium
    tergum scutum
    vexillum velum cecum caecum
    acetabulum
    infundibulum
    integumentum
    prothallium nephridium
    puparium
    residuum
    duodenum
    sacrum hilum
    ostium haustrum
    ovarium
    mitochondrium
    simulacrum
    speculum
    medium
""".split())

_HARD_CH = re.compile(
    r"(?:stomach|epoch|eunuch|loch|tech|czech|mach|pibroch|triptych|diptych"
    r"|polyptych|bach|almanach|pentateuch|sumach|tribrach|cromlech|sassenach"
    r"|coronach|clarsach|broch|trimarch"
    r"|(?:mon|patri|matri|olig|hier|tetr|hept|ex|an|heresi|ethn|pent|squire"
    r"|gymnasi|polem|top|sub|men|x|di|chili|n|tri|aut|ps|phyl|triar)arch)$")


# Regular exceptions to the -is -> -es rule are in _IRREGULAR.
_ON_A = re.compile(r"(?:hedron|zoon|mitochondrion|helion|ganglion)$")

_PREPOSITIONS = {"in", "of", "at", "de", "du", "da"}
_PARTICLES = {"up", "down", "off", "out", "over", "away", "back", "through",
              "around", "round", "together", "between"}
_ACCENTS = {
    "château": "châteaux", "gâteau": "gâteaux", "fiancé": "fiancés",
    "tête-à-tête": "tête-à-têtes", "précis": "précis",
    "coup d'état": "coups d'état", "coup d'etat": "coups d'etat",
    "hors d'oeuvre": "hors d'oeuvres", "hors d'œuvre": "hors d'œuvres",
    "vis-à-vis": "vis-à-vis",
}


def _simple(w):
    """Plural of a word without spaces or hyphens."""
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w in _UNCHANGED or w.endswith(_UNCHANGED_SUFFIX):
        return w

    # Germanic irregulars, also in closed compounds
    if w.endswith("man") and w not in _MAN_REGULAR:
        return w[:-3] + "men"
    if w in _LOUSE:
        return w[:-5] + "lice"
    for end, plural in _COMPOUND.items():
        if w.endswith(end):
            if end == "goose" and w.endswith("mongoose"):
                break
            return w[:-len(end)] + plural
    for end, plural in _VES.items():
        if w == end or (w.endswith(end) and _ves_compound(w, end)):
            return w[:-len(end)] + plural

    # Latin and Greek
    if w in _US_I or w.endswith(("coccus", "bacillus")):
        return w[:-2] + "i"
    if w in _UM_A or w.endswith(("bacterium", "thelium", "sporangium")):
        return w[:-2] + "a"
    if _ON_A.search(w):
        return w[:-2] + "a"
    if w == "arthritis":
        return "arthritides"
    if w.endswith(("itis", "dermis", "polis")):
        return w + "es"
    if w.endswith("is"):
        return w[:-2] + "es"

    # Spelling rules
    if w.endswith("ch"):
        return w + ("s" if _HARD_CH.search(w) else "es")
    if w.endswith("z") and not w.endswith("zz"):
        if re.search(r"[^aeiou][aeiou]z$", w) and len(w) <= 4:
            return w + "zes"
        return w + "es"
    if w.endswith(("s", "x", "sh", "z")):
        return w + "es"
    if w.endswith("y"):
        if re.search(r"(?:[^aeiou]|qu)y$", w):
            return w[:-1] + "ies"
        return w + "s"
    if w in _OES:
        return w + "es"
    return w + "s"


def _ves_compound(w, end):
    """True if w is a compound of an f-word (bookshelf, housewife, werewolf)."""
    head = w[:-len(end)]
    if end == "elf":
        return head.endswith(("sh", "s")) or head in ("half", "were")
    if end == "half":
        return head in ("better", "be")
    if end == "life":
        return head not in ("still",)
    if end == "leaf":
        return True
    return len(head) >= 2


def pluralize(word):
    """Return the plural of an English singular noun given in lower case."""
    w = word.strip()
    if not w:
        return word
    if w in _ACCENTS:
        return _ACCENTS[w]
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w in _UNCHANGED:
        return w
    if len(w) == 1:
        return w + "'s"

    parts = re.split(r"([ -])", w)
    if len(parts) > 1:
        # The spaced spelling of a listed hyphenated compound, and vice versa
        alt = w.replace(" ", "-")
        if alt in _IRREGULAR:
            plural = _IRREGULAR[alt]
            return plural.replace("-", " ") if " " in w else plural
        words = parts[::2]
        # mother-in-law, editor in chief, commander-in-chief, bill of fare
        if len(words) > 2:
            for i in range(1, len(words) - 1):
                if words[i] in _PREPOSITIONS:
                    if words[i - 1] in ("out", "stay"):
                        break
                    parts[2 * i - 2] = _simple(words[i - 1])
                    return "".join(parts)
        # man-/woman- compounds with both parts plural
        if len(words) == 2 and words[0] in ("man", "woman") \
                and words[1] in ("servant", "doctor", "teacher"):
            return _simple(words[0]) + parts[1] + _simple(words[1])
        # passer-by, hanger-on; but close-up, take-off, lay-by
        if len(words) == 2 and words[1] in (_PARTICLES | {"by", "on", "in"}):
            if re.search(r"(?:er|or)$", words[0]) and words[0] != "over":
                return _simple(words[0]) + parts[1] + words[1]
            return w + "s"
        if words[-1] == "general" and len(words) == 2 and words[0] in (
                "attorney", "consul", "director", "inspector", "auditor",
                "comptroller", "paymaster", "adjutant", "quartermaster"):
            return _simple(words[0]) + parts[1] + "general"
        parts[-1] = _simple(words[-1])
        return "".join(parts)
    return _simple(w)
