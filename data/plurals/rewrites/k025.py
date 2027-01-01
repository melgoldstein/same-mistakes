"""English noun pluralization: pluralize("wolf") -> "wolves".

Order of lookup: whole-word irregulars, multi-word compounds, invariant
nouns, irregular endings (so "stepchild" works like "child"), classical
(Latin/Greek) endings, then the regular spelling rules.
Where two plurals are in use, the more common one is returned.
"""

import re


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


_IRREGULAR = _pairs("""
ox:oxen muskox:muskoxen elf:elves die:dice person:people penny:pennies quiz:quizzes
genus:genera subgenus:subgenera corpus:corpora opus:opuses viscus:viscera
ephemeris:ephemerides epididymis:epididymides testis:testes glans:glandes
iris:irises incus:incudes stapes:stapedes femur:femurs cyclops:cyclopes
meninx:meninges phalanx:phalanges syrinx:syringes coccyx:coccyges
stigma:stigmata stoma:stomata schema:schemata stemma:stemmata
index:indices subindex:subindices appendix:appendices vertex:vertices
vortex:vortices codex:codices cortex:cortices helix:helices cervix:cervices
radix:radices calyx:calyces calix:calices varix:varices pontifex:pontifices
hallux:halluces pollex:pollices cimex:cimices cicatrix:cicatrices
caudex:caudices apex:apexes matrix:matrices haruspex:haruspices
graffito:graffiti paparazzo:paparazzi castrato:castrati mafioso:mafiosi
literato:literati panino:panini biscotto:biscotti putto:putti
cognoscente:cognoscenti carabiniere:carabinieri condottiere:condottieri
illuminato:illuminati raviolo:ravioli spaghetto:spaghetti sgraffito:sgraffiti
pentimento:pentimenti signore:signori signora:signore lazzarone:lazzaroni
seraph:seraphim kibbutz:kibbutzim goy:goyim moshav:moshavim
kibbutznik:kibbutzniks sefer:sefarim
beau:beaux chateau:chateaux tableau:tableaux gateau:gateaux
trousseau:trousseaux bandeau:bandeaux rondeau:rondeaux flambeau:flambeaux
rouleau:rouleaux bijou:bijoux jeu:jeux monsieur:messieurs madame:mesdames
mademoiselle:mesdemoiselles
lied:lieder wunderkind:wunderkinder krone:kroner krona:kronor lev:leva leu:lei
loti:maloti pfennig:pfennigs sente:lisente
standby:standbys layby:laybys flyby:flybys passerby:passersby poly:polys
zloty:zlotys henry:henrys runnerup:runnersup hangeron:hangerson
by:bys dry:drys lowlife:lowlifes tenderfoot:tenderfoots bigfoot:bigfoots
hotfoot:hotfoots coltsfoot:coltsfoots crowfoot:crowfoots
sabertooth:sabertooths mongoose:mongooses blouse:blouses flatfoot:flatfoots
pussyfoot:pussyfoots goosefoot:goosefoots
this:these that:those i:we he:they she:they it:they
chili:chilies chilli:chillies obelus:obeli talus:tali court-martial:courts-martial
""")
_IRREGULAR["château"] = "châteaux"
_IRREGULAR["gâteau"] = "gâteaux"

_COMPOUNDS = {
    "still life": "still lifes",
    "attorney general": "attorneys general",
    "solicitor general": "solicitors general",
    "surgeon general": "surgeons general",
    "governor general": "governors general",
    "secretary general": "secretaries general",
    "director general": "directors general",
    "inspector general": "inspectors general",
    "postmaster general": "postmasters general",
    "sergeant major": "sergeants major",
    "court martial": "courts martial",
    "notary public": "notaries public",
    "poet laureate": "poets laureate",
    "heir apparent": "heirs apparent",
    "heir presumptive": "heirs presumptive",
    "body politic": "bodies politic",
    "knight errant": "knights errant",
    "president elect": "presidents elect",
    "professor emeritus": "professors emeriti",
    "battle royal": "battles royal",
    "god almighty": "gods almighty",
    "femme fatale": "femmes fatales",
    "cause celebre": "causes celebres",
    "cause célèbre": "causes célèbres",
    "billet doux": "billets doux",
    "agent provocateur": "agents provocateurs",
    "enfant terrible": "enfants terribles",
    "nouveau riche": "nouveaux riches",
    "bon mot": "bons mots",
    "bon vivant": "bons vivants",
    "grand prix": "grands prix",
    "hors d'oeuvre": "hors d'oeuvres",
    "hors d'œuvre": "hors d'œuvres",
    "coup d'etat": "coups d'etat",
    "coup d'état": "coups d'état",
    "objet d'art": "objets d'art",
    "maitre d'": "maitre d's",
    "faux pas": "faux pas",
    "prima donna": "prima donnas",
    "magnum opus": "magnum opuses",
    "modus operandi": "modi operandi",
    "modus vivendi": "modi vivendi",
    "curriculum vitae": "curricula vitae",
    "terra incognita": "terrae incognitae",
    "lapsus linguae": "lapsus linguae",
    "alma mater": "alma maters",
    "hapax legomenon": "hapax legomena",
    "man servant": "men servants",
    "woman doctor": "women doctors",
    "manservant": "menservants",
    "cul de sac": "cul de sacs",
    "pas de deux": "pas de deux",
    "bric a brac": "bric a brac",
    "vis a vis": "vis a vis",
    "will o' the wisp": "will o' the wisps",
    "auto da fe": "autos da fe",
    "auto da fé": "autos da fé",
    "gin and tonic": "gin and tonics",
}
# Compounds whose first word does not take the plural despite a preposition.
_LAST_WORD = _words("""jack johnny stick love good free head hole one two
three four five six built live drive walk check break shut trade stand sit
log plug drop run cave put cut fill lean lie phone roll shoe sleep tie
opt teach weigh write pull lead buy fade tune phase line""")
_LINKS = _words("in of de du des at to with under for à a la")

_INVARIANT = _words("""
sheep deer reindeer moose elk bison swine salmon trout cod squid shrimp
mackerel halibut herring haddock plaice turbot pike carp bass tuna grouse
caribou wildebeest fish hake whiting smelt bream krill cattle poultry vermin
livestock
aircraft spacecraft hovercraft watercraft rotorcraft seacraft landcraft
warcraft hydrocraft
series miniseries species subspecies superspecies offspring means
headquarters crossroads barracks gallows shambles sweepstakes innings
bellows gasworks waterworks steelworks ironworks fireworks brickworks
glassworks dramatis kennels links
scissors pliers tweezers tongs shears pincers forceps binoculars glasses
eyeglasses sunglasses spectacles goggles trousers pants jeans shorts tights
slacks breeches knickers panties pajamas pyjamas overalls dungarees leggings
underpants boxers briefs clothes thanks riches alms amends remains
belongings surroundings outskirts proceeds earnings savings goods odds
genitals dregs suds smithereens doldrums shenanigans tidings
biceps triceps quadriceps
corps patois chamois bourgeois rendezvous precis précis debris chassis
glacis apropos kudos pathos mumps measles rabies shingles rickets herpes
diabetes news billiards dominoes darts cards checkers draughts
molasses hertz megahertz kilohertz gigahertz siemens lux yen baht won yuan
renminbi rand ringgit samurai ninja sashimi sushi bonsai geta sen sou
swiss roux prix faux bordeaux apparatchiki
japanese chinese portuguese vietnamese taiwanese lebanese maltese burmese
siamese sudanese senegalese congolese javanese balinese nepalese viennese
milanese genoese pekinese pekingese cantonese sinhalese singhalese ceylonese
gabonese togolese beninese guyanese surinamese faroese timorese bhutanese
shanghainese taiwanese iroquois sioux inuit
people police cattle folk data media dice mice lice geese feet teeth children
men women bacteria criteria phenomena oxen
information equipment furniture luggage baggage rice software hardware
homework housework knowledge evidence advice jewelry jewellery machinery
traffic electricity hay wildlife garbage rubbish trash cutlery
underwear footwear sportswear clothing happiness
sunshine lightning thunder shareware freeware malware firmware spyware
mathematics physics economics politics gymnastics athletics
linguistics electronics genetics statistics acoustics aerobics ethics
mechanics dynamics optics phonetics semantics logistics graphics robotics
aesthetics classics hysterics tactics obstetrics pediatrics ballistics
""")

# Irregular final elements, also used in closed compounds.
_ENDINGS = (
    ("child", "children"), ("person", "people"), ("foot", "feet"),
    ("tooth", "teeth"), ("goose", "geese"), ("mouse", "mice"),
    ("louse", "lice"), ("wife", "wives"), ("life", "lives"),
    ("knife", "knives"), ("half", "halves"), ("calf", "calves"),
    ("shelf", "shelves"), ("self", "selves"), ("wolf", "wolves"),
    ("leaf", "leaves"), ("loaf", "loaves"), ("sheaf", "sheaves"),
    ("thief", "thieves"), ("hoof", "hooves"), ("scarf", "scarves"),
    ("wharf", "wharves"), ("dwarf", "dwarves"), ("penny", "pennies"),
    ("sheep", "sheep"), ("fish", "fish"), ("deer", "deer"),
    ("quiz", "quizzes"),
)
_NOT_MAN = _words("""human superhuman nonhuman subhuman inhuman transhuman
prehuman protohuman roman german shaman talisman caiman cayman ottoman
mussulman brahman norman desman hetman ataman dolman toman turkoman turcoman
saman daman hanuman firman burman leman soman pullman dragoman roman
zaman walkman ceriman gherman alaman
colman amman oman""")

_O_ES = _words("""potato tomato hero superhero antihero echo veto torpedo
embargo negro mosquito domino buffalo volcano tornado mango cargo mulatto
desperado dingo jingo go no grotto portico calico fresco peccadillo virago
farrago bastinado dado undergo outgo supercargo bilbo
stucco innuendo reecho forego""")

_US_I = _words("""alumnus cactus fungus nucleus pronucleus radius stimulus
syllabus focus locus bacillus lactobacillus terminus uterus torus
magus humerus sarcophagus esophagus oesophagus hippocampus narcissus papyrus
colossus villus bronchus thrombus embolus thalamus hypothalamus meniscus
umbilicus incubus succubus tarsus metatarsus carpus metacarpus gluteus rectus
gladiolus nevus naevus polypus denarius sestertius aureus solidus obolus
tophus nimbus cirrus stratus cumulonimbus cirrostratus nimbostratus
altostratus stratocumulus altocumulus cirrocumulus acinus digitus fundus
hilus ramus condylus nucleolus alveolus malleolus bronchiolus sulcus gyrus
malleus hamulus emeritus limbus rhonchus
echinus discobolus canthus strobilus thallus prothallus tragus
philosophus lituus scirrhus
vagus fucus calculus modulus cumulus
tumulus annulus homunculus tubulus canaliculus fasciculus funiculus
sacculus utriculus ventriculus villulus globulus lobulus oculus loculus
famulus limulus cuniculus
""")

_UM_A = _words("""bacterium datum curriculum memorandum ovum stratum
substratum superstratum erratum addendum corrigendum symposium millennium
spectrum quantum maximum minimum optimum extremum momentum equilibrium
disequilibrium consortium crematorium honorarium cranium
agendum desideratum effluvium labium labrum atrium ilium
ischium endometrium myometrium epithelium endothelium mesothelium
pericardium endocardium myocardium perineum periosteum
phylum subphylum scholium sporangium
mycelium prothallium gametangium antheridium archegonium basidium conidium
ascidium pygidium flagellum cilium reticulum operculum speculum frenulum
septum sputum rostrum simulacrum candelabrum arboretum
aerarium vivarium columbarium ovarium trivium quadrivium
residuum continuum infimum supremum dictum
acetabulum diverticulum bacillum
haustorium hymenium perithecium apothecium pseudopodium puparium
rhizobium mycobacterium cyanobacterium clostridium staminodium synangium
votum triclinium impluvium compluvium tepidarium caldarium frigidarium
cribellum scutum sclerotium
subsellium principium hypogeum
paramecium spiculum vexillum velum gynoecium androecium
pinetum capitulum involucrum indusium scutellum mentum omentum tergum
medium""")

_ON_A = _words("""criterion phenomenon epiphenomenon automaton ganglion
mitochondrion noumenon prolegomenon taxon perihelion aphelion organon
legomenon spermatozoon protozoon metazoon entozoon epizoon ectozoon hematozoon
anacoluthon parhelion chondrion scholion
paralipomenon anthozoon bryozoon phytozoon""")

_A_AE = _words("""alga larva alumna vertebra antenna nebula supernova nova
hypernova pupa minutia lacuna fibula tibia papilla maxilla scapula patella
bursa vita trachea ulna fistula macula axilla hypha areola lamina
lamella fovea fossa cloaca cisterna zoea nympha exuvia mammilla
tessera lingula faunula facula
ruga seta striga stria stela tunica
valvula vesica vibrissa bulla ampulla medusa planula
radula cypsela coxa trochlea
mandibula columella
cupula gemma plica
papula pinna rima theca ootheca
spermatheca taenia trabecula
verruca zona chela microalga macroalga""")

# "-ch" pronounced k takes a plain -s.
_HARD_CH = _words("""stomach epoch eunuch loch tech mach czech pibroch broch
cromlech triptych diptych polyptych pentateuch psych moloch sumach conch
fintech biotech edtech nanotech almanach bach""")
_SOFT_ARCH = _words("arch march larch starch cornstarch countermarch overarch "
                    "outmarch routemarch frogmarch")

_DOUBLE_Z = _words("quiz whiz wiz fez biz showbiz squiz swiz")
_IS_ES = re.compile(r"(?:[^s]sis|xis)$")
_VOWELS = "aeiou"


def _simple(w):
    """Pluralize a single word without spaces or hyphens."""
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w in _INVARIANT:
        return w
    for sing, plur in _ENDINGS:
        if w.endswith(sing):
            return w[:-len(sing)] + plur
    if w.endswith("man") and len(w) >= 3 and w not in _NOT_MAN:
        return w[:-3] + "men"

    # Classical endings
    if w in _US_I or w.endswith(("coccus", "phagus", "bacillus")):
        return w[:-2] + "i"
    if w in _UM_A or w.endswith(("bacterium", "thelium")):
        return w[:-2] + "a"
    if w in _ON_A or w.endswith(("hedron", "zoon")):
        return w[:-2] + "a"
    if w in _A_AE:
        return w + "e"
    if w.endswith("trix"):
        return w[:-1] + "ces"
    if w.endswith("itis"):
        return w[:-2] + "ides"
    if _IS_ES.search(w):
        return w[:-2] + "es"

    # Regular spelling rules
    if w in _DOUBLE_Z:
        return w + "zes"
    if w in _HARD_CH or (w.endswith("arch") and not w.endswith("earch")
                         and w not in _SOFT_ARCH):
        return w + "s"
    if w.endswith(("s", "x", "z", "sh", "ch")):
        return w + "es"
    if w.endswith("y") and len(w) > 1:
        if w[-2] not in _VOWELS or w.endswith("quy"):
            return w[:-1] + "ies"
        return w + "s"
    if w in _O_ES:
        return w + "es"
    return w + "s"


def pluralize(word):
    """Return the plural of an English noun given in the singular."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    spaced = word.replace("-", " ")
    if spaced in _COMPOUNDS:
        plural = _COMPOUNDS[spaced]
        # Restore the hyphens; these compounds keep their word count.
        seps = re.findall(r"[ -]", word)
        for sep in seps:
            plural = plural.replace(" ", "\0" if sep == "-" else "\1", 1)
        return plural.replace("\0", "-").replace("\1", " ")

    parts = re.split(r"([ -])", word)
    if len(parts) == 1:
        return _simple(word)

    first, second, last = parts[0], parts[2], parts[-1]
    # mother-in-law, man-of-war, aide-de-camp; but jack-in-the-box
    if (len(parts) >= 5 and second in _LINKS and len(first) > 2
            and first not in _LAST_WORD):
        return _simple(first) + "".join(parts[1:])
    # runner-up, passer-by, hanger-on
    if (len(parts) == 3 and last in ("up", "by", "on", "in", "out", "off")
            and first.endswith("er") and first not in ("over", "under")):
        return _simple(first) + "".join(parts[1:])
    if len(parts) == 3 and last in ("elect", "designate", "errant"):
        return _simple(first) + "".join(parts[1:])
    return "".join(parts[:-1]) + (_simple(last) if last else "")
