"""Pluralize English nouns: pluralize("child") -> "children".

Lookup order: whole-word irregulars, invariant nouns, compounds, irregular
endings, Latin/Greek/French classes, then the regular spelling rules.
Where two plurals are in use, the one judged more common is returned.
"""

import re


def _pairs(text):
    return dict(item.split(":") for item in text.split())


def _words(text):
    return frozenset(text.split())


# Nouns whose plural equals the singular, including plural-only and mass nouns.
# Endings -fish, -sheep, -deer, -craft (vehicles), -ies and -ics: see below.
_INVARIANT = _words("""
moose elk bison swine salmon trout cod carp pike squid shrimp plankton grouse
bream halibut mackerel haddock perch plaice tuna hake bass sturgeon eland
offspring cattle poultry livestock vermin police wildfowl waterfowl
means headquarters crossroads barracks gallows innings shambles kudos bellows
chassis corps rendezvous patois chamois bourgeois precis debris sassafras
pince-nez abattis works gasworks waterworks ironworks steelworks brickworks
swiss chinese japanese portuguese vietnamese taiwanese burmese lebanese maltese
sinhalese siamese senegalese sudanese congolese nepalese iroquois sioux
scissors shears trousers pants jeans shorts pliers tweezers tongs glasses
sunglasses eyeglasses spectacles binoculars pajamas pyjamas clothes tights
leggings knickers panties overalls dungarees breeches thanks goods remains
surroundings whereabouts news measles mumps rickets shingles billiards
diabetes herpes alms amends doldrums dregs eaves smithereens forceps
biceps triceps quadriceps sweepstakes samurai sashimi sushi haiku bonsai
information equipment furniture luggage baggage advice homework housework
software hardware firmware malware freeware shareware rice traffic music
evidence knowledge machinery wildlife money garbage rubbish jewelry jewellery
scenery stationery cutlery weather happiness electricity butter hay
hertz siemens lux baht yen yuan renminbi won quid rand
kinfolk kinsfolk womenfolk menfolk gentlefolk townsfolk merfolk
you dice blues vis-a-vis hoi-polloi inuit
""")

_IRREGULAR = _pairs("""
ox:oxen musk-ox:musk-oxen muskox:muskoxen die:dice person:people
quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes biz:bizzes
this:these that:those i:we he:they she:they it:they
behalf:behalves turf:turfs manservant:menservants gentlewoman:gentlewomen
tenderfoot:tenderfoots bigfoot:bigfoots flatfoot:flatfoots
mongoose:mongooses titmouse:titmice still-life:still-lifes lowlife:lowlifes
cloverleaf:cloverleafs chairperson:chairpersons sabertooth:sabertooths
blouse:blouses
opus:opuses genus:genera subgenus:subgenera corpus:corpora viscus:viscera
os:ossa vas:vasa femur:femurs seraph:seraphim cherub:cherubim
kibbutz:kibbutzim goy:goyim mitzvah:mitzvot moshav:moshavim
graffito:graffiti paparazzo:paparazzi mafioso:mafiosi castrato:castrati
literato:literati cognoscente:cognoscenti illuminato:illuminati
carabiniere:carabinieri condottiere:condottieri biscotto:biscotti
panino:panini zucchino:zucchini raviolo:ravioli lira:lire soldo:soldi
scudo:scudi zecchino:zecchini palazzo:palazzi sgraffito:sgraffiti
ripieno:ripieni tempo:tempos blin:blini spaghetto:spaghetti
stigma:stigmata stoma:stomata schema:schemata kerygma:kerygmata
lemma:lemmas blastema:blastemata bema:bemata
appendix:appendices index:indices subindex:subindices matrix:matrices
vertex:vertices vortex:vortices apex:apices codex:codices cortex:cortices
neocortex:neocortices helix:helices radix:radices calix:calices calyx:calyces
cicatrix:cicatrices varix:varices cervix:cervices caudex:caudices
pontifex:pontifices culex:culices pollex:pollices hallux:halluces
haruspex:haruspices spadix:spadices fornix:fornices cimex:cimices
murex:murices calx:calces falx:falces faex:faeces
larynx:larynges pharynx:pharynges phalanx:phalanges syrinx:syringes
meninx:meninges salpinx:salpinges coccyx:coccyges
ephemeris:ephemerides epididymis:epididymides apsis:apsides aphis:aphides
ascaris:ascarides testis:testes cutis:cutes naris:nares glans:glandes
mons:montes pons:pontes dens:dentes lens:lenses pubis:pubes
lumen:lumina foramen:foramina numen:numina nomen:nomina praenomen:praenomina
agnomen:agnomina putamen:putamina caput:capita eidolon:eidola
imago:imagines logos:logoi topos:topoi hetaira:hetairai kore:korai
kouros:kouroi stela:stelae stele:stelae
beau:beaux chateau:chateaux tableau:tableaux gateau:gateaux
trousseau:trousseaux bandeau:bandeaux rondeau:rondeaux chapeau:chapeaux
flambeau:flambeaux nouveau:nouveaux morceau:morceaux fricandeau:fricandeaux
bijou:bijoux jeu:jeux bateau:bateaux batteau:batteaux
monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
mr:messrs mrs:mesdames
krone:kroner krona:kronor loti:maloti sente:lisente lev:leva
stotinka:stotinki eyrir:aurar markka:markkaa
fellah:fellahin mujahid:mujahideen talib:taliban inuk:inuit
pfennig:pfennigs
passerby:passersby looker-on:lookers-on court-martial:courts-martial
notary-public:notaries-public major-general:major-generals
lieutenant-general:lieutenant-generals brigadier-general:brigadier-generals
jack-in-the-box:jack-in-the-boxes jack-in-the-pulpit:jack-in-the-pulpits
stick-in-the-mud:stick-in-the-muds four-in-hand:four-in-hands
good-for-nothing:good-for-nothings stay-at-home:stay-at-homes
out-of-towner:out-of-towners
point-to-point:point-to-points
agent-provocateur:agents-provocateurs femme-fatale:femmes-fatales
bete-noire:betes-noires
enfant-terrible:enfants-terribles
nouveau-riche:nouveaux-riches faux-pas:faux-pas coup-d'etat:coups-d'etat
hors-d'oeuvre:hors-d'oeuvres objet-d'art:objets-d'art
corpus-callosum:corpora-callosa magnum-opus:magnum-opuses
alter-ego:alter-egos prima-donna:prima-donnas persona-non-grata:personae-non-gratae
curriculum-vitae:curricula-vitae
""")

# Irregular endings that also work in compounds (grandchild, bookshelf).
_ENDINGS = _pairs("""
child:children woman:women person:people tooth:teeth foot:feet goose:geese
mouse:mice louse:lice wife:wives knife:knives life:lives leaf:leaves
loaf:loaves sheaf:sheaves thief:thieves shelf:shelves self:selves
wolf:wolves calf:calves half:halves hoof:hooves scarf:scarves wharf:wharves
dwarf:dwarves vertebra:vertebrae
""")

# Words in -man that are not compounds of "man" (also "-human").
_MAN_S = _words("""
roman german norman ottoman shaman talisman caiman cayman brahman mussulman
turkoman turcoman hetman ataman desman toman dolman dragoman leman walkman
oman yaman pullman roman-a-clef hanuman ramen
""")

_US_I = _words("""
alumnus cactus focus fungus nucleus radius stimulus syllabus locus bacillus
hippocampus thalamus hypothalamus modulus tumulus cumulus stratus cirrus
coccus magus gladiolus papyrus colossus esophagus oesophagus sarcophagus
humerus torus annulus embolus thrombus bronchus villus tarsus metatarsus
carpus metacarpus acinus alveolus canaliculus denarius famulus fundus
glomerulus gyrus hilus homunculus limbus malleolus malleus meniscus naevus
nevus nidus nodulus obolus oculus ramus sestertius solidus sulcus talus
tophus umbilicus uterus calcaneus cuniculus cumulonimbus altocumulus
altostratus cirrocumulus cirrostratus stratocumulus nimbostratus regulus
stylus tribulus anulus loculus rhonchus strobilus thallus aureus gluteus
nucleolus dominus canthus incubus succubus terminus calculus lactobacillus
abacus bolus digitus tylus soredius
""")

_UM_A = _words("""
curriculum datum erratum medium memorandum ovum stratum symposium addendum
corrigendum desideratum candelabrum millennium cilium labium labrum flagellum
mycelium sporangium gametangium archegonium antheridium epithelium
endothelium mesothelium endometrium myocardium pericardium endocardium
phylum subphylum quantum spectrum substratum superstratum septum scutum
dictum effluvium consortium maximum minimum optimum extremum momentum infimum
supremum paramecium ischium ilium acetabulum bacterium clostridium basidium
conidium hilum haustorium infundibulum manubrium mitochondrium operculum
ostium perineum perithecium protozoum puparium reticulum scholium simulacrum
speculum spiculum tectum tegmentum velum vexillum vinculum triclinium
atrium sclerotium plasmodium pseudopodium residuum duodenum hymenium indusium
diverticulum frenulum caecum cecum labellum pallium pilum tenaculum
ommatidium definiendum explanandum notandum rostrum sternum capitulum
sputum principium oogonium ascogonium prothallium
""")

_ON_A = _words("""
criterion phenomenon epiphenomenon automaton ganglion mitochondrion
polyhedron prolegomenon noumenon perihelion aphelion parhelion organon
spermatozoon protozoon metazoon entozoon epizoon ectozoon bryozoon anthozoon
hydrozoon taxon hyperbaton anacoluthon stasimon etymon zoon acroterion
scholion hapteron
""")

_A_AE = _words("""
alga microalga macroalga alumna antenna larva nebula minutia hypha pupa
lacuna lamina supernova papilla tibia scapula ulna maxilla axilla bursa
trachea ampulla areola fovea fossa fimbria gemma glabella macula papula
pinna pleura ruga spatha stria tegula trabecula tunica valvula vesica
exuvia nympha seta scopula squama stipula theca ootheca costa coxa chela
cypsela cloaca blastula gastrula lamella ligula mamma mamilla radula taenia
tracheola venula vena vibrissa bulla cisterna columella concha cupula fascia
conjunctiva cochlea uvula fibula patella
amphora faecula fenestra
""")

_O_OES = _words("""
potato tomato hero superhero antihero echo reecho veto torpedo embargo
mosquito volcano supervolcano buffalo tornado mango cargo negro dingo go no
jingo desperado bastinado farrago vertigo fresco bravado dado domino
innuendo mulatto archipelago calico
""")

# "ch" pronounced /k/ (also any "-arch" title such as monarch).
_CH_S = _words("""
stomach epoch eunuch loch czech tech triptych diptych polyptych pentaptych
tetraptych mach pibroch moloch cromlech coronach almanach biotech fintech
edtech high-tech och laich quaich mach bach
""")
_ARCH = re.compile(r"(?:mon|tri|matri|patri|olig|hier|tetr|heresi|ex|ep|an|"
                   r"squire|nom|polem|aut|pent|gymnasi|hipp|es|end|chili)arch$")

# Words in -sis/-xis that simply add -es.
_SIS_REGULAR = _words("cassis coreopsis")

_VEHICLE = re.compile(r"(?:air|space|hover|water|rotor|sea|land|motor|"
                      r"surface-effect-)craft$")

_HEAD_FIRST = _words("in of at de du a la with for from under")
_PARTICLES = _words("by up on in out off down over away")
_POSTPOSED = _words("""
general martial elect laureate apparent presumptive emeritus designate
extraordinaire errant regnant manque militant politic
""")


def _compound(word):
    """Plural of a hyphenated or spaced noun, or None if not a compound."""
    parts = re.split(r"([- ])", word)
    if len(parts) < 3 or not all(parts):
        return None
    dashed = "-".join(parts[::2])
    if dashed in _IRREGULAR and dashed != word:
        plural = _IRREGULAR[dashed]
        return plural.replace("-", " ") if "-" not in word else plural
    if dashed in _INVARIANT:
        return word
    head, rest = parts[0], parts[2::2]
    if (len(rest) > 1 and rest[0] in _HEAD_FIRST and len(head) > 2
            and rest[0] != "a"):
        return pluralize(head) + "".join(parts[1:])
    if rest[-1] == "law" and "in" in rest:
        return pluralize(head) + "".join(parts[1:])
    if len(rest) == 1:
        if rest[0] in _POSTPOSED:
            return pluralize(head) + "".join(parts[1:])
        if rest[0] in _PARTICLES:
            if re.search(r"(?:er|or)$", head):      # runner-up, passer-by
                return pluralize(head) + "".join(parts[1:])
            return word + "s"                       # grown-up, stand-by
        if head in ("man", "woman") and rest[0] in _words(
                "servant doctor teacher driver"):
            return pluralize(head) + parts[1] + pluralize(rest[0])
    return "".join(parts[:-1]) + pluralize(parts[-1])


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _INVARIANT:
        return word

    compound = _compound(word)
    if compound is not None:
        return compound

    if (word.endswith(("fish", "sheep", "deer", "corps", "ies"))
            or _VEHICLE.search(word)
            or (word.endswith("ics") and len(word) > 5)):
        return word

    if word == "elf":
        return "elves"
    for end, plural in _ENDINGS.items():
        if word.endswith(end):
            return word[:-len(end)] + plural
    if word.endswith("man") and len(word) >= 3:
        if word in _MAN_S or word.endswith("human"):
            return word + "s"
        return word[:-2] + "en"

    # Latin and Greek classes.
    if word in _US_I or word.endswith("coccus"):
        return word[:-2] + "i"
    if word in _UM_A or word.endswith("bacterium"):
        return word[:-2] + "a"
    if word in _ON_A:
        return word[:-2] + "a"
    if word in _A_AE:
        return word + "e"
    if word.endswith("trix"):
        return word[:-1] + "ces"
    if word.endswith("itis"):
        return word[:-1] + "des"
    if word.endswith(("sis", "xis")) and word not in _SIS_REGULAR:
        return word[:-2] + "es"

    # Regular spelling rules.
    if word in _O_OES:
        return word + "es"
    if word in _CH_S or _ARCH.search(word):
        return word + "s"
    if word.endswith(("s", "x", "z", "ch", "sh")):
        return word + "es"
    if re.search(r"(?:[^aeiou]|qu)y$", word):
        return word[:-1] + "ies"
    return word + "s"
