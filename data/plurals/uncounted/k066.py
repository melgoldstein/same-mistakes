"""Plural forms of English nouns.

``pluralize(word)`` expects a singular noun in lower case. Where English
allows two plurals, the one that is more usual in general writing is given.

Lookup order: phrases and hyphenated compounds, whole-word tables, compound
heads (grandchild, dormouse, fireman), then spelling rules.
"""
import re

__all__ = ["pluralize"]


def _pairs(text):
    return dict(item.split(":") for item in text.split())


def _words(text):
    return frozenset(text.split())


# Whole words whose plural no rule below would produce.
_IRREGULAR = _pairs("""
    man:men woman:women child:children person:people foot:feet tooth:teeth
    goose:geese mouse:mice louse:lice ox:oxen die:dice brother:brothers
    penny:pennies quiz:quizzes whiz:whizzes fez:fezzes gas:gases yes:yeses
    bus:buses plus:pluses pus:puses

    calf:calves half:halves elf:elves self:selves shelf:shelves wolf:wolves
    leaf:leaves loaf:loaves thief:thieves sheaf:sheaves beef:beefs
    knife:knives life:lives afterlife:afterlives wife:wives midwife:midwives scarf:scarves
    hoof:hooves

    alumnus:alumni alumna:alumnae bacillus:bacilli bronchus:bronchi
    cactus:cacti fungus:fungi nucleus:nuclei radius:radii stimulus:stimuli
    syllabus:syllabi terminus:termini locus:loci focus:focuses
    thallus:thalli calculus:calculi embolus:emboli thrombus:thrombi
    meniscus:menisci sulcus:sulci gyrus:gyri coccus:cocci
    corpus:corpora genus:genera opus:opuses viscus:viscera

    larva:larvae pupa:pupae vertebra:vertebrae antenna:antennae
    nebula:nebulae supernova:supernovae alga:algae amoeba:amoebae

    bacterium:bacteria datum:data curriculum:curricula memorandum:memoranda
    millennium:millennia stratum:strata ovum:ova erratum:errata
    addendum:addenda corrigendum:corrigenda spectrum:spectra
    quantum:quanta septum:septa atrium:atria labium:labia ilium:ilia
    mitochondrion:mitochondria criterion:criteria phenomenon:phenomena
    automaton:automata ganglion:ganglia

    index:indices appendix:appendices matrix:matrices vertex:vertices
    cortex:cortices vortex:vortices apex:apexes codex:codices
    helix:helices radix:radices calyx:calyces phalanx:phalanges
    larynx:larynges pharynx:pharynges meninx:meninges

    axis:axes basis:bases oasis:oases crisis:crises thesis:theses
    iris:irises pelvis:pelvises trellis:trellises tennis:tennis

    schema:schemata stigma:stigmata stoma:stomata lemma:lemmas

    cherub:cherubim seraph:seraphim kibbutz:kibbutzim
    tableau:tableaux beau:beaux bureau:bureaus chateau:chateaux
    madame:mesdames monsieur:messieurs mademoiselle:mesdemoiselles
    mr:messrs
    graffito:graffiti paparazzo:paparazzi
""")

# Same form in the singular and the plural.
_INVARIANT = _words("""
    sheep deer moose elk bison swine fish cod trout salmon pike carp bass
    halibut mackerel shrimp squid aircraft spacecraft watercraft hovercraft
    craft offspring series species means headquarters barracks crossroads
    gallows innings chassis corps debris rendezvous precis bourgeois faux pas
    scissors pants trousers jeans shorts pajamas pyjamas tweezers pliers
    binoculars goggles clippers shears tongs
    equipment information money rice pasta furniture luggage baggage advice
    knowledge music news mathematics physics economics politics measles mumps
    rabies diabetes herpes scabies rickets billiards
    software hardware firmware middleware malware feedback evidence homework
    traffic wildlife livestock cattle police
    sushi bellows samurai ninja sioux swiss yen yuan baht rand won
    kudos chaos bliss
""")

# Compound heads: a word ending in the key takes the matching ending.
_HEADS = _pairs("""
    child:children woman:women tooth:teeth foot:feet mouse:mice louse:lice
    knife:knives wife:wives shelf:shelves wolf:wolves leaf:leaves
    loaf:loaves thief:thieves calf:calves half:halves
    fish:fish sheep:sheep deer:deer craft:craft
""")
_HEAD_EXCEPTIONS = _pairs("""
    bigfoot:bigfoots tenderfoot:tenderfoots sabertooth:sabertooths
    selfish:selfishes
""")

# Words ending in -man that are not "something + man".
_MAN_TAKES_S = _words("""
    human german roman norman shaman talisman ottoman caiman cayman dolman
    leman hetman atman desman firman walkman pullman brahman mussulman
    doberman dragoman
""")

# Most -o, -ch, -f and -fe words are regular; only the others are listed.
_O_TAKES_ES = _words("""
    potato tomato hero echo veto torpedo embargo mosquito volcano tornado
    buffalo domino mango go do no dingo cargo innuendo desperado
    superhero antihero
""")

# -ch pronounced "k" takes plain -s.
_HARD_CH = _words("""
    stomach epoch monarch patriarch matriarch oligarch anarch heptarch
    tetrarch eunuch loch conch technicolor
""")

_ON_WORDS = _pairs("""
    polyhedron:polyhedra tetrahedron:tetrahedra octahedron:octahedra
    dodecahedron:dodecahedra icosahedron:icosahedra
""")

_PHRASES = _pairs("""
    passerby:passersby passer-by:passers-by hanger-on:hangers-on
    looker-on:lookers-on runner-up:runners-up
    jack-in-the-box:jack-in-the-boxes jack-in-the-pulpit:jack-in-the-pulpits
    will-o'-the-wisp:will-o'-the-wisps
    still-life:still-lifes
""")

# Titles in which the first word is the noun.
_POSTPOSITIVE = re.compile(
    r"^(attorney|surgeon|postmaster|solicitor|secretary|consul|inspector)"
    r"([ -])(general)$"
)
_POSTPOSITIVE_OTHER = re.compile(
    r"^(court|notary|poet|heir|knight)([ -])(martial|public|laureate|apparent|errant)$"
)
_PREPOSITIONAL = re.compile(
    r"^(.+?)([ -])((?:in|of|at|on|to|de)[ -].+)$"
)


def pluralize(word):
    """Return the plural of the singular, lower-case English noun ``word``."""
    if not word:
        return word
    if word in _PHRASES:
        return _PHRASES[word]
    if word == "still life":
        return "still lifes"

    for pattern in (_POSTPOSITIVE, _POSTPOSITIVE_OTHER, _PREPOSITIONAL):
        match = pattern.match(word)
        if match:
            head, separator, tail = match.groups()
            return pluralize(head) + separator + tail

    # Otherwise the last part of a compound carries the plural.
    match = re.match(r"^(.*[ -])([^ -]+)$", word)
    if match:
        return match.group(1) + pluralize(match.group(2))

    for table in (_IRREGULAR, _HEAD_EXCEPTIONS, _ON_WORDS):
        if word in table:
            return table[word]
    if word in _INVARIANT:
        return word

    for head, plural in _HEADS.items():
        if word.endswith(head):
            return word[:-len(head)] + plural

    if word.endswith("man") and word not in _MAN_TAKES_S:
        return word[:-3] + "men"
    if word.endswith(("salesperson", "spokesperson", "townsperson")):
        return word[:-6] + "people"

    return _by_spelling(word)


def _by_spelling(word):
    # Greek and Latin endings that are productive enough to be rules.
    if word.endswith("sis"):                      # analysis, diagnosis
        return word[:-2] + "es"
    if word.endswith("xis") and len(word) > 4:    # praxis, prophylaxis
        return word[:-2] + "es"
    if word.endswith("itis"):                     # arthritis
        return word + "es"

    if word.endswith("z"):
        # Words that double the z (quiz, whiz, fez) are in the table.
        return word + "es"
    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith(("s", "x", "sh")):
        return word + "es"

    if word.endswith("y"):
        # consonant + y, or "quy" as in soliloquy
        if len(word) > 1 and (word[-2] not in "aeiou" or word.endswith("quy")):
            return word[:-1] + "ies"
        return word + "s"

    if word.endswith("o"):
        return word + ("es" if word in _O_TAKES_ES else "s")

    return word + "s"
