"""English noun pluralisation: pluralize(word) -> plural form."""

import re


def _set(text):
    return frozenset(text.split())


# Same form in singular and plural (or no usual plural at all).
_UNCHANGED = _set("""
sheep deer reindeer moose elk bison swine salmon trout cod carp pike perch
shrimp squid grouse plankton aircraft spacecraft hovercraft watercraft
rotorcraft series species miniseries subspecies means headquarters crossroads
barracks gallows shambles chassis corps precis rendezvous bourgeois chamois
patois sassafras debris pince-nez faux-pas offspring biceps triceps
quadriceps forceps kudos news innings gasworks waterworks steelworks ironworks
waxworks glassworks hertz megahertz kilohertz gigahertz siemens yen yuan
renminbi baht won rand sen dice cattle people police vermin poultry livestock
scissors trousers pants jeans shorts tights pliers tweezers tongs shears
binoculars spectacles glasses goggles pajamas pyjamas clothes thanks
measles mumps rabies rickets shingles diabetes billiards dominoes darts
information furniture luggage baggage equipment advice homework software
hardware knowledge evidence machinery jewelry jewellery sugarcane
apparatchiki samurai ninja sushi kanji insignia regalia paraphernalia
memorabilia genitalia marginalia sperm bream mackerel haddock halibut
hake plaice turbot tuna herring whitebait bluefish counsel remains
amends alms bellows scabies herpes pants knickers leggings overalls
dungarees undies slacks breeches spacecraft sweepstakes links
undergrowth wildlife traffic music rice
""")

_IRREGULAR = dict(p.split(":") for p in """
person:people chairperson:chairpersons ox:oxen muskox:muskoxen die:dice
this:these that:those be:bes
genus:genera subgenus:subgenera corpus:corpora opus:opuses viscus:viscera
magnum-opus:magnum-opuses
quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes biz:bizzes
criterion:criteria phenomenon:phenomena epiphenomenon:epiphenomena
noumenon:noumena prolegomenon:prolegomena automaton:automata
ganglion:ganglia mitochondrion:mitochondria taxon:taxa oxymoron:oxymora
spermatozoon:spermatozoa protozoon:protozoa entozoon:entozoa
metazoon:metazoa epizoon:epizoa hyperbaton:hyperbata asyndeton:asyndeta
perihelion:perihelia aphelion:aphelia organon:organa parhelion:parhelia
etymon:etyma chondrion:chondria acanthopterygion:acanthopterygia
index:indices appendix:appendices matrix:matrices vertex:vertices
vortex:vortices codex:codices cortex:cortices helix:helices apex:apices
radix:radices cervix:cervices calix:calices calyx:calyces directrix:directrices
dominatrix:dominatrices executrix:executrices testatrix:testatrices
varix:varices caudex:caudices cicatrix:cicatrices vertebra:vertebrae
larynx:larynges pharynx:pharynges phalanx:phalanges coccyx:coccyges
meninx:meninges syrinx:syringes salpinx:salpinges
stigma:stigmata stoma:stomata schema:schemata soma:somata
testis:testes ephemeris:ephemerides epididymis:epididymides
arthritis:arthritides iris:irises cyclops:cyclopes mythos:mythoi topos:topoi
kouros:kouroi kore:korai
foramen:foramina rumen:rumina nomen:nomina numen:numina
cherub:cherubim seraph:seraphim kibbutz:kibbutzim goy:goyim
moshav:moshavim mitzvah:mitzvot sabra:sabras
chateau:chateaux tableau:tableaux gateau:gateaux beau:beaux
trousseau:trousseaux portmanteau:portmanteaux rouleau:rouleaux
chapeau:chapeaux flambeau:flambeaux bandeau:bandeaux
bijou:bijoux adieu:adieux jeu:jeux
monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
monseigneur:messeigneurs oeil:yeux
graffito:graffiti paparazzo:paparazzi mafioso:mafiosi castrato:castrati
literato:literati illuminato:illuminati cognoscente:cognoscenti
carabiniere:carabinieri biscotto:biscotti panino:panini zucchetto:zucchettos
spaghetto:spaghetti raviolo:ravioli signore:signori lira:lire
soldo:soldi condottiere:condottieri ripieno:ripieni
lied:lieder leitmotiv:leitmotivs blintz:blintzes
passerby:passersby court-martial:courts-martial still-life:still-lifes
lowlife:lowlifes bigfoot:bigfoots tenderfoot:tenderfoots
hotfoot:hotfoots flatfoot:flatfoots crowfoot:crowfoots
sabertooth:sabertooths
soliloquy:soliloquies colloquy:colloquies obloquy:obloquies
paterfamilias:patresfamilias materfamilias:matresfamilias
sgraffito:sgraffiti talouse:talouses krone:kroner krona:kronor
eyrir:aurar loti:maloti kobo:kobo zloty:zlotys penny:pennies
stratum:strata inuk:inuit djinni:djinn jinni:jinn
kaddish:kaddishim matzo:matzos hanky-panky:hanky-pankies
quid-pro-quo:quid-pro-quos vas:vasa os:ossa crus:crura
femur:femurs incubus:incubi glans:glandes lens:lenses
sphinx:sphinxes octopus:octopuses bronchus:bronchi
desideratum:desiderata agendum:agenda poleis:poleis polis:poleis
starets:startsy mujahid:mujahideen fedayee:fedayeen talib:taliban
alumna:alumnae imago:imagines virtuoso:virtuosos
""".split())

# -us -> -i
_US_I = _set("""
alumnus cactus focus fungus nucleus radius stimulus syllabus locus bacillus
bronchus calculus cumulus stratus cirrus nimbus altocumulus cumulonimbus
humerus incubus succubus magus modulus nautilus papyrus sarcophagus
esophagus oesophagus streptococcus staphylococcus pneumococcus gonococcus
meningococcus enterococcus coccus diplococcus lactobacillus thrombus embolus
tumulus uterus villus annulus abacus colossus gladiolus hippocampus
hypothalamus thalamus terminus torus tarsus metatarsus carpus metacarpus
rhombus tylus malleus incus stylus umbilicus homunculus cunniculus
cuniculus gyrus sulcus fundus ramus rhizopus famulus denarius sestertius
limulus canaliculus glomerulus nidus obolus phallus
emeritus acinus alveolus nucleolus  tophus strobilus  hilus
hylobatus discobolus convolvulus eucalyptus trochus euripus echinus
aspergillus naevus nevus dracunculus fasciculus funiculus sacculus
utriculus tragus lituus pilus polypus villus  solidus aureus
legatus interlocus subnucleus  calcaneus trochilus  xystus
""")

# -um -> -a
_UM_A = _set("""
addendum bacterium corrigendum curriculum datum desideratum erratum
memorandum medium millennium ovum stratum substratum symposium spectrum
 quantum maximum minimum optimum extremum momentum 
candelabrum   consortium  
bacteriophagum cilium flagellum    
phylum labium atrium ischium ilium scholium septum  sputum
dictum  paramecium effluvium exordium  
     
animalculum arboretum antrum capitulum cecum caecum colloquium coagulum
cambium conidium corpusculum diverticulum duodenum endothelium epithelium
mesothelium  endometrium epicardium pericardium perineum
peritoneum fulcrum haustellum hilum infundibulum jejunum
labrum mycelium omentum operculum ovarium perichondrium
pudendum plectrum principium proscenium prothallium pseudopodium puparium
quinquennium decennium triennium biennium reticulum  rhytidectum
scutum sclerotium simulacrum  speculum sporangium stylopodium
subphylum superphylum synangium tectum tentaculum tegmentum triclinium
velum vexillum vinculum vestibulum  acetabulum agendum
archaeum archaebacterium cyanobacterium eubacterium mycobacterium
basidium antheridium archegonium gametangium ascogonium hymenium
integumentum  involucrum manubrium  metasternum
 opusculum oogonium periodontium phasmidium pericranium
brachium bronchium dolium impluvium compluvium columbarium
residuum continuum menstruum individuum  notum pleurum
sacrum ostium ommatidium osculum frenulum frenum trivium
 spicilegium spiculum gastrocnemium nasopharyngeum
tablinum novum factum errarum mesenchymum multimedium
labellum glochidium coenobium scriptorium sudarium
""")

# -a -> -ae
_A_AE = _set("""
larva alga vertebra alumna antenna nebula pupa supernova nova lacuna
papilla maxilla scapula trachea areola axilla bursa fistula macula patella
ulna uvula lamina hypha seta chaeta minutia   exuvia
fibula tibia ala ampulla   blastula gastrula
morula cella chela cloaca cochlea concha   
costa coxa crista cupula cuticula  faecula fenestra
fimbria  fossa fovea foveola gemma glabella  intima
lamella lingula lorica lunula mamma mammilla  microalga macroalga
nympha palea palpebra pinna   planula pleura plica porta
radula ruga scala  scopula  spatha spica  squama
stria tela tessera theca trabecula trochlea tunica  
vena vesica vibrissa vita vulva zoea  zona exedra tabula
hypogaea      hetaera
cypsela carina bulla ootheca gena galea lacinia infula stela
""")

# -o -> -oes
_O_OES = _set("""
echo hero superhero antihero potato tomato veto torpedo embargo mosquito
mango buffalo domino volcano tornado cargo mulatto negro jingo dingo
desperado go no fresco bastinado calico peccadillo portico grotto
bilbo bubo lingo supercargo stucco undergo outgo forego 
     barricado  
 farrago     microvolcano dado
  supervolcano
""")

# "ch" sounded as k
_CH_K = _set("""
stomach monarch patriarch matriarch eunuch epoch loch tech czech oligarch
hierarch tetrarch pibroch mach bach anarch exarch heresiarch squirearch
pentarch polyarch ethnarch autarch nomarch biotech fintech hi-tech
high-tech moloch almanach diptych triptych polyptych tribrach cromlech
pentateuch sumach   gralloch clarsach broch och
trierarch chiliarch toparch eparch
""")

# -man words not built on "man"
_MAN_S = _set("""
human superhuman subhuman nonhuman roman german shaman talisman ottoman
caiman cayman norman brahman mussulman desman hetman ataman dolman toman
leman firman  turcoman turkoman hanuman saman ataman 
dragoman  zaman daman walkman
""")

# -f / -fe -> -ves
_VES = re.compile(
    r"^(?:(?:.*[^aeiou])?(?:wife|knife|wolf|calf|thief|loaf|sheaf|hoof|"
    r"scarf|wharf|dwarf|shelf|leaf|half|life|self)|"
    r".*(?:wife|knife|wolf|calf|loaf|sheaf|hoof|shelf|leaf|half|life|self)|"
    r"elf)$")

_PARTICLES = _set("up by on in out down off over away through about")
_PREPOSITIONS = _set("of in at de du des la to for from under on with "
                     "d'oeuvre")
# Hyphenated nouns whose last element nevertheless takes the ending.
_WHOLE = re.compile(
    r"^(?:forget-me-not|jack-in-the-box|jack-in-the-pulpit|jack-of-the-green|"
    r"merry-go-round|good-for-nothing|johnny-come-lately|"
    r"stick-in-the-mud|love-in-a-mist|touch-me-not|"
    r"will-o'-the-wisp|jack-o'-lantern|cat-o'-nine-tails|"
    r"stay-at-home|pick-me-up|toad-in-the-hole|ready-to-wear|"
    r"face-to-face|one-to-one|head-to-head|mind-your-own-business|"
    r"up-to-date|.*-to-be|out-of-towner|hole-in-one|tie-in|break-in|"
    r"tete-a-tete|vis-a-vis)$")
# Noun + adjective phrases: the first word is the noun.
_POSTPOSED = _set("""general martial laureate elect emeritus designate royal
errant apparent presumptive politic militant immemorial regnant major-
""")
_POST_HEADS = _set("""attorney secretary solicitor surveyor governor
postmaster inspector director consul court poet president mayor governor
professor knight heir body church time queen prince princess battle astronaut
adjutant paymaster quartermaster minister chancellor bishop""")
_FIXED = {
    "hole-in-one": "holes-in-one",
    "jack-in-the-box": "jack-in-the-boxes",
    "cat-o'-nine-tails": "cat-o'-nine-tails",
    "vis-a-vis": "vis-a-vis",
    "hors d'oeuvre": "hors d'oeuvres",
    "hors-d'oeuvre": "hors-d'oeuvres",
    "cul-de-sac": "cul-de-sacs",
    "coup d'etat": "coups d'etat",
    "coup d'état": "coups d'état",
    "faux pas": "faux pas",
    "major general": "major generals",
    "brigadier general": "brigadier generals",
    "lieutenant general": "lieutenant generals",
    "fleur-de-lis": "fleurs-de-lis",
    "fleur-de-lys": "fleurs-de-lys",
    "agent provocateur": "agents provocateurs",
    "bete noire": "betes noires",
    "bête noire": "bêtes noires",
    "femme fatale": "femmes fatales",
    "nouveau riche": "nouveaux riches",
    "enfant terrible": "enfants terribles",
    "cause celebre": "causes celebres",
    "objet d'art": "objets d'art",
    "eau-de-vie": "eaux-de-vie",
    "eau de cologne": "eaux de cologne",
    "aide-de-camp": "aides-de-camp",
    "aide-memoire": "aide-memoires",
    "magnum opus": "magnum opuses",
    "modus operandi": "modi operandi",
    "modus vivendi": "modi vivendi",
    "curriculum vitae": "curricula vitae",
    "persona non grata": "personae non gratae",
    "terra incognita": "terrae incognitae",
    "still life": "still lifes",
    "notary public": "notaries public",
    "sergeant major": "sergeants major",
    "manservant": "menservants",
    "man-servant": "men-servants",
    "gin and tonic": "gin and tonics",
    "roman à clef": "romans à clef",
    "roman a clef": "romans a clef",
    "prix fixe": "prix fixes",
    "grand prix": "grands prix",
    "blood-and-thunder": "blood-and-thunders",
}


def _compound(word):
    """Plural of a hyphenated or spaced noun."""
    parts = re.split(r"([- ])", word)
    head, last = parts[0], parts[-1]
    first_plural = False
    if not _WHOLE.match(word):
        if len(parts) > 3 and any(p in _PREPOSITIONS for p in parts[2:-1:2]):
            first_plural = True
        elif len(parts) == 3:
            if last in _PARTICLES and head.endswith("er") and head != "over":
                first_plural = True         # runner-up, passer-by
            elif last in _POSTPOSED and (
                    last not in ("general", "royal", "major")
                    or head in _POST_HEADS):
                first_plural = True         # attorney general
    if first_plural:
        return pluralize(head) + "".join(parts[1:])
    if last in _PARTICLES:
        return word + "s"                   # sit-in, stand-by, close-up
    return "".join(parts[:-1]) + pluralize(last)


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word:
        return word
    if word in _FIXED:
        return _FIXED[word]
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word
    if "-" in word.strip("-") or " " in word.strip():
        return _compound(word)
    if len(word) == 1:
        return word + "'s"

    end = word.endswith

    # Old Germanic plurals, also at the end of compounds.
    if end("man") and word not in _MAN_S:
        return word[:-3] + "men"
    if end("child"):
        return word + "ren"
    if end("person"):
        return word[:-6] + "people"
    if end("foot"):
        return word[:-4] + "feet"
    if end("tooth"):
        return word[:-5] + "teeth"
    if end("goose") and word != "mongoose":
        return word[:-5] + "geese"
    if end("mouse") or (end("louse") and not end("blouse")):
        return word[:-4] + "ice"
    if end(("fish", "sheep", "deer")) and word != "selfish":
        return word
    if end("ese") and word not in ("cheese", "geese", "obese", "diocese",
                                   "archdiocese", "these"):
        return word                         # japanese, chinese
    if end("ics") and len(word) > 5:
        return word                         # physics
    if _VES.match(word) and word != "belief":
        return (word[:-2] if end("fe") else word[:-1]) + "ves"

    # Latin and Greek.
    if word in _US_I:
        return word[:-2] + "i"
    if word in _UM_A:
        return word[:-2] + "a"
    if word in _A_AE:
        return word + "e"
    if end("hedron"):
        return word[:-2] + "a"
    if end(("sis", "xis")) and len(word) > 3:
        return word[:-2] + "es"
    if end("itis") and len(word) > 5:
        return word[:-1] + "des"
    if end("trix") and len(word) > 6:
        return word[:-1] + "ces"

    # Regular spelling rules.
    if end("ch"):
        return word + ("s" if word in _CH_K else "es")
    if end("zz") or end(("s", "x", "sh")):
        return word + "es"
    if end("z"):
        if re.match(r"^[^aeiou]*[aeiou]z$", word):
            return word + "zes"
        return word + "es"
    if end("y") and len(word) > 1 and word[-2] not in "aeiou":
        return word[:-1] + "ies"
    if word in _O_OES:
        return word + "es"
    return word + "s"
