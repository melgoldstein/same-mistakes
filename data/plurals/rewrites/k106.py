"""Plurals of English nouns: pluralize(word) for a singular, lower-case noun.

Lookup order: compounds written with spaces or hyphens, words with no separate
plural, listed irregulars, compounds ending in a known irregular noun, then
spelling rules. Where English allows two plurals, the more usual one is given.
"""

import re

__all__ = ["pluralize"]


def _words(text):
    return frozenset(text.split())


# Mass nouns, plural-only nouns and nouns whose plural equals the singular.
_UNCHANGED = _words("""
    sheep deer moose bison elk swine cattle vermin offspring fish cod trout salmon
    mackerel tuna carp pike bream halibut haddock pollock mahimahi shrimp plankton
    squid bass perch whitefish grouse quail wildebeest caribou reindeer
    aircraft watercraft spacecraft hovercraft
    series species means headquarters barracks gallows crossroads shambles
    innings corps chassis debris rendezvous faux-pas pas bourgeois chamois patois
    scissors pliers tweezers pincers tongs shears trousers pants jeans shorts
    pajamas pyjamas glasses spectacles binoculars clothes goods thanks premises
    surroundings belongings earnings
    news measles mumps rabies herpes diabetes rickets shingles
    mathematics physics economics politics athletics gymnastics linguistics
    information equipment furniture luggage baggage advice knowledge research
    evidence homework housework software hardware firmware malware freeware
    middleware shareware feedback music traffic weather rice bread
    sugar milk butter mud dust garbage rubbish trash sewage pollution machinery
    scenery jewelry jewellery stationery merchandise clothing underwear
    wildlife livestock personnel police data media
    sushi sashimi samurai sioux swiss iroquois tennis
""")

# Nationality and people names in -ese do not change.
_ESE = _words("""
    chinese japanese portuguese vietnamese lebanese sudanese maltese burmese
    nepalese senegalese taiwanese congolese siamese balinese javanese cantonese
    viennese milanese genevese togolese gabonese guyanese faroese assamese
    sinhalese timorese beninese
""")

_IRREGULAR = {}


def _pairs(text):
    for item in text.split():
        singular, plural = item.split(":")
        _IRREGULAR[singular] = plural


# Old English survivals and other one-offs.
_pairs("""
    man:men woman:women child:children person:people foot:feet tooth:teeth
    goose:geese mouse:mice louse:lice ox:oxen die:dice penny:pennies
    quiz:quizzes whiz:whizzes fez:fezzes gas:gases yes:yeses bus:buses
    plus:pluses pus:puses
    passerby:passersby looker-on:lookers-on
""")

# -f and -fe words that take -ves (all others just add -s).
_pairs("""
    calf:calves half:halves elf:elves self:selves shelf:shelves leaf:leaves
    loaf:loaves thief:thieves sheaf:sheaves wolf:wolves knife:knives life:lives
    wife:wives scarf:scarves hoof:hooves
    lowlife:lowlifes still-life:still-lifes tenderfoot:tenderfoots
    sabertooth:sabertooths bigfoot:bigfoots
""")

# -o words that take -es (others just add -s).
_pairs("""
    hero:heroes potato:potatoes tomato:tomatoes echo:echoes veto:vetoes
    embargo:embargoes torpedo:torpedoes volcano:volcanoes tornado:tornadoes
    mosquito:mosquitoes buffalo:buffaloes domino:dominoes cargo:cargoes
    go:goes no:noes do:dos mango:mangoes motto:mottoes innuendo:innuendoes
    desperado:desperadoes superhero:superheroes
""")

# Latin.
_pairs("""
    alumnus:alumni bacillus:bacilli cactus:cacti fungus:fungi nucleus:nuclei
    radius:radii stimulus:stimuli syllabus:syllabi terminus:termini locus:loci
    bronchus:bronchi calculus:calculi meniscus:menisci thesaurus:thesauri
    gladiolus:gladioli tumulus:tumuli embolus:emboli thrombus:thrombi
    sarcophagus:sarcophagi oesophagus:oesophagi esophagus:esophagi
    magus:magi modulus:moduli annulus:annuli villus:villi bacchus:bacchi
    genus:genera corpus:corpora opus:opuses viscus:viscera
    alga:algae larva:larvae pupa:pupae vertebra:vertebrae alumna:alumnae
    nebula:nebulae supernova:supernovae patella:patellae scapula:scapulae
    tibia:tibiae fibula:fibulae antenna:antennas formula:formulas
    bacterium:bacteria datum:data curriculum:curricula memorandum:memoranda
    addendum:addenda erratum:errata ovum:ova stratum:strata
    millennium:millennia spectrum:spectra symposium:symposia
    desideratum:desiderata quantum:quanta septum:septa atrium:atria
    labium:labia cilium:cilia flagellum:flagella candelabrum:candelabra
    corrigendum:corrigenda effluvium:effluvia
    index:indices appendix:appendices matrix:matrices vertex:vertices
    vortex:vortices apex:apexes cortex:cortices codex:codices helix:helices
    radix:radices latex:latexes murex:murices cervix:cervices
    calyx:calyces larynx:larynges pharynx:pharynges phalanx:phalanges
    sphinx:sphinxes femur:femora
""")

# Greek. Regular -sis words are handled by a rule below.
_pairs("""
    criterion:criteria phenomenon:phenomena automaton:automata
    noumenon:noumena polyhedron:polyhedra ganglion:ganglia mitochondrion:mitochondria
    aphelion:aphelia perihelion:perihelia prolegomenon:prolegomena
    stigma:stigmata stoma:stomata lemma:lemmas schema:schemata
    axis:axes iris:irises pelvis:pelvises
""")

# Borrowings from other languages.
_pairs("""
    beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux
    plateau:plateaus trousseau:trousseaux
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    cherub:cherubs seraph:seraphim kibbutz:kibbutzim
    paparazzo:paparazzi graffito:graffiti virtuoso:virtuosos
""")

# Whole compounds whose plural is not built on the last element.
_pairs("""
    court-martial:courts-martial
""")

# Words ending in "man" that are not compounds of "man".
_MAN_S = _words("""
    human shaman talisman ottoman caiman cayman german roman norman brahman
    walkman pullman dragoman doberman leman hetman atman
""")

# Words in -ch with a hard k sound.
_HARD_CH = _words("""
    stomach monarch patriarch matriarch oligarch anarch epoch eunuch loch
    conch tech hierarch
""")

# Irregular nouns that also head closed compounds (firewoman, bookshelf, ...).
_HEADS = (
    "woman", "man", "child", "tooth", "foot", "goose", "mouse", "louse",
    "shelf", "knife", "wife", "life", "leaf", "loaf", "wolf", "calf", "half",
    "thief", "self", "hoof", "potato", "tomato", "hero", "person",
)

# Words that merely end like one of the heads above.
_NOT_COMPOUND = _words("mongoose behalf")

_PREPOSITIONS = _words("in of at to on de en by with")
_POSTPOSED = _words("general martial laureate elect")


def _compound(word):
    """Pluralize a noun written with spaces or hyphens."""
    parts = re.split(r"([ -])", word)
    words = parts[::2]
    head = len(words) - 1
    for i in range(1, len(words)):
        if words[i] in _PREPOSITIONS:          # mother-in-law
            head = i - 1
            break
    else:
        if words[-1] in _POSTPOSED:            # poet laureate
            head = len(words) - 2
        elif words[-1] in ("by", "on", "up") and words[0].endswith("er"):
            head = 0                           # hanger-on, runner-up
    parts[head * 2] = pluralize(parts[head * 2])
    return "".join(parts)


def pluralize(word):
    """Return the plural of an English noun given in the singular, lower case."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if " " in word or "-" in word:
        if all(re.split(r"[ -]", word)):
            return _compound(word)
    if word in _UNCHANGED or word in _ESE:
        return word

    # Compounds of unchanging nouns: swordfish, reindeer, spacecraft.
    if word.endswith(("fish", "sheep", "deer", "aircraft", "spacecraft", "hovercraft", "ware")):
        return word
    if word.endswith("pox"):
        return word
    if word.endswith("man") and (word in _MAN_S or len(word) < 5):
        return word + "s"
    if word not in _NOT_COMPOUND:
        for head in _HEADS:
            if word.endswith(head) and len(word) > len(head) + 1:
                return word[: -len(head)] + _IRREGULAR[head]
    if word.endswith(("dormouse", "titmouse")):
        return word[:-5] + "mice"

    if word.endswith(("sis", "xis")) or word == "testis":   # analysis, axis
        return word[:-2] + "es"
    if word.endswith("ch") and word in _HARD_CH:
        return word + "s"
    if word.endswith(("s", "x", "z", "ch", "sh")):
        return word + "es"
    if word.endswith("y"):
        # consonant + y, and -quy, change to -ies; vowel + y does not.
        if len(word) > 1 and (word[-2] not in "aeiou" or word.endswith("quy")):
            return word[:-1] + "ies"
    return word + "s"
