"""English noun pluralisation: pluralize(word) -> plural.

The word is expected to be a singular noun in lower case.  Lookup order:
phrases, exact exceptions, compound heads, then general spelling rules.
Where usage is divided, the common modern dictionary form is chosen.
"""

import re

__all__ = ["pluralize"]


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Nouns whose plural equals the singular (or that are not normally counted).
_UNCHANGED = _words("""
    sheep deer moose elk bison swine cattle fish cod trout salmon tuna
    mackerel halibut haddock pike carp bream flounder turbot mahimahi shrimp
    squid krill plankton reindeer caribou wildebeest grouse quail
    aircraft spacecraft hovercraft watercraft
    series species means headquarters barracks crossroads gallows
    works gasworks ironworks steelworks waterworks
    scissors pliers tweezers tongs shears trousers pants jeans shorts pyjamas
    pajamas binoculars goggles spectacles clothes premises thanks
    news mathematics physics economics politics athletics gymnastics
    tennis chess billiards darts
    measles mumps rabies herpes diabetes shingles
    information equipment furniture luggage baggage advice knowledge evidence
    homework housework software hardware firmware middleware malware
    feedback research traffic music rice bread butter milk water
    money mud rain weather wildlife machinery scenery jewelry jewellery
    garbage rubbish clothing sewage pollution health wealth
    chassis corps debris rendezvous bourgeois faux patois
    precis chamois apropos mews innings shambles kudos police personnel
    offspring counsel yen yuan won baht rand
    samurai sushi sashimi manga anime pokemon pokémon
    chinese japanese portuguese vietnamese lebanese maltese sudanese
    burmese nepalese senegalese congolese taiwanese swiss
""")

# Plurals that follow no productive rule.
_IRREGULAR = _pairs("""
    man:men woman:women child:children person:people foot:feet tooth:teeth
    goose:geese mouse:mice louse:lice dormouse:dormice titmouse:titmice
    ox:oxen die:dice penny:pennies
    quiz:quizzes whiz:whizzes fez:fezzes gas:gases yes:yeses
    bus:buses plus:pluses pus:puses

    leaf:leaves loaf:loaves thief:thieves wolf:wolves calf:calves
    half:halves self:selves shelf:shelves elf:elves life:lives knife:knives
    wife:wives sheaf:sheaves hoof:hooves scarf:scarves dwarf:dwarfs
    midwife:midwives housewife:housewives penknife:penknives
    jackknife:jackknives pocketknife:pocketknives bookshelf:bookshelves
    werewolf:werewolves yourself:yourselves myself:ourselves
    himself:themselves herself:themselves itself:themselves

    hero:heroes potato:potatoes tomato:tomatoes echo:echoes veto:vetoes
    embargo:embargoes torpedo:torpedoes volcano:volcanoes
    tornado:tornadoes mosquito:mosquitoes buffalo:buffaloes
    domino:dominoes cargo:cargoes mango:mangoes go:goes
    superhero:superheroes antihero:antiheroes desperado:desperadoes
    innuendo:innuendoes no:noes

    alumnus:alumni bacillus:bacilli bronchus:bronchi cactus:cacti
    calculus:calculi fungus:fungi locus:loci nucleus:nuclei radius:radii
    stimulus:stimuli syllabus:syllabi terminus:termini thesaurus:thesauri
    thrombus:thrombi embolus:emboli tumulus:tumuli coccus:cocci
    streptococcus:streptococci staphylococcus:staphylococci
    magus:magi villus:villi alveolus:alveoli sarcophagus:sarcophagi
    esophagus:esophagi oesophagus:oesophagi homunculus:homunculi
    meniscus:menisci modulus:moduli annulus:annuli
    genus:genera opus:opuses corpus:corpora viscus:viscera

    alga:algae larva:larvae pupa:pupae nebula:nebulae vertebra:vertebrae
    alumna:alumnae antenna:antennae supernova:supernovae nova:novae
    persona:personas minutia:minutiae papilla:papillae patella:patellae
    scapula:scapulae tibia:tibiae fibula:fibulae

    bacterium:bacteria datum:data erratum:errata addendum:addenda
    corrigendum:corrigenda desideratum:desiderata ovum:ova
    stratum:strata substratum:substrata curriculum:curricula
    memorandum:memoranda millennium:millennia spectrum:spectra
    quantum:quanta maximum:maxima minimum:minima optimum:optima
    medium:media symposium:symposia candelabrum:candelabra
    septum:septa atrium:atria labium:labia cilium:cilia
    flagellum:flagella mycelium:mycelia epithelium:epithelia
    diverticulum:diverticula sanctum:sancta

    criterion:criteria phenomenon:phenomena automaton:automata
    polyhedron:polyhedra tetrahedron:tetrahedra octahedron:octahedra
    dodecahedron:dodecahedra icosahedron:icosahedra
    ganglion:ganglia mitochondrion:mitochondria noumenon:noumena
    aphelion:aphelia perihelion:perihelia asyndeton:asyndeta
    prolegomenon:prolegomena

    index:indexes appendix:appendices matrix:matrices vertex:vertices
    cortex:cortices vortex:vortices apex:apexes codex:codices
    helix:helices cervix:cervices radix:radices
    calyx:calyces larynx:larynges pharynx:pharynges phalanx:phalanges
    sphinx:sphinxes

    axis:axes ax:axes axe:axes testis:testes pelvis:pelvises
    iris:irises
    stigma:stigmata stoma:stomata lemma:lemmata schema:schemas

    cherub:cherubim seraph:seraphim kibbutz:kibbutzim
    beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux
    plateau:plateaus trousseau:trousseaux
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    mr:messrs
    stomach:stomachs epoch:epochs monarch:monarchs patriarch:patriarchs
    matriarch:matriarchs oligarch:oligarchs anarch:anarchs eunuch:eunuchs
    loch:lochs conch:conchs tech:techs

    passerby:passersby hanger-on:hangers-on looker-on:lookers-on
    runner-up:runners-up passer-by:passers-by
    court-martial:courts-martial attorney-general:attorneys-general
    notary-public:notaries-public poet-laureate:poets-laureate
    spoonful:spoonfuls still-life:still-lifes lowlife:lowlifes
    bigfoot:bigfoots tenderfoot:tenderfoots behalf:behalfs
""")

# Words ending in -man that are not built on "man".
_PLAIN_MAN = _words("""
    human shaman talisman german roman ottoman caiman cayman dragoman
    walkman pullman norman desman hetman firman liman ataman
""")

# Longer words whose final part inflects like the irregular noun.
_HEADS = (
    "woman", "man", "child", "tooth", "foot", "wife", "knife", "shelf",
    "wolf", "leaf", "life", "half", "self", "louse",
)
# Hosts for "mouse" (mongoose and the like must stay regular).
_MOUSE_COMPOUNDS = _words("""
    fieldmouse housemouse shrewmouse flittermouse
""")

# Phrases whose first word is the noun, with no linking preposition.
_PHRASES = {
    "attorney general": "attorneys general",
    "court martial": "courts martial",
    "notary public": "notaries public",
    "poet laureate": "poets laureate",
    "secretary general": "secretaries general",
    "knight errant": "knights errant",
    "still life": "still lifes",
}

_PHRASE_LINK = re.compile(
    r"^(.+?)([- ])(in|of|at|to|on|de|en)([- ])(.+)$"
)


def _spelling_rules(word):
    """Regular English spelling, plus productive classical endings."""
    if word.endswith("sis") and len(word) > 4:       # analysis, crisis
        return word[:-2] + "es"
    if word.endswith("itis"):                     # arthritis
        return word[:-2] + "ides"
    if word.endswith(("ch", "sh", "ss", "x", "s", "z", "zz")):
        return word + "es"
    if word.endswith("y"):
        if len(word) > 1 and (word[-2] not in "aeiou" or word.endswith("quy")):
            return word[:-1] + "ies"
        return word + "s"
    return word + "s"


def _single(word):
    """Pluralise one word (possibly hyphenated, treated at its end)."""
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word

    head = word.rsplit("-", 1)[-1]
    if head != word and head:
        return word[: -len(head)] + _single(head)

    # Families that keep their form: swordfish, reindeer, aircraft...
    if word.endswith(("fish", "sheep", "deer", "craft", "works")):
        return word
    if word.endswith("pox"):
        return word

    if word in _MOUSE_COMPOUNDS:
        return word[:-5] + "mice"

    for tail in _HEADS:
        if len(word) > len(tail) + 1 and word.endswith(tail):
            if tail == "man" and word in _PLAIN_MAN:
                break
            return word[: -len(tail)] + _IRREGULAR[tail]

    return _spelling_rules(word)


def pluralize(word):
    """Return the plural of an English singular noun given in lower case."""
    if not word or not word.strip():
        return word
    if word in _IRREGULAR or word in _UNCHANGED:
        return _single(word)
    if word in _PHRASES:
        return _PHRASES[word]

    # "mother-in-law", "man of war": the first element takes the plural.
    match = _PHRASE_LINK.match(word)
    if match:
        first = match.group(1)
        return _single(first) + word[len(first):]

    # Other open compounds inflect the last word.
    if " " in word:
        start, _, last = word.rpartition(" ")
        return start + " " + _single(last)

    return _single(word)
