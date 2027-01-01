"""English noun pluralisation: pluralize(word) -> plural form."""
import re


def _w(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(p.split(":") for p in text.split())


_IRREGULAR = _pairs("""
ox:oxen muskox:muskoxen child:children brother:brothers person:people die:dice
goose:geese mouse:mice louse:lice foot:feet tooth:teeth man:men woman:women
quiz:quizzes whiz:whizzes fez:fezzes biz:bizzes wiz:wizzes swiz:swizzes
cow:cows penny:pennies pease:peas brethren:brethren
passerby:passersby genus:genera opus:opuses corpus:corpora viscus:viscera
ulcus:ulcera munus:munera tempus:tempora onus:onuses
testis:testes chrysalis:chrysalises epidermis:epidermises
iris:irises clitoris:clitorises ibis:ibises axis:axes penis:penises
ephemeris:ephemerides cantharis:cantharides glottis:glottises
epididymis:epididymides proboscis:proboscises pyxis:pyxides aphis:aphides
apsis:apsides hesperis:hesperises sepsis:sepses dais:daises marquis:marquises
arthritis:arthritides
stigma:stigmata stoma:stomata schema:schemata lemma:lemmas stemma:stemmata
trauma:traumas miasma:miasmas soma:somata zeugma:zeugmas
sarcoma:sarcomas magma:magmas numen:numina
lumen:lumina foramen:foramina stamen:stamens nomen:nomina cognomen:cognomina
praenomen:praenomina agnomen:agnomina rumen:rumina acumen:acumens
cyclamen:cyclamens putamen:putamina tegmen:tegmina
vas:vasa os:ossa cor:corda crus:crura femur:femurs
larynx:larynges pharynx:pharynges phalanx:phalanges meninx:meninges
syrinx:syringes salpinx:salpinges coccyx:coccyges sphinx:sphinxes lynx:lynxes
calyx:calyces calx:calces
matrix:matrices appendix:appendices index:indices vertex:vertices
vortex:vortices apex:apices codex:codices cortex:cortices helix:helices
radix:radices cervix:cervices directrix:directrices dominatrix:dominatrices
executrix:executrices testatrix:testatrices cicatrix:cicatrices
varix:varices calix:calices simplex:simplices caudex:caudices
silex:silexes pontifex:pontifices haruspex:haruspices auspex:auspices
ilex:ilexes murex:murices culex:culices pollex:pollices hallux:halluces
administratrix:administratrices aviatrix:aviatrices spadix:spadices
mediatrix:mediatrices bisectrix:bisectrices separatrix:separatrices
fornix:fornices tortrix:tortrices subindex:subindices imbrex:imbrices
quincunx:quincunxes faux:fauces fax:faxes
seraph:seraphim cherub:cherubim kibbutz:kibbutzim moshav:moshavim
goy:goyim mitzvah:mitzvot matzo:matzos sabra:sabras sephardi:sephardim
ashkenazi:ashkenazim hasid:hasidim chasid:chasidim
paparazzo:paparazzi graffito:graffiti libretto:librettos virtuoso:virtuosos
concerto:concertos tempo:tempos castrato:castrati cognoscente:cognoscenti
dilettante:dilettantes literato:literati illuminato:illuminati
mafioso:mafiosi carabiniere:carabinieri condottiere:condottieri
putto:putti lazzarone:lazzaroni zucchetto:zucchettos cicerone:ciceroni
biscotto:biscotti panino:panini raviolo:ravioli spaghetto:spaghetti
zingaro:zingari signora:signore lira:lire ripieno:ripienos
maestro:maestros inamorato:inamoratos bambino:bambinos palazzo:palazzi
conversazione:conversazioni secondo:secondi amoretto:amoretti
intaglio:intaglios scherzo:scherzos intermezzo:intermezzi
krone:kroner lev:leva stotinka:stotinki
lek:leks leu:lei ban:bans eyrir:aurar zloty:zlotys grosz:groszy
kobo:kobo sen:sen yen:yen baht:baht won:won yuan:yuan renminbi:renminbi
rand:rand loti:maloti sente:lisente lilangeni:emalangeni
penni:pennia markka:markkaa santims:santimi haler:halers
monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
monseigneur:messeigneurs monsignor:monsignors gentilhomme:gentilshommes
mister:messrs mr:messrs mrs:mesdames ms:mses
bijou:bijoux chou:choux joujou:joujoux
aide-de-camp:aides-de-camp aide-memoire:aide-memoires
bete-noire:betes-noires cul-de-sac:cul-de-sacs
coup:coups force-majeure:forces-majeures
jinni:jinn djinni:djinn genie:genies jinnee:jinn mujahid:mujahideen
fellah:fellahin talib:taliban inuk:inuit ushabti:ushabtis
fedayee:fedayeen alim:ulama hafiz:huffaz moslem:moslems
polis:poleis topos:topoi logos:logoi kouros:kouroi kore:korai
stele:stelae stoa:stoas hetaera:hetaerae hetaira:hetairai nous:nouses
oikos:oikoi lekythos:lekythoi pithos:pithoi tholos:tholoi
omphalos:omphaloi demos:demoi epos:eposes
octopus:octopuses platypus:platypuses rhinoceros:rhinoceroses
hippopotamus:hippopotamuses walrus:walruses
sanctum:sanctums magnum:magnums quantum:quanta
optimum:optima vademecum:vademecums
cestus:cesti quaestor:quaestors
rara:rarae dramatis:dramatis
canto:cantos ganglion:ganglia
aircraft:aircraft lied:lieder blintz:blintzes
yes:yeses no:noes gas:gases bus:buses plus:pluses pus:puses
minibus:minibuses omnibus:omnibuses trolleybus:trolleybuses
this:these that:those i:we he:they she:they it:they
is:are was:were has:have
stratus:strati cirrus:cirri cumulus:cumuli nimbus:nimbi
cumulonimbus:cumulonimbi
imago:imagines virago:viragos
beau:beaux glans:glandes lens:lenses dens:dentes
pons:pontes mons:montes trans:trans frons:frontes
rhyton:rhyta acropolis:acropolises
knight-errant:knights-errant court-martial:courts-martial
prophylaxis:prophylaxes
ovum:ova sputum:sputa vis:vires
man-of-war:men-of-war will-o'-the-wisp:will-o'-the-wisps
manservant:menservants womanservant:womenservants
gentleman-at-arms:gentlemen-at-arms
yourself:yourselves myself:ourselves himself:themselves herself:themselves
itself:themselves
jack-in-the-box:jack-in-the-boxes jack-in-the-pulpit:jack-in-the-pulpits
johnny-come-lately:johnny-come-latelies
ne'er-do-well:ne'er-do-wells good-for-nothing:good-for-nothings
stick-in-the-mud:stick-in-the-muds
bigfoot:bigfoots tenderfoot:tenderfoots hotfoot:hotfoots
sabretooth:sabretooths sabertooth:sabertooths bluetooth:bluetooths
lowlife:lowlifes flatfoot:flatfoots
grandchild:grandchildren stepchild:stepchildren
""")

_PHRASES = {
    "attorney general": "attorneys general",
    "surgeon general": "surgeons general",
    "governor general": "governors general",
    "governor-general": "governors-general",
    "solicitor general": "solicitors general",
    "auditor general": "auditors general",
    "secretary general": "secretaries general",
    "secretary-general": "secretaries-general",
    "director general": "directors general",
    "director-general": "directors-general",
    "inspector general": "inspectors general",
    "postmaster general": "postmasters general",
    "consul general": "consuls general",
    "adjutant general": "adjutants general",
    "court martial": "courts martial", "knight errant": "knights errant",
    "notary public": "notaries public", "poet laureate": "poets laureate",
    "poet-laureate": "poets-laureate",
    "heir apparent": "heirs apparent", "heir presumptive": "heirs presumptive",
    "body politic": "bodies politic", "sum total": "sum totals",
    "president elect": "presidents elect",
    "president-elect": "presidents-elect",
    "time immemorial": "times immemorial",
    "professor emeritus": "professors emeriti",
    "fleur-de-lis": "fleurs-de-lis", "fleur-de-lys": "fleurs-de-lys",
    "femme fatale": "femmes fatales", "bete noire": "betes noires",
    "faux pas": "faux pas", "nouveau riche": "nouveaux riches",
    "enfant terrible": "enfants terribles", "cause celebre": "causes celebres",
    "objet d'art": "objets d'art", "hors d'oeuvre": "hors d'oeuvres",
    "coup d'etat": "coups d'etat", "coup d'état": "coups d'état",
    "coup de grace": "coups de grace", "tour de force": "tours de force",
    "chef d'oeuvre": "chefs d'oeuvre", "eminence grise": "eminences grises",
    "agent provocateur": "agents provocateurs",
    "chaise longue": "chaises longues", "film noir": "films noirs",
    "idee fixe": "idees fixes", "maitre d'": "maitre d's",
    "maître d'": "maître d's", "bon mot": "bons mots",
    "pied-a-terre": "pieds-a-terre", "pied-à-terre": "pieds-à-terre",
    "roman a clef": "romans a clef", "trompe l'oeil": "trompe l'oeils",
    "prima donna": "prima donnas", "magnum opus": "magnum opuses",
    "alter ego": "alter egos", "still life": "still lifes",
    "curriculum vitae": "curricula vitae", "modus operandi": "modi operandi",
    "modus vivendi": "modi vivendi", "locum tenens": "locum tenentes",
    "persona non grata": "personae non gratae", "terra firma": "terrae firmae",
    "terra incognita": "terrae incognitae", "tabula rasa": "tabulae rasae",
    "rara avis": "rarae aves", "casus belli": "casus belli",
    "lapsus linguae": "lapsus linguae", "aqua vitae": "aquae vitae",
    "corpus delicti": "corpora delicti", "corpus callosum": "corpora callosa",
    "genius loci": "genii loci", "deus ex machina": "dei ex machina",
    "quid pro quo": "quid pro quos", "non sequitur": "non sequiturs",
    "post mortem": "post mortems", "vade mecum": "vade mecums",
    "compos mentis": "compotes mentis",
    "battle royal": "battles royal", "battle royale": "battles royale",
    "accent grave": "accents graves", "lily of the valley":
    "lilies of the valley", "mongoose": "mongooses",
    "whodunit": "whodunits", "hapax legomenon": "hapax legomena",
    "café au lait": "cafés au lait", "cafe au lait": "cafes au lait",
}

# Same form in singular and plural.
_SAME = _w("""
sheep deer reindeer moose elk bison swine grouse caribou wapiti eland
cod trout salmon tuna mackerel squid shrimp halibut haddock plaice carp pike
perch bass bream herring turbot hake roach tench tilapia pollock whiting
grayling kudu chamois krill plankton cattle vermin offspring
series species subspecies superspecies means headquarters barracks crossroads
gallows shambles kennels innings works gasworks waterworks steelworks
ironworks brickworks glassworks fireworks metalworks saltworks links
apparatus status:x hiatus:x nexus sinus:x plexus:x
chassis corps marine-corps rendezvous patois debris precis précis bourgeois
chamois pince-nez faux-pas sang-froid fracas:x sassafras:x
counsel dice pliers scissors trousers pants shorts jeans tweezers
tongs glasses spectacles binoculars goggles pajamas pyjamas shears tights
leggings knickers clothes thanks alms riches scissor:x amends congratulations
bellows forceps biceps triceps quadriceps pincers clippers secateurs
overalls dungarees breeches britches panties boxers briefs suds dregs
remains surroundings belongings outskirts earnings savings proceeds
furniture information equipment advice luggage baggage homework housework
knowledge money rice bread:x music news mumps measles rabies scabies
rickets diabetes herpes shingles pox:x smallpox chickenpox
software hardware firmware middleware malware spyware freeware shareware
silverware glassware kitchenware tableware earthenware
traffic weather:x progress evidence cutlery crockery stationery
machinery scenery poultry livestock wildlife police people folk
garbage rubbish trash litter:x sewage happiness electricity
mathematics gymnastics athletics aerobics linguistics billiards
checkers draughts dominoes darts
insignia hertz kilohertz megahertz gigahertz terahertz siemens lux
stadia:x quid:x ide samurai ninja:x geisha:x sushi sashimi sake:x
maori sioux iroquois cherokee:x swiss quechua navajo:x inuit
spacecraft hovercraft watercraft rotorcraft
kine graffiti:x data media:x sperm:x aspergillosis:x
shambles doldrums hustings smithereens
jackanapes aurochs cognoscenti literati paparazzi:x
goldfish shellfish swordfish fish
rhinos:x ms:x bourgeoisie:x pantyhose hose:x gentry clergy
kudos pathos:x bathos:x sweepstakes congeries superficies facies rabies
caries scabies undies duos:x pampas menses
chaos:x
percent kin kindred
""")
_SAME = frozenset(x for x in _SAME if not x.endswith(":x")) - {"nexus"}

_US_I = _w("""
alumnus bacillus cactus fungus stimulus radius nucleus syllabus locus focus:x
terminus:x thesaurus:x uterus:x abacus:x papyrus calculus:x modulus
homunculus hippocampus:x esophagus oesophagus sarcophagus gladiolus
bronchus thrombus embolus stylus:x torus tumulus umbilicus:x
magus incubus:x succubus:x lactobacillus staphylococcus streptococcus
pneumococcus gonococcus meningococcus enterococcus coccus diplococcus
annulus nucleolus villus microvillus humerus tarsus metatarsus carpus
metacarpus malleus incus:x hypothalamus thalamus
emeritus cumulus cirrus nimbus stratus altocumulus altostratus
cirrocumulus stratocumulus rhombus:x calculus:x acinus alveolus
bolus:x canaliculus denarius aureus solidus sestertius colossus
nautilus:x narcissus:x hibiscus:x crocus:x eucalyptus:x
genius:x sulcus gyrus ramus fundus gluteus rectus:x meniscus
tophus thallus:x strobilus sorus stolonus:x nidus:x limbus:x globus:x
gastrocnemius radius discus:x tragus hilus obolus stimulus famulus
troilus:x tribulus:x cuniculus loculus canthus trochus:x
funiculus fasciculus cumulus ventriculus utriculus sacculus
oculus naevus nevus lupus:x digitus polypus:x murus:x philus:x
volvulus:x manipulus umbo:x condylus:x legatus:x tubulus
convolvulus:x ranunculus:x papyrus
""")
_US_I = frozenset(x for x in _US_I if not x.endswith(":x")) | {
    "focus", "terminus", "abacus", "calculus"} - {"abacus"}

_A_AE = _w("""
alga larva pupa alumna vertebra antenna nebula lacuna minutia nova supernova
hypernova fibula tibia scapula patella ulna papilla maxilla axilla mamilla
mammilla trachea bursa lamina stria areola fovea hypha seta exuvia
microalga macroalga cyanobacteria:x fimbria ala mamma:x macula
vesicula persona:x hydria:x placenta:x fossa costa glabella
ruga scala:x spica:x tessera tela trabecula zona:x zoaea blastula
gastrula morula planula radula ligula:x lingula lunula fenestra
faecula facula cypsela carina cella chaeta conidia:x corolla:x
aula:x aura:x bulla concha cochlea fascia:x cercaria
intima lamella ampulla medulla:x nympha papula plica porta pinna
scilla:x scopula sella spicula squama tabula taenia tinea:x uvea:x
valvula vibrissa vagina:x vena vesica villa:x vita auricula:x
patina:x hydra:x formula:x inamorata:x umbra:x penumbra:x drachma:x
exedra domina faex:x noctiluca noctula:x caesura:x
gena:x glossa:x notochorda:x galea ceca:x theca ootheca spermatheca
hydrotheca glumella:x lorica nympha palea paraphysa:x mycorrhiza
actinia:x medusa:x chela sequela tegula
""")
_A_AE = frozenset(x for x in _A_AE if not x.endswith(":x"))

_UM_A = _w("""
bacterium datum medium:y stratum substratum superstratum erratum addendum
corrigendum memorandum:y curriculum ovum symposium:y millennium
spectrum desideratum agendum candelabrum phylum subphylum cilium
flagellum labium cranium:x sternum:x septum serum:x atrium
epithelium endothelium mesothelium myocardium pericardium endocardium
perineum peritoneum periosteum endometrium myometrium ovarium:x
mycobacterium cyanobacterium archaeobacterium eubacterium
mitochondrium:x cerebellum:x cerebrum:x diverticulum hilum ileum ischium
ilium pudendum scutum sputum speculum:y
operculum reticulum capitulum tentaculum:x vinculum
mycelium sporangium conidium basidium hymenium perithecium prothallium
archegonium antheridium gametangium gynoecium androecium
pseudopodium podium:x sympodium monopodium pallium involucrum
simulacrum arboretum:x equilibrium:x quantum optimum maximum:y minimum:y
extremum momentum:y effluvium compendium:y consortium:y colloquium:y
encomium:x moratorium:x emporium:x sanatorium:x crematorium:x
aquarium:x terrarium:x planetarium:x honorarium:y proscenium:x
scriptorium:y stadium:x gymnasium:x auditorium:x
residuum continuum:y vacuum:x interregnum:x scholium
principium referendum:x ultimatum:x dictum:y factum rostrum:y
plectrum:x fulcrum:x sacrum:y rectum:x omentum mesenterium
duodenum:y jejunum cecum caecum acetabulum antrum
infundibulum tympanum:x vestibulum velum frenulum frenum
haustellum labellum labrum flabellum ovulum:x pilum pinetum
indusium tegmentum integumentum:x bacterium trapezium:x geum:x
paramecium plasmodium triclinium atrium
sudatorium caldarium frigidarium tepidarium vivarium:y columbarium
spatium sensorium:x puparium hypogeum gerundium:x
hypocaustum aerarium marsupium collum cingulum
""")
_UM_A = frozenset(
    x.split(":")[0] for x in _UM_A if not x.endswith(":x")
) - _w("momentum consortium_ sacrum_ vivarium honorarium duodenum "
       "compendium rostrum colloquium_ memorandum_") | {"momentum"}

_ON_A = _w("""
criterion phenomenon automaton ganglion mitochondrion
noumenon prolegomenon hapax-legomenon legomenon taxon oxymoron organon
protozoon spermatozoon metazoon hyperbaton:x asyndeton epiphenomenon
perihelion aphelion parhelion anthelion entozoon epizoon ectozoon
phytozoon bryozoon hematozoon chondrion plastron:x etymon epimeron
sympathion:x acromion olecranon:x scolion paralipomenon
anacoluthon synanthropon:x mitochondrion hydrozoon
""")
_ON_A = frozenset(x for x in _ON_A if not x.endswith(":x"))

_O_OES = _w("""
potato tomato hero echo veto torpedo embargo mosquito tornado volcano mango
buffalo domino cargo negro superhero antihero go undergo forgo mulatto
mosquito innuendo:x dingo jingo lingo mango motto:x desperado bastinado
bravado farrago fandango:x manifesto:x peccadillo stucco tuxedo:x
archipelago:x calico portico grotto:x halo:x no fresco:x mestizo:x
zero:x lumbago:x virago:x ditto:x outgo cargo supercargo photo:x
haloo:x bilbo buffalo fatigo:x vertigo flamingo:x
""")
_O_OES = frozenset(x for x in _O_OES if not x.endswith(":x"))

_HARD_CH = _w("""
stomach monarch patriarch matriarch oligarch tetrarch eparch exarch hierarch
heresiarch anarch autarch epoch loch eunuch tech czech mach pibroch
broch cromlech almanach pentateuch hipparch polemarch nomarch trierarch
ethnarch squirearch diptych triptych polyptych sumach moloch
hi-tech biotech fintech nanotech edtech bach reich tribrach taoiseach
clarsach coronach quaich
""")

_MANS = _w("""
human superhuman subhuman nonhuman german roman norman shaman talisman ottoman
caiman cayman brahman mussulman turkoman turcoman hetman ataman desman dolman
dragoman toman leman soman roman saman daman oman pacman walkman
transhuman posthuman protohuman hanuman yataghan ramen landgraveman
""")

_EAU_X = _w("""
bureau chateau château plateau tableau gateau gâteau trousseau portemanteau
rouleau bandeau chapeau flambeau bateau manteau morceau nouveau tonneau
jambeau rondeau fricandeau tableau eau beau batteau
""")
_EAU_S = _w("bureau plateau portmanteau")

_IS_REG = _w("""
trellis pelvis tennis mantis portcullis metropolis necropolis megalopolis
cannabis clematis marquis brewis orchis coreopsis:x
""")

_F_VES = re.compile(
    r"(?:^(?:.*(?:s|sh))?el|(?:^|[^e])(?<!be)lea|^lea|cloverlea|loa|shea|"
    r"cal|hal|wol|thie|whar|scar|hoo|dwar)f$")
_NOT_VES = _w("behoof")

_PARTICLE = _w("by on up off out in down away over through about")


def _plain(w):
    """Pluralise a single, unhyphenated word."""
    if w in _PHRASES:
        return _PHRASES[w]
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w in _SAME:
        return w
    if w in _MANS:
        return w + "s"

    # Compounds of irregular Germanic nouns.
    if w.endswith("man"):
        return w[:-2] + "en"
    if w.endswith("child"):
        return w + "ren"
    if w.endswith("person"):
        return w[:-6] + "people"
    if w.endswith("foot"):
        return w[:-4] + "feet"
    if w.endswith("tooth"):
        return w[:-5] + "teeth"
    if w.endswith("mouse"):
        return w[:-5] + "mice"
    if w.endswith("louse") and not w.endswith("blouse"):
        return w[:-5] + "lice"
    if re.search(r"(?:craft|fish|deer|sheep|[a-z]{2}ware|works)$", w) \
            and w not in ("craft", "handicraft", "witchcraft", "beware",
                          "unaware", "delaware", "woodcraft", "stagecraft"):
        return w
    if len(w) > 5 and w.endswith("ese") and w not in (
            "cheese", "geese", "obese", "diocese", "archdiocese"):
        return w
    if len(w) > 6 and w.endswith("ics"):
        return w

    # -f / -fe
    if w not in _NOT_VES and _F_VES.search(w):
        return w[:-1] + "ves"
    if re.search(r"(?:kni|li|wi)fe$", w):
        return w[:-2] + "ves"

    # Classical endings.
    if w in _US_I:
        return w[:-2] + "i"
    if w in _A_AE:
        return w + "e"
    if w in _UM_A:
        return w[:-2] + "a"
    if w in _ON_A:
        return w[:-2] + "a"
    if w.endswith("coccus") or w.endswith("bacillus"):
        return w[:-2] + "i"
    if w.endswith(("bacterium", "thelium", "angium")):
        return w[:-2] + "a"
    if w.endswith("hedron") or (w.endswith("zoon") and len(w) > 5):
        return w[:-2] + "a"
    if w.endswith("eau"):
        return w + ("x" if w in _EAU_X and w not in _EAU_S else "s")
    if len(w) > 5 and w.endswith("itis"):
        return w[:-1] + "des"
    if w.endswith("is"):
        if w not in _IS_REG and (
                w.endswith(("sis", "xis")) or w == "amanuensis"):
            return w[:-2] + "es"
        return w + "es"

    # Spelling rules.
    if w.endswith("quy") or re.search(r"[^aeiou]y$", w):
        return w[:-1] + "ies"
    if w.endswith("ch"):
        return w + ("s" if w in _HARD_CH or w.endswith("arch")
                    and w not in ("arch", "march", "starch", "larch",
                                  "search", "research", "countermarch",
                                  "overarch", "cornstarch", "parch")
                    else "es")
    if re.search(r"[^aeiou][aeiou]z$", w) and len(w) <= 4 \
            and not w.endswith("tz"):
        return w + "zes"
    if w.endswith(("s", "x", "z", "sh")):
        return w + "es"
    if w in _O_OES:
        return w + "es"
    return w + "s"


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    w = word.strip()
    if not w:
        return word
    if w in _PHRASES:
        return _PHRASES[w]
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w in _SAME:
        return w
    if len(w) == 1:
        return w + "'s"

    parts = re.split(r"([ -])", w)
    if len(parts) == 1:
        return _plain(w)
    words = parts[::2]

    # mother-in-law, man of war, commander-in-chief, bird of paradise
    if len(words) > 2 and words[1] in (
            "in", "of", "at", "de", "du", "des", "to", "on", "for", "from",
            "with", "and", "la", "a", "à", "under", "without", "by") \
            and words[0] not in ("jack", "forget", "good", "stick", "dyed"):
        if words[1] == "and":        # gin-and-tonic, bed and breakfast
            parts[-1] = _plain(parts[-1])
        else:
            parts[0] = _plain(parts[0])
        return "".join(parts)
    # runner-up, hanger-on, passer-by (but close-up -> close-ups)
    if len(words) == 2 and words[1] in _PARTICLE \
            and re.search(r"(?:er|or)$", words[0]) and words[0] != "over":
        return _plain(words[0]) + parts[1] + words[1]
    # woman doctor -> women doctors
    if len(words) == 2 and words[0] in ("woman", "man") and re.search(
            r"(?:or|er|servant|child)$", words[1]) and words[1] != "eater":
        parts[0] = _plain(parts[0])
    if re.search(r"^\w+$", parts[-1]) and parts[-1] in _PARTICLE:
        parts[-1] += "s"
    else:
        parts[-1] = _plain(parts[-1])
    return "".join(parts)
