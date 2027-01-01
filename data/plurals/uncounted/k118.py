"""English noun pluralisation.

pluralize(word) takes a singular, lower-case noun and returns its plural.
Lookup order: compound phrases, unchanging nouns, irregular words,
irregular endings, classical (Latin/Greek) words, spelling rules.
Where English allows several plurals, the most usual general one is chosen.
"""

import re

__all__ = ["pluralize"]


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Nouns whose plural equals the singular (including mass nouns).
_UNCHANGED = _words("""
    sheep deer moose bison elk caribou reindeer swine grouse quail
    salmon trout cod halibut mackerel tuna pike carp bass haddock
    hake pollock flounder turbot sturgeon squid shrimp fish
    series species means offspring headquarters barracks crossroads
    gallows innings shambles kudos debris chassis corps rendezvous
    patois bourgeois faux-pas chamois ibis
    aircraft spacecraft hovercraft watercraft craft
    information equipment furniture advice knowledge luggage baggage
    homework housework software hardware firmware malware freeware
    middleware shareware spyware feedback evidence research rice
    news mathematics physics economics politics ethics athletics
    gymnastics linguistics acoustics electronics genetics measles mumps
    rabies diabetes herpes rickets shingles billiards darts
    scissors trousers pants jeans shorts pajamas pyjamas pliers tweezers
    tongs binoculars goggles clothes scales
    samurai sushi sashimi yen yuan won baht rand ringgit renminbi forint
    tennis chaos
""")

# Whole words with their own plural.
_IRREGULAR = _pairs("""
    man:men woman:women child:children person:people human:humans
    foot:feet tooth:teeth goose:geese mouse:mice louse:lice ox:oxen
    die:dice penny:pennies quiz:quizzes whiz:whizzes fez:fezzes
    gas:gases yes:yeses bus:buses plus:pluses pus:puses
    brother:brothers cow:cows staff:staff

    scarf:scarves hoof:hooves wharf:wharves talus:tali

    leaf:leaves loaf:loaves thief:thieves wolf:wolves calf:calves
    half:halves elf:elves self:selves shelf:shelves knife:knives
    life:lives wife:wives

    cactus:cacti fungus:fungi nucleus:nuclei radius:radii
    stimulus:stimuli syllabus:syllabi alumnus:alumni bacillus:bacilli
    locus:loci focus:focuses terminus:termini calculus:calculi
    thesaurus:thesauri magus:magi tumulus:tumuli sarcophagus:sarcophagi
    esophagus:esophagi oesophagus:oesophagi bronchus:bronchi
    embolus:emboli thrombus:thrombi gladiolus:gladioli
    meniscus:menisci coccus:cocci streptococcus:streptococci
    staphylococcus:staphylococci pneumococcus:pneumococci
    opus:opuses corpus:corpora genus:genera viscus:viscera

    alumna:alumnae larva:larvae pupa:pupae alga:algae vertebra:vertebrae
    antenna:antennae nebula:nebulae supernova:supernovae
    formula:formulas persona:personas patella:patellae tibia:tibiae
    fibula:fibulae scapula:scapulae clavicula:claviculae
    papilla:papillae axilla:axillae aorta:aortas hypha:hyphae
    lamina:laminae exuvia:exuviae

    bacterium:bacteria datum:data medium:media curriculum:curricula
    memorandum:memoranda millennium:millennia stratum:strata
    erratum:errata ovum:ova addendum:addenda corrigendum:corrigenda
    desideratum:desiderata spectrum:spectra symposium:symposia
    quantum:quanta atrium:atria septum:septa cilium:cilia
    flagellum:flagella labium:labia sanctum:sancta phylum:phyla
    ileum:ilea ischium:ischia sacrum:sacra infundibulum:infundibula

    criterion:criteria phenomenon:phenomena automaton:automata
    polyhedron:polyhedra tetrahedron:tetrahedra octahedron:octahedra
    dodecahedron:dodecahedra icosahedron:icosahedra noumenon:noumena
    mitochondrion:mitochondria ganglion:ganglia

    index:indices appendix:appendices matrix:matrices vertex:vertices
    vortex:vortices apex:apexes cortex:cortices codex:codices
    helix:helices radix:radices cervix:cervices calyx:calyces
    latex:latices simplex:simplices pontifex:pontifices
    larynx:larynges pharynx:pharynges phalanx:phalanges
    sphinx:sphinxes

    axis:axes testis:testes pelvis:pelvises iris:irises penis:penises
    mantis:mantises metropolis:metropolises clitoris:clitorises

    stigma:stigmata schema:schemata stoma:stomata lemma:lemmas

    seraph:seraphim cherub:cherubim kibbutz:kibbutzim goy:goyim
    matzo:matzot mitzvah:mitzvot
    beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux
    plateau:plateaus gateau:gateaux trousseau:trousseaux
    adieu:adieus milieu:milieus
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    virtuoso:virtuosos paparazzo:paparazzi graffito:graffiti
    concerto:concertos libretto:libretti
""")

# Endings that keep their irregular plural inside longer words.
# (ending, plural ending, words that only look like the compound)
_ENDINGS = (
    ("woman", "women", _words("")),
    ("man", "men", _words("""
        human shaman talisman caiman cayman ottoman german roman norman
        walkman pitman dragoman leman hanuman brahman atman saman
        firman liman desman hetman ataman
    """)),
    ("person", "people", _words("")),
    ("child", "children", _words("")),
    ("foot", "feet", _words("bigfoot tenderfoot lightfoot")),
    ("tooth", "teeth", _words("sabretooth sabertooth")),
    ("goose", "geese", _words("mongoose")),
    ("mouse", "mice", _words("")),
    ("louse", "lice", _words("")),
    ("knife", "knives", _words("")),
    ("wife", "wives", _words("")),
    ("life", "lives", _words("lowlife highlife")),
    ("leaf", "leaves", _words("")),
    ("loaf", "loaves", _words("")),
    ("shelf", "shelves", _words("")),
    ("wolf", "wolves", _words("")),
    ("thief", "thieves", _words("")),
    ("half", "halves", _words("")),
    ("self", "selves", _words("")),
    ("fish", "fish", _words("")),
    ("sheep", "sheep", _words("")),
    ("deer", "deer", _words("")),
    ("craft", "craft", _words("handicraft witchcraft statecraft")),
    ("works", "works", _words("")),
)

# "ch" pronounced as k, so only "s" is added.
_HARD_CH = _words("""
    stomach monarch patriarch matriarch oligarch anarch tetrarch
    heptarch hierarch autarch exarch epoch eunuch loch lough pibroch
    conch triptych diptych polyptych mach tech hierarch psych
    czech sassenach
""")

# Consonant + "o" words that take "es"; all others take "s".
_O_ES = _words("""
    potato tomato hero echo veto embargo torpedo mosquito buffalo
    volcano tornado cargo domino mango motto superhero go do no
    dingo innuendo desperado fresco outgo forgo hobo lingo
""")

# "-is" words that do not follow the Greek "-es" pattern.
_IS_REGULAR = _words("""
    trellis bris penis pelvis iris mantis metropolis clitoris
""")

# Words ending in "ese" that are not nationalities.
_PLAIN_ESE = _words("cheese geese obese these manganese diocese")

# Words ending in "y" after a vowel that still change to "ies".
_VOWEL_IES = _words("soliloquy obloquy colloquy")


def _regular(word):
    """Plural by spelling alone."""
    if word.endswith("quiz"):
        return word + "zes"
    if word.endswith("y"):
        consonant_before = len(word) > 1 and word[-2] not in "aeiou"
        if consonant_before or word.endswith("quy") or word in _VOWEL_IES:
            return word[:-1] + "ies"
        return word + "s"
    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"
    if word.endswith("o"):
        return word + ("es" if word in _O_ES else "s")
    return word + "s"


def _single(word):
    """Plural of one unbroken word."""
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word

    # Nationalities in -ese (japanese, chinese); "cheese" etc. stay regular.
    if word.endswith("ese") and word not in _PLAIN_ESE:
        return word

    for ending, plural, exceptions in _ENDINGS:
        if word.endswith(ending) and word not in exceptions:
            return word[:-len(ending)] + plural

    # Greek: -sis -> -ses (analysis), -itis -> -itides (arthritis),
    # -xis -> -xes (praxis).
    if word.endswith("sis") and word not in _IS_REGULAR:
        return word[:-2] + "es"
    if word.endswith("itis"):
        return word[:-1] + "des"
    if word.endswith("xis") and len(word) > 3:
        return word[:-2] + "es"

    return _regular(word)


# Head nouns that come first: "mother-in-law", "passer-by", "editor in chief".
_LINKS = _words("in of at by on to de en")
# Titles where the adjective follows the noun.
_POSTPOSITIVE = re.compile(
    r"^(attorney|solicitor|surgeon|postmaster|consul|secretary|director|"
    r"inspector|governor|notary|poet|heir|court|knight|battle)"
    r"([ -])(general|public|laureate|apparent|presumptive|martial|errant|"
    r"royal)$"
)


def pluralize(word):
    """Return the plural of an English singular noun given in lower case."""
    if not word:
        return word

    match = _POSTPOSITIVE.match(word)
    if match:
        head, sep, tail = match.groups()
        return _single(head) + sep + tail

    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word
    if word in ("still-life", "still life"):
        return word + "s"

    # Split into words and separators, then decide which word is the head.
    parts = re.split(r"([ -])", word)
    if len(parts) > 1:
        words = parts[::2]
        head = len(words) - 1
        for i in range(1, len(words)):
            if words[i] in _LINKS:
                head = i - 1
                break
        # "lean-to", "drive-in": a trailing particle is not a link.
        if head == len(words) - 2 and words[-1] in _LINKS:
            if words[0] not in ("passer", "hanger", "looker", "runner",
                                "goer", "listener"):
                head = len(words) - 1
        # "runner-up", "hanger-on"
        if (len(words) == 2 and words[1] in ("up", "on", "off", "out")
                and words[0].endswith("er")):
            head = 0
        parts[head * 2] = _single(parts[head * 2])
        return "".join(parts)

    if word == "passerby":
        return "passersby"
    return _single(word)
