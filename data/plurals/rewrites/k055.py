"""English plural of a singular, lower-case noun."""

import re


def _pairs(text):
    return dict(item.split(":", 1) for item in text.split())


# Whole-word irregulars. Also used for words that the rules below would get wrong.
_IRREGULAR = _pairs("""
man:men woman:women child:children person:people foot:feet tooth:teeth goose:geese
mouse:mice louse:lice dormouse:dormice titmouse:titmice woodlouse:woodlice ox:oxen
die:dice penny:pennies brother:brothers cow:cows sex:sexes

leaf:leaves loaf:loaves thief:thieves wolf:wolves calf:calves half:halves self:selves
shelf:shelves elf:elves knife:knives life:lives wife:wives sheaf:sheaves
scarf:scarves hoof:hooves wharf:wharves dwarf:dwarfs staff:staff

potato:potatoes tomato:tomatoes hero:heroes echo:echoes veto:vetoes torpedo:torpedoes
embargo:embargoes mosquito:mosquitoes volcano:volcanoes tornado:tornadoes
buffalo:buffaloes domino:dominoes mango:mangoes cargo:cargoes go:goes do:dos
no:noes dingo:dingoes innuendo:innuendoes desperado:desperadoes
superhero:superheroes antihero:antiheroes

quiz:quizzes whiz:whizzes fez:fezzes gas:gases bus:buses plus:pluses yes:yeses
lens:lenses iris:irises atlas:atlases canvas:canvases alias:aliases bias:biases
pancreas:pancreases christmas:christmases pus:puses thermos:thermoses
rhinoceros:rhinoceroses walrus:walruses circus:circuses virus:viruses
campus:campuses bonus:bonuses chorus:choruses census:censuses status:statuses
octopus:octopuses platypus:platypuses apparatus:apparatuses sinus:sinuses
surplus:surpluses minus:minuses lotus:lotuses citrus:citruses hiatus:hiatuses
prospectus:prospectuses ignoramus:ignoramuses

cactus:cacti fungus:fungi nucleus:nuclei radius:radii stimulus:stimuli
syllabus:syllabi alumnus:alumni bacillus:bacilli locus:loci focus:focuses
terminus:termini bronchus:bronchi thesaurus:thesauri calculus:calculi
tumulus:tumuli sarcophagus:sarcophagi oesophagus:oesophagi esophagus:esophagi
magus:magi colossus:colossi homunculus:homunculi meniscus:menisci
thrombus:thrombi embolus:emboli gladiolus:gladioli narcissus:narcissi
coccus:cocci streptococcus:streptococci staphylococcus:staphylococci
opus:opuses corpus:corpora genus:genera viscus:viscera

alumna:alumnae larva:larvae pupa:pupae alga:algae vertebra:vertebrae
antenna:antennae formula:formulas nebula:nebulae nova:novae supernova:supernovae
persona:personas patella:patellae scapula:scapulae tibia:tibiae fibula:fibulae
ulna:ulnae papilla:papillae aorta:aortas larynx:larynges pharynx:pharynges
phalanx:phalanges

datum:data bacterium:bacteria curriculum:curricula memorandum:memoranda
addendum:addenda erratum:errata ovum:ova stratum:strata desideratum:desiderata
corrigendum:corrigenda millennium:millennia spectrum:spectra
septum:septa cilium:cilia flagellum:flagella atrium:atria labium:labia
ischium:ischia ilium:ilia sacrum:sacra quantum:quanta maximum:maxima
minimum:minima optimum:optima medium:media

criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra tetrahedron:tetrahedra ganglion:ganglia
mitochondrion:mitochondria noumenon:noumena

index:indexes appendix:appendices matrix:matrices vertex:vertices
vortex:vortices apex:apexes codex:codices cortex:cortices helix:helices
cervix:cervices radix:radices calyx:calyces

axis:axes analysis:analyses basis:bases crisis:crises thesis:theses
diagnosis:diagnoses oasis:oases ellipsis:ellipses synopsis:synopses
testis:testes pelvis:pelvises metropolis:metropolises acropolis:acropolises
clitoris:clitorises epidermis:epidermises

stigma:stigmas schema:schemas stoma:stomata lemma:lemmas
cherub:cherubim seraph:seraphim kibbutz:kibbutzim
tableau:tableaux beau:beaux bureau:bureaus chateau:chateaux plateau:plateaus
gateau:gateaux trousseau:trousseaux
libretto:libretti graffito:graffiti paparazzo:paparazzi
madame:mesdames monsieur:messieurs mademoiselle:mesdemoiselles
mr:messrs mrs:mesdames ms:mses

passerby:passersby hanger-on:hangers-on looker-on:lookers-on
runner-up:runners-up passer-by:passers-by

human:humans german:germans roman:romans shaman:shamans talisman:talismans
caiman:caimans cayman:caymans ottoman:ottomans walkman:walkmans
pitman:pitmen dolman:dolmans hetman:hetmans leman:lemans firman:firmans
dragoman:dragomans norman:normans brahman:brahmans ataman:atamans
atman:atmans liman:limans yeoman:yeomen

talus:tali uterus:uteri villus:villi bacchus:bacchuses
soliloquy:soliloquies

mongoose:mongooses lowlife:lowlifes still-life:still-lifes
superhuman:superhumans subhuman:subhumans nonhuman:nonhumans prehuman:prehumans
whiz:whizzes swiz:swizzes squiz:squizzes phiz:phizzes gee-whiz:gee-whizzes
biceps:biceps triceps:triceps quadriceps:quadriceps forceps:forceps
gallows:gallows kudos:kudos chamois:chamois coypu:coypus
chief:chiefs goldfish:goldfish starfish:starfish
synthesis:syntheses neurosis:neuroses
bandeau:bandeaux portmanteau:portmanteaux rondeau:rondeaux
minutia:minutiae amoeba:amoebas lacuna:lacunae vita:vitae
effluvium:effluvia emporium:emporiums symposium:symposia
continuum:continua referendum:referendums
emphasis:emphases
schema:schemas virtuoso:virtuosos
sister-in-law:sisters-in-law
""")

# Same form in singular and plural.
_UNCHANGED = set("""
sheep deer moose bison salmon trout cod pike carp tuna mackerel halibut haddock
bream plaice squid shrimp swine elk caribou reindeer grouse quail mullet
fish aircraft spacecraft hovercraft watercraft craft offspring series species
means headquarters barracks crossroads gallows shambles innings corps chassis
debris rendezvous faux-pas bourgeois patois precis apropos
scissors trousers pants jeans shorts pyjamas pajamas tweezers pliers tongs
binoculars goggles spectacles glasses clothes thanks news mathematics physics
economics politics athletics gymnastics measles mumps rabies diabetes herpes
information equipment furniture luggage baggage advice knowledge rice
japanese chinese portuguese vietnamese lebanese sudanese burmese maltese
siamese swiss iroquois sioux
yen yuan won baht rand
samurai sushi feedback software hardware firmware middleware malware
""".split())

# Compounds ending in these keep the same form (swordfish, reindeer, airship is not).
_UNCHANGED_SUFFIXES = ("fish", "deer", "sheep", "craft", "works", "ware")
_UNCHANGED_SUFFIX_EXCEPTIONS = {"selfish"}

# Irregulars that carry over to compounds (grandchild, bookshelf, housewife).
_COMPOUND_SUFFIXES = (
    "woman", "child", "tooth", "goose", "knife", "wife", "shelf", "leaf", "wolf",
    "loaf", "thief", "mouse",
)

# -foot words take -feet, except these.
_FOOT_REGULAR = {"tenderfoot", "lightfoot", "bigfoot"}

# Words ending in -man that are not compounds of "man" are listed above.

# -f/-fe words are regular by default; the -ves ones are irregular entries.
# -o words take -s by default; the -oes ones are irregular entries.

# -ch pronounced /k/.
_HARD_CH = set("""
stomach monarch patriarch matriarch oligarch anarch epoch eunuch loch
conch psych tech hierarch tetrarch heresiarch exarch
""".split())

# -is words that are not Greek -is/-es nouns.
_REGULAR_IS = {"iris", "pelvis", "tennis", "trellis", "mantis", "portcullis",
               "penis", "cannabis", "ibis", "glottis", "epiglottis", "chassis"}

# Heads of phrases such as "court martial" or "attorney general" (head is first).
_HEAD_FIRST = set("""
attorney:general secretary:general surgeon:general solicitor:general
postmaster:general consul:general governor:general court:martial notary:public
heir:apparent heir:presumptive poet:laureate knight:errant
""".split())

_PARTICLES = {"in", "of", "at", "on", "de", "du", "en", "a", "au", "aux", "to",
              "by", "for", "with", "from", "under", "la"}


def _compound(word):
    """Pluralize a hyphenated or spaced noun."""
    parts = re.split(r"([- ])", word)
    words = parts[0::2]
    seps = parts[1::2]

    index = len(words) - 1
    for i in range(1, len(words)):
        if words[i] in _PARTICLES:          # mother-in-law, man of war
            index = i - 1
            break
    else:
        if len(words) == 2:
            first, last = words
            if first + ":" + last in _HEAD_FIRST:
                index = 0
            elif last in ("by", "on", "up") and first.endswith("er"):
                index = 0                   # passer-by, but: close-up
            elif last in ("elect", "designate"):
                index = 0
    words[index] = pluralize(words[index])
    result = words[0]
    for sep, part in zip(seps, words[1:]):
        result += sep + part
    return result


def pluralize(word):
    """Return the plural of a singular English noun given in lower case."""
    word = word.strip()
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word
    if "-" in word or " " in word:
        return _compound(word)

    if word.endswith(_UNCHANGED_SUFFIXES) and word not in _UNCHANGED_SUFFIX_EXCEPTIONS:
        return word
    for suffix in _COMPOUND_SUFFIXES:
        if word.endswith(suffix) and word != suffix:
            return word[:-len(suffix)] + _IRREGULAR[suffix]
    if word.endswith("foot") and word not in _FOOT_REGULAR:
        return word[:-4] + "feet"
    if word.endswith("man"):
        return word[:-3] + "men"
    if word.endswith("person"):             # chairperson
        return word + "s"

    # Greek and Latin endings.
    if word.endswith("sis"):
        return word[:-2] + "es"
    if word.endswith("itis"):
        return word[:-2] + "ides"           # arthritis -> arthritides
    if word.endswith("xis") and word not in _REGULAR_IS:
        return word[:-2] + "es"             # praxis, taxis
    if word.endswith(("coccus", "bacillus")):
        return word[:-2] + "i"

    if word.endswith("quiz"):
        return word + "zes"
    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"
    if word.endswith("y"):
        if len(word) > 1 and (word[-2] not in "aeiou" or word.endswith("quy")):
            return word[:-1] + "ies"
        return word + "s"
    return word + "s"
