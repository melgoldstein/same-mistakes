"""Plural forms of English nouns (singular, lower case in; plural out).

Where English allows several plurals, the most usual one is returned.
"""

import re


def _pairs(text):
    return dict(item.split(":") for item in text.split())


def _words(text):
    return frozenset(text.split())


# Whole-word irregular forms.
_IRREGULAR = _pairs("""
man:men woman:women child:children person:people mouse:mice louse:lice
dormouse:dormice titmouse:titmice woodlouse:woodlice headlouse:headlice booklouse:booklice
goose:geese foot:feet tooth:teeth ox:oxen die:dice penny:pennies
brother:brothers cow:cows human:humans

leaf:leaves loaf:loaves thief:thieves wolf:wolves calf:calves half:halves
self:selves elf:elves shelf:shelves knife:knives life:lives wife:wives
sheaf:sheaves scarf:scarves hoof:hooves

analysis:analyses axis:axes basis:bases crisis:crises diagnosis:diagnoses
thesis:theses hypothesis:hypotheses parenthesis:parentheses oasis:oases
synopsis:synopses synthesis:syntheses antithesis:antitheses
prosthesis:prostheses nemesis:nemeses ellipsis:ellipses emphasis:emphases
paralysis:paralyses catalysis:catalyses electrolysis:electrolyses
dialysis:dialyses psychosis:psychoses neurosis:neuroses
prognosis:prognoses metamorphosis:metamorphoses
cirrhosis:cirrhoses sclerosis:scleroses scoliosis:scolioses
thrombosis:thromboses fibrosis:fibroses psychoanalysis:psychoanalyses
testis:testes

criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra tetrahedron:tetrahedra octahedron:octahedra
dodecahedron:dodecahedra icosahedron:icosahedra ganglion:ganglia
mitochondrion:mitochondria noumenon:noumena

datum:data bacterium:bacteria medium:media curriculum:curricula
memorandum:memoranda addendum:addenda erratum:errata ovum:ova
stratum:strata substratum:substrata millennium:millennia
spectrum:spectra symposium:symposia corrigendum:corrigenda
desideratum:desiderata quantum:quanta atrium:atria septum:septa
cilium:cilia flagellum:flagella bacillus:bacilli ischium:ischia
ilium:ilia sacrum:sacra labium:labia phylum:phyla

alumnus:alumni alumna:alumnae stimulus:stimuli nucleus:nuclei
radius:radii fungus:fungi cactus:cacti syllabus:syllabi focus:focuses
locus:loci bronchus:bronchi thalamus:thalami calculus:calculi
tumulus:tumuli gladiolus:gladioli meniscus:menisci coccus:cocci
streptococcus:streptococci staphylococcus:staphylococci
magus:magi modulus:moduli annulus:annuli sarcophagus:sarcophagi
oesophagus:oesophagi esophagus:esophagi embolus:emboli
thrombus:thrombi villus:villi humerus:humeri
corpus:corpora genus:genera opus:opuses viscus:viscera

larva:larvae pupa:pupae vertebra:vertebrae antenna:antennae
nebula:nebulae supernova:supernovae alga:algae amoeba:amoebae
patella:patellae scapula:scapulae tibia:tibiae fibula:fibulae
vulva:vulvae aorta:aortas

index:indices appendix:appendices matrix:matrices vertex:vertices
vortex:vortices apex:apexes cortex:cortices helix:helices
codex:codices latex:latexes radix:radices calyx:calyces
thorax:thoraxes larynx:larynges pharynx:pharynges phalanx:phalanges
sphinx:sphinxes cervix:cervices

schema:schemas stigma:stigmas
cherub:cherubs seraph:seraphim
kibbutz:kibbutzim goy:goyim
monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux
plateau:plateaus gateau:gateaux trousseau:trousseaux
libretto:libretti paparazzo:paparazzi graffito:graffiti

quiz:quizzes whiz:whizzes fez:fezzes gas:gases bus:buses
yes:yeses pus:puses plus:pluses

passerby:passersby hanger-on:hangers-on runner-up:runners-up
bigfoot:bigfoots tenderfoot:tenderfoots blackfoot:blackfoots
sabertooth:sabertooths sabretooth:sabretooths lowlife:lowlifes
still-life:still-lifes
looker-on:lookers-on passer-by:passers-by
""")

# Same form in the plural.
_UNCHANGED = _words("""
sheep deer fish moose bison salmon trout swine aircraft spacecraft
hovercraft watercraft series species means headquarters crossroads
gallows barracks chassis corps debris rendezvous bourgeois patois
faux pas offspring shrimp squid cod carp pike mackerel halibut
haddock herring elk caribou reindeer antelope grouse quail mullet
plankton krill cattle police poultry vermin
scissors trousers pants jeans shorts pliers tweezers binoculars
goggles pyjamas pajamas news mathematics physics economics politics
ethics athletics gymnastics measles mumps rabies diabetes herpes
information equipment furniture luggage baggage advice knowledge
software hardware firmware malware feedback homework
samurai sushi kudos shambles innings
chinese japanese portuguese vietnamese lebanese swiss sioux
yen yuan won baht rand
""")

# Endings that stay the same: swordfish, reindeer, spacecraft, ...
_UNCHANGED_SUFFIXES = (
    "fish", "sheep", "deer", "craft", "works", "ware", "series", "species",
)

# Words in -man that are not compounds of "man".
_MAN_PLAIN = _words("""
human german roman ottoman talisman caiman cayman shaman walkman pullman
norman brahman dragoman leman hetman atman firman doberman
""")

# Compounds that follow their irregular last part.
_COMPOUND_SUFFIXES = (
    ("woman", "women"), ("man", "men"), ("child", "children"),
    ("tooth", "teeth"), ("foot", "feet"), ("goose", "geese"),
    ("mouse", "mice"), ("woodlouse", "woodlice"), ("knife", "knives"),
    ("wife", "wives"), ("shelf", "shelves"), ("leaf", "leaves"),
    ("loaf", "loaves"), ("wolf", "wolves"), ("half", "halves"),
    ("thief", "thieves"),
)

# -o words that take -es; most others take -s.
_O_ES = _words("""
hero potato tomato echo veto torpedo embargo mosquito volcano buffalo
domino mango cargo tornado go do superhero antihero desperado innuendo
motto lingo outgo forgo undergo dingo
""")

# -f / -fe words that change to -ves beyond those in the tables.
_CH_HARD = _words("""
stomach monarch patriarch matriarch oligarch anarch epoch eunuch loch
conch tech hierarch heptarch tetrarch autarch exarch pibroch sassenach
czech mach triptych diptych
""")

# Words whose "-is" is just part of the stem.
_IS_PLAIN = _words("""
iris pelvis penis clitoris epidermis glottis epiglottis metropolis
acropolis necropolis chrysalis mantis tennis trellis
""")


def pluralize(word):
    """Return the plural of an English singular noun given in lower case."""
    if not word:
        return word

    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word

    # Phrases: "mother-in-law", "attorney general", "coat of arms".
    parts = re.split(r"([ -])", word)
    if len(parts) > 1:
        return _phrase(parts)

    if word.endswith(_UNCHANGED_SUFFIXES):
        return word

    if word.endswith("man"):
        return word + "s" if word in _MAN_PLAIN else word[:-3] + "men"
    if word.endswith("mongoose"):
        return word + "s"
    for singular, plural in _COMPOUND_SUFFIXES:
        if word.endswith(singular):
            return word[: -len(singular)] + plural

    # Greek and Latin endings.
    if word.endswith("sis"):
        return word[:-2] + "es"
    if word.endswith("itis"):
        return word + "es"
    if word.endswith("xis"):
        return word[:-2] + "es"
    if word in _IS_PLAIN:
        return word + "es"

    # -z doubles after a single short vowel.
    if word.endswith("z"):
        if word.endswith("zz"):
            return word + "es"
        if re.fullmatch(r"[^aeiou]*(qu)?[aeiou]z", word):
            return word + "zes"
        return word + "es"

    if word.endswith("ch"):
        return word + ("s" if word in _CH_HARD else "es")
    if word.endswith(("s", "x", "sh")):
        return word + "es"

    # consonant + y -> ies; "qu" counts as a consonant.
    if word.endswith("y"):
        if len(word) > 1 and (word[-2] not in "aeiou" or word.endswith("quy")):
            return word[:-1] + "ies"
        return word + "s"

    if word.endswith("o"):
        return word + ("es" if word in _O_ES else "s")

    return word + "s"


# Words after which the head of a phrase has already ended.
_LINKS = _words("in of on at by to de en au à")

# Titles where the first word carries the plural.
_HEAD_FIRST_BEFORE = _words("general martial laureate apparent presumptive errant")


def _phrase(parts):
    """Pluralize the head of a hyphenated or spaced compound."""
    words = parts[::2]
    head = len(words) - 1
    for i in range(1, len(words)):
        if words[i] in _LINKS:
            # "stand-in", "lean-to": nothing follows, so the end is marked.
            if i < len(words) - 1:
                head = i - 1
            break
    else:
        last = words[-1]
        if words == ["notary", "public"]:
            head = 0
        elif last in _HEAD_FIRST_BEFORE and words[0] not in ("lieutenant",
                                                          "major",
                                                          "brigadier"):
            head = 0
        elif last in ("by", "up", "on") and words[0].endswith(("er", "or")):
            head = 0
        elif last in ("in", "up", "out", "off", "on", "over", "back", "by",
                      "down", "away", "to"):
            head = len(words) - 1
    parts[head * 2] = pluralize(parts[head * 2])
    return "".join(parts)
