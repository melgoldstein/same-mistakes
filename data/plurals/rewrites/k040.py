"""English noun pluralization: pluralize(word) -> plural form."""

import re


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Whole words with a plural that no rule below gives.
_IRREGULAR = _pairs("""
child:children ox:oxen person:people die:dice penny:pence foot:feet goose:geese
tooth:teeth mouse:mice louse:lice dormouse:dormice man:men woman:women
brother-in-arms:brothers-in-arms cow:cows subgenus:subgenera incus:incudes thorax:thoraces
latus:latera glomus:glomera anthrax:anthraces testis:testes muskox:muskoxen
opus:opera corpus:corpora genus:genera viscus:viscera
soliloquy:soliloquies colloquy:colloquies obloquy:obloquies
quiz:quizzes whiz:whizzes fez:fezzes wiz:wizzes biz:bizzes swiz:swizzes
gas:gases bus:buses yes:yeses plus:pluses pus:puses
cherub:cherubim seraph:seraphim kibbutz:kibbutzim goy:goyim moshav:moshavim
mitzvah:mitzvot golem:golems
beau:beaux bureau:bureaus chateau:chateaux gateau:gateaux tableau:tableaux
plateau:plateaus trousseau:trousseaux portmanteau:portmanteaus eau:eaux
bandeau:bandeaux rondeau:rondeaux flambeau:flambeaux nouveau:nouveaux
jeu:jeux milieu:milieus adieu:adieus lieu:lieus bijou:bijoux
madame:mesdames monsieur:messieurs mademoiselle:mesdemoiselles
sir:sirs mister:misters
libretto:libretti graffito:graffiti paparazzo:paparazzi virtuoso:virtuosos
concerto:concertos mafioso:mafiosi literato:literati castrato:castrati
cognoscente:cognoscenti dilettante:dilettantes illuminato:illuminati
condottiere:condottieri carabiniere:carabinieri panino:panini
zucchino:zucchini raviolo:ravioli signore:signori signora:signore
biscotto:biscotti spaghetto:spaghetti confetto:confetti ripieno:ripieni
bambino:bambini concertino:concertinos lazzarone:lazzaroni scudo:scudi
soldo:soldi palazzo:palazzi putto:putti tondo:tondi zingaro:zingari
stamen:stamens stoma:stomata stigma:stigmata schema:schemata soma:somata
trauma:traumas dogma:dogmas enema:enemas lemma:lemmas carcinoma:carcinomas
leiomyoma:leiomyomas gumma:gummas miasma:miasmas
iris:irises clitoris:clitorises pelvis:pelvises penis:penises
trellis:trellises metropolis:metropolises necropolis:necropolises
acropolis:acropolises megalopolis:megalopolises cosmopolis:cosmopolises
tennis:tennises portcullis:portcullises ibis:ibises mantis:mantises
marquis:marquises cannabis:cannabises epidermis:epidermises
dermis:dermises chrysalis:chrysalises pubis:pubes glottis:glottises
epiglottis:epiglottises cutis:cutes brewis:brewises orchis:orchises
arris:arrises loris:lorises kris:krises tigris:tigrises
proboscis:proboscises amaryllis:amaryllises clematis:clematises
coreopsis:coreopsises bis:bises pastis:pastises haggis:haggises
cuspis:cuspides ephemeris:ephemerides apsis:apsides
aphis:aphides cantharis:cantharides epididymis:epididymides
arthritis:arthritides iritis:iritides hepatitis:hepatitides
dermatitis:dermatitides glans:glandes cul-de-sac:cul-de-sacs
appendix:appendices matrix:matrices vertex:vertices vortex:vortices
index:indices apex:apices cortex:cortices codex:codices helix:helices
radix:radices cervix:cervices calix:calices directrix:directrices
cicatrix:cicatrices dominatrix:dominatrices executrix:executrices
testatrix:testatrices administratrix:administratrices varix:varices
caudex:caudices pontifex:pontifices haruspex:haruspices auspex:auspices
cimex:cimices culex:culices ilex:ilexes murex:murices pollex:pollices
hallux:halluces simplex:simplexes subindex:subindices spadix:spadices
fornix:fornices bisectrix:bisectrices
generatrix:generatrices rectrix:rectrices imperatrix:imperatrices
silex:silexes vibrissa:vibrissae
larynx:larynges pharynx:pharynges phalanx:phalanges syrinx:syringes
meninx:meninges salpinx:salpinges coccyx:coccyges calyx:calyces
sphinx:sphinxes lynx:lynxes minx:minxes jinx:jinxes
crux:cruxes faux:faux roux:roux
falx:falces calx:calces dux:duces
atlas:atlases atlantes:atlantes
canto:cantos octopus:octopuses platypus:platypuses
cyclops:cyclopes biceps:biceps triceps:triceps quadriceps:quadriceps
forceps:forceps
passerby:passersby passer-by:passers-by hanger-on:hangers-on
runner-up:runners-up looker-on:lookers-on onlooker:onlookers
listener-in:listeners-in summing-up:summings-up dressing-down:dressing-downs
court-martial:courts-martial notary:notaries maid-of-honor:maids-of-honor
attorney-general:attorneys-general governor-general:governors-general
solicitor-general:solicitors-general postmaster-general:postmasters-general
secretary-general:secretaries-general surgeon-general:surgeons-general
director-general:directors-general consul-general:consuls-general
inspector-general:inspectors-general
major-general:major-generals lieutenant-general:lieutenant-generals
brigadier-general:brigadier-generals
heir-apparent:heirs-apparent poet-laureate:poets-laureate
knight-errant:knights-errant battle-royal:battles-royal
bon-vivant:bons-vivants agent-provocateur:agents-provocateurs
femme-fatale:femmes-fatales
manservant:menservants gentleman-farmer:gentlemen-farmers
talisman:talismans shaman:shamans human:humans roman:romans german:germans
ottoman:ottomans caiman:caimans cayman:caymans norman:normans
brahman:brahmans mussulman:mussulmans turcoman:turcomans turkoman:turkomans
ataman:atamans hetman:hetmans desman:desmans dolman:dolmans
toman:tomans hanuman:hanumans saman:samans soman:somans
leman:lemans pitman:pitmen ramen:ramen zaman:zamans
superhuman:superhumans subhuman:subhumans nonhuman:nonhumans
prehuman:prehumans ceriman:cerimans landsman:landsmen
mongoose:mongooses vamoose:vamooses papoose:papooses
staff:staffs flagstaff:flagstaffs tipstaff:tipstaffs distaff:distaffs
fish:fish starfish:starfish
djinni:djinn jinni:jinn genie:genies
dais:daises krone:kroner krona:kronor eyrir:aurar ore:ores
lira:lire lev:leva stotinka:stotinki kopek:kopeks lek:leks
pfennig:pfennigs groschen:groschen markka:markkaa penni:pennia
haler:halers zloty:zlotys leu:lei ban:bans litas:litai lats:lati santims:santimi
loti:maloti sente:lisente pula:pula ngwee:ngwee kwacha:kwacha
rand:rand yen:yen won:won yuan:yuan baht:baht renminbi:renminbi
euro:euros paisa:paise agora:agorot sen:sen satang:satang
hertz:hertz siemens:siemens lux:lux
tuareg:tuareg inuk:inuit inukshuk:inuksuit
matryoshka:matryoshkas bolshevik:bolsheviks oblast:oblasts
gastrula:gastrulae ganglion:ganglia
aide-de-camp:aides-de-camp aide-memoire:aides-memoire
homo:homos ego:egos
os:ossa vas:vasa ren:renes pons:pontes dens:dentes lens:lenses mons:montes
rhinoceros:rhinoceroses hippopotamus:hippopotamuses
tripos:triposes cosmos:cosmoses chaos:chaoses asbestos:asbestoses
thermos:thermoses albatross:albatrosses pathos:pathoses ethos:ethoses
topos:topoi kouros:kouroi kore:korai logos:logoi epos:eposes
hapax:hapaxes polis:poleis
lied:lieder bildungsroman:bildungsromane kunstlerroman:kunstlerromane
gestalt:gestalts wunderkind:wunderkinder leitmotiv:leitmotivs
ubermensch:ubermenschen hausfrau:hausfraus autobahn:autobahns
landsknecht:landsknechts land:lands doppelganger:doppelgangers
smorgasbord:smorgasbords
oy:oys buoy:buoys guy:guys
eye:eyes dye:dyes axe:axes ax:axes adze:adzes
numen:numina nomen:nomina cognomen:cognomina praenomen:praenomina
agnomen:agnomina foramen:foramina lumen:lumens
rumen:rumens acumen:acumens abdomen:abdomens cerumen:cerumens
bitumen:bitumens albumen:albumens specimen:specimens regimen:regimens
gravamen:gravamina tegmen:tegmina culmen:culmina putamen:putamina
cyclamen:cyclamens dolmen:dolmens hymen:hymens omen:omens semen:semens
duramen:duramens examen:examens flamen:flamens
sensorium:sensoria
pater:paters mater:maters ibex:ibexes
starets:startsy talib:taliban mujahid:mujahideen fedayee:fedayeen
fellah:fellahin hadith:hadith alim:ulama sharif:sharifs
cestus:cesti census:censuses
tempo:tempos timpano:timpani
virtu:virtus bantu:bantu
kohlrabi:kohlrabies alkali:alkalis
caddis:caddises stapes:stapes
pancreas:pancreases canvas:canvases
sheaf:sheaves
sou:sous
bourgeois:bourgeois
rendezvous:rendezvous
grand-prix:grands-prix prix:prix
femur:femurs
aircraftman:aircraftmen
jack-in-the-box:jack-in-the-boxes jack-o'-lantern:jack-o'-lanterns
will-o'-the-wisp:will-o'-the-wisps johnny-come-lately:johnny-come-latelies
good-for-nothing:good-for-nothings ne'er-do-well:ne'er-do-wells
forget-me-not:forget-me-nots love-in-a-mist:love-in-a-mists
stick-in-the-mud:stick-in-the-muds hole-in-one:holes-in-one
tete-a-tete:tete-a-tetes vis-a-vis:vis-a-vis pick-me-up:pick-me-ups
merry-go-round:merry-go-rounds no-man's-land:no-man's-lands
man-of-war:men-of-war man-o'-war:men-o'-war man-at-arms:men-at-arms
pied-a-terre:pieds-a-terre coup-de-grace:coups-de-grace
two-by-four:two-by-fours hand-me-down:hand-me-downs
free-for-all:free-for-alls cat-o'-nine-tails:cat-o'-nine-tails
ignoramus:ignoramuses
this:these that:those i:we he:they she:they it:they
is:are was:were has:have
""")

_UNCHANGED = set("""
abatis accused acoustics advice aerobics aircraft airspacecraft alms amends
annals apropos arms athletics bacteria baggage balinese barracks bellows
belongings biceps billiards binoculars bison bourgeois boxers bream breeches
brickworks briefs burmese cantonese cards caries carp cattle chamois chassis
checkers children chinese clippers clothes cod congeries congolese
congratulations corps counsel criteria crossroads cutlery darts data debris
deceased deer diabetes dice doldrums dominoes dramatis-personae draughts dregs
dungarees earnings economics electronics elk entrails equipment ethics
eyeglasses facies faux-pas feet fireworks firmware forceps furniture gallows
gasworks geese genetics genitals glasses glassworks goggles goods grayling
grouse gymnastics haddock hake halibut hardware headquarters herpes hoi-polloi
homework hors-d'oeuvre housework hovercraft hundredweight information innings
intelligentsia ironworks iroquois japanese javanese jeans kennels kine
knickers knowledge kudos lebanese leggings lice linguistics livestock luggage
mackerel maltese malware marine-corps mathematics means measles mechanics
media men mews mice money moose mumps nepalese news offal offspring optics
outskirts overalls oxen pajamas pampas panties pants patois pekingese pence
people perch phenomena phonetics physics pike pince-nez pincers plaice pliers
police politics portuguese poultry precis premises printworks proceeds précis
pyjamas quadriceps quid rabies reindeer remains rendezvous rice riches rickets
robotics rotorcraft salmon saltworks samurai sans-culottes sashimi sassafras
savings scabies scissors seacraft secateurs semantics senegalese series
shambles shears sheep shenanigans shingles shorts shrimp siamese sinhalese
sioux slacks smelt smithereens software spacecraft species spectacles squid
statistics steelworks subspecies sudanese suds sunglasses superficies
superspecies surroundings sushi sweepstakes swine swiss taiwanese teeth thanks
tights tongs trews triceps trousers trout tuna turbot tweezers underpants
undersigned undies vermin victuals vietnamese warcraft watercraft waterworks
waxworks whiting women works
""".split())

# -f / -fe words that take -ves; matched also at the end of compounds.
_VES = _pairs("""
wife:wives knife:knives life:lives
calf:calves half:halves elf:elves self:selves shelf:shelves wolf:wolves
leaf:leaves loaf:loaves sheaf:sheaves thief:thieves scarf:scarves
wharf:wharves hoof:hooves dwarf:dwarves beef:beeves
""")
_NOT_VES = {"belief", "disbelief", "relief", "still-life", "lowlife",
            "pelf", "delf"}

# -o words that take -oes.
_OES = set("""
antihero bastinado buffalo calico cargo desperado dingo domino echo embargo
farrago fresco go hero innuendo jingo lingo mango mosquito mulatto negro no
outgo peccadillo portico potato supercargo superhero tomato tornado torpedo
vertigo veto virago volcano
""".split())

# Latin -us -> -i.
_US_I = set("""
abacus acinus altocumulus altostratus alumnus alveolus annulus aspergillus
aureus bacillus bronchus bulbus cactus caduceus calculus canaliculus carpus
cirrocumulus cirrostratus cirrus clypeus coccus colossus corymbus cumulonimbus
cumulus cuniculus dactylus denarius diplococcus discobolus ductulus echinus
embolus emeritus enterococcus esophagus fasciculus flocculus focus fundus
fungus funiculus gladiolus glomerulus gluteus gonococcus gyrus hamulus hilus
hippocampus homunculus humerus hypothalamus incubus lactobacillus latissimus
limbus loculus locus magus malleus meningococcus meniscus metacarpus
metatarsus micrococcus modulus naevus narcissus nevus nidus nimbostratus
nimbus nucleolus nucleus obolus oculus oesophagus papyrus pileus pilus
pneumococcus polypus pylorus radius ramus rectus rhabdus rhonchus sacculus
sarcophagus scirrhus sestertius solidus staphylococcus stimulus stratocumulus
stratus streptococcus strobilus succubus sulcus syllabus talus tarsus terminus
thalamus thallus thesaurus thrombus tophus torulus torus tragus trochus
tubulus tumulus umbilicus uterus utriculus vagus ventriculus villus
""".split())

# -a -> -ae.
_A_AE = set("""
ala alga alula alumna ampulla antenna arteriola axilla blastula bractea bulla
bursa caruncula cella chela cloaca concha costa coxa crista cupula cypsela
exedra exuvia facula fimbria fossa fovea foveola furcula galea gemma gena
glabella hypha infula lacuna lamella larva lingula lorica macroalga macula
mamma mammilla mandibula maxilla maxillula medusa microalga minutia morula
nebula neurula nova nympha ocrea palea palpebra papilla papula penna pinna
pinnula planula pleura plica pupa radula rima ruga scala scapula scopa sequela
seta silicula siliqua spica spina squama stela stria striga subcosta supernova
taenia tegula tenia terebra tessera theca trabecula trachea trochlea tunica
ungula valva valvula venula verruca vertebra vesica vesicula vibrissa vita
vitta vola zoea zona
""".split())

# -um -> -a.
_UM_A = set("""
acetabulum addendum aecium agendum androecium animalculum antependium
antheridium antrum apothecium archaebacterium archegonium ascidium atrium
bacterium basidium brachium caecum caldarium candelabrum capitulum cecum
cerebellum cerebrum cilium cingulum claustrum cleistothecium clostridium
coagulum columbarium compluvium conidium consortium continuum corium
corniculum corrigendum cribellum curriculum cyanobacterium datum desideratum
diverticulum dolium dorsum duodenum effluvium endocardium endometrium
endothelium epicardium epithelium ergastulum erratum eubacterium extremum
flagellum frigidarium frustum gametangium gonidium gynoecium haustorium
herbarium hilum hymenium hypanthium hypochondrium ilium impluvium incunabulum
indusium infimum infundibulum involucrum ischium jejunum labium labrum
laconicum manubrium marsupium maximum medium memorandum mesenterium mesonotum
mesothelium metanephridium metanotum millennium minimum momentum mycelium
mycobacterium myocardium myometrium nephridium notum omentum ommatidium
operculum optimum osculum ostium ovarium ovum pallium paramecium pericardium
perichondrium perineum periosteum perithecium phylum pilum pinetum plasmodium
postscriptum principium proctodeum pronotum prothallium protonephridium
pseudopodium pudendum puparium pygidium quadrivium quantum residuum reticulum
retinaculum rhizobium rostrum sacrarium scholium sclerotium scriptorium
scutellum scutum sensillum septum sestertium simulacrum spectrum speculum
sporangium sputum stomodeum stratum subphylum substratum sudarium superstratum
supremum symposium synangium synsacrum tectum tegmentum telium tenaculum
tentaculum tepidarium tergum triclinium triforium trivium tuberculum uredinium
vasculum velarium velum vexillum viaticum vinculum vomitorium
""".split())

# -on -> -a.
_ON_A = set("""
acromion anthelion anthozoon aphelion asyndeton automaton bryozoon criterion
ectozoon entozoon epiphenomenon epizoon etymon ganglion hapteron hydrozoon
hyperbaton metazoon mitochondrion noumenon onomasticon organon oxymoron
paralipomenon parhelion perihelion phenomenon polyhedron polysyndeton
prolegomenon protozoon scyphozoon spermatozoon sporozoon symposion taxon zoon
""".split())

# Heads of compounds, matched as word endings.
_TAILS = [
    ("grandchild", "grandchildren"), ("stepchild", "stepchildren"),
    ("child", "children"), ("person", "people"),
    ("woman", "women"), ("man", "men"),
    ("foot", "feet"), ("tooth", "teeth"), ("goose", "geese"),
    ("dormouse", "dormice"), ("mouse", "mice"), ("louse", "lice"),
    ("penny", "pennies"),
]

_PREPOSITIONS = {"in", "of", "at", "to", "de", "du", "des", "by", "on", "up",
                 "for", "from", "with", "la", "le", "a", "under",
                 "over", "out", "off", "down", "about", "de-la", "o'", "through"}

_SPACED = _pairs("""
vas_deferens:vasa_deferentia
court_martial:courts_martial attorney_general:attorneys_general
notary_public:notaries_public heir_apparent:heirs_apparent
heir_presumptive:heirs_presumptive poet_laureate:poets_laureate
governor_general:governors_general surgeon_general:surgeons_general
secretary_general:secretaries_general solicitor_general:solicitors_general
postmaster_general:postmasters_general director_general:directors_general
inspector_general:inspectors_general consul_general:consuls_general
knight_errant:knights_errant knight_templar:knights_templar
body_politic:bodies_politic sum_total:sums_total
professor_emeritus:professors_emeriti time_immemorial:times_immemorial
femme_fatale:femmes_fatales agent_provocateur:agents_provocateurs
bon_vivant:bons_vivants bon_mot:bons_mots cause_celebre:causes_celebres
idee_fixe:idees_fixes enfant_terrible:enfants_terribles
nouveau_riche:nouveaux_riches objet_d'art:objets_d'art
hors_d'oeuvre:hors_d'oeuvres magnum_opus:magnum_opuses
modus_operandi:modi_operandi modus_vivendi:modi_vivendi
curriculum_vitae:curricula_vitae
habeas_corpus:habeas_corpuses alma_mater:alma_maters
prima_donna:prima_donnas ignis_fatuus:ignes_fatui
terminus_ad_quem:termini_ad_quem lapsus_linguae:lapsus_linguae
passer_by:passers_by faux_pas:faux_pas coup_d'etat:coups_d'etat
coup_d'état:coups_d'état tour_de_force:tours_de_force grand_prix:grands_prix
esprit_de_corps:esprits_de_corps bete_noire:betes_noires bête_noire:bêtes_noires
cul_de_sac:cul_de_sacs persona_non_grata:personae_non_gratae
battle_royal:battles_royal battle_royale:battles_royale
president_elect:presidents_elect mayor_elect:mayors_elect
chaise_longue:chaises_longues still_life:still_lifes
vice_versa:vice_versas fleur_de_lis:fleurs_de_lis
""")

_IRREGULAR.update(_pairs("""
penny:pennies ninja:ninjas fleur-de-lis:fleurs-de-lis coup-d'etat:coups-d'etat
president-elect:presidents-elect faux-pas:faux-pas still-life:still-lifes
hors-d'oeuvre:hors-d'oeuvres château:châteaux gâteau:gâteaux
fiancé:fiancés genius:geniuses halfpenny:halfpence sixpence:sixpences
quarry:quarries sheepdog:sheepdogs
djinn:djinn magnum-opus:magnum-opuses
sweetheart:sweethearts tenderfoot:tenderfoots bigfoot:bigfoots
crowfoot:crowfoots pussyfoot:pussyfoots goosefoot:goosefoots
coltsfoot:coltsfoots hotfoot:hotfoots webfoot:webfeet
sabertooth:sabertooths bluetooth:bluetooths
eyetooth:eyeteeth titmouse:titmice
canoe:canoes salesperson:salespeople
quash:quashes stomach:stomachs monarch:monarchs matriarch:matriarchs
patriarch:patriarchs eunuch:eunuchs epoch:epochs loch:lochs
tech:techs czech:czechs mach:machs
"""))

# -ch pronounced /k/ -> plain -s.
_CH_K = re.compile(r"(?:[nixgr]arch|stomach|eunuch|epoch|loch|"
                   r"tech|czech|mach|bach|pibroch|cromlech|"
                   r"triptych|diptych|polyptych|tych|almanach|sumach|"
                   r"pentateuch|broch|conch|moloch)$")
_CH_S_EXCEPT = {"conch": "conches", "larch": "larches", "starch": "starches",
                "cornstarch": "cornstarches", "broach": "broaches"}


def _regular(w):
    if w.endswith("quy"):
        return w[:-1] + "ies"
    if w.endswith("y") and len(w) > 1 and w[-2] not in "aeiou":
        return w[:-1] + "ies"
    if w in _CH_S_EXCEPT:
        return _CH_S_EXCEPT[w]
    if w.endswith("ch") and _CH_K.search(w):
        return w + "s"
    if re.search(r"[^aeiou][aeiou]z$", w) and len(w) <= 4:
        return w + "zes"
    if re.search(r"(?:s|x|z|ch|sh)$", w):
        return w + "es"
    return w + "s"


def _simple(w):
    """Pluralize one word that has no hyphen or space."""
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w in _UNCHANGED:
        return w

    # f -> ves
    if w not in _NOT_VES and w.endswith(("f", "fe")):
        for sing, plur in _VES.items():
            if w.endswith(sing):
                return w[:-len(sing)] + plur

    if w in _OES:
        return w + "es"
    if w in _US_I:
        return w[:-2] + "i"
    if w in _A_AE:
        return w + "e"
    if w in _UM_A or w in _ON_A:
        return w[:-2] + "a"

    for sing, plur in _TAILS:
        if w.endswith(sing) and not w.endswith("blouse"):
            return w[:-len(sing)] + plur

    if w.endswith("fish") or w.endswith(("craft",)) and w.startswith(
            ("air", "space", "water", "hover", "rotor", "sea", "land")):
        return w
    if w.endswith(("works", "ceps", "species", "series", "quarters")):
        return w

    # Productive learned suffixes
    if w.endswith("coccus") or w.endswith("bacillus"):
        return w[:-2] + "i"
    if w.endswith("bacterium") or re.search(
            r"(?:thelium|cardium|angium|thecium|idium)$", w):
        return w[:-2] + "a"
    if w.endswith(("zoon", "chondrion", "hedron")):
        return w[:-2] + "a"
    if w.endswith("itis"):
        return w[:-1] + "des"
    if w.endswith("polis"):
        return w + "es"
    if re.search(r"(?:[aeiouy]sis|[nplbr]sis|xis)$", w):
        return w[:-2] + "es"
    if w.endswith("trix"):
        return w[:-1] + "ces"
    if w.endswith("eau"):
        return w + "x"

    return _regular(w)


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    w = word.strip()
    if not w:
        return word
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w in _UNCHANGED:
        return w

    if " " in w:
        key = w.replace(" ", "_")
        if key in _SPACED:
            return _SPACED[key].replace("_", " ")

    for sep in (" ", "-"):
        if sep in w:
            parts = w.split(sep)
            for i in range(1, len(parts)):
                if parts[i] in _PREPOSITIONS or parts[i].startswith("d'"):
                    # mother-in-law -> mothers-in-law, but close-up ->
                    # close-ups, where the first part is not an agent noun.
                    if i == len(parts) - 1:
                        if parts[0].endswith("er") and parts[0] != "over":
                            break
                        return w + "s"
                    break
            else:
                i = 0
            if i:
                head = sep.join(parts[:i])
                return pluralize(head) + sep + sep.join(parts[i:])
            if len(parts) == 2 and parts[0] in ("man", "woman") and \
                    parts[1] in ("servant", "doctor", "child"):
                return _simple(parts[0]) + sep + pluralize(parts[1])
            return sep.join(parts[:-1]) + sep + pluralize(parts[-1])
    return _simple(w)
