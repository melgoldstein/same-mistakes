"""English noun pluralisation: pluralize(singular_lowercase_noun) -> plural."""

import re


def _w(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(p.split(":") for p in text.split())


# Nouns whose plural is the same as the singular.
_SAME = _w("""
sheep bighorn deer reindeer moose elk swine bison grouse cod salmon trout squid
haddock halibut mackerel plankton shrimp carp tuna bream hake turbot
plaice tench whiting pollock krill offspring series species
subspecies superspecies means aircraft spacecraft hovercraft watercraft
rotorcraft seacraft headquarters barracks crossroads gallows
gasworks steelworks ironworks waterworks glassworks brickworks saltworks
shambles sweepstakes innings kudos chassis corps rendezvous patois
chamois faux-pas pas precis apropos sassafras bourgeois hertz kilohertz megahertz gigahertz
siemens lux dice baht yen yuan renminbi won rand sen satang ringgit dong
kwacha quid pence
information equipment furniture luggage baggage rice money advice news
software hardware firmware malware spyware freeware shareware homework
housework feedback evidence knowledge jewelry jewellery machinery scenery
cutlery crockery garbage rubbish trash traffic mud electricity music
livestock cattle poultry police vermin cannon bellows
scissors trousers pants shorts jeans tights pyjamas pajamas knickers
pliers tweezers tongs shears binoculars glasses eyeglasses sunglasses
spectacles goggles forceps leggings overalls dungarees panties clothes
thanks alms amends riches remains goods proceeds surroundings
outskirts oats odds belongings earnings savings
mathematics physics economics linguistics gymnastics athletics aerobics
acoustics genetics electronics ethics politics statistics classics
measles mumps rabies rickets shingles diabetes herpes billiards draughts
chinese japanese portuguese vietnamese siamese burmese taiwanese lebanese
maltese senegalese sudanese congolese nepalese balinese javanese cantonese
viennese milanese genoese pekingese pekinese sinhalese swiss iroquois sioux
aborigines wildebeest wildfowl waterfowl peafowl legwear headwear
underwear footwear sportswear menswear swimwear knitwear
folk kinfolk womenfolk menfolk
bric-a-brac jackanapes ides biceps triceps quadriceps
undies smithereens doldrums molasses mews
counterintelligence rolling-stock
samurai sashimi sushi tofu
""")

# Straight irregulars, matched on the whole word.
_IRREGULAR = _pairs("""
ox:oxen person:people salesperson:salespeople
penny:pennies die:dice brother:brothers cow:cows pig:pigs
quiz:quizzes whiz:whizzes wiz:wizzes biz:bizzes fez:fezzes
topaz:topazes waltz:waltzes quartz:quartzes
bus:buses gas:gases yes:yeses plus:pluses minus:minuses
mongoose:mongooses goose:geese foot:feet tooth:teeth louse:lice mouse:mice
man:men woman:women child:children
graffito:graffiti
genus:genera subgenus:subgenera opus:opuses magnum-opus:magnum-opuses
corpus:corpora viscus:viscera
genius:geniuses octopus:octopuses platypus:platypuses hippopotamus:hippopotamuses
rhinoceros:rhinoceroses
ephemeris:ephemerides iris:irises clitoris:clitorises epididymis:epididymides
glans:glandes ibis:ibises pelvis:pelvises penis:penises trellis:trellises
metropolis:metropolises tennis:tennises cannabis:cannabises
arthritis:arthritides mantis:mantises marquis:marquises portcullis:portcullises
chrysalis:chrysalises proboscis:proboscises dais:daises bis:bises
hubris:hubrises debris:debris ambergris:ambergrises orris:orrises
kris:krises cutis:cutes cuspis:cuspides
apsis:apsides periapsis:periapsides apoapsis:apoapsides
testis:testes axis:axes
codex:codices index:indices appendix:appendices matrix:matrices
vertex:vertices vortex:vortices apex:apexes cortex:cortices helix:helices
radix:radices calyx:calyces cervix:cervixes simplex:simplices
directrix:directrices dominatrix:dominatrices executrix:executrices
bisectrix:bisectrices generatrix:generatrices testatrix:testatrices
administratrix:administratrices mediatrix:mediatrices aviatrix:aviatrices
cicatrix:cicatrices varix:varices caudex:caudices cimex:cimices
pollex:pollices hallux:halluces silex:silexes murex:murices
ilex:ilexes ibex:ibexes vibex:vibices culex:culices pontifex:pontifices
phalanx:phalanges larynx:larynges pharynx:pharynges coccyx:coccyges
meninx:meninges syrinx:syringes salpinx:salpinges sphinx:sphinxes lynx:lynxes
onyx:onyxes oryx:oryxes calx:calces falx:falces crux:cruxes
bureau:bureaus tableau:tableaux chateau:chateaux plateau:plateaus
trousseau:trousseaux gateau:gateaux beau:beaux portmanteau:portmanteaus
bandeau:bandeaux rondeau:rondeaux nouveau:nouveaux flambeau:flambeaux
rouleau:rouleaux jeu:jeux milieu:milieus adieu:adieus lieu:lieus
fricandeau:fricandeaux tonneau:tonneaus bateau:bateaux batteau:batteaux
morceau:morceaux manteau:manteaus coteau:coteaux jambeau:jambeaux
chapeau:chapeaux carreau:carreaux damoiseau:damoiseaux plumeau:plumeaux
cadeau:cadeaux bayou:bayous
seraph:seraphim cherub:cherubim kibbutz:kibbutzim goy:goyim
moshav:moshavim mitzvah:mitzvot matzo:matzos matzoh:matzohs sephardi:sephardim
ashkenazi:ashkenazim hasid:hasidim chasid:chasidim tzaddik:tzaddikim
midrash:midrashim yeshiva:yeshivas sefer:sefarim shtetl:shtetls
golem:golems nephil:nephilim
stigma:stigmata stoma:stomata schema:schemata enigma:enigmas dogma:dogmas
trauma:traumas lemma:lemmas drama:dramas
criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra tetrahedron:tetrahedra octahedron:octahedra
dodecahedron:dodecahedra icosahedron:icosahedra hexahedron:hexahedra
prolegomenon:prolegomena noumenon:noumena organon:organa
ganglion:ganglia mitochondrion:mitochondria spermatozoon:spermatozoa
protozoon:protozoa entozoon:entozoa epizoon:epizoa metazoon:metazoa
zoon:zoa bryozoon:bryozoa hapteron:haptera
asyndeton:asyndeta polysyndeton:polysyndeta
taxon:taxa parhelion:parhelia perihelion:perihelia aphelion:aphelia
oxymoron:oxymora etymon:etyma epiphenomenon:epiphenomena
chiton:chitons hyperbaton:hyperbata acroterion:acroteria
sphincter:sphincters
ephemeron:ephemera anacoluthon:anacolutha
rhombus:rhombuses
paparazzo:paparazzi libretto:librettos virtuoso:virtuosos tempo:tempos
concerto:concertos castrato:castrati mafioso:mafiosi carabiniere:carabinieri
literato:literati illuminato:illuminati dilettante:dilettantes
cognoscente:cognoscenti conversazione:conversazioni
condottiere:condottieri lazzarone:lazzaroni
biscotto:biscotti panino:panini spaghetto:spaghetti zucchetto:zucchettos
raviolo:ravioli gnocco:gnocchi cannolo:cannoli porcino:porcini
crostino:crostini tortellino:tortellini putto:putti
ripieno:ripienos palazzo:palazzi intaglio:intaglios
signore:signori signora:signore lira:lire scudo:scudi
soldo:soldi ragazzo:ragazzi bambino:bambinos
timpano:timpani
lied:lieder wunderkind:wunderkinder
monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
monseigneur:messeigneurs gentilhomme:gentilshommes
mr:messrs mrs:mesdames
seaman:seamen
krone:kroner krona:kronor eyrir:aurar ore:ores øre:øre
markka:markkaa pfennig:pfennigs zloty:zlotys
inuk:inuit blin:blini oblast:oblasts
kolkhoz:kolkhozes sovkhoz:sovkhozes
mujahid:mujahideen fedayee:fedayeen talib:taliban
alim:ulema
os:ora genu:genua cornu:cornua
femur:femurs ulna:ulnae
iter:itinera
caput:capita sinciput:sincipita occiput:occiputs foramen:foramina
stamen:stamens numen:numina lumen:lumens nomen:nomina
cognomen:cognomens abdomen:abdomens specimen:specimens
rumen:rumina putamen:putamina tegmen:tegmina culmen:culmina
acumen:acumens bitumen:bitumens cerumen:cerumens
cyclamen:cyclamens
paterfamilias:patresfamilias materfamilias:matresfamilias
vas:vasa pancreas:pancreases atlas:atlases
aircraftman:aircraftmen
ascus:asci naiad:naiads dryad:dryads
passerby:passersby hanger-on:hangers-on
runner-up:runners-up looker-on:lookers-on listener-in:listeners-in
summer-up:summers-up washer-up:washers-up
lay-by:lay-bys stand-by:stand-bys
court-martial:courts-martial
notary-public:notaries-public
poet-laureate:poets-laureate
man-of-war:men-of-war
will-o'-the-wisp:will-o'-the-wisps
jack-in-the-box:jack-in-the-boxes jack-o'-lantern:jack-o'-lanterns
ne'er-do-well:ne'er-do-wells forget-me-not:forget-me-nots
agent-provocateur:agents-provocateurs
cul-de-sac:cul-de-sacs
tete-a-tete:tete-a-tetes
aide-de-camp:aides-de-camp aide-memoire:aides-memoire
fleur-de-lis:fleurs-de-lis fleur-de-lys:fleurs-de-lys
coup:coups
roman-a-clef:romans-a-clef objet-d'art:objets-d'art
cri-de-coeur:cris-de-coeur
bon-vivant:bons-vivants femme-fatale:femmes-fatales
feme-covert:femes-covert
billet-doux:billets-doux
teaspoonful:teaspoonfuls
eisteddfod:eisteddfodau
talisman:talismans
ottoman:ottomans
pharmacopoeia:pharmacopoeias
hoof:hooves
beef:beefs
staff:staffs
turf:turfs
soliloquy:soliloquies colloquy:colloquies obloquy:obloquies
guy:guys
trellis-work:trellis-works
mousse:mousses
polis:poleis necropolis:necropolises acropolis:acropolises
domino:dominoes
dwarf:dwarfs
stratum:strata substratum:substrata
magus:magi
chrysanthemum:chrysanthemums
lens:lenses
summons:summonses
mews:mews
bathos:bathoses
cyclops:cyclopes
muskox:muskoxen manservant:menservants womanservant:womenservants
bijou:bijoux lev:leva loti:maloti matzah:matzot anthelion:anthelia
cantharis:cantharides
""")

_SPACED = {
    "magnum opus": "magnum opuses", "cul de sac": "cul de sacs",
    "coup d'etat": "coups d'etat", "coup d'état": "coups d'état",
    "coup de grace": "coups de grace", "hors d'oeuvre": "hors d'oeuvres",
    "hors d'œuvre": "hors d'œuvres", "fait accompli": "faits accomplis",
    "femme fatale": "femmes fatales", "faux pas": "faux pas",
    "bon mot": "bons mots", "bete noire": "betes noires",
    "bête noire": "bêtes noires", "enfant terrible": "enfants terribles",
    "nouveau riche": "nouveaux riches", "idee fixe": "idees fixes",
    "piece de resistance": "pieces de resistance",
    "agent provocateur": "agents provocateurs", "grand prix": "grands prix",
    "cause celebre": "causes celebres", "cause célèbre": "causes célèbres",
    "prix fixe": "prix fixes", "objet d'art": "objets d'art",
    "nom de plume": "noms de plume", "nom de guerre": "noms de guerre",
    "passer by": "passers by", "curriculum vitae": "curricula vitae",
    "vol-au-vent": "vol-au-vents", "vas deferens": "vasa deferentia",
    "chaise longue": "chaises longues", "sergeant major": "sergeants major",
    "sergeant-major": "sergeants-major", "jack of all trades": "jacks of all trades",
    "jack-of-all-trades": "jacks-of-all-trades",
    "princess royal": "princesses royal",
    "alma mater": "alma maters",
    "alter ego": "alter egos", "prima donna": "prima donnas",
    "persona non grata": "personae non gratae",
    "terminus ad quem": "termini ad quem", "locum tenens": "locum tenentes",
    "modus operandi": "modi operandi", "modus vivendi": "modi vivendi",
    "casus belli": "casus belli", "lapsus linguae": "lapsus linguae",
    "homo sapiens": "homo sapiens", "deus ex machina": "dei ex machina",
    "bon vivant": "bons vivants", "film noir": "films noirs",
    "deja vu": "deja vus", "vis-a-vis": "vis-a-vis",
    "vis-à-vis": "vis-à-vis", "pied-a-terre": "pieds-a-terre",
    "pied-à-terre": "pieds-à-terre", "trompe l'oeil": "trompe l'oeils",
    "court martial": "courts martial", "notary public": "notaries public",
    "poet laureate": "poets laureate", "heir apparent": "heirs apparent",
    "heir-apparent": "heirs-apparent", "heir presumptive": "heirs presumptive",
    "body politic": "bodies politic", "sum total": "sum totals",
    "time immemorial": "times immemorial", "knight errant": "knights errant",
    "knight-errant": "knights-errant", "president elect": "presidents elect",
    "professor emeritus": "professors emeriti", "battle royal": "battles royal",
    "knight templar": "knights templar", "minister plenipotentiary":
    "ministers plenipotentiary", "astronomer royal": "astronomers royal",
    "lord chancellor": "lord chancellors",
}

# Endings that keep their irregular plural in any compound (grandchild, ...).
_SUFFIX_IRREGULAR = [
    ("woman", "women"), ("child", "children"), ("person", "people"),
    ("foot", "feet"), ("tooth", "teeth"), ("goose", "geese"),
    ("mouse", "mice"), ("louse", "lice"),
    ("sheep", "sheep"), ("deer", "deer"), 
    ("series", "series"), ("species", "species"), ("works", "works"),
    ("penny", "pennies"),
    ("zoon", "zoa"), ("hedron", "hedra"), ("chondrion", "chondria"),
    ("phenomenon", "phenomena"), ("ganglion", "ganglia"),
    ("matrix", "matrices"), ("vertex", "vertices"), ("cortex", "cortices"),
    ("helix", "helices"), ("genus", "genera"), ("corpus", "corpora"),
    ("opus", "opuses"),
]
_SUFFIX_EXCEPT = _w("mongoose sixpenny delouse")

# -man words that are not compounds of "man".
_MAN_S = _w("""
doberman walkman human superhuman subhuman nonhuman roman german norman ottoman talisman shaman
caiman cayman ataman hetman mussulman turcoman turkoman brahman desman
dolman dragoman pullman burman saman toman firman hanuman
musselman yataghan oman toman leman 
""")

# -f / -fe -> -ves (also as the last part of compounds).
_VES = {
    "wife": "wives", "knife": "knives", "life": "lives", "leaf": "leaves",
    "loaf": "loaves", "half": "halves", "calf": "calves", "shelf": "shelves",
    "self": "selves", "elf": "elves", "wolf": "wolves", "thief": "thieves",
    "sheaf": "sheaves", "scarf": "scarves", "wharf": "wharves",
    "hoof": "hooves",
}
_VES_EXCEPT = _w("""still-life lowlife belief relief disbelief unbelief pelf delf
golf """)

# -o -> -oes.
_OES = _w("""
fresco grotto portico potato tomato hero antihero superhero echo veto torpedo embargo cargo mosquito
domino negro mango tornado volcano buffalo go no dingo jingo lingo
mulatto innuendo desperado bastinado mango supercargo
farrago virago vertigo
peccadillo tornado 

""")

# -us -> -i.
_US_I = _w("""
terminus succubus sarcophagus esophagus calculus narcissus
colossus umbilicus talus alumnus cactus focus fungus nucleus radius stimulus syllabus locus bacillus
incubus magus hippocampus gladiolus
papyrus esophagus oesophagus bronchus humerus thrombus embolus
tumulus cumulus stratus cirrus altocumulus stratocumulus
cirrocumulus cumulonimbus modulus annulus torus
tarsus metatarsus metacarpus streptococcus staphylococcus
pneumococcus meningococcus gonococcus enterococcus micrococcus diplococcus
coccus lactobacillus rhizobus villus microvillus sulcus gyrus
hypothalamus thalamus malleolus malleus acinus
alveolus nucleolus canaliculus homunculus calyculus ramus fundus
limbus meniscus discobolus denarius sestertius
aureus solidus emeritus cubiculus 
polypus scirrhus strobilus thallus
hamulus tophus nidus naevus nevus obelus famulus
rhonchus trochilus 

ductulus dermatophagus trophus locus gynoecius
funiculus fasciculus utriculus sacculus calcaneus
echinus euripus mythus oculus loculus digitus soleus
peritus tribulus xystus conus lituus
modulus archaeus uraeus caduceus 
lacertus murus triumphus cippus
""")

# -us with invariable, or -era / -ora plural.
_US_OTHER = _pairs("""
genus:genera viscus:viscera corpus:corpora
apparatus:apparatuses tempus:tempora ulcus:ulcera
incus:incudes subincus:subincudes latus:latera onus:onuses
""")

# -um -> -a.
_UM_A = _w("""
medium millennium symposium spectrum equilibrium trapezium
cerebellum bacterium cyanobacterium mycobacterium archaebacterium eubacterium datum
erratum corrigendum addendum ovum stratum substratum superstratum
curriculum memorandum desideratum agendum candelabrum
maximum minimum optimum quantum momentum
dictum obiter-dictum phylum subphylum septum labium scholium
cilium flagellum atrium ilium ischium epithelium
endothelium mesothelium myocardium pericardium endocardium perineum
peritoneum periosteum endometrium sputum
capitulum operculum reticulum frenulum diverticulum
simulacrum effluvium 
involucrum indusium labrum sacrum tectum velum vexillum
scutellum scutum tergum sporangium gametangium antheridium archegonium
basidium conidium mycelium pseudopodium hypogeum
hypochondrium pudendum 
consortium 
paramecium ciborium aphrodisium
plasmodium perithecium apothecium synangium hymenium 
propylaeum bronchium brachium
omentum mentum punctum infundibulum
cingulum coagulum tentaculum vasculum spiculum
haustellum haustorium labellum lamellum mendacium
notum pronotum mesonotum puparium
acetabulum antrum bacteriophagum 
hilum ovulum pallium patagium
principium sartorium sclerotium 
triclinium trivium quadrivium gynoecium androecium
residuum continuum 
analogum factum arcanum
pilum pessulum postulatum
quaesitum explanandum definiendum analysandum
planetesimum sudarium tepidarium caldarium frigidarium columbarium
""")

# -a -> -ae.
_A_AE = _w("""
antenna tibia alga alumna larva vertebra nebula pupa lacuna
minutia ulna 
papilla maxilla axilla bursa fossa 
trabecula macula 
exuvia fovea 
hypha seta chela cloaca costa concha tunica
faecula facula faecula nympha gemma stria tessera
lamella columella mandibula maxillula 
microalga macroalga blastula gastrula morula planula
ootheca spermatheca theca 
vena vesica bulla ala ampulla 
cypsela glabella glumella ligula lodicula lorica
macroalga palea patera pinnula 
plica radula rima scala scopula
sequela silicula siliqua squama stipula
taenia trochlea 
valvula vibrissa zoaea
zoea intima 
hydrotheca foveola fimbria fenestra cisterna
chorda carinula auricula arteriola arista
aula 
""")

# -a -> -ata.
_A_ATA = _w("""
stigma stoma schema zygoma 
gumma condyloma 
""")


# -is words that simply take -es.
_IS_ES = _w("""
iris ibis pelvis penis trellis metropolis cannabis mantis marquis
clitoris portcullis chrysalis proboscis dais tennis hubris kris orris
necropolis acropolis megalopolis cosmopolis brewis bis glottis epiglottis
loris slow-loris syphilis tamis arris parvis
clematis amaryllis aegis pastis ambergris verdigris
propolis cassis vis finis 
""")

# ch pronounced /k/.
_CH_K = _w("""
conch stomach monarch patriarch matriarch oligarch eunuch loch epoch tech czech
hierarch tetrarch heresiarch almanach pibroch mach bach triptych diptych
polyptych squillarch exarch biotech fintech hi-tech high-tech 
sumach tribrach ethnarch anarch nomarch broch cromlech pentateuch
moloch pentarch
""")

# -z / -s doubled or not is resolved here.
_SS_DOUBLE = _w("quiz whiz fez wiz biz showbiz squiz")

_FIRST_HEAD = re.compile(
    r"^([^\s-]+)([\s-])((?:in|of|at|to|on|up|by|de|du|des|d'\w+|a|à|la|with|"
    r"without|for|from|under|over|out|off|down|through|about|upon|aux?|"
    r"general|elect|errant|designate|emeritus|laureate|martial|"
    r"presumptive|apparent|regnant|consort)(?:[\s-].*)?)$")

# Hyphenated words where the last part takes the ending after all.
_PARTICLES = _w("""in on up by to off out down over under through about away
back""")
_AGENT_EXTRA = _w("""passer runner hanger looker listener washer filler
fixer """)
_HEAD_NOUNS_OK = _w("general elect errant designate laureate martial "
                    "presumptive apparent regnant consort")
_GENERAL = _w("""attorney secretary solicitor governor postmaster surgeon
paymaster surveyor inspector consul adjutant auditor comptroller director
procurator advocate""")
_NOT_HEAD = _w("""jack will forget ne'er stick johnny merry good happy
one two three four free ready made higher hard well touch pick
step tete tête face""")


def _ends_compound(word, base):
    """True if word is base itself or a plausible compound ending in it."""
    return word == base or (word.endswith(base) and len(word) - len(base) >= 2)


def _single(w):
    """Plural of one word without spaces or hyphens."""
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w in _SAME:
        return w
    if w in _US_OTHER:
        return _US_OTHER[w]

    if w not in _SUFFIX_EXCEPT and not w.endswith("mongoose"):
        for sing, plur in _SUFFIX_IRREGULAR:
            if w.endswith(sing) and len(w) - len(sing) >= 2:
                return w[:-len(sing)] + plur
    if w.endswith("fish"):
        return w
    if w.endswith("man") and w not in _MAN_S:
        return w[:-3] + "men"

    # f / fe
    if w not in _VES_EXCEPT and w.endswith(("f", "fe")):
        for sing, plur in _VES.items():
            if _ends_compound(w, sing) and not w.endswith(
                    ("belief", "relief")):
                return w[:-len(sing)] + plur
        return w + "s"

    # Latin and Greek
    if w.endswith("us"):
        if w in _US_I:
            return w[:-2] + "i"
        if w.endswith(("coccus", "bacillus")):
            return w[:-2] + "i"
        return w + "es"
    if w.endswith("um"):
        if w in _UM_A or w.endswith(
                ("bacterium", "thelium", "cardium", "sporangium", "ovum")):
            return w[:-2] + "a"
        return w + "s"
    if w.endswith("a"):
        if w in _A_AE:
            return w + "e"
        if w in _A_ATA:
            return w + "ta"
        return w + "s"
    if w.endswith("itis"):
        return w[:-2] + "ides" if w not in _IS_ES else w + "es"
    if w.endswith("is"):
        if w in _IS_ES or w.endswith("polis"):
            return w + "es"
        return w[:-2] + "es"
    if w.endswith(("trix",)) and len(w) > 6:
        return w[:-1] + "ces"
    if w.endswith("eau"):
        return w + "x"

    # Regular spelling rules
    if w.endswith("ch"):
        return w + ("s" if w in _CH_K or w.endswith(("arch", "tych", "tech"))
                    and w not in _w("arch march starch larch parch search "
                                    "research overarch cornstarch countermarch "
                                    "frogmarch")
                    and not w.endswith(("search", "starch", "march"))
                    else "es")
    if w.endswith("z"):
        if w in _SS_DOUBLE or w.endswith("quiz"):
            return w + "zes"
        return w + "es"
    if w.endswith(("s", "x", "sh")):
        return w + "es"
    if w.endswith("y"):
        if len(w) > 1 and (w[-2] not in "aeiou" or w.endswith("quy")):
            return w[:-1] + "ies"
        return w + "s"
    if w.endswith("o"):
        return w + ("es" if w in _OES or w.endswith(
            ("potato", "tomato", "superhero", "antihero", "torpedo", "buffalo")) else "s")
    return w + "s"


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word or word != word.strip():
        core = word.strip()
        return word.replace(core, pluralize(core), 1) if core else word
    if word in _SPACED:
        return _SPACED[word]
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _SAME:
        return word
    if len(word) == 1:
        return word + "'s" if word.isalpha() else word + "s"

    if " " in word or "-" in word:
        dashed = word.replace(" ", "-")
        if dashed in _IRREGULAR:
            plural = _IRREGULAR[dashed]
            return plural.replace("-", " ") if " " in word else plural

        m = _FIRST_HEAD.match(word)
        if m:
            head, sep, rest = m.groups()
            parts = re.split(r"[\s-]", rest)
            first = parts[0]
            if first in _HEAD_NOUNS_OK or first == "emeritus":
                if first != "general" or head in _GENERAL:
                    return _single(head) + sep + rest
            elif len(parts) == 1:
                # runner-up, passer-by; but grown-up, sit-in, take-off
                if first in _PARTICLES and (
                        head in _AGENT_EXTRA or
                        (head.endswith("er") and len(head) > 4
                         and head not in _w("power counter cover under over fewer"))):
                    return _single(head) + sep + rest
            elif head not in _NOT_HEAD and first not in ("a", "à") \
                    and not head.endswith("-"):
                # mother-in-law, editor-in-chief, man of war
                return _single(head) + sep + rest

        # man/woman as first element: both parts change
        m = re.match(r"^(man|woman)([\s-])(servant|doctor|teacher|driver|"
                     r"writer|priest|friend)$", word)
        if m and (m.group(1) == "woman" or m.group(3) == "servant"):
            return _single(m.group(1)) + m.group(2) + _single(m.group(3))

        cut = max(word.rfind(" "), word.rfind("-")) + 1
        last = word[cut:]
        if not last:
            return word + "s"
        if last in _PARTICLES:
            return word[:cut] + (last + "s" if not last.endswith("s") else last)
        if last == "life" and word[:cut] in ("still ", "still-"):
            return word + "s"
        return word[:cut] + _single(last)

    return _single(word)
