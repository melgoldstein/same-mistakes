"""Pluralize English nouns using only rules and word lists."""


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Whole-word irregulars.
_IRREGULAR = _pairs("""
person:people ox:oxen child:children die:dice penny:pennies
foot:feet tooth:teeth goose:geese mouse:mice louse:lice man:men woman:women
brother-in-arms:brothers-in-arms
quiz:quizzes fez:fezzes whiz:whizzes wiz:wizzes swiz:swizzes biz:bizzes
gas:gases yes:yeses bus:buses plus:pluses pus:puses

cactus:cacti fungus:fungi nucleus:nuclei radius:radii stimulus:stimuli
syllabus:syllabi alumnus:alumni bacillus:bacilli locus:loci focus:foci
terminus:termini bronchus:bronchi thesaurus:thesauri calculus:calculi
tumulus:tumuli cumulus:cumuli stratus:strati nimbus:nimbi embolus:emboli
thrombus:thrombi meniscus:menisci sarcophagus:sarcophagi
oesophagus:oesophagi esophagus:esophagi homunculus:homunculi
magus:magi uterus:uteri villus:villi alveolus:alveoli gladiolus:gladioli
coccus:cocci streptococcus:streptococci staphylococcus:staphylococci
corpus:corpora genus:genera opus:opera viscus:viscera

alumna:alumnae larva:larvae alga:algae vertebra:vertebrae pupa:pupae
nebula:nebulae antenna:antennae formula:formulas persona:personas
amoeba:amoebae patella:patellae scapula:scapulae tibia:tibiae
fibula:fibulae ulna:ulnae papilla:papillae supernova:supernovae
nova:novae hypha:hyphae lamina:laminae exuvia:exuviae

datum:data bacterium:bacteria curriculum:curricula memorandum:memoranda
addendum:addenda erratum:errata ovum:ova stratum:strata medium:media
millennium:millennia spectrum:spectra symposium:symposia
referendum:referendums corrigendum:corrigenda desideratum:desiderata
quantum:quanta septum:septa atrium:atria cilium:cilia flagellum:flagella
labium:labia phylum:phyla serum:sera maximum:maxima minimum:minima
optimum:optima momentum:momenta ilium:ilia ischium:ischia sacrum:sacra
mycelium:mycelia rostrum:rostra

criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra tetrahedron:tetrahedra octahedron:octahedra
dodecahedron:dodecahedra icosahedron:icosahedra ganglion:ganglia
mitochondrion:mitochondria noumenon:noumena prolegomenon:prolegomena
oxymoron:oxymorons

index:indices appendix:appendices matrix:matrices vertex:vertices
vortex:vortices apex:apexes cortex:cortices codex:codices helix:helices
cervix:cervices radix:radices calyx:calyces latex:latices
simplex:simplices executrix:executrices dominatrix:dominatrices
thorax:thoraces larynx:larynges pharynx:pharynges phalanx:phalanges
sphinx:sphinxes

axis:axes analysis:analyses basis:bases crisis:crises thesis:theses
testis:testes pelvis:pelvises iris:irises penis:penises

stigma:stigmata schema:schemata lemma:lemmas stoma:stomata
libretto:libretti paparazzo:paparazzi graffito:graffiti
tempo:tempos virtuoso:virtuosos
cherub:cherubim seraph:seraphim kibbutz:kibbutzim
beau:beaux chateau:chateaux tableau:tableaux trousseau:trousseaux
monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
mr:messrs mrs:mesdames

standby:standbys lay-by:lay-bys still-life:still-lifes layby:laybys muskox:muskoxen
passerby:passersby hanger-on:hangers-on
bigfoot:bigfoots tenderfoot:tenderfoots mongoose:mongooses
talisman:talismans
""")

# Words whose plural is the same as the singular.
_SAME = set("""
sheep deer moose bison elk caribou swine fish cod trout salmon bass pike
carp halibut mackerel tuna shrimp squid plankton krill offspring series
species means headquarters crossroads barracks gallows aircraft watercraft
spacecraft hovercraft rotorcraft craps news mathematics physics economics
politics ethics athletics gymnastics measles mumps rabies diabetes
scissors trousers pants jeans shorts pliers tweezers binoculars glasses
clothes pyjamas pajamas shears tongs thanks premises goods remains
chassis corps debris rendezvous faux pas apropos patois bourgeois
information equipment furniture luggage baggage advice knowledge
rice traffic homework evidence
software hardware firmware malware freeware shareware middleware
chinese japanese portuguese vietnamese lebanese sudanese maltese
burmese siamese swiss sioux iroquois samurai ninja sushi kudos
grouse quail pheasant wildebeest buffalofish mullet haddock
herring pollock flounder sturgeon tilapia
gps innings shambles insignia bellows alms
""".split())

# Endings that keep their form inside longer words (catfish, reindeer).
_SAME_SUFFIXES = ("fish", "sheep", "deer", "craft", "works")

# -man words that are not compounds of "man".
_MANS = set("""
human german roman norman ottoman shaman caiman cayman talisman pitman
dragoman walkman pullman brahman atman hetman leman firman
doberman mussulman
""".split())

# -f / -fe words that take -ves (matched as whole word or compound ending).
_VES_SUFFIXES = ("knife", "wife", "leaf", "loaf", "thief", "wolf", "shelf",
                 "calf", "half")
_VES = _pairs("""
life:lives self:selves elf:elves scarf:scarves hoof:hooves dwarf:dwarves
wharf:wharves midlife:midlives afterlife:afterlives lowlife:lowlifes
still-life:still-lifes himself:themselves herself:themselves
itself:themselves myself:ourselves yourself:yourselves
bookshelf:bookshelves oneself:oneselves
""")

_O_ES = set("""
hero potato tomato echo veto torpedo embargo volcano mosquito buffalo
domino cargo mango tornado go no superhero antihero negro innuendo
desperado motto grotto dingo fresco peccadillo calico farrago
""".split())

_HARD_CH = set("""
stomach monarch epoch loch eunuch patriarch matriarch oligarch anarch
heptarch tetrarch hierarch conch tech psych sassenach czech pibroch lech
mach
""".split())

_PHRASES = _pairs("""
man-servant:menservants woman-servant:womenservants
attorney-general:attorneys-general court-martial:courts-martial
""")


def _compound(word):
    """Handle hyphenated and spaced compounds."""
    if word in _PHRASES:
        return _PHRASES[word]
    if word == "still life":
        return "still lifes"
    spaced = word.replace(" ", "-")
    if spaced in _PHRASES:
        return _PHRASES[spaced].replace("-", " ")
    sep = " " if " " in word else "-"
    parts = word.split(sep)
    # mother-in-law, commander in chief, man-of-war, coup d'etat
    if len(parts) > 2 and parts[1] in ("in", "of", "at", "de", "on", "to",
                                       "for", "d'", "du", "la", "à"):
        parts[0] = pluralize(parts[0])
    elif len(parts) == 2 and (
            parts[1] in ("general", "martial", "public", "elect", "laureate",
                         "emeritus")
            and parts[0] not in ("the", "a")
            or parts[1] in ("by", "on", "up", "in-law")
            and parts[0].endswith(("er", "or"))):
        parts[0] = pluralize(parts[0])
    else:
        parts[-1] = pluralize(parts[-1])
    return sep.join(parts)


def pluralize(word):
    """Return the plural of a singular, lower-case English noun."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _VES:
        return _VES[word]
    if word in _SAME:
        return word
    if " " in word or "-" in word:
        return _compound(word)

    if word.endswith(_SAME_SUFFIXES):
        return word

    # Compounds of irregular nouns.
    if word.endswith("man") and len(word) > 4 and word not in _MANS:
        return word[:-3] + "men"
    if word.endswith("person"):
        return word[:-6] + "people"
    if word.endswith("child"):
        return word + "ren"
    if word.endswith("foot"):
        return word[:-4] + "feet"
    if word.endswith("tooth"):
        return word[:-5] + "teeth"
    if word.endswith(("dormouse", "titmouse", "shrewmouse", "flittermouse",
                      "woodlouse")):
        return word[:-4] + "ice"
    if word.endswith("mouse"):
        return word[:-5] + "mice"
    if word.endswith("goose"):
        return word[:-5] + "geese"

    if word.endswith(_VES_SUFFIXES):
        stem = word[:-2] if word.endswith("fe") else word[:-1]
        return stem + "ves"

    # Greek and Latin endings that are regular enough to generalise.
    if word.endswith("sis"):
        return word[:-2] + "es"
    if word.endswith("xis") and len(word) > 4:
        return word[:-2] + "es"

    if word.endswith("ch"):
        if word in _HARD_CH or word.endswith(("stomach", "monarch")):
            return word + "s"
        return word + "es"
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"
    if word.endswith("y"):
        if len(word) > 1 and (word[-2] not in "aeiou" or word.endswith("quy")):
            return word[:-1] + "ies"
        return word + "s"
    if word in _O_ES:
        return word + "es"
    return word + "s"
