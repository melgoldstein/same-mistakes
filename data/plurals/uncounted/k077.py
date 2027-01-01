"""Pluralization of English nouns."""

import re


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Exact-match irregulars (not applied to the ends of longer words).
_IRREGULAR = _pairs("""
man:men woman:women child:children person:people foot:feet tooth:teeth
goose:geese mouse:mice louse:lice ox:oxen die:dice penny:pennies
brother:brothers cow:cows
criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra noumenon:noumena organon:organa
prolegomenon:prolegomena
datum:data bacterium:bacteria curriculum:curricula memorandum:memoranda
addendum:addenda erratum:errata ovum:ova stratum:strata
corrigendum:corrigenda desideratum:desiderata agendum:agenda
millennium:millennia spectrum:spectra quantum:quanta symposium:symposia
septum:septa labium:labia cilium:cilia flagellum:flagella
atrium:atria bacillus:bacilli effluvium:effluvia interregnum:interregna
maximum:maxima minimum:minima optimum:optima infimum:infima
supremum:suprema extremum:extrema momentum:momenta referendum:referendums
alumnus:alumni alumna:alumnae stimulus:stimuli nucleus:nuclei
radius:radii fungus:fungi cactus:cacti syllabus:syllabi focus:focuses
locus:loci bronchus:bronchi thesaurus:thesauri terminus:termini
calculus:calculi annulus:annuli modulus:moduli tumulus:tumuli
cumulus:cumuli stratus:strati nimbus:nimbi gladiolus:gladioli
meniscus:menisci sarcophagus:sarcophagi oesophagus:oesophagi
esophagus:esophagi uterus:uteri thrombus:thrombi embolus:emboli
villus:villi coccus:cocci streptococcus:streptococci
staphylococcus:staphylococci magus:magi homunculus:homunculi
tarsus:tarsi carpus:carpi humerus:humeri talus:tali calculus:calculi
genus:genera opus:opera corpus:corpora viscus:viscera
larva:larvae antenna:antennae vertebra:vertebrae nebula:nebulae
supernova:supernovae nova:novae pupa:pupae alga:algae amoeba:amoebae
formula:formulas persona:personas vita:vitae aorta:aortas
lacuna:lacunae patella:patellae scapula:scapulae tibia:tibiae
fibula:fibulae ulna:ulnae papilla:papillae trachea:tracheae
hypha:hyphae exuvia:exuviae
index:indices appendix:appendices matrix:matrices vertex:vertices
apex:apices vortex:vortices cortex:cortices codex:codices
latex:latices helix:helices cervix:cervices radix:radices
simplex:simplices calyx:calyces phalanx:phalanges larynx:larynges
pharynx:pharynges meninx:meninges sphinx:sphinxes
schema:schemata stigma:stigmas stoma:stomata lemma:lemmas
cherub:cherubim seraph:seraphim kibbutz:kibbutzim
matzo:matzos goy:goyim
beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux
plateau:plateaus trousseau:trousseaux bijou:bijoux
monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
libretto:libretti virtuoso:virtuosos paparazzo:paparazzi
graffito:graffiti
corps:corps octopus:octopuses platypus:platypuses
quiz:quizzes whiz:whizzes fez:fezzes gas:gases yes:yeses
bus:buses plus:pluses pus:puses
iris:irises clitoris:clitorises
os:ossa staff:staff
this:these that:those
he:they she:they it:they i:we
""")

# Plural same as singular.
_UNCHANGED = _words("""
sheep deer fish moose swine bison salmon trout cod pike carp halibut
mackerel tuna shrimp squid elk caribou reindeer antelope buffalo grouse
quail pheasant mullet haddock herring pollock flounder sole bream perch
sturgeon plaice whitebait mahimahi
aircraft spacecraft hovercraft watercraft craft hangar-craft
series species means headquarters crossroads gallows barracks shambles
works gasworks ironworks waterworks steelworks
scissors pants trousers jeans shorts pliers tweezers binoculars glasses
clothes pajamas pyjamas tongs shears
news mathematics physics economics politics athletics gymnastics
linguistics measles mumps rabies diabetes herpes
chassis debris rendezvous faux-pas pas bourgeois patois apropos
precis chamois
chinese japanese portuguese vietnamese lebanese maltese sudanese swiss
burmese siamese
offspring kudos information equipment furniture luggage software hardware
feces innings
samurai sushi yen yuan won baht rand
""")

# Endings that keep the plural unchanged in compounds (swordfish, reindeer).
_UNCHANGED_SUFFIXES = (
    "fish", "sheep", "deer", "craft", "works", "series", "species",
    "moose", "bison", "salmon", "trout",
)

# Irregular endings that carry over to compounds.
_SUFFIX_IRREGULAR = (
    ("tooth", "teeth"), ("foot", "feet"), ("goose", "geese"),
    ("child", "children"), ("louse", "lice"),
)

_MOUSE_WORDS = _words("mouse dormouse titmouse shrewmouse flittermouse")

# Words ending in -man that simply take -s.
_MAN_REGULAR = _words("""
human german roman shaman talisman caiman cayman ottoman walkman pitman
dragoman leman desman hanuman brahman ataman hetman firman toman
norman mussulman atman
""")

# -f / -fe words that take -ves.
_VES = _pairs("""
calf:calves half:halves elf:elves self:selves shelf:shelves leaf:leaves
loaf:loaves thief:thieves wolf:wolves knife:knives life:lives wife:wives
sheaf:sheaves scarf:scarves hoof:hooves wharf:wharves
flyleaf:flyleaves
""")
_VES_SUFFIXES = (
    ("knife", "knives"), ("wife", "wives"), ("life", "lives"),
    ("leaf", "leaves"), ("loaf", "loaves"), ("shelf", "shelves"),
    ("half", "halves"), ("wolf", "wolves"), ("thief", "thieves"),
    ("self", "selves"), ("calf", "calves"),
)

# -o words that take -es; all others take -s.
_OES = _words("""
potato tomato hero echo embargo veto torpedo volcano mosquito buffalo
domino go no cargo mango motto tornado desperado innuendo dingo
mulatto outgo superhero antihero peccadillo lingo vertigo
""")

# -ch words pronounced with a k sound.
_HARD_CH = _words("""
stomach monarch patriarch matriarch oligarch anarch epoch loch eunuch
conch tech hierarch autarch heptarch tetrarch exarch polymath pibroch
sassenach
""")

# -is -> -es (Greek).
_IS_TO_ES = _words("""
axis analysis basis crisis diagnosis ellipsis hypothesis oasis
parenthesis synopsis synthesis thesis nemesis neurosis psychosis
prognosis paralysis catharsis emphasis metamorphosis antithesis
dialysis electrolysis genesis mitosis meiosis osmosis cirrhosis
thrombosis sclerosis scoliosis cyanosis necrosis symbiosis
amanuensis testis pelvis praxis exegesis prosthesis periphrasis
apotheosis anamnesis aphaeresis apheresis diaeresis dieresis
""")

# Head-first compounds: pluralize the first part.
_HEAD_FIRST = re.compile(
    r"^(.+?)([- ])(in[- ]law|of[- ].+|in[- ].+|at[- ].+|by|on|to[- ].+|"
    r"de[- ].+|d'.+|en[- ].+|up)$"
)
# Endings like these after a short word form an ordinary compound (lean-to).
_PARTICLE_COMPOUNDS = _words("""
lean-to add-on run-up set-up setup make-up check-up pick-up pin-up
push-up sit-up pull-up close-up mix-up line-up follow-up warm-up
build-up hang-up tie-up slip-up stick-up grown-up lay-by stand-by
drive-in break-in walk-in sit-in lie-in teach-in fill-in shut-in
check-in log-in plug-in phone-in love-in trade-in stand-in
head-on clip-on slip-on try-on carry-on
""")

_POSTPOSITIVE_PHRASES = _words("""
attorney-general postmaster-general surgeon-general solicitor-general
secretary-general governor-general consul-general inspector-general
adjutant-general court-martial notary-public heir-apparent
heir-presumptive poet-laureate knight-errant
""")


def pluralize(word):
    """Return the plural of a singular, lower-case English noun."""
    if not word:
        return word

    if word in _UNCHANGED:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _VES:
        return _VES[word]
    if word.replace(" ", "-") == "still-life":
        return word + "s"

    # Multi-word and hyphenated nouns.
    if "-" in word or " " in word:
        normal = word.replace(" ", "-")
        if normal in _POSTPOSITIVE_PHRASES:
            cut = max(word.rfind("-"), word.rfind(" "))
            return pluralize(word[:cut]) + word[cut:]
        if normal not in _PARTICLE_COMPOUNDS:
            match = _HEAD_FIRST.match(word)
            if match:
                head, sep, tail = match.groups()
                return pluralize(head) + sep + tail
        match = re.match(r"^(.*[- ])([^- ]+)$", word)
        if match:
            return match.group(1) + pluralize(match.group(2))

    if word == "passerby":
        return "passersby"

    if word in ("tenderfoot", "lowlife"):
        return word + "s"

    # -ful: spoonful -> spoonfuls
    if word.endswith("ful"):
        return word + "s"

    if word in _MOUSE_WORDS:
        return word[:-5] + "mice"

    for end, plural in _SUFFIX_IRREGULAR:
        if word.endswith(end) and word != "mongoose":
            return word[:-len(end)] + plural

    if word.endswith("man"):
        return word + "s" if word in _MAN_REGULAR else word[:-3] + "men"

    if word.endswith(_UNCHANGED_SUFFIXES):
        return word
    # Nationalities in -ese (but not cheese, obese).
    if word.endswith("ese") and word.endswith(("nese", "guese", "lese")):
        return word

    for end, plural in _VES_SUFFIXES:
        # "self" etc. as a tail of a compound: bookshelf, penknife.
        if word.endswith(end):
            return word[:-len(end)] + plural

    # Greek and Latin endings.
    if word in _IS_TO_ES:
        return word[:-2] + "es"
    if word.endswith(("lysis", "thesis", "osis", "gnosis", "phasis", "stasis")):
        return word[:-2] + "es"
    if word.endswith("itis"):
        return word + "es"

    if word.endswith("z"):
        if re.search(r"(^|[^aeiou])[aeiou]z$", word) and len(word) <= 4:
            return word + "zes"
        return word + "es"
    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith(("s", "x", "sh")):
        return word + "es"

    if word.endswith("y"):
        if word.endswith("quy") or (len(word) > 1 and word[-2] not in "aeiou"):
            return word[:-1] + "ies"
        return word + "s"

    if word.endswith("o"):
        return word + ("es" if word in _OES else "s")

    return word + "s"
