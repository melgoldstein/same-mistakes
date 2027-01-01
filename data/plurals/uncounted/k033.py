"""English pluralization of singular, lower-case nouns (standard library only)."""

import re

# Explicit irregulars: "singular:plural".
_IRREGULAR = dict(pair.split(":") for pair in """
child:children person:people ox:oxen die:dice brother-in-law:brothers-in-law
foot:feet tooth:teeth goose:geese mouse:mice louse:lice dormouse:dormice
man:men woman:women
penny:pennies quiz:quizzes whiz:whizzes fez:fezzes gas:gases bus:buses
yes:yeses pus:puses plus:pluses

alumnus:alumni bacillus:bacilli bronchus:bronchi cactus:cacti calculus:calculi
colossus:colossi focus:foci fungus:fungi locus:loci nucleus:nuclei
radius:radii stimulus:stimuli syllabus:syllabi terminus:termini
thesaurus:thesauri tumulus:tumuli cumulus:cumuli stratus:strati
nimbus:nimbi meniscus:menisci coccus:cocci gladiolus:gladioli
homunculus:homunculi magus:magi modulus:moduli narcissus:narcissi
sarcophagus:sarcophagi uterus:uteri villus:villi alveolus:alveoli
embolus:emboli thrombus:thrombi sulcus:sulci gyrus:gyri fundus:fundi
annulus:annuli torus:tori rhombus:rhombi uncus:unci
corpus:corpora genus:genera opus:opuses viscus:viscera

alumna:alumnae alga:algae larva:larvae antenna:antennae nebula:nebulae
vertebra:vertebrae pupa:pupae formula:formulas supernova:supernovae
nova:novae amoeba:amoebae persona:personas patella:patellae
scapula:scapulae tibia:tibiae fibula:fibulae ulna:ulnae trachea:tracheae
aorta:aortas lamina:laminae papilla:papillae exuvia:exuviae
hypha:hyphae seta:setae minutia:minutiae axilla:axillae
vertex:vertices vortex:vortices cortex:cortices apex:apices
index:indices appendix:appendices matrix:matrices codex:codices
helix:helices cervix:cervices radix:radices latex:latices
simplex:simplices pontifex:pontifices calyx:calyces
thorax:thoraces phalanx:phalanges larynx:larynges pharynx:pharynges
coccyx:coccyges sphinx:sphinxes

bacterium:bacteria datum:data curriculum:curricula memorandum:memoranda
millennium:millennia ovum:ova stratum:strata erratum:errata
addendum:addenda corrigendum:corrigenda desideratum:desiderata
medium:media symposium:symposia spectrum:spectra quantum:quanta
maximum:maxima minimum:minima optimum:optima momentum:momenta
septum:septa serum:sera labium:labia cilium:cilia flagellum:flagella
atrium:atria diverticulum:diverticula
epithelium:epithelia mycelium:mycelia inoculum:inocula
paramecium:paramecia substratum:substrata scriptorium:scriptoria
sanatorium:sanatoria

criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra tetrahedron:tetrahedra octahedron:octahedra
dodecahedron:dodecahedra icosahedron:icosahedra ganglion:ganglia
mitochondrion:mitochondria noumenon:noumena organon:organa

axis:axes testis:testes pelvis:pelves penis:penises iris:irises
clitoris:clitorises epidermis:epidermises metropolis:metropolises
basis:bases oasis:oases

stigma:stigmata stoma:stomata schema:schemata lemma:lemmas
carcinoma:carcinomas

cherub:cherubim seraph:seraphim kibbutz:kibbutzim
beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux
plateau:plateaus trousseau:trousseaux gateau:gateaux
adieu:adieus monsieur:messieurs madame:mesdames
mademoiselle:mesdemoiselles

virtuoso:virtuosos tempo:tempos graffito:graffiti paparazzo:paparazzi
libretto:librettos concerto:concertos
passerby:passersby hanger-on:hangers-on looker-on:lookers-on
runner-up:runners-up passer-by:passers-by
still-life:still-lifes lowlife:lowlifes
""".split())

# Same form in singular and plural.
_UNCHANGED = set("""
sheep deer fish moose swine bison salmon trout cod halibut mackerel pike
carp bass squid shrimp elk reindeer caribou antelope buffalo grouse quail
pheasant aircraft spacecraft hovercraft watercraft craft series species
means headquarters crossroads barracks gallows scissors trousers pants
jeans shorts pliers tweezers binoculars spectacles clothes corps
chassis debris rendezvous faux-pas offspring news information equipment rice money
furniture luggage baggage advice knowledge homework software hardware
firmware middleware feedback mathematics physics economics politics
athletics measles mumps rabies diabetes shingles samurai sushi
tuna mahi-mahi haddock herring mullet flounder sturgeon plankton krill
mews innings shambles bellows tongs forceps biceps triceps quadriceps
gasworks ironworks waterworks sweepstakes alms cattle police
""".split())

# Words ending in -man whose plural is just -mans.
_MAN_REGULAR = set("""
human german roman ottoman talisman shaman caiman cayman dolman desman
firman hetman leman atman brahman walkman pullman norman mussulman
ataman dragoman liman toman saman
""".split())

# -f / -fe words that change to -ves.
_F_TO_VES = set("""
calf half elf shelf self wolf leaf loaf thief knife life wife midwife
scarf hoof sheaf wharf
""".split())
# Endings that, in compounds, also take -ves (bookshelf, penknife, werewolf).
_F_SUFFIXES = ("calf", "half", "shelf", "wolf", "leaf", "loaf", "thief",
               "knife", "wife", "scarf", "hoof", "sheaf", "self", "life")

# -o words that take -es (the rest take -s).
_O_ES = set("""
potato tomato hero echo veto embargo torpedo mosquito volcano tornado
domino buffalo cargo mango motto halo no go do innuendo desperado
superhero antihero dingo outgo forgo
""".split())

# -ch pronounced /k/: add -s only.
_HARD_CH = set("""
stomach epoch monarch patriarch matriarch oligarch anarch eunuch loch
tech conch triptych diptych hierarch autarch tetrarch exarch heptarch
mach sassenach pibroch broch
""".split())

# Words ending in -man / -foot / -tooth etc. that inflect inside compounds.
_COMPOUND_SUFFIXES = (
    ("woman", "women"), ("man", "men"), ("foot", "feet"),
    ("tooth", "teeth"), ("goose", "geese"), ("louse", "lice"),
    ("child", "children"), ("person", "people"),
)
# Words that end like the suffixes above but are regular.
_COMPOUND_REGULAR = {"mongoose", "blouse", "tenderfoot", "bigfoot"}

_PREFIXED_MOUSE = {"titmouse", "dormouse", "flittermouse", "shrewmouse"}

# Head-first compounds: the first element is pluralized.
_HEAD_FIRST = re.compile(
    r"^(.+?)([- ])(in[- ]law|in[- ]chief|at[- ]law|of[- ].+|de[- ].+|"
    r"by[- ].+|on[- ].+)$|"
    r"^(.+?)([- ])(general|martial|laureate|elect|emeritus|public)$"
)


def pluralize(word):
    """Return the plural of a singular, lower-case English noun."""
    if not word:
        return word

    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word

    # Compounds written with hyphens or spaces.
    if "-" in word or " " in word:
        match = _HEAD_FIRST.match(word)
        if match:
            if match.group(1):
                head, sep, tail = match.group(1, 2, 3)
            else:
                head, sep, tail = match.group(4, 5, 6)
            return pluralize(head) + sep + tail
        cut = max(word.rfind("-"), word.rfind(" ")) + 1
        last = word[cut:]
        if last in ("up", "on", "in", "off", "out"):
            # "passer-by" style handled above; "check-in" -> "check-ins".
            first = word[:cut - 1]
            if first.endswith("er"):
                return first + "s" + word[cut - 1:]
            return word + "s"
        return word[:cut] + pluralize(last)

    # Compounds of irregular nouns.
    if word in _PREFIXED_MOUSE or (word.endswith("mouse") and len(word) > 5):
        return word[:-5] + "mice"
    if word not in _COMPOUND_REGULAR and word not in _MAN_REGULAR:
        for singular, plural in _COMPOUND_SUFFIXES:
            if word.endswith(singular) and len(word) > len(singular):
                return word[:-len(singular)] + plural
    if word.endswith(("fish", "craft", "sheep", "deer", "works")):
        return word

    # -f / -fe
    if word in _F_TO_VES or (word.endswith(_F_SUFFIXES)
                             and not word.endswith(("belief", "chief"))):
        stem = word[:-2] if word.endswith("fe") else word[:-1]
        return stem + "ves"

    # Greek -sis -> -ses
    if word.endswith("sis"):
        return word[:-2] + "es"
    if word.endswith("xis") and len(word) > 4:      # praxis, taxis
        return word[:-2] + "es"
    if word.endswith("itis"):
        return word[:-4] + "itides" if word == "arthritis" else word + "es"

    # Sibilants take -es (z-doubling words are in _IRREGULAR).
    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"

    # -y
    if word.endswith("y"):
        if len(word) > 1 and (word[-2] not in "aeiou" or word.endswith("quy")):
            return word[:-1] + "ies"
        return word + "s"

    # -o
    if word.endswith("o"):
        return word + ("es" if word in _O_ES else "s")

    return word + "s"
