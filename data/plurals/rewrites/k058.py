"""Plural forms of singular, lower-case English nouns.

Lookup order: phrases, whole-word tables, compound heads, then spelling rules.
Where usage is divided, the form that dictionaries usually list first is used.
"""

import re

__all__ = ["pluralize"]


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Nouns whose plural is the same as the singular (or that are not counted).
_UNCHANGED = _words("""
    sheep deer moose elk bison swine cod trout salmon bass pike carp bream
    halibut mackerel tuna haddock shrimp plankton krill squid buffalo
    wildebeest reindeer grouse quail mullet perch sturgeon turbot
    species series means crossroads headquarters barracks gallows chassis corps
    debris rendezvous precis bourgeois chamois faux-pas patois apropos
    aircraft spacecraft hovercraft watercraft craft offspring
    information equipment furniture advice knowledge luggage baggage news
    music rice money homework housework software hardware firmware
    middleware malware feedback evidence research traffic weather scenery
    machinery jewelry jewellery clothing pollution progress
    scissors pliers trousers jeans pants shorts pajamas pyjamas tweezers
    binoculars spectacles clothes thanks
    mathematics physics economics politics athletics gymnastics linguistics
    ethics statistics electronics
    measles mumps rabies herpes diabetes shingles rickets
    sushi sashimi samurai yen yuan won baht rand
    sioux iroquois inuit
    wildlife tennis chess bison bellows innings shambles
    police cattle personnel poultry vermin
""")

# Plurals that no spelling rule predicts.
_IRREGULAR = _pairs("""
    child:children person:people ox:oxen brother-in-arms:brothers-in-arms
    man:men woman:women human:humans
    foot:feet tooth:teeth goose:geese mouse:mice louse:lice
    die:dice penny:pennies

    leaf:leaves loaf:loaves thief:thieves wolf:wolves half:halves
    calf:calves elf:elves self:selves shelf:shelves sheaf:sheaves
    knife:knives life:lives wife:wives midwife:midwives
    scarf:scarves hoof:hooves

    cactus:cacti fungus:fungi nucleus:nuclei radius:radii stimulus:stimuli
    syllabus:syllabi alumnus:alumni bacillus:bacilli focus:foci locus:loci
    terminus:termini tumulus:tumuli calculus:calculi bronchus:bronchi
    thesaurus:thesauri meniscus:menisci gladiolus:gladioli sarcophagus:sarcophagi
    oesophagus:oesophagi esophagus:esophagi magus:magi
    genus:genera opus:opuses corpus:corpora viscus:viscera

    alumna:alumnae larva:larvae pupa:pupae alga:algae vertebra:vertebrae
    nebula:nebulae supernova:supernovae antenna:antennae persona:personas

    bacterium:bacteria datum:data erratum:errata addendum:addenda
    ovum:ova stratum:strata curriculum:curricula memorandum:memoranda
    millennium:millennia spectrum:spectra symposium:symposia
    desideratum:desiderata candelabrum:candelabra corrigendum:corrigenda
    quantum:quanta septum:septa ileum:ilea labium:labia
    cilium:cilia flagellum:flagella atrium:atria

    criterion:criteria phenomenon:phenomena automaton:automata
    polyhedron:polyhedra noumenon:noumena prolegomenon:prolegomena
    ganglion:ganglia mitochondrion:mitochondria

    appendix:appendices index:indexes matrix:matrices vertex:vertices
    vortex:vortices apex:apexes cortex:cortices helix:helices
    codex:codices calyx:calyces radix:radices cervix:cervices
    larynx:larynges pharynx:pharynges phalanx:phalanges

    axis:axes testis:testes pelvis:pelvises penis:penises iris:irises
    clitoris:clitorises metropolis:metropolises

    stigma:stigmata stoma:stomata schema:schemata lemma:lemmas

    cherub:cherubim seraph:seraphim kibbutz:kibbutzim
    beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux
    plateau:plateaus gateau:gateaux trousseau:trousseaux
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    mr:messrs

    quiz:quizzes whiz:whizzes fez:fezzes gas:gases yes:yeses bus:buses
    plus:pluses

    passerby:passersby passer-by:passers-by looker-on:lookers-on hanger-on:hangers-on
    runner-up:runners-up
""")

# Compounds ending in one of these take the plural of that final part.
_HEADS = (
    "woman man child foot tooth goose mouse louse "
    "wife knife life leaf loaf shelf half wolf thief fish"
).split()

# Words that only look like compounds of a head above.
_NOT_MAN = _words("""
    human shaman talisman caiman cayman ottoman german roman norman pitman
    ataman caiman firman hetman liman ceriman desman walkman dragoman leman hetman atman brahman doberman
""")
_REGULAR_TAILS = _words("blouse mongoose sabretooth tenderfoot lowlife still-life")

_O_ES = _words("""
    hero potato tomato echo veto torpedo embargo volcano tornado mosquito
    buffalo domino mango cargo motto go no dingo grotto halo
    innuendo desperado superhero antihero
""")

# "ch" sounding like "k" takes a plain "s".
_HARD_CH = _words("""
    stomach monarch patriarch matriarch oligarch anarch epoch eunuch loch
    conch tech hierarch
""")

# -is words that are not of Greek origin.
_IS_ES = _words("iris tennis pelvis penis clitoris metropolis mantis portcullis")

# -in-law style and postpositive-adjective compounds: the first word changes.
_HEAD_FIRST = _words("""
    attorney-general solicitor-general surgeon-general postmaster-general
    court-martial notary-public poet-laureate heir-apparent
""")
_PREPOSITIONS = _words("in of de at on to by with")


def _sibilant(word):
    return word.endswith(("s", "x", "z", "ch", "sh"))


def _compound_phrase(word):
    """Plural of a hyphenated or spaced compound."""
    parts = re.split(r"([ -])", word)
    joined = "-".join(parts[::2])
    if joined in _HEAD_FIRST or (len(parts) >= 5 and parts[2] in _PREPOSITIONS and parts[4] != "the"):
        parts[0] = pluralize(parts[0])
    else:
        parts[-1] = pluralize(parts[-1])
    return "".join(parts)


def pluralize(word):
    """Return the plural of the singular, lower-case English noun `word`."""
    if not word:
        return word
    if word in _UNCHANGED:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if " " in word or "-" in word:
        return _compound_phrase(word)

    for head in _HEADS:
        if word.endswith(head) and word != head and word not in _REGULAR_TAILS:
            if head == "man" and word in _NOT_MAN:
                break
            if head == "fish":
                return word
            return word[: -len(head)] + _IRREGULAR[head]

    # Nationalities and similar: japanese, portuguese, swiss.
    if word.endswith("ese") and word not in _words("cheese diocese obese geese these"):
        if len(word) > 5:
            return word
    if word.endswith(("craft", "sheep", "deer", "pox", "works")):
        return word

    # Greek -sis: analysis, crisis, thesis.
    if word.endswith("sis"):
        return word[:-2] + "es"
    if word.endswith("itis"):
        return word[:-1] + "des"

    if word.endswith("z") and re.fullmatch(r"[^aeiou]*[aeiou]z", word):
        return word + "zes"
    if word.endswith("ch") and word in _HARD_CH:
        return word + "s"
    if _sibilant(word):
        return word + "es"

    # Consonant (or "qu") before "y".
    if re.search(r"([^aeiou]|qu)y$", word):
        return word[:-1] + "ies"

    if word in _O_ES:
        return word + "es"

    return word + "s"
