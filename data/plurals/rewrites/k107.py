"""English noun pluralisation: pluralize(word) -> plural.

Order of lookup: phrases and hyphenated compounds, whole-word exceptions,
irregular final elements (policeman, grandchild), then spelling rules.
Where usage allows several plurals, the commonest general one is returned.
"""
import re

__all__ = ["pluralize"]


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Whole words with an unpredictable plural.
_IRREGULAR = _pairs("""
    ox:oxen child:children brother:brothers person:people die:dice penny:pennies
    man:men woman:women foot:feet tooth:teeth goose:geese mouse:mice louse:lice
    quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes biz:bizzes swiz:swizzes
    topaz:topazes gas:gases yes:yeses bus:buses plus:pluses pus:puses
    this:these that:those i:we he:they she:they it:they me:us him:them
    myself:ourselves yourself:yourselves himself:themselves herself:themselves
    itself:themselves oneself:oneselves is:are was:were has:have my:our
    passerby:passersby hanger-on:hangers-on looker-on:lookers-on
    runner-up:runners-up listener-in:listeners-in court-martial:courts-martial
    agent-provocateur:agents-provocateurs man-of-war:men-of-war
    attorney-general:attorneys-general notary-public:notaries-public
    cul-de-sac:cul-de-sacs tete-a-tete:tete-a-tetes vis-a-vis:vis-a-vis
    aide-de-camp:aides-de-camp fleur-de-lis:fleurs-de-lis
    manservant:menservants womanservant:womenservants
    bon-vivant:bons-vivants billet-doux:billets-doux
    genus:genera subgenus:subgenera opus:opera corpus:corpora viscus:viscera
    ulcus:ulcera tempus:tempora femur:femurs
    iris:irises clitoris:clitorises penis:penises pelvis:pelvises
    trellis:trellises metropolis:metropolises necropolis:necropolises
    acropolis:acropolises megalopolis:megalopolises cosmopolis:cosmopolises
    ibis:ibises tennis:tennises cannabis:cannabises marquis:marquises
    portcullis:portcullises mantis:mantises hibiscus:hibiscuses
    epidermis:epidermises dermis:dermises brewis:brewises
    clematis:clematises amaryllis:amaryllises arsis:arses
    proboscis:proboscises glottis:glottises epiglottis:epiglottises
    ambergris:ambergrises oasis:oases pubis:pubes kris:krises
    bis:bises cutis:cutes loris:lorises orchis:orchises haggis:haggises
    pastis:pastises coreopsis:coreopses propolis:propolises
    dais:daises chassis:chassis debris:debris
    ephemeris:ephemerides apsis:apsides iritis:iritides
    arthritis:arthritides hepatitis:hepatitides
    dermatitis:dermatitides meningitis:meningitides neuritis:neuritides
    chrysalis:chrysalises ascaris:ascarides
    sphinx:sphinxes larynx:larynges pharynx:pharynges syrinx:syringes
    phalanx:phalanges coccyx:coccyges meninx:meninges salpinx:salpinges
    index:indices subindex:subindices appendix:appendices
    matrix:matrices submatrix:submatrices vertex:vertices vortex:vortices
    apex:apices codex:codices cortex:cortices neocortex:neocortices
    cicatrix:cicatrices radix:radices helix:helices caudex:caudices
    simplex:simplices calyx:calyces calix:calices directrix:directrices
    dominatrix:dominatrices executrix:executrices testatrix:testatrices
    administratrix:administratrices varix:varices cervix:cervices
    pontifex:pontifices haruspex:haruspices spadix:spadices fornix:fornices
    ilex:ilexes murex:murices thorax:thoraces pollex:pollices
    hallux:halluces vertebra:vertebrae
    beau:beaux bureau:bureaus plateau:plateaus tableau:tableaux
    chateau:chateaux gateau:gateaux bandeau:bandeaux trousseau:trousseaux
    portmanteau:portmanteaus rouleau:rouleaux flambeau:flambeaux
    fricandeau:fricandeaux nouveau:nouveaux jeu:jeux adieu:adieus
    milieu:milieus lieu:lieus bijou:bijoux
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    mister:messrs mr:messrs mrs:mesdames gentilhomme:gentilshommes
    seraph:seraphim cherub:cherubim kibbutz:kibbutzim goy:goyim
    moshav:moshavim mitzvah:mitzvot kibbutznik:kibbutzniks
    golem:golems matzo:matzos matzah:matzot sephardi:sephardim
    ashkenazi:ashkenazim chalutz:chalutzim hasid:hasidim chasid:chasidim
    midrash:midrashim sefer:sefarim shul:shuls tzaddik:tzaddikim
    alumna:alumnae alga:algae larva:larvae antenna:antennae
    formula:formulas nebula:nebulae supernova:supernovae nova:novae
    persona:personas minutia:minutiae lacuna:lacunae
    lamina:laminae scapula:scapulae fibula:fibulae tibia:tibiae
    ulna:ulnae patella:patellae maxilla:maxillae axilla:axillae
    papilla:papillae fovea:foveae trachea:tracheae bursa:bursae
    pupa:pupae exuvia:exuviae faux:fauces nympha:nymphae
    hypha:hyphae ruga:rugae stria:striae amoeba:amoebae
    costa:costae concha:conchae cochlea:cochleae areola:areolae
    fossa:fossae aorta:aortas fistula:fistulas macula:maculae
    lamella:lamellae umbra:umbrae penumbra:penumbrae
    nota:notae tessera:tesserae placenta:placentas uvula:uvulas
    ala:alae ligula:ligulae spica:spicae seta:setae chaeta:chaetae
    radula:radulae medulla:medullae scala:scalae vena:venae vita:vitae
    zoea:zoeae pinna:pinnae pleura:pleurae sequela:sequelae
    trabecula:trabeculae tunica:tunicae vagina:vaginas
    verruca:verrucas mamma:mammae glabella:glabellae ampulla:ampullae
    bulla:bullae plica:plicae valvula:valvulae tarantula:tarantulas
    faunula:faunulae lingula:lingulae cicada:cicadas
    morula:morulae blastula:blastulae gastrula:gastrulae planula:planulae
    fimbria:fimbriae cypsela:cypselae drupa:drupae theca:thecae
    spermatheca:spermathecae ootheca:oothecae nauplius:nauplii
    paramecium:paramecia
    criterion:criteria phenomenon:phenomena epiphenomenon:epiphenomena
    automaton:automata polyhedron:polyhedra tetrahedron:tetrahedra
    octahedron:octahedra dodecahedron:dodecahedra icosahedron:icosahedra
    hexahedron:hexahedra rhombohedron:rhombohedra ganglion:ganglia
    mitochondrion:mitochondria noumenon:noumena prolegomenon:prolegomena
    oxymoron:oxymorons organon:organa taxon:taxa phytoplankton:phytoplankton
    asyndeton:asyndeta anacoluthon:anacolutha hyperbaton:hyperbata
    spermatozoon:spermatozoa protozoon:protozoa bryozoon:bryozoa
    metazoon:metazoa entozoon:entozoa epizoon:epizoa zoon:zoa
    perihelion:perihelia aphelion:aphelia parhelion:parhelia
    etymon:etyma hapteron:haptera sporozoon:sporozoa
    plasmodesma:plasmodesmata chiton:chitons
    stigma:stigmata stoma:stomata schema:schemata soma:somata
    dogma:dogmas stemma:stemmata trauma:traumas enema:enemas
    carcinoma:carcinomas lemma:lemmas miasma:miasmas
    graffito:graffiti paparazzo:paparazzi libretto:librettos
    virtuoso:virtuosos concerto:concertos tempo:tempos
    mafioso:mafiosi castrato:castrati literato:literati
    illuminato:illuminati cognoscente:cognoscenti dilettante:dilettantes
    condottiere:condottieri panino:panini zucchetto:zucchettos
    maestro:maestros ripieno:ripienos putto:putti palazzo:palazzi
    biscotto:biscotti cicerone:ciceroni confetto:confetti
    raviolo:ravioli spaghetto:spaghetti cannolo:cannoli scampo:scampi
    signora:signoras signore:signori lira:lire intaglio:intaglios
    leitmotiv:leitmotivs lied:lieder ubermensch:ubermenschen
    weltanschauung:weltanschauungen wunderkind:wunderkinder
    kindergarten:kindergartens gestalt:gestalten
    krone:kroner krona:kronor eyrir:aurar zloty:zlotys loti:maloti
    stotinka:stotinki sente:lisente penni:pennia markka:markkaa
    kobold:kobolds oblast:oblasts fellah:fellahin mujahid:mujahideen
    talib:taliban muzhik:muzhiks pfennig:pfennigs
    genie:genies jinni:jinn djinni:djinn
    sheaf:sheaves leaf:leaves loaf:loaves thief:thieves
    beef:beefs staff:staffs scarf:scarves wharf:wharves hoof:hooves
    dwarf:dwarves calf:calves half:halves elf:elves self:selves
    shelf:shelves wolf:wolves knife:knives life:lives wife:wives
    midwife:midwives still-life:still-lifes lowlife:lowlifes
    oaf:oafs turf:turfs
    money:monies soliloquy:soliloquies colloquy:colloquies
    obloquy:obloquies guy:guys
    stylus:styluses octopus:octopuses platypus:platypuses
    ouzo:ouzos imago:imagines virago:viragos cyclops:cyclopes
    atlas:atlases vas:vasa os:ossa naris:nares testis:testes
    caput:capita occiput:occiputs sinciput:sinciputs
    stamen:stamens foramen:foramina lumen:lumina numen:numina
    nomen:nomina rumen:rumens cognomen:cognomens abdomen:abdomens
    specimen:specimens omen:omens acumen:acumens cyma:cymae
    praenomen:praenomina agnomen:agnomina
    glans:glandes lens:lenses mons:montes pons:pontes dens:dentes
    frons:frontes rhinoceros:rhinoceroses paterfamilias:patresfamilias
    materfamilias:matresfamilias quantum:quanta
    corps:corps biceps:biceps triceps:triceps quadriceps:quadriceps
    forceps:forceps falx:falces calx:calces lex:leges rex:reges
    lore:lores kine:kine cow:cows eye:eyes eave:eaves
    tornado:tornadoes ego:egos talisman:talismans
    chef-d'oeuvre:chefs-d'oeuvre bete-noire:betes-noires
    nom-de-plume:noms-de-plume nom-de-guerre:noms-de-guerre
    coup-d'etat:coups-d'etat roman-a-clef:romans-a-clef
    femme-fatale:femmes-fatales objet-d'art:objets-d'art
    jack-in-the-box:jack-in-the-boxes will-o'-the-wisp:will-o'-the-wisps
    good-for-nothing:good-for-nothings ne'er-do-well:ne'er-do-wells
    forget-me-not:forget-me-nots merry-go-round:merry-go-rounds
    jack-o'-lantern:jack-o'-lanterns stick-in-the-mud:stick-in-the-muds
    hand-me-down:hand-me-downs up-and-comer:up-and-comers
    love-in-a-mist:love-in-a-mists johnny-come-lately:johnny-come-latelies
    teaspoonful:teaspoonfuls cupful:cupfuls spoonful:spoonfuls
    craft:crafts higher-up:higher-ups people:peoples talus:tali lingo:lingos
    château:châteaux tête-à-tête:tête-à-têtes bête-noire:bêtes-noires
    grouse:grouse titmouse:titmice dormouse:dormice
""")

# Phrases (with spaces) whose head is not found by the general phrase rule.
_PHRASES = {
    "attorney general": "attorneys general",
    "solicitor general": "solicitors general",
    "surgeon general": "surgeons general",
    "postmaster general": "postmasters general",
    "governor general": "governors general",
    "secretary general": "secretaries general",
    "inspector general": "inspectors general",
    "auditor general": "auditors general",
    "director general": "directors general",
    "consul general": "consuls general",
    "court martial": "courts martial",
    "notary public": "notaries public",
    "poet laureate": "poets laureate",
    "heir apparent": "heirs apparent",
    "heir presumptive": "heirs presumptive",
    "body politic": "bodies politic",
    "professor emeritus": "professors emeriti",
    "sergeant major": "sergeants major",
    "president elect": "presidents elect",
    "knight errant": "knights errant",
    "time immemorial": "times immemorial",
    "agent provocateur": "agents provocateurs",
    "femme fatale": "femmes fatales",
    "bon vivant": "bons vivants",
    "bon mot": "bons mots",
    "bete noire": "betes noires",
    "bête noire": "bêtes noires",
    "enfant terrible": "enfants terribles",
    "nouveau riche": "nouveaux riches",
    "idee fixe": "idees fixes",
    "cause celebre": "causes celebres",
    "fait accompli": "faits accomplis",
    "film noir": "films noirs",
    "petit four": "petits fours",
    "grand prix": "grands prix",
    "objet d'art": "objets d'art",
    "coup d'etat": "coups d'etat",
    "coup d'état": "coups d'état",
    "hors d'oeuvre": "hors d'oeuvres",
    "hors d'œuvre": "hors d'œuvres",
    "prima donna": "prima donnas",
    "alma mater": "alma maters",
    "alter ego": "alter egos",
    "magnum opus": "magnum opuses",
    "curriculum vitae": "curricula vitae",
    "modus operandi": "modi operandi",
    "modus vivendi": "modi vivendi",
    "locus classicus": "loci classici",
    "terminus ad quem": "termini ad quem",
    "persona non grata": "personae non gratae",
    "lapsus linguae": "lapsus linguae",
    "tabula rasa": "tabulae rasae",
    "terra incognita": "terrae incognitae",
    "vena cava": "venae cavae",
    "casus belli": "casus belli",
    "habeas corpus": "habeas corpora",
    "non sequitur": "non sequiturs",
    "ignis fatuus": "ignes fatui",
    "annus mirabilis": "anni mirabiles",
    "annus horribilis": "anni horribiles",
    "still life": "still lifes",
    "passer by": "passers by",
    "lord chancellor": "lord chancellors",
    "jack in the box": "jack in the boxes",
    "cat o' nine tails": "cat o' nine tails",
}

# Same form in the plural.
_UNCHANGED = set("""
    sheep deer reindeer moose elk swine bison fish cod salmon trout carp
    squid shrimp mackerel haddock halibut hake plaice tuna herring whiting
    sturgeon turbot grayling bream chub krill plankton zooplankton
    aircraft spacecraft hovercraft watercraft rotorcraft offspring series
    species subspecies means crossroads headquarters barracks gallows
    shambles innings mews sweepstakes works kennels links golf-links
    bellows alms amends doldrums whereabouts chassis debris rendezvous
    patois corps precis précis bourgeois chamois faux-pas pas apropos
    hertz kilohertz megahertz gigahertz terahertz siemens scissors shears
    pliers tongs tweezers trousers pants shorts jeans tights pajamas
    pyjamas knickers panties briefs boxers slacks leggings overalls
    dungarees binoculars glasses spectacles goggles sunglasses eyeglasses
    clippers nippers pincers breeches jodhpurs trunks clothes thanks goods
    remains surroundings belongings earnings savings riches odds dregs
    oats genitals entrails victuals outskirts premises proceeds arms
    tidings congratulations regards leftovers suds news mathematics
    physics economics politics ethics statistics linguistics athletics
    gymnastics acoustics aerobics electronics genetics mechanics optics
    phonetics semantics dynamics thermodynamics aerodynamics hydraulics
    logistics obstetrics pediatrics mnemonics classics civics billiards
    darts dominoes checkers draughts cards measles mumps rickets shingles
    rabies diabetes herpes scabies hiccups caries aries pisces cattle
    livestock poultry police vermin gentry clergy folk swiss chinese
    japanese portuguese vietnamese lebanese maltese sudanese taiwanese
    burmese siamese nepalese senegalese congolese balinese javanese
    cantonese pekingese sinhalese milanese viennese genoese guyanese
    togolese timorese bhutanese british english french irish dutch welsh
    scottish spanish sioux iroquois inuit maori baht yen yuan renminbi won
    ringgit satang sen jiao kwacha dong tenge dice data media bacteria
    algae criteria phenomena graffiti spaghetti ravioli macaroni confetti
    paparazzi bourgeoisie intelligentsia literati furniture information
    equipment luggage baggage homework housework knowledge advice evidence
    traffic software hardware firmware shareware malware freeware
    underwear footwear knitwear stemware silverware glassware earthenware
    jewelry jewellery machinery weaponry cutlery crockery stationery
    advertising rubbish garbage quail kudos sheepfish waterfowl wildfowl
    wildebeest eland pence ides aurochs aides yours ours theirs hers
    undies undergrowth counterintelligence proletariat nous mankind
    womankind superseries miniseries samurai nisei issei sansei bonsai
    sashimi mbuna coitus grouse wildlife cat-o'-nine-tails
""".split())

# -us words taking Latin -i as the usual plural.
_US_I = set("""
    alumnus cactus fungus nucleus radius stimulus bacillus syllabus locus
    focus terminus streptococcus staphylococcus pneumococcus gonococcus
    meningococcus enterococcus diplococcus coccus lactobacillus magus
    thrombus embolus bronchus bronchiolus villus microvillus humerus
    tumulus cumulus stratus cirrus altocumulus cirrocumulus stratocumulus
    cumulonimbus nimbostratus cirrostratus altostratus sulcus gyrus hilus
    incubus succubus tarsus metatarsus carpus metacarpus thallus
    homunculus colossus modulus annulus tophus digitus dactylus denarius
    sestertius aureus solidus emeritus esophagus oesophagus sarcophagus
    fundus fundulus funiculus ramus radiculus ventriculus acinus
    glomerulus canaliculus calcaneus astragalus condylus nevus naevus
    polypus scyphus legatus loculus sacculus utriculus strobilus pileus
    stolus cubitus papyrus trochilus tribulus cuniculus gluteus myocardius
    platyrhinus tylus limbus caduceus decurius globus rhonchus meniscus
    lumbricus hydrocephalus hypothalamus thalamus hippocampus parnassius
    archaeopterus nucleolus cauliculus floccus pilus uterus echinus
    euripus tragus antitragus famulus calamus subnucleus obelus fasciculus
    torus
""".split())

# -um words taking -a.
_UM_A = set("""
    bacterium datum medium erratum addendum corrigendum ovum stratum
    substratum superstratum curriculum memorandum agendum symposium
    millennium spectrum desideratum candelabrum maximum minimum optimum
    extremum momentum quantum labium capitulum operculum cilium flagellum
    septum scutum ischium ilium sacrum dorsum acetabulum hilum
    infundibulum frenulum frenum tergum pygidium sporangium gametangium
    antheridium archegonium basidium conidium ascidium mycelium epithelium
    endothelium mesothelium myocardium endocardium perineum endometrium
    myometrium pericarpium diverticulum haustellum hypogeum labrum velum
    vexillum phylum subphylum scholium trivium quadrivium principium
    spiculum speculum tympanum simulacrum sputum sudarium pudendum
    effluvium interstitium cingulum coagulum gluteum jugum sclerotium
    puparium paramecium plasmodium ostium omentum mendacium magisterium
    definiendum explanandum explicandum analysandum perisporium
    cotyledonum eluvium alluvium colluvium synsacrum manubrium mentum
    pinetum triclinium tepidarium caldarium frigidarium columbarium
    apodyterium impluvium cyanobacterium mycobacterium eubacterium
    archaebacterium enterobacterium clostridium pallium brachium
    epithalamium perithecium apothecium cleistothecium hymenium protonemum
    scutellum clitellum gonium ovarium ostracum rhytidium pterygium
    ommatidium nephridium osmeterium stragulum tentaculum subsellium
    pessum hibernaculum tenaculum retinaculum
""".split())

# -o words taking -es (others take -s).
_O_ES = set("""
    potato tomato hero echo veto torpedo embargo tornado volcano mosquito
    buffalo domino mango negro mulatto cargo go jingo no desperado
    superhero antihero undergo forego lingo bastinado outgo bravado bilbo
    peccadillo stucco farrago portico grotto vertigo dingo reecho fresco
""".split())

# Words in -man that are not compounds of "man" (or take -s).
_MAN_S = set("""
    human german roman shaman talisman ottoman caiman cayman norman
    brahman turkoman turcoman ataman hetman mussulman desman superhuman
    subhuman nonhuman inhuman prehuman protohuman dolman dragoman pac-man
    walkman ceriman soman toman saman daman leman roman-fleuve oman zaman
    aman hooman taliman mandaman ramman yataghan bhagaman
""".split())

# Irregular last elements of solid compounds, longest first.
_FINALS = [
    ("grandchild", "grandchildren"), ("child", "children"),
    ("person", "people"), ("tooth", "teeth"), ("foot", "feet"),
    ("goose", "geese"), ("mouse", "mice"), ("louse", "lice"),
    ("wife", "wives"), ("knife", "knives"), ("life", "lives"),
    ("leaf", "leaves"), ("loaf", "loaves"), ("sheaf", "sheaves"),
    ("shelf", "shelves"), ("wolf", "wolves"), ("thief", "thieves"),
    ("calf", "calves"), ("half", "halves"), ("self", "selves"),
    ("hoof", "hooves"), ("scarf", "scarves"), ("wharf", "wharves"),
    ("fish", "fish"), ("sheep", "sheep"), ("deer", "deer"),
    ("craft", "craft"), ("quiz", "quizzes"), ("bus", "buses"),
    ("vertebra", "vertebrae"), ("woman", "women"), ("man", "men"),
    ("penny", "pennies"), ("passerby", "passersby"), ("ox", "oxen"),
    ("hero", "heroes"), ("alga", "algae"),
    ("ware", "ware"), ("wear", "wear"), ("folk", "folk"),
    ("series", "series"), ("species", "species"),
    ("works", "works"), ("ics", "ics"),
    ("zoon", "zoa"), ("hedron", "hedra"), ("werewolf", "werewolves"),
    ("helix", "helices"), ("bacterium", "bacteria"),
    ("bacillus", "bacilli"), ("coccus", "cocci"),
    ("nucleus", "nuclei"), ("mycelium", "mycelia"),
    ("antenna", "antennae"), ("genus", "genera"),
]
# Words that merely look as if they ended in one of the above.
_FALSE_FINALS = set("""
    mongoose blouse belouse flouse beware aware unaware delouse box fox
    pox cox lox sox vox phlox equinox paradox orthodox heterodox mailbox
    detox xerox firebox aftershave handicraft arts-and-craft witchcraft
    statecraft handcraft stagecraft woodcraft needlecraft kraft
    priestcraft tradecraft bigfoot tenderfoot hotfoot flatfoot crowfoot
    incubus succubus rebus syllabus nimbus cumulonimbus rhombus thrombus
    columbus limbus globus colobus bulbus barbus choirbus norfolk suffolk
    swear ox sherwear lowlife picks basics comics critics topics
    stenograph shadoof kloof
""".split())
_FINAL_SPECIAL = {
    "bigfoot": "bigfoots", "tenderfoot": "tenderfoots",
    "flatfoot": "flatfoots", "crowfoot": "crowfoots", "hotfoot": "hotfoots",
    "behalf": "behalves", "bandersnatch": "bandersnatches",
    "loach": "loaches", "stomach": "stomachs", "monarch": "monarchs",
    "sassafras": "sassafrases",
}
_OX_OXEN = {"muskox", "musk-ox"}

# -ch pronounced /k/ (or Scottish /x/): plain -s.
_CH_K = re.compile(
    r"(?:(?<!o)och|mach|tech|bach|czech|eunuch|almanach|tych|cromlech|stich|"
    r"pentateuch|(?:mon|i|olig|hier|tetr|ex|hept|pent|an|aut|ethn|squire|nav|"
    r"dem|gyn|phyl|tox|en|ep|plut|men|top)arch)$")

# -sis words that do not follow -sis -> -ses; other -is words -> -ises.
_IS_ES = re.compile(r"(?:sis|xis|testis|ptysis)$")

_PREPOSITIONS = set("""
    about against before of in at on to by for from with without under over de du des del della
    la à a-la up down off out and or
""".split())
# Hyphen compounds whose last word is a particle: pluralise as a unit,
# unless the first word is an agent noun (runner-up, passer-by).
_PARTICLES = {"up", "down", "off", "out", "in", "on", "by", "over", "away",
              "back", "through", "around", "together", "between", "upon"}
_AGENTS = {"passer", "runner", "hanger", "looker", "listener", "caller",
           "stander", "filler", "picker", "summer", "tryer", "washer"}
_NUMBERS = set("one two three four five six seven eight nine ten".split())
_ELECT = {"elect", "designate", "general", "errant", "martial", "laureate",
          "apparent", "emeritus", "regnant"}


def _by_rule(w):
    """Plural of a single solid word by spelling."""
    if len(w) == 1:
        return w + "'s"
    # Latin and Greek classes
    if w in _US_I:
        return w[:-2] + "i"
    if w in _UM_A:
        return w[:-2] + "a"
    if w in _O_ES:
        return w + "es"
    if w.endswith("eau"):
        return w + "x"
    if w.endswith("itis"):
        return w[:-2] + "ides"
    if _IS_ES.search(w):
        return w[:-2] + "es"
    if w.endswith("ese") and len(w) > 6 and w not in ("diocese", "archdiocese", "obese"):
        return w + "s" if w.endswith("eese") else w
    # Sibilants
    if w.endswith("ch"):
        return w + ("s" if _CH_K.search(w) else "es")
    if w.endswith("z"):
        if re.search(r"[^aeiou][aeiou]z$", w) and len(w) <= 4:
            return w + "zes"
        return w + "es"
    if w.endswith(("s", "x", "sh")):
        return w + "es"
    if w.endswith("quy"):
        return w[:-1] + "ies"
    if re.search(r"[^aeiou]y$", w):
        return w[:-1] + "ies"
    return w + "s"


def _solid(w):
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w in _FINAL_SPECIAL:
        return _FINAL_SPECIAL[w]
    if w in _UNCHANGED:
        return w
    if w in _MAN_S:
        return w + "s"
    if w not in _FALSE_FINALS:
        for end, plural in _FINALS:
            if w.endswith(end) and (len(w) >= len(end) + 2 or w == end):
                if end == "ox" and w not in _OX_OXEN:
                    continue
                if end == "man" and w.endswith("human"):
                    return w + "s"
                if end == "bus" and not re.search(
                        r"(?:mini|omni|trolley|motor|auto|micro|air|"
                        r"school|post|water|rail|bi)bus$", w):
                    continue
                return w[:-len(end)] + plural
    return _by_rule(w)


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    w = word.strip()
    if not w:
        return word
    if w in _PHRASES:
        return _PHRASES[w]
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w in _UNCHANGED:
        return w
    spaced = w.replace("-", " ")
    if "-" in w and spaced in _PHRASES and spaced.count(" ") == w.count("-"):
        return _PHRASES[spaced].replace(" ", "-")
    unhyphened = w.replace(" ", "-")
    if " " in w and unhyphened in _IRREGULAR:
        return _IRREGULAR[unhyphened].replace("-", " ")

    parts = re.split(r"([ -])", w)
    if len(parts) > 1 and all(parts[::2]):
        words = parts[::2]
        # man/woman + noun: both parts change (woman doctor)
        if (len(words) == 2 and words[0] in ("man", "woman")
                and words[1] in ("servant", "doctor", "driver", "priest",
                                 "writer", "teacher")):
            if words[0] == "woman" or words[1] == "servant":
                return _solid(words[0]) + parts[1] + _solid(words[1])
        if words[-1] in _ELECT and len(words) == 2 \
                and words[0] not in ("major", "brigadier", "lieutenant"):
            return _solid(words[0]) + parts[1] + words[1]
        if len(words) == 2 and words[1] in _PARTICLES:
            if words[0] in _AGENTS:
                return _solid(words[0]) + parts[1] + words[1]
            return parts[0] + parts[1] + _by_rule(words[1])
        # noun + preposition + ...: mother-in-law, editor in chief
        if len(words) >= 3 and words[1] in _PREPOSITIONS \
                and words[1] not in ("and", "or", "up", "down", "off", "out") \
                and words[0] not in _NUMBERS:
            return _solid(words[0]) + "".join(parts[1:])
        return "".join(parts[:-1]) + _solid(words[-1])
    return _solid(w)
