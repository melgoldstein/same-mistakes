"""English noun pluralisation: pluralize(word) -> plural form."""

import re

_VOWELS = "aeiou"


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Whole-word irregular plurals.
_IRREGULAR = _pairs("""
ox:oxen die:dice penny:pennies person:people brother:brothers cow:cows
quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes biz:bizzes
this:these that:those i:we he:they she:they it:they
is:are was:were has:have
genus:genera corpus:corpora opus:opera viscus:viscera
magnum-opus:magnum-opuses
testis:testes penis:penises iris:irises clitoris:clitorises
pelvis:pelvises trellis:trellises metropolis:metropolises
necropolis:necropolises acropolis:acropolises megalopolis:megalopolises
cannabis:cannabises ibis:ibises tennis:tennises mantis:mantises
marquis:marquises portcullis:portcullises chrysalis:chrysalises
epidermis:epidermises dermis:dermises glottis:glottises
epiglottis:epiglottises proboscis:proboscises
cutlass:cutlasses bis:bises brewis:brewises
kris:krises dais:daises loris:lorises tigris:tigrises
arthritis:arthritides hepatitis:hepatitides meningitis:meningitides
iambus:iambuses ephemeris:ephemerides
sphinx:sphinxes larynx:larynges pharynx:pharynges phalanx:phalanges
syrinx:syringes meninx:meninges coccyx:coccyges calyx:calyces
appendix:appendices index:indices matrix:matrices vertex:vertices
vortex:vortices cortex:cortices apex:apices codex:codices
helix:helices radix:radices directrix:directrices cicatrix:cicatrices
dominatrix:dominatrices executrix:executrices simplex:simplices
caudex:caudices pontifex:pontifices ilex:ilexes varix:varices
calix:calices fornix:fornices cervix:cervices murex:murices
chairperson:chairpersons mother-superior:mothers-superior
testatrix:testatrices administratrix:administratrices
subindex:subindices submatrix:submatrices neocortex:neocortices
schema:schemata stigma:stigmata stoma:stomata
genie:genies seraph:seraphim cherub:cherubim kibbutz:kibbutzim
goy:goyim moshav:moshavim mitzvah:mitzvot
paparazzo:paparazzi libretto:libretti graffito:graffiti
mafioso:mafiosi virtuoso:virtuosos castrato:castrati
literato:literati illuminato:illuminati carabiniere:carabinieri
dilettante:dilettantes condottiere:condottieri cicerone:ciceroni
concertino:concertinos signore:signori signora:signore lira:lire
biscotto:biscotti panino:panini raviolo:ravioli zucchetto:zucchetti
spaghetto:spaghetti tifoso:tifosi cognoscente:cognoscenti
palazzo:palazzi putto:putti intaglio:intaglios
bildungsroman:bildungsromane lied:lieder leitmotiv:leitmotivs
blini:blini zloty:zlotys markka:markkaa penni:pennia
krone:kroner krona:kronor eyrir:aurar
ovum:ova octopus:octopuses platypus:platypuses
sir:sirs madam:mesdames madame:mesdames monsieur:messieurs
mademoiselle:mesdemoiselles mister:messrs
bon-mot:bons-mots cul-de-sac:cul-de-sacs
lens:lenses summons:summonses atlas:atlases
mongoose:mongooses blouse:blouses
beef:beefs staff:staffs talus:tali os:ossa
imago:imagines virago:viragoes vas:vasa mos:mores
lemma:lemmas dogma:dogmas trauma:traumas enema:enemas
kudos:kudos pathos:pathoses rhinoceros:rhinoceroses
albatross:albatrosses octahedron:octahedra
iris:irises gas:gases bus:buses yes:yeses plus:pluses minus:minuses
glans:glandes sal:sals mythos:mythoi topos:topoi
tempo:tempos basis:bases axis:axes
passerby:passersby passer-by:passers-by hanger-on:hangers-on
runner-up:runners-up looker-on:lookers-on listener-in:listeners-in
court-martial:courts-martial notary-public:notaries-public
aide-de-camp:aides-de-camp agent-provocateur:agents-provocateurs
femme-fatale:femmes-fatales nouveau-riche:nouveaux-riches
fait-accompli:faits-accomplis enfant-terrible:enfants-terribles
cause-celebre:causes-celebres curriculum-vitae:curricula-vitae
coup-d'etat:coups-d'etat grand-prix:grands-prix
hors-d'oeuvre:hors-d'oeuvres billet-doux:billets-doux
attorney-general:attorneys-general
director-general:directors-general secretary-general:secretaries-general
governor-general:governors-general surgeon-general:surgeons-general
solicitor-general:solicitors-general postmaster-general:postmasters-general
auditor-general:auditors-general consul-general:consuls-general
poet-laureate:poets-laureate heir-apparent:heirs-apparent
heir-presumptive:heirs-presumptive body-politic:bodies-politic
sergeant-major:sergeants-major knight-errant:knights-errant
professor-emeritus:professors-emeriti president-elect:presidents-elect
battle-royal:battles-royal chaise-longue:chaises-longues
tableau-vivant:tableaux-vivants prix-fixe:prix-fixes
roman-a-clef:romans-a-clef jack-in-the-box:jack-in-the-boxes
manservant:menservants gentleman-farmer:gentlemen-farmers
woman-doctor:women-doctors man-of-war:men-of-war
will-o'-the-wisp:will-o'-the-wisps ne'er-do-well:ne'er-do-wells
forget-me-not:forget-me-nots
""")

# Same form in singular and plural.
_UNCHANGED = set("""
sheep deer moose swine elk bison fish shrimp salmon trout cod carp squid
plaice halibut mackerel pike tuna haddock grouse reindeer aircraft
spacecraft hovercraft watercraft rotorcraft offspring series species
subspecies superspecies miniseries means crossroads headquarters barracks
gallows bellows shambles gasworks waterworks steelworks ironworks
brickworks glassworks saltworks waxworks kennels innings mews sweepstakes
chassis corps precis rendezvous patois faux-pas faux bourgeois chamois
debris apropos pants trousers jeans shorts scissors tweezers pliers
glasses spectacles binoculars goggles tongs shears pajamas pyjamas
clothes tights leggings overalls knickers thanks news mathematics physics
economics politics athletics gymnastics linguistics ethics
electronics measles mumps rabies diabetes billiards molasses
information equipment furniture luggage baggage rice advice
knowledge software hardware homework housework music
traffic jewelry jewellery machinery scenery evidence
cattle police poultry vermin livestock plankton
samurai ninja sashimi sushi yen yuan baht won renminbi rand
kohlrabi dice data bacteria people
counterintelligence hertz kilohertz megahertz gigahertz lux siemens
shaman's biceps triceps quadriceps forceps
chinese japanese portuguese vietnamese swiss burmese maltese taiwanese
lebanese sudanese congolese senegalese nepalese javanese balinese sinhalese
iroquois sioux inuit maori
amends doldrums alms remains outskirts premises earnings savings
cannon nous insignia
pince-nez kamikaze golf
gemsbok bream roe turbot whitefish
congeries facies superficies undies
""".split()) - {"shaman's", "kamikaze", "golf", "gemsbok", "kennels", "bream",
                "turbot", "nous", "faux", "cannon", "roe", "kohlrabi", "ninja"}

# Irregular word endings that also work inside compounds.
_IRREGULAR_ENDINGS = [
    ("woman", "women"), ("child", "children"), ("person", "people"),
    ("foot", "feet"), ("tooth", "teeth"), ("goose", "geese"),
    ("dormouse", "dormice"), ("titmouse", "titmice"),
    ("mouse", "mice"), ("louse", "lice"),
    ("knife", "knives"), ("wife", "wives"), ("life", "lives"),
    ("leaf", "leaves"), ("loaf", "loaves"), ("sheaf", "sheaves"),
    ("thief", "thieves"), ("shelf", "shelves"), ("wolf", "wolves"),
    ("calf", "calves"), ("half", "halves"), ("scarf", "scarves"),
    ("wharf", "wharves"), ("hoof", "hooves"), ("dwarf", "dwarves"),
    ("myself", "ourselves"), ("yourself", "yourselves"),
    ("himself", "themselves"), ("herself", "themselves"),
    ("itself", "themselves"),
    ("craft", "craft"), ("fish", "fish"), ("sheep", "sheep"),
    ("deer", "deer"), ("species", "species"), ("series", "series"),
    ("works", "works"),
    ("penny", "pennies"),
]
_ENDING_EXCEPTIONS = {
    "blouse": "blouses", "delouse": "delouses", "still life": "still lifes",
    "still-life": "still-lifes", "handicraft": "handicrafts",
    "craft": "crafts", "witchcraft": "witchcrafts", "kraft": "krafts",
    "stagecraft": "stagecrafts", "woodcraft": "woodcrafts",
    "needlecraft": "needlecrafts", "handcraft": "handcrafts",
    "statecraft": "statecrafts",
    "lowlife": "lowlifes", "tenderfoot": "tenderfoots",
    "bigfoot": "bigfoots", "hotfoot": "hotfoots",
    "sabretooth": "sabretooths", "sabertooth": "sabertooths",
    "bluetooth": "bluetooths", "behalf": "behalves",
}
_F_WORDS = {"self": "selves", "elf": "elves"}

# Words in -man that are not compounds of "man".
_MAN_S = set("""
human german roman shaman talisman ottoman caiman cayman norman brahman
mussulman turkoman hetman ataman toman desman dolman dragoman
superhuman subhuman nonhuman inhuman ramen pullman burman
hanuman zaman saman ahriman daman firman landsman's saaman leman soman
talaman catamaran roman-a-clef transhuman posthuman protohuman
""".split())

# -o words that take -oes.
_OES = set("""
potato tomato hero echo veto torpedo embargo negro mosquito domino
volcano tornado buffalo mango cargo mulatto motto innuendo jingo lingo
dingo go no peccadillo desperado bastinado bravado fresco
manifesto superhero antihero outgo forgo dado archipelago
noncombatant vertigo farrago fiasco grotto portico calico
buboe bubo tobacco virago hobo weirdo stucco mestizo
""".split()) - {"bravado", "noncombatant", "buboe", "manifesto", "fiasco",
                "tobacco", "hobo", "weirdo", "mestizo", "archipelago",
                "stucco", "fresco", "dado", "vertigo"} | {"fresco"}

# -us -> -i
_US_I = set("""
alumnus cactus focus fungus nucleus radius stimulus syllabus locus bacillus
terminus hippopotamus incubus succubus magus modulus calculus cumulus
stratus cirrus nimbus emeritus abacus tumulus torus thesaurus uterus
esophagus oesophagus sarcophagus streptococcus staphylococcus coccus
pneumococcus gonococcus meningococcus enterococcus diplococcus
humerus gladiolus bronchus villus thrombus embolus
annulus homunculus nautilus papyrus colossus narcissus
hypothalamus thalamus rhombus denarius aureus sestertius solidus
genius umbilicus acinus alveolus malleolus nucleolus
bolus calcaneus canthus cestus cumulonimbus altostratus
cirrocumulus altocumulus stratocumulus cirrostratus nimbostratus
discobolus echinus emeritus euripus famulus fundus gyrus sulcus
hilus limbus lituus meniscus naevus nevus obolus
polypus pylorus ramus rhonchus scirrhus strobilus stylus tarsus
metatarsus carpus metacarpus thallus tophus tragus
trochilus trochus tylus volvulus zygomaticus lupus
fuscus asparagus eucalyptus hibiscus crocus
tetanus gluteus soleus rectus epicanthus hallux
cubitus dactylus peritus trapezius triumphus
""".split()) - {"lupus", "asparagus", "hibiscus", "crocus", "tetanus",
                "genius", "nimbus", "bolus", "hallux", "euripus",
                "cestus", "abacus", "uterus", "solidus",
                "eucalyptus", "thesaurus", "nautilus", "narcissus",
                "colossus", "umbilicus", "rhombus", "hippopotamus",
                "papyrus"}

# -um -> -a
_UM_A = set("""
addendum agendum bacterium curriculum datum erratum medium memorandum
millennium ovum stratum symposium spectrum corrigendum desideratum
candelabrum dictum effluvium emporium encomium gymnasium honorarium
quantum rostrum sanctum scrotum septum serum sternum substratum
superstratum ultimatum vacuum velum aquarium referendum
arboretum atrium cerebellum cerebrum cilium compendium consortium
cranium duodenum equilibrium flagellum forum fulcrum
ileum ilium interregnum labium labrum maximum minimum optimum
momentum moratorium mycelium myocardium neurum operculum ostium
pericardium perineum peritoneum phylum planetarium plectrum
podium epithelium endothelium endometrium ganglium
proscenium pudendum reticulum rectum sacrum sanatorium
simulacrum solarium speculum sporangium stadium trapezium
triclinium vivarium terrarium paramecium pallium
cyanobacterium mycobacterium definiendum definiens notandum
residuum continuum colloquium subphylum tympanum ischium
scholium symposium sputum hymenium perithecium archegonium
antheridium conidium basidium ascidium gonidium
infundibulum sensorium
""".split()) - {"vacuum", "ultimatum", "aquarium", "forum", "stadium",
                "gymnasium", "emporium", "planetarium", "podium", "serum",
                "rostrum", "sanctum", "scrotum", "moratorium", "sanatorium",
                "solarium", "terrarium", "rectum", "duodenum",
                "premium", "definiens", "neurum", "cranium", "compendium",
                "trapezium", "plectrum", "sternum",
                "interregnum", "proscenium", "tympanum", "arboretum"}

# -on -> -a
_ON_A = set("""
criterion phenomenon automaton ganglion noumenon prolegomenon
organon hyperbaton asyndeton oxymoron mitochondrion hedron
spermatozoon protozoon metazoon entozoon epizoon taxon parhelion
perihelion aphelion anacoluthon etymon epiphenomenon
""".split()) - {"hedron"}

# -a -> -ae
_A_AE = set("""
alga alumna larva vertebra antenna formula nebula nova supernova
pupa lacuna lamina minutia persona amoeba
vita aorta areola axilla bursa cornea fibula tibia patella scapula
trachea ulna maxilla papilla macula fovea
fistula hydra hyphema hypha exuvia faecula fossa
hyphae lamella medulla mamma nympha papula
placenta scoria tessera tegula trabecula tuba uvula vagina
vesica zoea chela cloaca costa fascia gemma glabella
microalga macroalga cicada differentia conjunctiva
""".split()) - {"nova", "supernova", "amoeba", "persona", "hydra", "aorta",
                "cornea", "placenta", "tuba", "uvula", "vagina", "hyphema",
                "hyphae", "scoria", "areola", "gemma", "medulla",
                "cicada", "conjunctiva", "fistula", "patella", "tibia"}

_EAU_X = set("""
bureau chateau tableau plateau gateau beau bateau trousseau
portmanteau flambeau rondeau nouveau tonneau jeu lieu milieu adieu
""".split()) - {"bureau", "plateau", "portmanteau", "lieu", "milieu",
                "adieu", "tonneau"} | {"rouleau", "fabliau", "morceau",
                                       "château", "gâteau", "chapeau", "manteau", "berceau"}

# -ch pronounced /k/.
_CH_K = re.compile(
    r"(?:stomach|eunuch|epoch|loch|tech|czech|mach|bach|pibroch|sumach|"
    r"triptych|diptych|polyptych|cromlech|almanach|pentateuch|"
    r"(?:mon|patri|matri|olig|hier|tetr|ex|hept|squirearch|gymnasi|"
    r"heresi|ethn|top|an|chili)arch)$")

# -is words that change to -es.
_IS_CHANGE = re.compile(
    r"(?:[aeiouy]sis|psis|xis|osis|ysis|asis|esis|isis|usis|"
    r"stasis|phrasis|ensis|rsis|testis|nemesis)$")

_PREPOSITIONS = {"in", "of", "at", "on", "by", "to", "up", "de", "du",
                 "des", "la", "with", "for", "from", "under", "about",
                 "before", "out", "and", "a", "over"}
_HEADS = {
    "mother", "father", "sister", "brother", "son", "daughter", "parent",
    "man", "woman", "lady", "gentleman", "maid", "matron", "commander",
    "editor", "sergeant", "officer", "chief", "head", "secretary", "member",
    "prisoner", "bird", "lily", "jack", "master", "justice", "attorney",
    "lord", "lieutenant", "coat", "rule", "point", "bill", "right", "piece",
    "cat", "work", "state", "act", "soldier", "friend", "hanger", "looker",
    "passer", "runner", "listener", "stander", "filler", "fixer", "caller",
    "love", "flower", "fleur", "tour", "coup", "chef", "aide", "piece",
    "nom", "pied", "comrade", "brothers", "cousin", "aunt", "uncle", "law",
    "writer", "artist", "doctor", "scholar", "mate", "man", "power",
    "place", "port", "letter", "court", "next", "step", "house",
    "standard", "rite", "word", "matter", "code", "line", "cost", "unit",
    "way", "child", "loaf", "cup", "glass", "slice", "bag", "leader",
    "goer", "picker", "washer", "putter",
} - {"next", "jack", "brothers", "love", "law", "step"}
_WHOLE_COMPOUNDS = {"pied-a-terre": "pieds-a-terre",
                    "pied-à-terre": "pieds-à-terre",
                    "tete-a-tete": "tete-a-tetes",
                    "tour de force": "tours de force",
                    "jack-of-all-trades": "jacks-of-all-trades",
                    "head-to-head": "head-to-heads",
                    "word-of-mouth": "words-of-mouth",
                    "coat-of-arms": "coats-of-arms",
                    "court-martial": "courts-martial",
                    "step-by-step": "step-by-steps"}

_DOUBLE_Z = {"quiz", "whiz", "wiz", "fez", "biz", "swiz", "squiz"}


def _regular(w):
    if w.endswith("y"):
        if len(w) > 1 and (w[-2] not in _VOWELS or w.endswith("quy")):
            return w[:-1] + "ies"
        return w + "s"
    if w.endswith("ch"):
        return w + ("s" if _CH_K.search(w) else "es")
    if w.endswith("z"):
        if w in _DOUBLE_Z:
            return w + "zes"
        return w + "es"
    if w.endswith(("s", "x", "sh")):
        return w + "es"
    return w + "s"


def _single(w):
    """Pluralise a word without spaces or hyphens."""
    for table in (_IRREGULAR, _ENDING_EXCEPTIONS, _F_WORDS):
        if w in table:
            return table[w]
    if w in _UNCHANGED:
        return w
    if w in _MAN_S:
        return w + "s"
    for sing, plur in _IRREGULAR_ENDINGS:
        if w.endswith(sing):
            return w[:-len(sing)] + plur
    if w.endswith("man"):
        return w[:-3] + "men"
    if w in _OES:
        return w + "es"
    if w in _US_I or (w.endswith("coccus")):
        return w[:-2] + "i"
    if w in _UM_A:
        return w[:-2] + "a"
    if w in _ON_A or w.endswith("hedron"):
        return w[:-2] + "a"
    if w in _A_AE:
        return w + "e"
    if w in _EAU_X:
        return w + "x"
    if w.endswith("is") and _IS_CHANGE.search(w):
        return w[:-2] + "es"
    if w.endswith("itis"):
        return w[:-2] + "ides"
    return _regular(w)


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word:
        return word
    if word in _WHOLE_COMPOUNDS:
        return _WHOLE_COMPOUNDS[word]
    if word in _ENDING_EXCEPTIONS:
        return _ENDING_EXCEPTIONS[word]
    if " " in word or "-" in word:
        key = word.replace(" ", "-")
        if key in _IRREGULAR:
            plural = _IRREGULAR[key]
            return plural.replace("-", " ") if " " in word else plural
        if key in _UNCHANGED:
            return word
        parts = re.split(r"([ -])", word)
        # mother-in-law -> mothers-in-law
        if len(parts) > 2 and parts[2] in _PREPOSITIONS and (
                parts[0] in _HEADS or (" " in word and len(parts) > 3)):
            parts[0] = _single(parts[0])
        else:
            parts[-1] = _single(parts[-1])
        return "".join(parts)
    return _single(word)
