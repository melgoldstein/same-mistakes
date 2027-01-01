"""English noun pluralisation: pluralize(word) -> plural of a singular noun."""

import re


def _pairs(text):
    items = text.split()
    return dict(zip(items[::2], items[1::2]))


# Whole-word irregulars (also used for the last part of hyphenated/spaced words).
_IRREGULAR = _pairs("""
ox oxen muskox muskoxen aurochs aurochs die dice person people brother brothers penny pennies
quiz quizzes whiz whizzes wiz wizzes fez fezzes biz bizzes showbiz showbizzes
topaz topazes quartz quartzes waltz waltzes
cherub cherubs seraph seraphim kibbutz kibbutzim moshav moshavim goy goyim
mitzvah mitzvot sabra sabras matzo matzos golem golems
genus genera opus opuses magnum-opus magna-opera corpus corpora viscus viscera
ulcus ulcera glomus glomera tempus tempora subgenus subgenera onus onuses
genie genies stigma stigmata stoma stomata schema schemata lemma lemmas dogma dogmas
trauma traumas enigma enigmas miasma miasmas magma magmas soma somata zygoma zygomata
gumma gummas trachoma trachomas dilemma dilemmas drama dramas
blastema blastemata scotoma scotomata chiasma chiasmata
passerby passersby passer-by passers-by hanger-on hangers-on looker-on lookers-on onlooker onlookers
runner-up runners-up listener-in listeners-in summing-up summings-up
whipper-in whippers-in filler-in fillers-in washer-up washers-up
court-martial courts-martial notary-public notaries-public
cul-de-sac cul-de-sacs forget-me-not forget-me-nots jack-in-the-box jack-in-the-boxes
jack-in-the-pulpit jack-in-the-pulpits love-in-a-mist love-in-a-mists
will-o'-the-wisp will-o'-the-wisps jack-o'-lantern jack-o'-lanterns o'clock o'clock
good-for-nothing good-for-nothings ne'er-do-well ne'er-do-wells
johnny-come-lately johnny-come-latelies stick-in-the-mud stick-in-the-muds
tete-a-tete tete-a-tetes pied-a-terre pieds-a-terre vis-a-vis vis-a-vis
hand-me-down hand-me-downs merry-go-round merry-go-rounds
bride-to-be brides-to-be mother-to-be mothers-to-be father-to-be fathers-to-be
get-together get-togethers know-it-all know-it-alls
aide-de-camp aides-de-camp aide-memoire aides-memoire
agent-provocateur agents-provocateurs femme-fatale femmes-fatales
bete-noire betes-noires coup-d'etat coups-d'etat objet-d'art objets-d'art
hors-d'oeuvre hors-d'oeuvres nom-de-plume noms-de-plume nom-de-guerre noms-de-guerre
enfant-terrible enfants-terribles cause-celebre causes-celebres
grand-prix grands-prix fait-accompli faits-accomplis
prima-donna prima-donnas alter-ego alter-egos
manservant menservants womanservant womenservants
mister messrs monsieur messieurs madame mesdames mademoiselle mesdemoiselles
monseigneur messeigneurs gentilhomme gentilshommes
signor signori signora signore signorina signorine
gentleman gentlemen
this these that those i we he they she they it they is are was were has have
myself ourselves yourself yourselves himself themselves herself themselves itself themselves
oneself oneselves my our his their her their its their
graffito graffiti paparazzo paparazzi virtuoso virtuosos libretto librettos
tempo tempos concerto concertos soprano sopranos castrato castrati
mafioso mafiosi cognoscente cognoscenti dilettante dilettantes literato literati illuminato illuminati
carabiniere carabinieri condottiere condottieri putto putti spaghetto spaghetti
panino panini biscotto biscotti zucchino zucchini raviolo ravioli gnocco gnocchi
cannolo cannoli crostino crostini lazzarone lazzaroni palazzo palazzi
intermezzo intermezzi scherzo scherzos cicerone ciceroni
ripieno ripieni amoretto amoretti bambino bambinos
lira lire scudo scudi soldo soldi zloty zlotys baiocco baiocchi centesimo centesimi
krone kroner krona kronor eyrir aurar ore ore markka markkaa pfennig pfennigs
groschen groschen loti maloti sente lisente kobo kobo lev leva stotinka stotinki
lat lats litas litai kwacha kwacha baht baht yen yen yuan yuan won won renminbi renminbi
rand rand sen sen satang satang tala tala leu lei ban bani
matryoshka matryoshkas oblast oblasts
blin blini pirog pirogi pierogi pierogi
kolkhoz kolkhozes sovkhoz sovkhozes inuk inuit
landsman landsmen talisman talismans
lied lieder festschrift festschriften gestalt gestalten
ubermensch ubermenschen wunderkind wunderkinder kindergarten kindergartens
weltanschauung weltanschauungen auslander auslander
fuehrer fuehrers doppelganger doppelgangers rottweiler rottweilers
ephemeris ephemerides iris irises clitoris clitorises epididymis epididymides
ephemeron ephemera apsis apsides cantharis cantharides chrysalis chrysalises proboscis proboscises
glottis glottises epiglottis epiglottises pelvis pelvises penis penises
tennis tennis trellis trellises portcullis portcullises metropolis metropolises
necropolis necropolises acropolis acropolises megalopolis megalopolises cosmopolis cosmopolises
mantis mantises marquis marquises ibis ibises cannabis cannabises
clematis clematises tigris tigrises bis bises brewis brewises
orchis orchises arthritis arthritides iritis iritides hepatitis hepatitides
meningitis meningitides dermatitis dermatitides
bronchitis bronchitides kris krises loris lorises coreopsis coreopsis
pubis pubes cutis cutes unguis ungues canis canes
ambergris ambergris verdigris verdigrises debris debris
chassis chassis precis precis
bus buses minibus minibuses omnibus omnibuses trolleybus trolleybuses
gas gases biogas biogases yes yeses plus pluses surplus surpluses
canvas canvases atlas atlases bias biases alias aliases pancreas pancreases
christmas christmases pyjamas pyjamas pajamas pajamas
lens lenses summons summonses
rhinoceros rhinoceroses pathos pathoses cosmos cosmoses asbestos asbestoses
albatross albatrosses thermos thermoses
rhinos rhinos os ossa epos eposes tripos triposes
atlantes atlantes caryatid caryatids
femur femurs
caput capita occiput occiputs sinciput sinciputs
ovum ova corpus-luteum corpora-lutea
larynx larynges pharynx pharynges syrinx syringes phalanx phalanges
sphinx sphinxes lynx lynxes jinx jinxes minx minxes meninx meninges salpinx salpinges
coccyx coccyges calyx calyces calx calces bombyx bombyxes oryx oryxes pyx pyxes onyx onyxes styx styxes
archaeopteryx archaeopteryxes sardonyx sardonyxes
crux cruxes lux luxes flux fluxes nux nuces
tableau tableaux
faux-pas faux-pas pas pas bourgeois bourgeois patois patois chamois chamois
rendezvous rendezvous corps corps
sou sous bijou bijoux caillou cailloux chou choux
beau beaux trousseau trousseaux
roman-a-clef romans-a-clef
ides ides
imago imagines virago viragoes lumbago lumbagos cargo cargoes embargo embargoes
farrago farragoes
testis testes
vas vasa mas mas
paterfamilias patresfamilias materfamilias matresfamilias
locus-classicus loci-classici
cyclops cyclopes biceps biceps triceps triceps quadriceps quadriceps forceps forceps
anthropos anthropoi topos topoi logos logoi kudos kudos hoi hoi
kouros kouroi kore korai polis poleis tholos tholoi
nemesis nemeses
mongoose mongooses
staff staffs quarterstaff quarterstaves flagstaff flagstaffs distaff distaffs
stave staves
turf turfs dwarf dwarves scarf scarves wharf wharves hoof hooves roof roofs
kerchief kerchiefs handkerchief handkerchiefs
beef beefs still-life still-lifes lowlife lowlifes
tenderfoot tenderfoots bigfoot bigfoots flatfoot flatfoots pussyfoot pussyfoots
crowfoot crowfoots goosefoot goosefoots
sabertooth sabertooths bluetooth bluetooths
eyetooth eyeteeth
titmouse titmice dormouse dormice
soliloquy soliloquies colloquy colloquies obloquy obloquies obsequy obsequies
guy guys
taxi taxis alibi alibis ski skis
alga algae larva larvae antenna antennae vertebra vertebrae formula formulas nebula nebulae
alumna alumnae pupa pupae persona personas amoeba amoebas
minutia minutiae lacuna lacunae
aqua aquas
emphasis emphases
talus tali
sweetie-pie sweetie-pies
magus magi
djinni djinn jinni jinn
fellah fellahin mujahid mujahideen talib taliban
sharif sharifs hadith hadiths
bedouin bedouin
cassis cassis chairperson chairpersons incus incudes
cat-o'-nine-tails cat-o'-nine-tails stay-at-home stay-at-homes free-for-all free-for-alls
out-of-towner out-of-towners one-on-one one-on-ones
""")
_IRREGULAR.update({
    "château": "châteaux", "gâteau": "gâteaux", "bête noire": "bêtes noires",
    "matzoh": "matzohs", "shaman": "shamans",
    "chargé d'affaires": "chargés d'affaires", "charge d'affaires": "charges d'affaires",
    "né": "nés", "deus ex machina": "dei ex machina",
    "maître d'": "maître d's", "maitre d'": "maitre d's",
    "vol-au-vent": "vol-au-vents", "bon mot": "bons mots",
    "bon vivant": "bons vivants", "bon-vivant": "bons-vivants",
    "nouveau riche": "nouveaux riches", "eau de cologne": "eaux de cologne",
    "cri de coeur": "cris de coeur", "folie a deux": "folies a deux",
    "tour de force": "tours de force", "coup de grace": "coups de grace",
    "coup": "coups", "carte blanche": "cartes blanches",
    "beau geste": "beaux gestes", "beau ideal": "beau ideals",
    "beau monde": "beau mondes", "film noir": "films noirs",
    "hapax legomenon": "hapax legomena", "hapax": "hapaxes",
    "vade mecum": "vade mecums", "vade-mecum": "vade-mecums",
    "curriculum vitae": "curricula vitae", "modus operandi": "modi operandi",
    "modus vivendi": "modi vivendi", "terminus ante quem": "termini ante quem",
    "lapsus linguae": "lapsus linguae", "lapsus": "lapsus",
    "casus belli": "casus belli", "homo sapiens": "homo sapiens",
    "rara avis": "rarae aves", "lingua franca": "lingua francas",
    "terra incognita": "terrae incognitae", "tabula rasa": "tabulae rasae",
    "persona non grata": "personae non gratae", "camera obscura": "camera obscuras",
    "aurora borealis": "aurorae boreales", "corpus delicti": "corpora delicti",
    "corpus callosum": "corpora callosa", "membrum virile": "membra virilia",
    "quid pro quo": "quid pro quos", "status quo": "status quos",
    "pro rata": "pro ratas", "non sequitur": "non sequiturs",
    "ignis fatuus": "ignes fatui", "vox populi": "voces populi", "vox": "voces",
    "novus homo": "novi homines", "prima facie": "prima facies",
    "optimum": "optima", "man-of-war": "men-of-war", "man-o'-war": "men-o'-war",
    "major general": "major generals",
})

# Nouns whose plural equals the singular.
_SAME = set("""
sheep bighorn deer reindeer moose elk swine bison grouse quail plaice shrimp squid salmon trout cod carp
pike perch bass mackerel haddock halibut hake herring tuna tench turbot bream roach
wapiti caribou eland fish krill kine cattle bream dace whiting mullet pollock sturgeon barbel
chub grayling smelt snapper walleye menhaden brill gar hoki tilapia barramundi
aircraft spacecraft hovercraft watercraft rotorcraft
series species subspecies means headquarters crossroads barracks gallows shambles
innings works gasworks waterworks steelworks ironworks brickworks glassworks fireworks
offspring counsel dice pence hertz kilohertz megahertz gigahertz
siemens swiss chinese japanese portuguese vietnamese burmese maltese taiwanese lebanese sudanese
senegalese congolese cantonese javanese balinese nepalese siamese pekinese pekingese sinhalese milanese
viennese genoese bengalese sioux iroquois
scissors trousers pants shorts jeans tights leggings glasses spectacles binoculars goggles
pliers tweezers shears tongs clippers knickers briefs overalls dungarees slacks breeches
clothes thanks congratulations remains riches belongings surroundings earnings savings
outskirts premises proceeds goods amends annals alms doldrums smithereens
mathematics physics economics politics statistics athletics gymnastics linguistics ethics
acoustics aerobics electronics genetics mechanics robotics thermodynamics optics phonetics
semantics pragmatics obstetrics pediatrics aesthetics hysterics logistics ballistics
measles mumps rabies rickets shingles herpes diabetes scabies caries hives
billiards dominoes darts draughts molasses
news information equipment rice money luggage baggage furniture homework housework
wildlife knowledge advice evidence software hardware firmware shareware malware freeware spyware
music traffic electricity garbage rubbish trash mankind humankind womankind
police people livestock poultry vermin
progress research happiness sadness weather scenery machinery jewelry jewellery
cutlery stationery wheat
luck cash broccoli macaroni spaghetti vermicelli
chess golf tennis soccer hockey
sunshine moonlight wealth health education laughter leisure lightning
courage honesty patience violence chaos bravery anger
 rubble feedback nonsense underwear
pyrites isosceles contretemps apropos
sweepstakes undies whereabouts
faux-pas chassis corps rendezvous
samurai maori inuit sashimi sushi tofu
 bellows
 blues
diabetes kudos

plankton manna
""".split())

# Suffix (closed compounds) replacements; only when a plausible stem precedes.
_COMPOUND = [
    ("woman", "women"), ("child", "children"), ("tooth", "teeth"),
    ("foot", "feet"), ("goose", "geese"), ("mouse", "mice"), ("louse", "lice"),
    ("wife", "wives"), ("knife", "knives"), ("life", "lives"),
    ("leaf", "leaves"), ("loaf", "loaves"), ("half", "halves"), ("calf", "calves"),
    ("shelf", "shelves"), ("self", "selves"), ("thief", "thieves"),
    ("wolf", "wolves"), ("sheaf", "sheaves"), ("hoof", "hooves"),
    ("wharf", "wharves"), ("scarf", "scarves"), ("dwarf", "dwarves"),
    ("quiz", "quizzes"), ("person", "people"), ("penny", "pennies"),
    ("sheep", "sheep"), ("fish", "fish"), ("deer", "deer"),
    ("craft", "craft"), ("works", "works"), ("ware", "ware"),
    ("bus", "buses"), ("gas", "gases"), ("lens", "lenses"), ("staff", "staffs"),
]
# Words that merely end like one of the above.
_COMPOUND_NO = set("""
belief relief disbelief delouse blouse
person craft handicraft witchcraft statecraft stagecraft needlecraft priestcraft woodcraft bushcraft
spouse grouse incubus succubus syllabus rebus nimbus thrombus colobus bulbus rhombus
 columbus abacus cumulonimbus limbus arquebus harquebus choriambus trochanter
beware ware delaware vargas degas las-vegas
""".split())

# -man words that are not compounds of "man".
_MANS = set("""
human superhuman subhuman nonhuman prehuman roman german norman ottoman caiman cayman talisman
shaman hetman ataman mussulman musselman turkoman turcoman brahman desman dolman dragoman hanuman
 toman ceriman saman soman leman coloman firman farman ottoman zaman yataghan
walkman discman pacman pullman
""".split())

_FVES = set("elf calf half leaf loaf self sheaf shelf thief wolf knife wife life "
            "hoof scarf wharf dwarf beeve".split())

_O_ES = set("""
echo hero potato tomato torpedo veto embargo cargo mosquito buffalo domino mango volcano tornado
negro mulatto desperado jingo dingo lingo go no superhero antihero
bastinado buffalo farrago virago peccadillo
 grotto portico stucco dado
vertigo undergo forego outgo
 re-echo reecho mosquito renegado bubo magnifico
""".split())

_UM_A = set("""
addendum agendum bacterium corrigendum datum desideratum erratum medium millennium
ovum stratum substratum superstratum symposium memorandum curriculum spectrum
maximum minimum optimum extremum momentum quantum phylum subphylum cilium flagellum
labium labrum septum sputum
bacillum epithelium endothelium mycelium sporangium gametangium ischium ilium
candelabrum dictum effluvium honorarium
 consortium trivium quadrivium ovarium paramecium
 simulacrum velum operculum reticulum diverticulum
capitulum tuberculum frenulum frenum hilum hyphomycetium perineum peritoneum
prothallium pericardium endocardium myocardium periosteum ganglium speculum
acetabulum infundibulum vestibulum coagulum scutum sclerotium
haustorium antheridium archegonium ascidium basidium conidium pycnidium perithecium apothecium
oogonium spermatogonium nephridium ommatidium osmeterium pygidium gonidium
antependium scholium
 vivarium columbarium herbarium sudarium caldarium frigidarium tepidarium

hypogeum duodenum jejunum omentum tegmentum integumentum mentum indumentum
residuum continuum praesidium triclinium impluvium atriolum
pilum vexillum sigillum labarum aerarium ostium brachium manubrium tentaculum vibraculum
vinculum subiculum cingulum jugulum notandum explanandum
definiendum ovulum novum propylaeum triforium
""".split())

_US_I = set("""
alumnus bacillus cactus focus fungus locus nucleus radius stimulus syllabus terminus thesaurus
torus tumulus villus succubus incubus magus modulus
cumulus sarcophagus esophagus oesophagus thrombus embolus humerus gladiolus
 homunculus bronchus streptococcus staphylococcus pneumococcus gonococcus meningococcus
enterococcus diplococcus coccus lactobacillus obelus limbus colossus tarsus metatarsus
carpus metacarpus nucleolus annulus canaliculus fasciculus funiculus gyrus sulcus
hypothalamus thalamus hippocampus ramus scirrhus strobilus stratus cirrus altocumulus
cumulonimbus stratocumulus cirrocumulus altostratus nimbostratus cirrostratus
acinus alveolus malleus meniscus
 papyrus polypus dracunculus
cippus denarius sestertius aureus solidus emeritus hamulus loculus
nidus oculus peduculus pediculus pilus pylorus sacculus utriculus
 simulus tophus trochilus truncus ventriculus
calcaneus astragalus digitus naevus nevus tragus antitragus
 thallus
 legatus baculus discobolus

""".split())

_A_AE = set("""
alga alumna antenna larva pupa vertebra lacuna minutia supernova nova
macula fibula tibia scapula patella papilla maxilla mandibula axilla
fovea bursa bulla ampulla lamina lamella fossa costa
exuvia faveola gemma glabella hypha intima lingula lunula nympha
palea pinna pinnula planula plica radula ruga
seta spicula squama striga stria tegula theca trachea trabecula tunica
ungula valvula vena vesica vibrissa vita zona zoaea

 cupula blastula gastrula morula tessera
faecula facula fimbria galea notula nubecula
 scoria sequela stela tabula taenia
 zoea ala ancilla arista
cypsela gena gula hydrula lorica mamma mammilla micella
 ocrea pleura
 siliqua
 chaeta actinula coxa cuticula
 foveola
""".split())

_IX_ICES = _pairs("""
index indices vertex vertices matrix matrices appendix appendices codex codices vortex vortices
cortex cortices apex apices helix helices radix radices cervix cervices ibex ibexes
cicatrix cicatrices directrix directrices dominatrix dominatrices executrix executrices
testatrix testatrices administratrix administratrices aviatrix aviatrices varix varices
calix calices fornix fornices simplex simplices multiplex multiplexes complex complexes
caudex caudices pontifex pontifices haruspex haruspices auspex auspices murex murices
ilex ilexes latex latices silex silexes vibex vibices spadix spadices separatrix separatrices
subindex subindices bisectrix bisectrices generatrix generatrices podex podices
cimex cimices culex culices pollex pollices carnifex carnifices obex obices
rectrix rectrices remex remiges tortrix tortrices tectrix tectrices hallux halluces
submatrix submatrices neocortex neocortices rumex rumexes
judex judices artifex artifices frutex frutices scolex scolices thorax thoraces anthrax anthraces
hyrax hyraxes borax boraxes climax climaxes pneumothorax pneumothoraces
mediatrix mediatrices inheritrix inheritrices
prosecutrix prosecutrices janitrix janitrices
""")

_ON_A = set("""
phenomenon epiphenomenon criterion automaton ganglion prolegomenon noumenon asyndeton polyhedron organon taxon mitochondrion oxymoron spermatozoon protozoon metazoon
entozoon epizoon bryozoon zoon perihelion aphelion polysyndeton anacoluthon
hendiadyon parhelion plastochondrion anthelion
 etymon stasimon acroterion sporozoon hematozoon phenomenom legomenon paralipomenon
chondrion eidolon hypogeion propylon ephemeron
""".split())

_EAU = set("""
 beau chateau gateau tableau trousseau bandeau rouleau portmanteau morceau
flambeau jambeau manteau rondeau nouveau bateau batteau
fricandeau eau couteau bordereau
""".split())

# -ch pronounced /k/.
_CH_K = set("""
stomach monarch matriarch patriarch eunuch epoch loch tech biotech oligarch
czech mach bach pibroch tetrarch hierarch heresiarch exarch squirearch
diptych triptych polyptych pentateuch cromlech hipparch ethnarch nomarch
almanach sumach moloch lakh high-tech fintech edtech ich plutarch
""".split())

# "noun + modifier" compounds, where the first word is the head.
_POSTPOSED = set("""
 martial royal errant emeritus laureate elect designate apparent presumptive
 extraordinary plenipotentiary regnant politic militant
""".split())
_HEAD_PREP = set("in-law of de du to by at for on under from with upon".split())
_PARTICLES = set("up down out off in on over away back through by around about together along "
                 "under after".split())
_NOT_AGENT = set("""
over under never after counter cover power order layer water butter
""".split())
_FULL_PHRASES = {
    "attorney general": "attorneys general", "solicitor general": "solicitors general",
    "governor general": "governors general", "secretary general": "secretaries general",
    "postmaster general": "postmasters general", "surgeon general": "surgeons general",
    "inspector general": "inspectors general", "auditor general": "auditors general",
    "director general": "directors general", "consul general": "consuls general",
    "adjutant general": "adjutants general", "comptroller general": "comptrollers general",
    "paymaster general": "paymasters general", "notary public": "notaries public",
    "battle royal": "battles royal", "battle royale": "battles royale",
    "time immemorial": "times immemorial", "god forbid": "god forbids",
    "queen consort": "queens consort", "prince consort": "princes consort",
    "sergeant major": "sergeants major", "chaise longue": "chaises longues",
    "body politic": "bodies politic", "editor in chief": "editors in chief",
    "commander in chief": "commanders in chief", "lord lieutenant": "lords lieutenant",
    "postmortem": "postmortems", "knight templar": "knights templar",
    "heir apparent": "heirs apparent", "letter patent": "letters patent",
}

_COMPOUND_HEADS = set("man woman".split())


def pluralize(word):
    """Return the plural of an English singular noun."""
    core = word.strip()
    if not core:
        return word
    low = core.lower()
    if low == core:
        return _phrase(core)
    out = _phrase(low)
    if core.isupper() and len(core) > 1:
        return core + "s" if len(core) <= 4 else out.upper()
    if core[0].isupper():
        return out[0].upper() + out[1:]
    return out


def _phrase(w):
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w in _FULL_PHRASES:
        return _FULL_PHRASES[w]
    if w in _SAME:
        return w
    parts = re.split(r"([ -])", w)
    if len(parts) < 3 or not parts[0] or not parts[-1]:
        return _single(w)
    # The same expression, written with the other separator.
    sep = parts[1]
    for alt in (w.replace("-", " "), w.replace(" ", "-")):
        for table in (_FULL_PHRASES, _IRREGULAR):
            if alt in table:
                res = table[alt]
                return res.replace(" ", "-") if sep == "-" else res.replace("-", " ")
    words = parts[::2]
    first, last = words[0], words[-1]

    def head_first():
        return _single(first) + w[len(first):]

    if len(words) >= 3:
        if words[1] in _HEAD_PREP or (words[1] == "in" and last in ("law", "chief", "waiting",
                                      "residence", "arms", "charge", "command", "training", "one", "law")):
            return head_first()
        # e.g. "second lieutenant of marines", "great-uncle-in-law"
        if "of" in words[2:-1] or words[-2:] == ["in", "law"]:
            i = words.index("of") if "of" in words else len(words) - 2
            words_out = parts[:]
            words_out[2 * (i - 1)] = _single(words[i - 1])
            return "".join(words_out)
    elif last in _POSTPOSED:
        return head_first()
    elif sep == "-" and last in _PARTICLES:
        # passer-by, hanger-on -> agent noun is the head; push-up, take-off are not
        if first.endswith("er") and first not in _NOT_AGENT and last in ("by", "on", "up", "in", "out", "off"):
            return head_first()
        return w + "s"
    elif first in _COMPOUND_HEADS and last in ("servant", "doctor", "driver") and first == "woman":
        return "women" + sep + _single(last)
    return w[:len(w) - len(last)] + _single(last)


def _single(w):
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w in _SAME:
        return w
    if w in _IX_ICES:
        return _IX_ICES[w]
    if not w[-1].isalpha():
        return w + ("s" if w[-1].isdigit() or w[-1] == "." else "'s")
    if len(w) == 1:
        return w + "'s"

    if w not in _COMPOUND_NO:
        for end, plural in _COMPOUND:
            if w.endswith(end) and (w == end or len(w) - len(end) >= 2):
                return w[:-len(end)] + plural
    if w.endswith("man"):
        return w + "s" if w in _MANS else w[:-3] + "men"
    if w in _FVES:
        return (w[:-2] if w.endswith("fe") else w[:-1]) + "ves"

    if w in _US_I:
        return w[:-2] + "i"
    if w in _UM_A:
        return w[:-2] + "a"
    if w in _ON_A:
        return w[:-2] + "a"
    if w in _A_AE:
        return w + "e"
    if w in _EAU:
        return w + "x"
    if w in _O_ES:
        return w + "es"

    if w.endswith("itis"):
        return w[:-2] + "ides"
    if w.endswith(("sis", "xis")):
        return w[:-2] + "es"
    if w.endswith("zoon"):
        return w[:-2] + "a"
    if w.endswith("coccus") or w.endswith("bacillus"):
        return w[:-2] + "i"
    if re.search(r"[^aeiou]z$|zz$|tz$", w):
        return w + "es"
    if w.endswith("z"):
        return w + ("zes" if re.search(r"[^aeiou][aeiou]z$", w) and len(w) <= 4 else "es")
    if w.endswith("ch"):
        return w + ("s" if w in _CH_K or w.endswith(("arch", "ptych")) and
                    w not in ("arch", "march", "starch", "larch", "search", "research",
                              "overarch", "countermarch", "cornstarch", "parch")
                    else "es")
    if w.endswith(("s", "x", "sh")):
        return w + "es"
    if w.endswith("y") and (len(w) < 2 or w[-2] not in "aeiou" or w.endswith("quy")):
        return w[:-1] + "ies"
    return w + "s"
