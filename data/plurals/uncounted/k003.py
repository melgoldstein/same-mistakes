"""Plural forms of English nouns.

pluralize(word) takes a singular, lower-case noun and returns its plural.
Where English allows two plurals, the one common in everyday modern use wins.

Lookup order: phrases, whole-word exceptions, unchanging nouns,
compound endings, then spelling rules.
"""

__all__ = ["pluralize"]


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Plurals that no spelling rule predicts.
_IRREGULAR = _pairs("""
    person:people ox:oxen child:children man:men foot:feet tooth:teeth
    goose:geese mouse:mice louse:lice die:dice penny:pennies
    brother-in-arms:brothers-in-arms

    cactus:cacti fungus:fungi nucleus:nuclei radius:radii stimulus:stimuli
    syllabus:syllabi alumnus:alumni bacillus:bacilli locus:loci
    terminus:termini bronchus:bronchi thesaurus:thesauri magus:magi
    calculus:calculi tarsus:tarsi carpus:carpi meniscus:menisci
    embolus:emboli thrombus:thrombi glomerulus:glomeruli sulcus:sulci
    gyrus:gyri annulus:annuli coccus:cocci streptococcus:streptococci
    staphylococcus:staphylococci incubus:incubi succubus:succubi
    uterus:uteri humerus:humeri femur:femora
    genus:genera corpus:corpora opus:opera viscus:viscera

    bacterium:bacteria datum:data erratum:errata ovum:ova
    addendum:addenda corrigendum:corrigenda desideratum:desiderata
    curriculum:curricula memorandum:memoranda millennium:millennia
    stratum:strata substratum:substrata spectrum:spectra
    quantum:quanta continuum:continua symposium:symposia
    ischium:ischia ilium:ilia septum:septa atrium:atria
    labium:labia cilium:cilia flagellum:flagella mycelium:mycelia
    phylum:phyla serum:serums diverticulum:diverticula
    endothelium:endothelia epithelium:epithelia

    criterion:criteria phenomenon:phenomena automaton:automata
    noumenon:noumena ganglion:ganglia mitochondrion:mitochondria
    prolegomenon:prolegomena polyhedron:polyhedra
    tetrahedron:tetrahedra octahedron:octahedra
    dodecahedron:dodecahedra icosahedron:icosahedra

    larva:larvae pupa:pupae alga:algae vertebra:vertebrae
    alumna:alumnae nebula:nebulae supernova:supernovae
    antenna:antennae tibia:tibiae fibula:fibulae scapula:scapulae
    patella:patellae ulna:ulnae aorta:aortae trachea:tracheae
    papilla:papillae patina:patinas vulva:vulvae pinna:pinnae
    seta:setae exuvia:exuviae minutia:minutiae

    stigma:stigmata stoma:stomata lemma:lemmata

    index:indices appendix:appendices matrix:matrices vertex:vertices
    vortex:vortices apex:apices cortex:cortices helix:helices
    codex:codices calyx:calyces radix:radices cervix:cervices
    simplex:simplices latex:latexes

    axis:axes testis:testes ellipsis:ellipses
    iris:irises pelvis:pelvises
    larynx:larynges pharynx:pharynges phalanx:phalanges
    meninx:meninges

    tableau:tableaux beau:beaux chateau:chateaux plateau:plateaus
    bureau:bureaus trousseau:trousseaux

    seraph:seraphim cherub:cherubim kibbutz:kibbutzim
    paparazzo:paparazzi graffito:graffiti virtuoso:virtuosos
    libretto:librettos

    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    mister:messrs still-life:still-lifes

    quiz:quizzes whiz:whizzes fez:fezzes swiz:swizzes
    gas:gases yes:yeses bus:buses plus:pluses
    canto:cantos
""")

# Same form for one and many (including mass nouns).
_UNCHANGED = _words("""
    sheep deer moose bison elk caribou swine cattle
    fish cod trout salmon tuna mackerel carp pike bream halibut haddock
    herring flounder whiting mahimahi shrimp plankton krill squid
    grouse quail wildebeest
    aircraft spacecraft watercraft hovercraft
    series species chassis corps debris rendezvous faux-pas precis
    apropos bourgeois patois chamois
    means headquarters barracks crossroads gallows innings shambles
    mews works gasworks
    scissors pliers tweezers trousers jeans pants shorts pajamas pyjamas
    binoculars glasses clothes premises thanks
    news mathematics physics economics politics athletics gymnastics
    linguistics electronics ethics measles mumps rabies diabetes herpes
    shingles
    information equipment furniture luggage baggage advice knowledge
    homework housework research software hardware firmware middleware
    malware shareware freeware feedback music rice bread butter traffic
    weather garbage rubbish sewage machinery scenery jewelry jewellery
    clothing wildlife pollution evidence progress
    offspring counterspell sushi sashimi yen yuan won baht rand
    samurai ninja sioux swiss
    chinese japanese portuguese vietnamese lebanese sudanese maltese
    burmese nepalese senegalese congolese taiwanese siamese
    pokemon pokémon manga anime
""")

# Compounds ending in these also stay the same.
_UNCHANGED_ENDINGS = ("fish", "sheep", "deer", "craft", "pox", "works")
_UNCHANGED_ENDING_EXCEPTIONS = _words("craft handicraft witchcraft statecraft")

# Endings that take their irregular plural inside compounds too.
_COMPOUND_ENDINGS = (
    ("woman", "women"),
    ("man", "men"),
    ("child", "children"),
    ("person", "people"),
    ("tooth", "teeth"),
    ("foot", "feet"),
    ("goose", "geese"),
    ("mouse", "mice"),
    ("louse", "lice"),
)

# Words that only look like one of those compounds.
_PLAIN_S = _words("""
    human superhuman subhuman nonhuman inhuman german roman norman shaman
    talisman caiman cayman ottoman walkman pullman dragoman leman
    ataman hetman firman dolman desman liman brahman mussulman turkoman
    bigfoot tenderfoot lightfoot sabretooth sabertooth mongoose
    blouse spouse
""")

# ch pronounced "k": no extra "e".
_HARD_CH = _words("""
    stomach monarch patriarch matriarch oligarch anarch heptarch tetrarch
    autarch epoch eunuch loch lough conch technophobe psych
    triptych diptych polyptych hierarch exarch
    czech sassenach pibroch
""")

# Consonant + o that takes "es".
_O_ES = _words("""
    hero superhero antihero potato tomato echo veto torpedo embargo
    volcano tornado mosquito buffalo cargo domino mango motto go
    no dingo desperado innuendo
""")

# f / fe nouns that change to "ves".
_F_VES = _words("""
    leaf loaf thief wolf half calf elf self shelf knife life wife
    sheaf hoof scarf afterlife midlife
""")

# Longer words ending in these change in the same way.
_F_VES_ENDINGS = ("leaf", "loaf", "thief", "wolf", "half", "calf", "self",
                  "shelf", "knife", "wife")
_VOWELS = "aeiou"

# Phrases whose first part is the noun.
_HEAD_FIRST_TAILS = ("-in-law", "-at-law", "-in-chief", "-in-waiting",
                     "-de-camp", "-of-war", "-of-state", "-of-arms")
_POSTPOSED = _words("general martial laureate apparent")


def _phrase(word):
    """Return the plural of a multi-part noun, or None if it is not one."""
    if word in _IRREGULAR or word in _UNCHANGED:
        return None

    for sep in (" ", "-"):
        if sep not in word:
            continue
        parts = word.split(sep)
        first, last = parts[0], parts[-1]

        # mother-in-law, commander in chief, bill of rights
        if len(parts) >= 3 and parts[1] in ("in", "of", "at", "de", "to", "on"):
            if not (first in ("jack", "stick", "forget", "will", "merry")):
                parts[0] = pluralize(first)
                return sep.join(parts)
        # passer-by, hanger-on, looker-on, runner-up
        if len(parts) == 2 and last in ("by", "on", "up") and first.endswith("er"):
            parts[0] = pluralize(first)
            return sep.join(parts)
        # attorney general, court martial, poet laureate
        if len(parts) == 2 and last in _POSTPOSED and first not in (
                "brigadier", "major", "lieutenant"):
            parts[0] = pluralize(first)
            return sep.join(parts)

        parts[-1] = pluralize(last)
        return sep.join(parts)
    return None


def pluralize(word):
    """Return the plural of an English singular noun given in lower case."""
    if not word:
        return word
    phrase = _phrase(word)
    if phrase is not None:
        return phrase

    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word
    if word.endswith(_UNCHANGED_ENDINGS) and word not in _UNCHANGED_ENDING_EXCEPTIONS:
        return word
    if word in _PLAIN_S:
        return word + "s"

    # passerby, hangeron
    if word in ("passerby", "hangeron", "lookeron"):
        return word[:-2] + "s" + word[-2:]

    for ending, plural in _COMPOUND_ENDINGS:
        if word.endswith(ending):
            return word[:-len(ending)] + plural

    if word in _F_VES or word.endswith(_F_VES_ENDINGS):
        stem = word[:-2] if word.endswith("fe") else word[:-1]
        return stem + "ves"

    # Greek -sis: analysis, crisis, thesis.
    if word.endswith("sis"):
        return word[:-2] + "es"

    if word in _HARD_CH:
        return word + "s"

    # Sibilant endings. Words that double the z are listed above.
    if word.endswith(("s", "x", "z", "ch", "sh")):
        return word + "es"

    if word.endswith("quy") or (
            word.endswith("y") and len(word) > 1 and word[-2] not in _VOWELS):
        # The short word "by" keeps its y.
        if word == "by":
            return word + "s"
        return word[:-1] + "ies"

    if word in _O_ES:
        return word + "es"

    return word + "s"
