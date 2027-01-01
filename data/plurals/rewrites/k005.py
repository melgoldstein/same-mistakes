"""English pluralization of singular, lower-case nouns."""
import re


def _pairs(text):
    return dict(item.split(":") for item in text.split())


def _words(text):
    return frozenset(text.split())


# Whole-word irregulars.
_IRREGULAR = _pairs("""
person:people ox:oxen child:children brainchild:brainchildren die:dice
foot:feet tooth:teeth goose:geese mouse:mice louse:lice man:men woman:women
penny:pennies sou:sous cow:cows brother:brothers

alumnus:alumni alumna:alumnae bacillus:bacilli bronchus:bronchi
cactus:cacti calculus:calculi coccus:cocci colossus:colossi focus:foci
fungus:fungi gladiolus:gladioli locus:loci meniscus:menisci
narcissus:narcissi nucleus:nuclei nucleolus:nucleoli radius:radii
sarcophagus:sarcophagi stimulus:stimuli stylus:styluses syllabus:syllabi
terminus:termini thesaurus:thesauri tumulus:tumuli uterus:uteri
villus:villi alveolus:alveoli annulus:annuli bolus:boluses
cumulus:cumuli stratus:strati nimbus:nimbi cirrus:cirri
embolus:emboli fundus:fundi glomerulus:glomeruli hippocampus:hippocampi
humerus:humeri incubus:incubi succubus:succubi magus:magi modulus:moduli
oculus:oculi talus:tali thrombus:thrombi tophus:tophi umbilicus:umbilici
corpus:corpora genus:genera opus:opuses viscus:viscera

addendum:addenda agendum:agenda bacterium:bacteria candelabrum:candelabra
corrigendum:corrigenda datum:data desideratum:desiderata erratum:errata
extremum:extrema flagellum:flagella cilium:cilia labium:labia
ovum:ova phylum:phyla quantum:quanta septum:septa stratum:strata
substratum:substrata superstratum:superstrata atrium:atria
bacterium:bacteria cerebellum:cerebella diverticulum:diverticula
endothelium:endothelia epithelium:epithelia ileum:ilea ischium:ischia
ilium:ilia jejunum:jejuna labrum:labra mycelium:mycelia
pericardium:pericardia sacrum:sacra scrotum:scrota serum:serums
symposium:symposia curriculum:curricula memorandum:memoranda
millennium:millennia spectrum:spectra maximum:maxima minimum:minima
optimum:optima momentum:momenta referendum:referendums rostrum:rostra
vacuum:vacuums medium:media

criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra tetrahedron:tetrahedra octahedron:octahedra
icosahedron:icosahedra dodecahedron:dodecahedra hexahedron:hexahedra
noumenon:noumena organon:organa ganglion:ganglia mitochondrion:mitochondria
prolegomenon:prolegomena etymon:etyma

larva:larvae pupa:pupae nebula:nebulae vertebra:vertebrae antenna:antennae
formula:formulas alga:algae amoeba:amoebae supernova:supernovae
nova:novae patella:patellae tibia:tibiae fibula:fibulae scapula:scapulae
clavicula:claviculae tracheid:tracheids trachea:tracheae aorta:aortas
lamina:laminae papilla:papillae persona:personas exuvia:exuviae
hypha:hyphae lacuna:lacunae mamma:mammae medulla:medullae
petechia:petechiae scapula:scapulae seta:setae spatula:spatulas
ulna:ulnae uvula:uvulae fascia:fasciae coxa:coxae bursa:bursae
minutia:minutiae axilla:axillae conjunctiva:conjunctivae cornea:corneas

appendix:appendices index:indices matrix:matrices vertex:vertices
vortex:vortices apex:apices cortex:cortices codex:codices helix:helices
radix:radices cervix:cervices calyx:calyces latex:latices murex:murices
pontifex:pontifices simplex:simplices varix:varices caudex:caudices
executrix:executrices dominatrix:dominatrices aviatrix:aviatrices
thorax:thoraces larynx:larynges pharynx:pharynges phalanx:phalanges
sphinx:sphinxes coccyx:coccyges meninx:meninges

axis:axes iris:irises pelvis:pelvises clitoris:clitorises
testis:testes penis:penises

stigma:stigmata stoma:stomata schema:schemata lemma:lemmas
carcinoma:carcinomas soma:somata

tableau:tableaux beau:beaux bureau:bureaus plateau:plateaus
chateau:chateaux gateau:gateaux trousseau:trousseaux
monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
mister:messrs
cherub:cherubim seraph:seraphim kibbutz:kibbutzim
libretto:librettos virtuoso:virtuosos tempo:tempos
paparazzo:paparazzi graffito:graffiti mafioso:mafiosi
goy:goyim matzo:matzos mitzvah:mitzvot
valet:valets quiz:quizzes whiz:whizzes fez:fezzes swiz:swizzes
gas:gases yes:yeses bus:buses plus:pluses pus:puses
passerby:passersby hanger-on:hangers-on looker-on:lookers-on
runner-up:runners-up
""")

# Same form in both numbers.
_UNCHANGED = _words("""
sheep deer moose elk bison swine fish salmon trout cod pike carp tuna
mackerel halibut haddock herring bass perch flounder sturgeon mullet shad
hake pollock tilapia squid shrimp krill plankton offspring grouse quail
partridge wildebeest caribou reindeer antelope impala gnu buffalo boar
series species means headquarters crossroads barracks gallows works
aircraft spacecraft hovercraft watercraft craft sweepstakes
corps chassis faux-pas patois bourgeois rendezvous debris precis
innings shambles insignia kudos scissors pants jeans trousers
pliers tweezers binoculars goggles shorts pajamas pyjamas clothes
news mathematics physics economics politics ethics athletics gymnastics
measles mumps rabies scabies herpes diabetes rickets shingles
information equipment rice money furniture luggage baggage advice
software hardware firmware shareware malware freeware middleware
feedback knowledge traffic homework housework research evidence
samurai ninja sushi sake kimono-ya yen yuan won baht rand ringgit
hertz siemens lux quid percent dozen
chinese japanese portuguese vietnamese lebanese sudanese maltese
burmese siamese senegalese taiwanese nepalese swiss
iroquois sioux inuit
""")

# Endings of compounds that stay unchanged.
_UNCHANGED_ENDINGS = (
    "fish", "sheep", "deer", "craft", "works", "moose", "bison",
    "series", "species", "ware", "pox",
)

# -man words that simply take -s.
_HUMAN = _words("""
human subhuman superhuman inhuman nonhuman prehuman german roman norman
ottoman shaman talisman caiman cayman walkman pullman brahman atman
dragoman leman firman hetman desman dolman turkoman mussulman
ataman ceriman hanuman liman soman toman
""")

# -f / -fe words that change to -ves (matched as word endings where safe).
_VES_EXACT = _words("""
calf half elf self shelf leaf loaf thief wolf life knife wife sheaf
""")
_VES_ENDINGS = (
    "calf", "half", "shelf", "leaf", "loaf", "thief", "wolf", "knife",
    "wife", "midlife", "afterlife", "wildlife", "yourself",
    "himself", "herself", "itself", "myself",
)

# -o words that take -es.
_OES = _words("""
potato tomato hero echo veto embargo torpedo mosquito volcano tornado
buffalo cargo domino mango motto go no do dingo dodo
superhero antihero mosquito desperado innuendo bilbo
tally-ho mulatto
lingo hobo
""")

# Hard "ch" (sounds like k): plural takes only -s.
_HARD_CH = _words("""
stomach monarch patriarch matriarch oligarch anarch heptarch tetrarch
hierarch autarch exarch epoch eunuch loch conch technophile
psych tech hi-tech fintech biotech mach bach pibroch sassenach hierarch
triptych diptych polyptych czech pentateuch
""")

# Latin / Greek compound endings.
_ENDINGS = (
    ("bacterium", "bacteria"),
    ("phylum", "phyla"),
    ("stratum", "strata"),
    ("spermum", "sperma"),
    ("hedron", "hedra"),
    ("mitochondrion", "mitochondria"),
    ("phenomenon", "phenomena"),
    ("coccus", "cocci"),
    ("bacillus", "bacilli"),
)

# Compounds built on an irregular final element.
_COMPOUND = (
    ("grandchild", "grandchildren"),
    ("child", "children"),
    ("tooth", "teeth"),
    ("foot", "feet"),
    ("goose", "geese"),
    ("dormouse", "dormice"),
    ("mouse", "mice"),
    ("woodlouse", "woodlice"),
)

# Head-first compounds: "court martial", "attorney general", ...
_HEAD_FIRST = _words("""
attorney-general solicitor-general postmaster-general surgeon-general
secretary-general governor-general court-martial notary-public
heir-apparent heir-presumptive poet-laureate knight-errant
""")


def pluralize(word):
    """Return the plural of an English singular noun given in lower case."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word

    # Phrases and hyphenated compounds: pluralize the head.
    if " " in word or "-" in word:
        parts = re.split(r"([ -])", word)
        if len(parts) >= 3:
            joined = "-".join(parts[::2])
            head = 0 if joined in _HEAD_FIRST else None
            for i in range(2, len(parts), 2):
                if parts[i] in ("in", "of", "at", "on", "de", "en", "to",
                                "by", "with", "du", "à"):
                    head = 0 if head is None else head
                    break
            if head is None:
                head = len(parts) - 1
            parts[head] = pluralize(parts[head])
            return "".join(parts)

    if word.endswith("man") and word not in _HUMAN:
        return word[:-3] + "men"
    for ending, plural in _COMPOUND:
        # "mongoose" is not a goose.
        if word.endswith(ending) and word != "mongoose":
            return word[:-len(ending)] + plural
    if word.endswith(_UNCHANGED_ENDINGS):
        return word

    if word in _VES_EXACT or word.endswith(_VES_ENDINGS):
        stem = word[:-2] if word.endswith("fe") else word[:-1]
        return stem + "ves"

    if word in _OES:
        return word + "es"

    if word.endswith("sis") or word.endswith("xis"):
        return word[:-2] + "es"
    for ending, plural in _ENDINGS:
        if word.endswith(ending):
            return word[:-len(ending)] + plural

    if word.endswith("quy"):
        return word[:-1] + "ies"
    if len(word) > 1 and word[-1] == "y" and word[-2] not in "aeiou":
        return word + "s" if len(word) == 2 else word[:-1] + "ies"

    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith(("s", "x", "sh", "z")):
        return word + "es"
    return word + "s"
