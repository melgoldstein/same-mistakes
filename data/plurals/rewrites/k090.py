"""English noun pluralisation: pluralize(word) -> plural form.

Order: exact irregulars, invariant nouns, multi-part nouns, irregular
endings of compounds (grandchild, bookshelf), classical endings, then the
regular spelling rules. Where dictionaries allow several plurals, the more
usual one in general English is returned.
"""


def _pairs(text):
    items = text.split()
    return dict(zip(items[::2], items[1::2]))


_IRREGULAR = _pairs("""
    child children person people ox oxen die dice people peoples
    brother brothers cow cows foot feet tooth teeth goose geese mouse mice
    louse lice man men woman women quiz quizzes whiz whizzes wiz wizzes
    fez fezzes biz bizzes gas gases bus buses yes yeses sis sises
    passerby passersby manservant menservants
    womanservant womenservants gentlewoman gentlewomen
    eyetooth eyeteeth bucktooth buckteeth
    cloverleaf cloverleafs lowlife lowlifes flatfoot flatfoots
    tenderfoot tenderfoots hotfoot hotfoots bigfoot bigfoots
    crowfoot crowfoots goosefoot goosefoots pussyfoot pussyfoots
    mongoose mongooses blouse blouses
    hoof hooves scarf scarves wharf wharves dwarf dwarves beef beefs
    staff staffs flagstaff flagstaffs tipstaff tipstaffs
    this these that those i we he they she they it they
    myself ourselves himself themselves herself themselves itself themselves
    yourself yourselves oneself themselves

    genus genera subgenus subgenera corpus corpora viscus viscera
    opus opuses magnum magnums tempus tempora
    testis testes ephemeris ephemerides ascaris ascarides
    iris irises clitoris clitorises
    glans glandes lens lenses mons montes dens dentes
    stamen stamens foramen foramina lumen lumens numen numina
    nomen nomina cognomen cognomina praenomen praenomina
    rumen rumens putamen putamina
    os ossa vas vasa pancreas pancreases atlas atlases
    femur femurs caput capita sinciput sincipita occiput occiputs
    larynx larynges pharynx pharynges nasopharynx nasopharynges
    oropharynx oropharynges phalanx phalanges meninx meninges
    salpinx salpinges coccyx coccyges calyx calyces syrinx syringes
    paries parietes abscissa abscissas quantum quanta
    rhinoceros rhinoceroses albatross albatrosses
    epos eposes topos topoi kouros kouroi kore korai logos logoi
    omphalos omphaloi tholos tholoi pithos pithoi lekythos lekythoi
    polis poleis hetaira hetairai
    pontifex pontifices opifex opifices
    paterfamilias patresfamilias materfamilias matresfamilias

    beau beaux chateau chateaux tableau tableaux gateau gateaux
    trousseau trousseaux bandeau bandeaux rouleau rouleaux
    flambeau flambeaux bateau bateaux fricandeau fricandeaux
    tonneau tonneaus plateau plateaus bureau bureaus
    monsieur messieurs madame mesdames mademoiselle mesdemoiselles
    gentilhomme gentilshommes bijou bijoux
    roman-fleuve romans-fleuves billet-doux billets-doux

    graffito graffiti paparazzo paparazzi castrato castrati
    literato literati illuminato illuminati cognoscente cognoscenti
    mafioso mafiosi carabiniere carabinieri lira lire palazzo palazzi
    putto putti panino panini biscotto biscotti raviolo ravioli
    gnocco gnocchi cannolo cannoli zucchino zucchini spaghetto spaghetti
    timpano timpani solfeggio solfeggi condottiere condottieri
    scudo scudi soldo soldi concertino concertinos ripieno ripienos
    concetto concetti tortellino tortellini campanile campaniles
    porcino porcini crostino crostini fascista fascisti
    signora signoras signore signori signorina signorinas
    confetto confetti dilettante dilettantes maestro maestros
    virtuoso virtuosos

    cherub cherubim seraph seraphim kibbutz kibbutzim moshav moshavim
    goy goyim mitzvah mitzvot sefirah sefirot kibbutznik kibbutzniks
    chalutz chalutzim hasid hasidim chasid chasidim
    fellah fellahin mujahid mujahideen talib taliban fedayee fedayeen
    inuk inuit dybbuk dybbuks golem golems
    krona kronor krone kroner lev leva leu lei ban bani
    stotinka stotinki grosz groszy loti maloti sente lisente
    eyrir aurar penni pennia markka markkaa haler haleru
    kobo kobo qindarka qindarka
    lied lieder festschrift festschriften leitmotiv leitmotivs
    wunderkind wunderkinder gestalt gestalten
    ubermensch ubermenschen
    landsman landsmen matryoshka matryoshkas
    blini blini pirog pirogi oblast oblasts

    conch conchs money moneys
    genie genies djinni djinn jinni jinn
    trilby trilbys
    talisman talismans mussulman mussulmans
    sphinx sphinxes auspex auspices haruspex haruspices
    tarsus tarsi metatarsus metatarsi meniscus menisci
    hapax hapaxes locum locums
    sergeant-major sergeants-major
    mister messrs
    bon-mot bons-mots
    looker-on lookers-on hanger-on hangers-on runner-up runners-up
    passer-by passers-by listener-in listeners-in
    summing-up summings-up dressing-down dressings-down
    court-martial courts-martial
    knight-errant knights-errant governor-general governors-general
    attorney-general attorneys-general secretary-general secretaries-general
    postmaster-general postmasters-general solicitor-general solicitors-general
    aide-de-camp aides-de-camp cul-de-sac culs-de-sac
    fleur-de-lis fleurs-de-lis fleur-de-lys fleurs-de-lys
    bric-a-brac bric-a-brac tete-a-tete tete-a-tetes
    vis-a-vis vis-a-vis pied-a-terre pieds-a-terre
    jack-of-all-trades jacks-of-all-trades
    chef-d'oeuvre chefs-d'oeuvre
    still-life still-lifes man-about-town men-about-town
    eau eaux cyclops cyclopes taoiseach taoisigh insigne insignia
    quarterstaff quarterstaves landlady landladies
""")

# Multi-word entries: singular=plural
_IRREGULAR.update(p.split("=") for p in """
still life=still lifes|faux pas=faux pas|grand prix=grands prix
coup d'etat=coups d'etat|coup d'état=coups d'état|coup de grace=coups de grace
coup de grâce=coups de grâce|hors d'oeuvre=hors d'oeuvres
hors d'œuvre=hors d'œuvres|femme fatale=femmes fatales|bon mot=bons mots
bon vivant=bons vivants|nouveau riche=nouveaux riches|beau geste=beaux gestes
agent provocateur=agents provocateurs|enfant terrible=enfants terribles
objet d'art=objets d'art|eminence grise=eminences grises
idee fixe=idees fixes|idée fixe=idées fixes|cause celebre=causes celebres
cause célèbre=causes célèbres|petit four=petits fours|cri de coeur=cris de coeur
roman a clef=romans a clef|roman à clef=romans à clef|pied-à-terre=pieds-à-terre
tête-à-tête=tête-à-têtes|vis-à-vis=vis-à-vis|ménage à trois=ménages à trois
menage a trois=menages a trois|trompe l'oeil=trompe l'oeils
attorney general=attorneys general|solicitor general=solicitors general
surgeon general=surgeons general|governor general=governors general
secretary general=secretaries general|postmaster general=postmasters general
notary public=notaries public|court martial=courts martial
poet laureate=poets laureate|heir apparent=heirs apparent
heir presumptive=heirs presumptive|knight errant=knights errant
body politic=bodies politic|professor emeritus=professors emeriti
president elect=presidents elect|president-elect=presidents-elect
time immemorial=times immemorial|sum total=sum totals
curriculum vitae=curricula vitae|magnum opus=magnum opuses
sergeant major=sergeants major|alter ego=alter egos|alma mater=alma maters|modus operandi=modi operandi
modus vivendi=modi vivendi|locus classicus=loci classici
terminus ante quem=termini ante quem|terminus post quem=termini post quem
rara avis=rarae aves|lapsus linguae=lapsus linguae|casus belli=casus belli
persona non grata=personae non gratae|dramatis persona=dramatis personae
homo sapiens=homo sapiens|corpus delicti=corpora delicti
prima donna=prima donnas|lingua franca=lingua francas|terra incognita=terrae incognitae
tabula rasa=tabulae rasae|camera obscura=camera obscuras|aurora borealis=aurora borealises
château=châteaux|gâteau=gâteaux|précis=précis|penny-farthing=penny-farthings
""".replace("\n", "|").split("|") if p)

_INVARIANT = set("""
    sheep deer moose swine bison elk caribou grouse
    trout salmon cod pike carp halibut mackerel haddock plaice hake
    tuna squid shrimp whitebait bream
    offspring series species subspecies means headquarters crossroads
    gallows barracks innings gasworks waterworks steelworks ironworks
    glassworks brickworks saltworks kudos shambles bellows
    aircraft spacecraft hovercraft watercraft rotorcraft landcraft
    motorcraft antiaircraft warcraft starcraft
    rendezvous corps chamois patois bourgeois debris chassis
    precis pince-nez sangfroid apropos sassafras
    scissors pants trousers jeans shorts tweezers pliers glasses
    spectacles binoculars tongs shears pajamas pyjamas goggles clothes
    tights leggings knickers panties overalls dungarees slacks breeches
    thanks alms amends riches remains surroundings belongings earnings
    outskirts premises proceeds savings goods credentials smithereens
    doldrums shenanigans genitals entrails valuables
    news mathematics physics politics economics ethics athletics
    gymnastics linguistics statistics aerobics electronics acoustics
    aesthetics genetics logistics optics phonetics mechanics dynamics
    thermodynamics hysterics obstetrics pediatrics robotics ballistics
    measles mumps rabies rickets shingles diabetes herpes billiards
    checkers dominoes darts draughts scabies caries molasses
    pancreatitides congeries
    information furniture equipment luggage baggage rice music advice
    homework housework software hardware firmware malware livestock
    cattle police poultry vermin mankind
    evidence knowledge jewelry jewellery machinery scenery
    traffic wildlife glacis cat-o'-nine-tails
    japanese chinese vietnamese portuguese burmese taiwanese lebanese
    maltese sudanese senegalese nepalese congolese javanese balinese
    sinhalese singhalese cantonese siamese pekinese pekingese swiss
    viennese milanese genoese cypriote iroquois sioux
    yen yuan baht won renminbi rand sen ngwee satang kyat dong
    hertz kilohertz megahertz gigahertz terahertz siemens
    bonsai samurai ninja sashimi sushi sakura
    data
    insignia regalia marginalia memorabilia paraphernalia genitalia
    juvenilia trivia
    kin counsel
    pants biceps triceps quadriceps forceps
    undies
    jackanapes hijinks spacecraft
""".split())

_NOT_MEN = set("""
    human superhuman subhuman nonhuman protohuman german roman shaman
    talisman ottoman caiman cayman norman brahman hetman ataman mussulman
    turkoman turcoman toman desman dolman soman saman daman ramen pullman
    walkman oman ceriman hanuman landdaman zaman leman
    burman musselman rahman
""".split())

# Compound endings: (singular ending, plural ending, exceptions)
_ENDINGS = [
    ("woman", "women", ()),
    ("man", "men", _NOT_MEN),
    ("child", "children", ("fairchild",)),
    ("person", "people", ()),
    ("tooth", "teeth", ()),
    ("foot", "feet", ()),
    ("goose", "geese", ()),
    ("dormouse", "dormice", ()),
    ("titmouse", "titmice", ()),
    ("mouse", "mice", ()),
    ("louse", "lice", ("blouse", "overblouse", "underblouse")),
    ("muskox", "muskoxen", ()),
    ("musk-ox", "musk-oxen", ()),
    ("wife", "wives", ()),
    ("life", "lives", ()),
    ("knife", "knives", ()),
    ("leaf", "leaves", ()),
    ("loaf", "loaves", ()),
    ("sheaf", "sheaves", ()),
    ("thief", "thieves", ()),
    ("shelf", "shelves", ()),
    ("self", "selves", ()),
    ("elf", "elves", ("pelf", "delf")),
    ("half", "halves", ()),
    ("calf", "calves", ()),
    ("wolf", "wolves", ()),
    ("fish", "fish", ()),
    ("sheep", "sheep", ()),
    ("deer", "deer", ()),
    ("aircraft", "aircraft", ()),
    ("quiz", "quizzes", ()),
]

_US_TO_I = set("""
    calculus colossus uterus stylus narcissus rectus gladiolus incubus
    succubus caduceus
    cactus fungus nucleus radius stimulus alumnus focus locus syllabus
    bacillus terminus humerus
    modulus cumulus stratus cirrus tumulus
    thrombus embolus bronchus esophagus oesophagus sarcophagus
    villus nevus naevus torus hippocampus thalamus
    hypothalamus sulcus gyrus annulus
    papyrus acinus alveolus malleus
    magus emeritus canaliculus homunculus denarius sestertius solidus
    aureus obolus tarsus carpus metacarpus metatarsus
    meniscus fundus ramus calcaneus astragalus umbilicus
    talus limbus nodus gastrocnemius soleus deltoideus
    trochanterus loculus nucleolus cuniculus
    discobolus digitus dracunculus echinus funiculus fasciculus hilus
    globulus lituus nidus oculus pilus racemus tophus
    trochilus utriculus sacculus stylobus cumulonimbus stratocumulus
    cirrocumulus altocumulus altostratus cirrostratus nimbostratus
    pylorus pediculus
    strobilus thallus euripus hamulus
    aspergillus lactobacillus streptobacillus
    calamus canthus clivus cubitus
    famulus gluteus musculus
    scirrhus scyphus
""".split())

_UM_TO_A = set("""
    atrium
    datum memorandum stratum substratum superstratum erratum
    addendum ovum curriculum symposium millennium corrigendum desideratum
    bacterium spectrum quantum maximum minimum optimum momentum
    effluvium candelabrum rostrum
    phylum subphylum scholium equilibrium
    dictum consortium compendium
    honorarium labium cilium flagellum capitulum
    operculum reticulum frenulum frenum septum sputum
    haustorium sporangium gametangium antheridium archegonium
    perithecium apothecium ascogonium basidium conidium mycelium
    prothallium plasmodium epithelium endothelium mesothelium
    endometrium myometrium pericardium perineum
    periosteum ischium ilium hymenium
    paramecium cyanobacterium mycobacterium eubacterium archaeobacterium
    scutum scutellum sclerotium pygidium puparium pronotum
    labrum velum tectum tegmentum hilum acetabulum infundibulum
    vestibulum vexillum simulacrum
    colloquium triclinium vivarium
    ostium omentum manubrium jejunum cecum caecum
    diverticulum coagulum ergastulum gynoecium androecium perianthium
    indusium pallium peculium principium
    sacrum tergum trivium quadrivium
    agendum definiendum explanandum notandum
    antependium impluvium compluvium columbarium
    sudatorium scriptorium cochlearium tentaculum dolium
    ovarium
    pudendum residuum continuum
    ileum myocardium endocardium epicardium periodontium ascidium
    pycnidium synangium zoosporangium oogonium nymphaeum
""".split()) | {"medium"}

_ON_TO_A = set("""
    criterion phenomenon epiphenomenon automaton ganglion mitochondrion
    taxon noumenon prolegomenon organon perihelion aphelion parhelion
    etymon prokaryon hyperbaton anacoluthon
    chitinozoon acroterion
    chondrion synaxarion
    enchiridion
    triskelion
    archaeon metazoon
""".split())

_A_TO_AE = set("""
    amphora vita
    alga larva alumna vertebra antenna nebula supernova nova lacuna
    minutia persona pupa papilla maxilla fibula tibia scapula ulna
    patella lamina areola bursa axilla trachea hypha exuvia hypernova
    kilonova
    fossa fovea ampulla bulla macula nympha
    planula gastrula blastula morula chela costa cella
    cisterna concha fimbria glabella
    intima lingula lunula mandibula maculopapula papula
    plica pleura pluma radula rugula ruga scala
    scopula seta spicula squama stria sutura tegula tela theca
    ootheca spermatheca trabecula trochlea tunica valvula
    vena verruca vesica vibrissa zoaea aedicula alula
    amygdala arteriola branchia bacca bracteola cypsela
    facula fenestra galea gena gemma
    lamella ligula micropyla mamilla mammilla
    ora penna pinnula
    scapha taenia
    tessera tibiofibula ungula vagula
    zoea zooea faecula actinia
    cloaca coxa ala alveola nymphula
""".split())

_MA_TO_MATA = set("""
    stemma
    stigma stoma schema
    blastema chiasma protonema scotoma
    condyloma
""".split())

_X_TO_ICES = set("""
    hallux
    index appendix matrix submatrix vertex vortex codex cortex neocortex
    helix radix cicatrix varix caudex subindex calix pollex
    vibix fornix pontifex spadix cimex culex
    frutex murex imbrex
    ramex superhelix
""".split())

_O_TO_OES = set("""
    potato tomato hero superhero antihero echo veto torpedo embargo
    mosquito mango volcano tornado cargo domino buffalo negro mulatto
    innuendo no go dingo jingo lingo motto grotto desperado portico
    peccadillo bastinado fresco calico farrago virago vertigo
    dado undergo forego
    stucco outgo reecho
    supervolcano microtomato tornado
    supercargo
""".split())

_CH_AS_K = ("stomach", "monarch", "patriarch", "matriarch", "oligarch",
            "hierarch", "tetrarch", "exarch", "heresiarch", "autarch",
            "anarch", "eparch", "ethnarch", "nomarch", "squirearch",
            "polemarch", "gymnasiarch", "plutarch", "chiliarch",
            "toparch", "trierarch", "triarch", "epoch", "eunuch",
            "loch", "broch", "pibroch", "czech", "tych", "stich", "tech",
            "mach", "almanach", "cromlech", "moloch", "pentateuch",
            "hexateuch", "heptateuch", "bach", "lakh",
            "tribrach", "amphibrach", "sassenach", "coronach", "clarsach",
            "sumach", "lech", "taoiseach")

_HEAD_PREPOSITIONS = ("-in-", "-of-", "-at-", "-de-", "-to-", "-on-",
                      " in ", " of ", " at ", " de ", " to ", " for ",
                      " on ", " with ", " by ", " from ")
_NO_HEAD = ("jack-in-the-box", "stick-in-the-mud", "johnny-on-the-spot",
            "jack-in-the-pulpit", "ready-to-wear", "well-to-do",
            "out-of-towner", "crepe de chine", "toad-in-the-hole",
            "ship-to-shore", "love-in-idleness", "hole-in-the-wall",
            "one-to-one", "drive-by", "man-to-man", "head-to-head",
            "face-to-face", "love-in-a-mist",
            "back-to-back", "end-of-season", "jack in the box",
            "stick in the mud", "right-of-centre")


def _keep_case(word, plural):
    if word.isupper() and len(word) > 1:
        return plural.upper()
    if word[:1].isupper():
        return plural[:1].upper() + plural[1:]
    return plural


def pluralize(word):
    """Return the plural of an English singular noun."""
    if not word or not word.strip():
        return word
    low = word.lower()
    plural = _plural(low)
    return plural if low == word else _keep_case(word, plural)


def _plural(w):
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w in _INVARIANT:
        return w

    # Nouns with several parts: usually the last part changes, but in
    # "mother-in-law" or "maid of honor" the head does.
    if " " in w or "-" in w:
        if w not in _NO_HEAD:
            hits = [(w.find(p), p) for p in _HEAD_PREPOSITIONS if w.find(p) > 0]
            if hits:
                at = min(hits)[0]
                head = _plural(w[:at])
                if w.startswith(("man-of-", "man-at-", "woman-of-")):
                    head = "women" if w[0] == "w" else "men"
                return head + w[at:]
        cut = max(w.rfind(" "), w.rfind("-")) + 1
        last = w[cut:]
        if last in ("by", "on", "off", "up", "in", "out", "down", "over",
                    "through", "away", "back"):
            return w + "s"
        if last:
            return w[:cut] + _plural(last)

    for end, repl, exceptions in _ENDINGS:
        if w.endswith(end) and w not in exceptions:
            return w[:-len(end)] + repl

    return _classical(w) or _regular(w)


def _classical(w):
    if w in _US_TO_I or w.endswith(("coccus", "bacillus")):
        return w[:-2] + "i"
    if w in _UM_TO_A or w.endswith(("bacterium", "sporangium", "thecium")):
        return w[:-2] + "a"
    if w in _ON_TO_A or (w.endswith(("hedron", "zoon", "mitochondrion"))):
        return w[:-2] + "a"
    if w in _A_TO_AE:
        return w + "e"
    if w in _MA_TO_MATA:
        return w + "ta"
    if w in _X_TO_ICES or (w.endswith("trix") and len(w) > 5):
        return w[:-2] + "ices"
    if w.endswith("itis"):
        return w[:-2] + "ides"
    if w.endswith(("sis", "xis")):
        return w[:-2] + "es"
    return None


def _regular(w):
    if w in _O_TO_OES:
        return w + "es"
    if w.endswith("ch"):
        # "tech"/"lech"/"bach"/"mach"/"loch" only count as whole words or
        # in well-known compounds.
        for k in _CH_AS_K:
            if w == k or (len(k) > 4 and w.endswith(k)):
                return w + "s"
        if w.endswith(("tych", "biotech", "nanotech", "fintech", "edtech")):
            return w + "s"
        return w + "es"
    if w.endswith("z") and len(w) > 1:
        if w.endswith("zz") or w[-2] not in "aeiou":
            return w + "es"
        if len(w) <= 4 and w[-2] in "ie" and w[-3:-2] not in tuple("aeiou"):
            return w + "zes"
        return w + "es"
    if w.endswith(("s", "x", "sh")):
        return w + "es"
    if w.endswith("y") and len(w) > 1:
        if w[-2] not in "aeiou" or w.endswith("quy"):
            return w[:-1] + "ies"
    return w + "s"
