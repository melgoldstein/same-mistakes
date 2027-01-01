"""English noun pluralisation: pluralize(word) -> plural form.

Where a noun has several accepted plurals, the one most usual in general
modern English is returned (octopuses, cacti, formulas, criteria).
"""

import re


def _pairs(text):
    items = text.split()
    return dict(zip(items[::2], items[1::2]))


# Whole-word irregulars (not applied to longer words that end the same way).
_IRREGULAR = _pairs("""
ox oxen  person people  die dice  penny pennies  brother brothers
goose geese  man men  woman women  human humans  elf elves  dwarf dwarves
scarf scarves  wharf wharves  hoof hooves  beef beefs  staff staffs
turf turfs  oaf oafs  sheaf sheaves  beeves beeves  wolf wolves
quiz quizzes  whiz whizzes  whizz whizzes  fez fezzes  biz bizzes
yes yeses  gas gases  bus buses  plus pluses  bias biases  pus pus
minibus minibuses  trolleybus trolleybuses  omnibus omnibuses
biogas biogases  sis sises
this these  that those  i we  he they  she they  it they  me us
myself ourselves  yourself yourselves  himself themselves
herself themselves  itself themselves  oneself oneselves
is are  was were  has have
genus genera  opus opuses  corpus corpora  viscus viscera  magnum magnums
genie genies  djinni djinn  jinni jinn  jinnee jinn
seraph seraphim  cherub cherubs  kibbutz kibbutzim  goy goyim
mitzvah mitzvot  matzah matzot  matzo matzos  sefer sefarim
hasid hasidim  chasid chasidim  sephardi sephardim  ashkenazi ashkenazim
moshav moshavim  sabra sabras
graffito graffiti  paparazzo paparazzi  virtuoso virtuosos
libretto librettos  concerto concertos  tempo tempos  soprano sopranos
mafioso mafiosi  castrato castrati  cognoscente cognoscenti
dilettante dilettantes  literato literati  illuminato illuminati
panino panini  zucchino zucchini  raviolo ravioli  biscotto biscotti
cannolo cannoli  crostino crostini  spaghetto spaghetti  lazzarone lazzaroni
signora signore  signorina signorine  condottiere condottieri
carabiniere carabinieri  ripieno ripieni  concertino concertinos
lied lieder  leitmotiv leitmotivs  gestalt gestalten  blintz blintzes
festschrift festschriften  wunderkind wunderkinder  autobahn autobahns
land lands  krone kroner  ore ore  krona kronor  kroon krooni  markka markkaa
lira lire  zloty zlotys  penni pennia  stotinka stotinki  kopeck kopecks
lev leva  leu lei  loti maloti  sen sen  litas litai  lats lati
forint forints  koruna korunas  eyrir aurar  euro euros
dollar dollars  oblast oblasts  haler halers
stoma stomata  stigma stigmata  schema schemas  soma somas
bacterium bacteria  datum data  medium media
rhinoceros rhinoceroses  octopus octopuses  platypus platypuses
sphinx sphinxes  phalanx phalanges  larynx larynges  pharynx pharynges
syrinx syringes  meninx meninges  salpinx salpinges  coccyx coccyges
lynx lynxes  minx minxes  jinx jinxes
calyx calyces  calx calces  chalice chalices  radix radices
iris irises  ephemeris ephemerides  epididymis epididymides
glottis glottises  epiglottis epiglottises  clitoris clitorises
arthritis arthritides  proboscis proboscises  sphincter sphincters
chrysalis chrysalises  cantharis cantharides  aphis aphides
ascaris ascarides  caryatid caryatids  apsis apsides  periapsis periapsides
apoapsis apoapsides  hendiadys hendiadys
vas vasa  os ossa  crus crura  femur femurs  corps corps
glans glandes  lens lenses  mons montes  pons pontes  dens dentes
ens entia  sensorium sensoria  tempus tempora  mandamus mandamuses
atlas atlases  canvas canvases  pancreas pancreases  alias aliases
albatross albatrosses  isthmus isthmuses  abacus abacuses
cyclops cyclopes  biceps biceps  triceps triceps  quadriceps quadriceps
forceps forceps  caput capita  occiput occiputs  sinciput sinciputs
stamen stamens  foramen foramina  lumen lumens  numen numina
nomen nomina  cognomen cognomens  praenomen praenomina  agnomen agnomina
rumen rumens  cerumen cerumens  putamen putamina  tegmen tegmina
gravamen gravamina  duramen duramens  abdomen abdomens  examen examens
bijou bijoux  chou choux  caillou cailloux  joujou joujoux
monsieur messieurs  madame mesdames  mademoiselle mesdemoiselles
madam madams  milord milords  mister misters  mr messrs
oeil yeux  roman-fleuve romans-fleuves  feu feux
tableau tableaux  trousseau trousseaux  portmanteau portmanteaus
bureau bureaus  plateau plateaus  esau esaus
beau beaux  milieu milieus  adieu adieus  lieu lieus  purlieu purlieus
bayou bayous  landau landaus  noyau noyaux  aide-de-camp aides-de-camp
matrix matrices  vertex vertices  vortex vortices  apex apexes
index indices  appendix appendices  codex codices  cortex cortices
helix helices  directrix directrices  cicatrix cicatrices  varix varices
cervix cervixes  simplex simplices  caudex caudices  pontifex pontifices
vertix vertices  murex murices  silex silexes  pollex pollices
hallux halluces  cimex cimices  culex culices  ilex ilexes  latex latexes
imbrex imbrices  carnifex carnifices  spinifex spinifexes  fornix fornices
executrix executrices  dominatrix dominatrices  aviatrix aviatrices
testatrix testatrices  administratrix administratrices
bisectrix bisectrices  generatrix generatrices  mediatrix mediatrices
separatrix separatrices  prosecutrix prosecutrices  tortrix tortrices
quadratrix quadratrices  rectrix rectrices  tectrix tectrices
faux faux  crux cruxes  lux luxes  flux fluxes  lex leges  rex reges
nux nuces  fax faxes  thorax thoraxes  anthrax anthraces  borax boraxes
climax climaxes  hapax hapaxes  hyrax hyraxes  storax storaxes  pax paxes
chrysanthemum chrysanthemums  polyhedron polyhedra
talisman talismans  shaman shamans  ottoman ottomans  caiman caimans
cayman caymans  roman romans  norman normans  german germans  dolman dolmans
hetman hetmans  ataman atamans  brahman brahmans  dragoman dragomans
mussulman mussulmans  turcoman turcomans  turkoman turkomans
desman desmans  toman tomans  saman samans  soman somans  naman namans
daman damans  leman lemans  hanuman hanumans  ramman rammans  zaman zamans
pullman pullmans  walkman walkmans  bushman bushmen  mortman mortmans
ceriman cerimans  oman omans  yataghan yataghans  talaman talamans
musselman musselmans  subhuman subhumans  superhuman superhumans
nonhuman nonhumans  prehuman prehumans  protohuman protohumans
bookmaker bookmakers  mongoose mongooses  papoose papooses
blouse blouses  spouse spouses  grouse grouse  titmouse titmice
cloth cloths  belief beliefs
stomach stomachs  epoch epochs  eunuch eunuchs  loch lochs  czech czechs
tech techs  mach machs  bach bachs  pibroch pibrochs  almanach almanachs
lech leches  cromlech cromlechs  broch brochs  laich laichs  zilch zilches
triptych triptychs  diptych diptychs  polytych polytychs
polyptych polyptychs  tetraptych tetraptychs  pentateuch pentateuchs
mensch menschen  conch conches  moloch molochs  pentarch pentarchs
sumach sumachs  hipparch hipparchs  sassenach sassenachs
taj tajes  hajj hajjes  soliloquy soliloquies  colloquy colloquies
obloquy obloquies  obsequy obsequies  ventriloquy ventriloquies
money money  poultry poultry  attorney-general attorneys-general
court-martial courts-martial  courtmartial courtsmartial
passerby passersby  passer-by passers-by  hanger-on hangers-on
looker-on lookers-on  onlooker onlookers  runner-up runners-up
man-of-war men-of-war  jack-in-the-box jack-in-the-boxes
jack-o'-lantern jack-o'-lanterns  forget-me-not forget-me-nots
good-for-nothing good-for-nothings  ne'er-do-well ne'er-do-wells
stick-in-the-mud stick-in-the-muds  merry-go-round merry-go-rounds
will-o'-the-wisp will-o'-the-wisps  johnny-come-lately johnny-come-latelies
love-in-a-mist love-in-a-mists  bill-of-fare bills-of-fare
listener-in listeners-in  cul-de-sac cul-de-sacs  tete-a-tete tete-a-tetes
vis-a-vis vis-a-vis  bric-a-brac bric-a-brac  pied-a-terre pieds-a-terre
hors-d'oeuvre hors-d'oeuvres  coup-de-grace coups-de-grace
cartouche cartouches  poet-laureate poets-laureate
manservant menservants  gentleman-farmer gentlemen-farmers
spoonful spoonfuls  still-life still-lifes  lowlife lowlifes
tenderfoot tenderfoots  bigfoot bigfoots  sabertooth sabertooths
bluetooth bluetooths  eyetooth eyeteeth  flatfoot flatfoots
hotfoot hotfoots  pussyfoot pussyfoots  bleeding-tooth bleeding-tooths
dormouse dormice  delouse delouses  werewolf werewolves  aardwolf aardwolves
cookhouse cookhouses  flyleaf flyleaves  cloverleaf cloverleafs
ptarmigan ptarmigans  tarsus tarsi  auspice auspices
kine kine  cow cows  sow sows  alumna alumnae  emeritus emeriti  emerita emeritae
magus magi  coccus cocci  ovum ova  addendum addenda
trauma traumas  drama dramas  enigma enigmas  dogma dogmas  lemma lemmas
dilemma dilemmas  magma magmas  miasma miasmas  plasma plasmas
gumma gummata  zeugma zeugmas  zygoma zygomata  trema tremata
leiomyoma leiomyomas  condyloma condylomata  atheroma atheromas
prolegomenon prolegomena  numen numina  noumenon noumena
hypogeum hypogea  penis penises  pelvis pelvises  trellis trellises
marquis marquises  portcullis portcullises  mantis mantises  ibis ibises
tennis tennis  cannabis cannabises  metropolis metropolises
necropolis necropolises  acropolis acropolises  megalopolis megalopolises
cosmopolis cosmopolises  propolis propolises  brewis brewises
clematis clematises  amaryllis amaryllises  coreopsis coreopsises
bronchitis bronchitides  dais daises  oasis oases  kris krises  tigris tigrises
loris lorises  orris orrises  cutis cutes  verdigris verdigrises
ambergris ambergrises  arris arrises  haggis haggises  pubis pubes
tamis tamises  parvis parvises  cassis cassises  anis anises  bis bises
glacis glacis  chassis chassis  debris debris  rendezvous rendezvous
bourgeois bourgeois  patois patois  precis precis  chablis chablis
chamois chamois  sais saises  pastis pastises  basis bases  unguis ungues
testis testes  neurosis neuroses  axis axes  canis canes  aegis aegises
caddis caddises  kermis kermises
mavis mavises  parulis parulides  syphilis syphilises  tennis tennis
yogi yogis  taxi taxis  alkali alkalis  octopod octopods
inamorato inamoratos  inamorata inamoratas  pasta pastas
buffalo buffaloes  sheep sheep
talus tali  ziz zizzes  squiz squizzes  swiz swizzes  topaz topazes
showbiz showbizzes  hertz hertz  megahertz megahertz  kilohertz kilohertz
gigahertz gigahertz  quartz quartzes  waltz waltzes
soph sophs  sou sous  iamb iambs  lunatic lunatics
starets startsy  tsarevich tsareviches  matryoshka matryoshkas
kolkhoz kolkhozes  sovkhoz sovkhozes  inuk inuit  inukshuk inuksuit
mujahid mujahideen  fedayee fedayeen  talib taliban  alim ulema
bedouin bedouin  tuareg tuareg  fellah fellahin  haji hajis
rubai rubaiyat  hadith hadiths  pasha pashas  ushabti ushabtiu
poilu poilus  santo santos  shtetl shtetls  shtreimel shtreimels
bracero braceros  conquistador conquistadors  matador matadors
auto-da-fe autos-da-fe  auto-da-fé autos-da-fé  bateau bateaux
hidalgo hidalgos  lar lares  penates penates  pulse pulses
sal sals  paterfamilias patresfamilias  materfamilias matresfamilias
rara-avis rarae-aves  jus jura  ius iura  sui suis  genu genua  cornu cornua
aide-memoire aides-memoire  aide-mémoire aides-mémoire
agent-provocateur agents-provocateurs  femme femmes
imago imagines  virago viragos  cacoethes cacoethes  farrago farragoes
triton tritons  dado dadoes  by bys  standby standbys  flyby flybys  layby laybys
dice dice  handicraft handicrafts  lumpfish lumpfish  uterus uteruses
sylva sylvas  anthropos anthropoi  hoplite hoplites
topos topoi  kouros kouroi  kore korai  omphalos omphaloi  logos logoi
mythos mythoi  pathos pathoses  ethos ethoses  cosmos cosmoses
nomos nomoi  tholos tholoi  pithos pithoi  lekythos lekythoi  oikos oikoi
daimon daimones  hetaira hetairai  polis poleis  stele stelae
epos eposes  eidos eide  telos teloi  melos mele  chaos chaoses
charisma charismata  dreadnought dreadnoughts  hippocampus hippocampi
mythomania mythomanias  sastruga sastrugi  zastruga zastrugi
beastie beasties  schtick schticks  tornado tornadoes
hypha hyphae  bona-fide bona-fides  ptosis ptoses  slough sloughs
aircraftman aircraftmen  dozen dozens  iter itinera  vis vires
quid quid  alga algae  slipper slippers  pease peas
cwm cwms  wife wives  housewife housewives
nemesis nemeses  mythopoesis mythopoeses  sassafras sassafrases
madras madrases  pampas pampas  christmas christmases  pyjamas pyjamas
""")

# Compounds whose last element is irregular: matched as an ending.
_ENDINGS = _pairs("""
child children  foot feet  tooth teeth  person people  mouse mice
louse lice  penny pence  woman women
wife wives  midlife midlives  life lives  knife knives  leaf leaves
loaf loaves  half halves  calf calves  shelf shelves  self selves
wolf wolves  thief thieves  hoof hooves  sheaf sheaves
quiz quizzes
eau eaux  werewolf werewolves  goosefoot goosefoots
bacterium bacteria  phenomenon phenomena  criterion criteria
hedron hedra  ganglion ganglia  automaton automata  spermatozoon spermatozoa
zoon zoa  mitochondrion mitochondria  chondrion chondria
stylopodium stylopodia  vertebra vertebrae  medusa medusae
larva larvae  nucleus nuclei  bacillus bacilli  coccus cocci
fungus fungi  thrombus thrombi  gyrus gyri  sulcus sulci
genesis geneses  corpus corpora
""")

_UNCHANGED = set("""
sheep deer moose elk swine bison salmon trout cod carp pike squid shrimp
grouse plaice halibut mackerel tuna haddock hake whiting turbot
bream tench bass
offspring series species aircraft spacecraft hovercraft watercraft
means headquarters crossroads barracks gallows shambles kudos innings
bellows sweepstakes mews gasworks waterworks steelworks ironworks brickworks
glassworks saltworks printworks works woodworks fireworks dregs
scissors trousers pants shorts jeans tights pliers tweezers tongs shears
glasses spectacles binoculars goggles clothes pajamas knickers leggings
overalls dungarees slacks breeches boxers panties briefs clippers nutcrackers
secateurs forceps thanks remains surroundings earnings savings outskirts
premises riches goods congratulations amends odds alms oats belongings
contents customs arms genitals entrails innards smithereens doldrums
mathematics physics economics politics ethics athletics gymnastics acoustics
linguistics statistics mechanics electronics aerobics genetics dynamics
optics phonetics robotics logistics obstetrics pediatrics semantics news
measles mumps rabies rickets shingles diabetes herpes billiards darts
dominoes draughts scabies caries
information furniture equipment luggage baggage advice homework housework
knowledge music money traffic research
evidence software hardware firmware malware spyware shareware freeware
machinery scenery jewelry jewellery stationery cutlery crockery poultry
livestock cattle vermin police people folk gentry clergy bourgeoisie
barley rye oxygen hydrogen nitrogen
progress happiness sunshine lightning
garbage rubbish wildlife spinach
chinese japanese portuguese vietnamese taiwanese burmese senegalese lebanese
maltese swiss sinhalese javanese balinese sudanese congolese nepalese
siamese cantonese milanese viennese tyrolese pekinese pekingese
sioux iroquois british
nexus apparatus hiatus status coitus census prospectus
yen yuan baht renminbi rand won ringgit
chassis corps rendezvous patois faux-pas pince-nez sangfroid
precis précis samurai sushi origami haiku sashimi
blues pox smallpox chickenpox cowpox monkeypox
superspecies subspecies miniseries undies
bourgeois plankton
caribou reindeer
wildfowl waterfowl moorfowl triceps biceps
tenterhooks shenanigans hijinks heebie-jeebies
santims quadriceps multiceps hundredweight dace
oodles vibes victuals antipodes environs hustings
hydroponics hysterics
""".split())
# Latin fourth-declension words that take plain -es in English.
_UNCHANGED -= {"nexus", "hiatus", "status", "coitus", "census", "prospectus",
               "apparatus", "nutcrackers", "ninja"}

# -f/-fe words are regular by default; -o -> -oes words:
_OES = set("""
potato tomato hero echo veto torpedo embargo negro mango mosquito volcano
tornado buffalo domino cargo mulatto innuendo desperado dingo jingo
lingo bastinado calico  peccadillo fresco go
vertigo no superhero antihero  farrago stucco
reecho undergo outgo forego  grotto portico motto
 bubo
""".split())

_US_I = set("""
cactus fungus alumnus stimulus nucleus radius bacillus locus  syllabus
cumulus stratus cirrus  altocumulus cirrocumulus stratocumulus
altostratus nimbostratus cirrostratus cumulonimbus
bronchus esophagus oesophagus sarcophagus
calculus tumulus  modulus annulus  colossus hippocampus
hypothalamus thalamus  embolus thrombus villus gladiolus
streptococcus staphylococcus pneumococcus gonococcus meningococcus
enterococcus diplococcus micrococcus cryptococcus echinococcus
lactobacillus  denarius aureus solidus sestertius
tarsus metatarsus carpus metacarpus magus famulus emeritus
homunculus gyrus sulcus  ramus fundus
acinus alveolus nevus naevus meniscus nidus limbus strombus umbilicus
malleus rhombus tophus tragus pilus stylus
terminus incubus succubus canaliculus cuniculus digitus discobolus
 lapillus  nucleolus oculus papyrus  pylorus
polypus rectus scirrhus sacculus utriculus vagus
 bulbus colliculus condylus funiculus glomerulus globus
hamulus hilus  loculus lobulus  modiolus
panniculus pediculus peritus  ramulus  saccus
stimulus surculus tabulus thallus torulus
 truncus tubulus  urceolus uncus
      cubitus
 gluteus calamus
clypeus cyathus dactylus
 echinus interradius legatus
limulus literatus  obolus oculus orbiculus
pileus scyphus sorus villus


macronucleus micronucleus pronucleus conus cumulus tumulus
""".split())

_UM_A = set("""
bacterium datum  erratum addendum corrigendum stratum substratum ovum
curriculum memorandum millennium symposium  spectrum desideratum
agendum candelabrum quantum momentum
effluvium labium septum scholium phylum
subphylum superphylum simulacrum sputum sacrum


paramecium  plasmodium pseudopodium epithelium endothelium
mesothelium  ilium ischium  mycelium sporangium
gametangium antheridium archegonium basidium conidium hymenium perithecium
apothecium cleistothecium sclerotium haustorium zoosporangium prothallium
ostium  triclinium tepidarium caldarium frigidarium
impluvium compluvium vestibulum acetabulum operculum reticulum
diverticulum frenulum infundibulum tentaculum  cilium
flagellum  cingulum coagulum capitulum ovulum  jugulum
punctum  scutum mentum velum vallum  sensorium
tectum tegmentum  omentum filum pilum pilum
cavum caecum cecum  manubrium
hypochondrium  perineum  periosteum propylaeum
 pinetum  involucrum  vexillum
labellum haustellum  clostridium penicillium
exordium consortium

residuum continuum  menstruum
novum  postscriptum notandum explicandum explanandum definiendum
  pudendum  credendum
definiendum explanandum  animalculum corpusculum
 cyathium gynoecium androecium gynaecium pericranium
neuroepithelium microsporangium megasporangium
""".split())

_ON_A = set("""
criterion phenomenon automaton ganglion mitochondrion noumenon prolegomenon
phenomenon epiphenomenon hyperbaton  polyhedron tetrahedron
organon taxon hapaxlegomenon  parhelion perihelion aphelion
apastron periastron protozoon spermatozoon metazoon entozoon epizoon
ectozoon polyzoon bryozoon zoon anthozoon hydrozoon sporozoon
    acroterion
  symposion gymnasion stasimon encephalon
mesencephalon diencephalon telencephalon prosencephalon rhombencephalon
metencephalon myelencephalon scholion onomasticon enchiridion
     idolon eidolon
""".split())

_A_AE = set("""
alumna alga larva vertebra  nebula supernova  lacuna papilla
minutia trachea
 bursa hypha lamina lamella
maxilla mandibula macula ampulla axilla  blastula gastrula morula
    fovea fossa gemma glabella
  lorica  microfilaria  nympha
 palea planula pleura plica  radula
  ruga  scopula seta  spicula stria
tabula taenia tela tessera theca trabecula trochlea tunica
 ungula valvula vena vesica vibrissa
 vita  zona zoea costa concha chela
 cisterna cloaca cochlea coxa crista
cuticula facula fimbria fenestra  galea
ootheca  sequela  spina squama
     ala
     lacinia lingula

bulla bacca caruncula  capsula
cypsela  emerita mamilla mammilla
gena  lunula phalera
""".split())

# -is words that simply add -es even though most turn into -es from -is.
_IS_ES_ADD = set("""
iris penis pelvis trellis marquis mantis ibis tennis cannabis
clematis loris haggis portcullis chrysalis kris orchis
 tigris brindis mavis arris orris dais glottis
""".split())

# Final ch pronounced /k/ or /x/.
_HARD_CH = re.compile(
    r"(?:(?:mon|olig|patri|matri|tetr|ex|hier|heresi|symposi|ethn|gymnasi|"
    r"tri|chili|poly|an|top|ep|hept|phyl|squire|nom|tox|aut)arch"
    r"|stomach|epoch|eunuch|loch|ptych|tech)$")

# "F" words that end like a -ves word but are regular.
_F_REGULAR = set("belief disbelief unbelief relief bas-relief".split())

_PREPOSITIONS = {
    "of", "in", "at", "to", "on", "de", "du", "la", "for", "from", "by",
    "with", "without", "under", "over", "up", "and", "a", "à", "au", "en",
    "off", "about", "d'", "against", "around", "down", "out", "into", "des",
    "than", "after", "before", "the", "through", "away"}

_HYPHEN_HEADS = set("""
son daughter mother father sister brother parent man woman maid lady
commander editor attorney sergeant secretary lord master mistress
passer looker hanger runner filler lily  right point coat prisoner
bill theatre matter maid work stay leave fact cost rate state president
officer author chief member friend doctor bird  court heir notary
governor surgeon poet minister guest aide coup chargé charge crime
tour carte femme maître maitre objet pomme pièce piece raison nom billet
croix fleur eau chaise cri tug tale cup  ambassador justice
 professor queen king prince consul knight letter postmaster
inspector battle solicitor adjutant auditor agent
bride  mayor sum line order flag power hole standard word house
city day  code center centre place ship car sign part act
""".split())

# Post-positive adjectives: "attorney general", "heir apparent", ...
_POSTPOSITIVE = set("""
general martial laureate apparent presumptive elect emeritus designate
errant public plenipotentiary royal extraordinary politic immemorial
simple manque manqué incarnate regent
""".split())
_POSTPOS_HEADS = set("""
attorney court poet heir president governor professor notary knight minister
solicitor postmaster consul surgeon secretary envoy body ambassador
adjutant director auditor inspector mayor  chancellor senator bishop
princess prince queen battle astronomer time fee devil
""".split())

_PHRASES = {
    "faux pas": "faux pas", "status quo": "status quos",
    "curriculum vitae": "curricula vitae", "magnum opus": "magnum opuses",
    "modus operandi": "modi operandi", "modus vivendi": "modi vivendi",
    "alma mater": "alma maters", "alter ego": "alter egos",
    "femme fatale": "femmes fatales", "fait accompli": "faits accomplis",
    "enfant terrible": "enfants terribles", "cause celebre": "causes celebres",
    "cause célèbre": "causes célèbres", "nouveau riche": "nouveaux riches",
    "bon vivant": "bons vivants", "bon mot": "bons mots",
    "idee fixe": "idees fixes", "idée fixe": "idées fixes",
    "roman a clef": "romans a clef", "roman à clef": "romans à clef",
    "grand prix": "grands prix", "objet d'art": "objets d'art",
    "hors d'oeuvre": "hors d'oeuvres", "hors d'œuvre": "hors d'œuvres",
    "coup d'etat": "coups d'etat", "coup d'état": "coups d'état",
    "tour de force": "tours de force", "film noir": "films noirs",
    "cul de sac": "cul de sacs", "persona non grata": "personae non gratae",
    "prima donna": "prima donnas", "vice versa": "vice versas",
    "still life": "still lifes", "terminus ante quem": "termini ante quem",
    "lapsus linguae": "lapsus linguae", "rara avis": "rarae aves",
    "agent provocateur": "agents provocateurs", "beau geste": "beaux gestes",
    "homo sapiens": "homo sapiens", "bête noire": "bêtes noires",
    "bete noire": "betes noires", "chaise longue": "chaises longues",
    "beau ideal": "beau ideals", "ignis fatuus": "ignes fatui",
    "locum tenens": "locum tenentes", "locus classicus": "loci classici",
    "sine qua non": "sine qua nons", "table d'hote": "tables d'hote",
    "table d'hôte": "tables d'hôte", "carte blanche": "cartes blanches",
    "tableau vivant": "tableaux vivants", "eau de cologne": "eaux de cologne",
    "eau de toilette": "eaux de toilette", "vol-au-vent": "vol-au-vents",
    "chargé d'affaires": "chargés d'affaires",
    "charge d'affaires": "charges d'affaires", "jack of all trades":
    "jacks of all trades", "will-o-the-wisp": "will-o-the-wisps",
    "corpus delicti": "corpora delicti", "quid pro quo": "quid pro quos",
    "pro forma": "pro formas", "aurora borealis": "aurorae boreales",
    "aurora australis": "aurorae australes", "terra incognita":
    "terrae incognitae", "casus belli": "casus belli",
    "deus ex machina": "dei ex machina", "habeas corpus": "habeas corpuses",
    "trompe-l'oeil": "trompe-l'oeils", "mea culpa": "mea culpas",
    "ex libris": "ex libris", "per cent": "per cent",
    "double entendre": "double entendres", "cri de coeur": "cris de coeur",
    "manservant": "menservants", "man servant": "men servants",
    "woman doctor": "women doctors", "woman-doctor": "women-doctors",
    "force majeure": "forces majeures", "petit four": "petits fours",
    "petit bourgeois": "petits bourgeois", "pas de deux": "pas de deux",
    "esprit de corps": "esprits de corps", "hapax legomenon":
    "hapax legomena", "vena cava": "venae cavae", "pince-nez": "pince-nez",
    "jack-in-the-pulpit": "jack-in-the-pulpits",
    "lady-in-waiting": "ladies-in-waiting", "do-it-yourself":
    "do-it-yourselves", "john dory": "john dories",
    "lily of the valley": "lilies of the valley",
}

# Hyphenated words formed from verb + particle pluralise at the end
# (sit-in, grown-up, check-up); agent nouns in -er pluralise the head.
_AGENT_EXCEPTIONS = {"corner", "over", "under", "after", "water", "layer",
                     "summer", "higher", "power", "cover", "order"}


def _simple(word):
    """Plural of a single, unhyphenated word."""
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word
    if len(word) == 1:
        return word + "'s"

    if word in _F_REGULAR:
        return word + "s"
    if word in _US_I:
        return word[:-2] + "i"
    if word in _UM_A or word in _ON_A:
        return word[:-2] + "a"
    if word in _A_AE:
        return word + "e"
    if word in _OES:
        return word + "es"

    # -man compounds (loan words in -man are listed above)
    if word.endswith("man"):
        return word[:-3] + "men"
    # fish: catfish, swordfish, ...
    if word.endswith("fish"):
        return word
    for end in sorted(_ENDINGS, key=len, reverse=True):
        if word.endswith(end):
            return word[:-len(end)] + _ENDINGS[end]

    # compounds of unchanged nouns
    if re.search(r"(?:species|series|works|headquarters|sheep|ware|"
                 r"wear|deer|(?:air|space|water|hover|rotor|land|sea)craft)$",
                 word) and word != "swear":
        return word

    if word.endswith("is"):
        if word in _IS_ES_ADD:
            return word + "es"
        if word.endswith("itis"):
            return word[:-2] + "ides"
        if word.endswith("polis"):
            return word + "es"
        if len(word) > 4 and re.search(r"[sx]is$", word):
            return word[:-2] + "es"
        return word + "es"

    if word.endswith("trix") and len(word) > 6:
        return word[:-1] + "ces"

    if word.endswith("ch"):
        return word + ("s" if _HARD_CH.search(word) else "es")
    if re.search(r"[^aeiou]iz$|^[^aeiou]+[aeiou]z$", word):
        return word + "zes"
    if re.search(r"(?:s|x|z|sh)$", word):
        return word + "es"
    if word.endswith("quy"):
        return word[:-1] + "ies"
    if re.search(r"[^aeiou]y$", word):
        return word[:-1] + "ies"
    return word + "s"


def _compound(word, sep):
    parts = word.split(sep)
    head, rest = parts[0], parts[1:]

    if len(parts) == 2:
        if rest[0] in _POSTPOSITIVE and head in _POSTPOS_HEADS:
            return _simple(head) + sep + rest[0]
        # man-eater keeps "man"; woman/man + person noun is listed separately
        if rest[0] in _PREPOSITIONS:
            if (head.endswith("er") and head not in _AGENT_EXCEPTIONS
                    and len(head) > 4):
                return _simple(head) + sep + rest[0]
            return sep.join([head, _simple(rest[0])])
    elif rest[0] in _PREPOSITIONS or rest[0].startswith("d'"):
        # mother-in-law, man-of-war, bird of paradise
        if sep == " " or head in _HYPHEN_HEADS or rest[0] == "of":
            return sep.join([_simple(head)] + rest)
    elif sep == " ":
        # secretary of state behind a modifier: "deputy chief of staff"
        for i, part in enumerate(parts[1:], 1):
            if part in ("of", "in", "de") and i < len(parts) - 1:
                return sep.join(parts[:i - 1] + [_simple(parts[i - 1])]
                                + parts[i:])
    return sep.join(parts[:-1] + [_simple(parts[-1])])


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    word = word.strip()
    if not word:
        return word
    for table in (_PHRASES, _IRREGULAR):
        if word in table:
            return table[word]
    if word in _UNCHANGED:
        return word
    if " " in word:
        parts = word.split(" ")
        if "-" in parts[-1] and len(parts) > 1:
            return " ".join(parts[:-1] + [pluralize(parts[-1])])
        return _compound(word, " ")
    if "-" in word.strip("-"):
        return _compound(word, "-")
    return _simple(word)
