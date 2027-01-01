"""English noun pluralization: pluralize(word) for a lower-case singular noun.

Lookup order: compounds, whole-word tables, compound heads (suffix tables),
then spelling rules. Where dictionaries allow two plurals, the one more common
in general modern English is chosen.
"""

import re


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Same form in the plural: animals, peoples, mass nouns and plural-only nouns.
_UNCHANGED = _words("""
    sheep deer moose bison elk swine cod trout salmon tuna mackerel carp pike
    bream halibut haddock pollock mahimahi shrimp krill plankton squid bass
    wildebeest reindeer caribou grouse quail snipe fish
    aircraft spacecraft watercraft hovercraft craft hertz kilohertz megahertz
    gigahertz yen yuan won rand baht ringgit renminbi
    series species means headquarters barracks crossroads gallows shambles
    innings corps chassis debris rendezvous faux-pas precis chamois patois
    bourgeois mews insignia offspring
    scissors pants jeans trousers shorts pliers tweezers binoculars glasses
    spectacles pajamas pyjamas clothes premises thanks remains goods belongings
    surroundings earnings savings odds
    news tennis mathematics physics economics politics ethics linguistics acoustics
    athletics gymnastics aerobics electronics genetics statistics measles mumps
    rabies herpes diabetes rickets shingles billiards checkers dominoes
    information equipment furniture luggage baggage advice knowledge homework
    housework research evidence software hardware firmware malware freeware
    shareware middleware rice music traffic feedback machinery scenery jewelry
    jewellery pottery poetry weather wheat flour butter milk bread sugar money
    wildlife livestock personnel police cattle poultry vermin staff aluminium
    aluminum oxygen hydrogen nitrogen gold silver copper
    sewage garbage rubbish pollution electricity courage patience
    samurai ninja sushi sashimi manga anime sake
    chinese japanese portuguese vietnamese lebanese sudanese maltese burmese
    siamese nepalese senegalese taiwanese congolese swiss sioux iroquois
""")

# Whole words only.
_IRREGULAR = _pairs("""
    person:people child:children ox:oxen man:men woman:women human:humans
    mouse:mice louse:lice woodlouse:woodlice die:dice
    foot:feet tooth:teeth goose:geese

    leaf:leaves loaf:loaves thief:thieves wolf:wolves calf:calves half:halves
    self:selves elf:elves shelf:shelves scarf:scarves hoof:hooves
    sheaf:sheaves knife:knives life:lives wife:wives

    cactus:cacti fungus:fungi nucleus:nuclei radius:radii stimulus:stimuli
    syllabus:syllabi alumnus:alumni bacillus:bacilli locus:loci focus:foci
    terminus:termini magus:magi uterus:uteri bronchus:bronchi
    thesaurus:thesauri tumulus:tumuli calculus:calculi gladiolus:gladioli
    annulus:annuli meniscus:menisci sarcophagus:sarcophagi
    oesophagus:oesophagi esophagus:esophagi narcissus:narcissi
    coccus:cocci streptococcus:streptococci staphylococcus:staphylococci
    genus:genera corpus:corpora opus:opuses viscus:viscera

    bacterium:bacteria datum:data erratum:errata addendum:addenda
    desideratum:desiderata ovum:ova stratum:strata curriculum:curricula
    memorandum:memoranda millennium:millennia spectrum:spectra
    quantum:quanta medium:media symposium:symposia agendum:agenda
    candelabrum:candelabra corrigendum:corrigenda ischium:ischia
    ilium:ilia septum:septa cilium:cilia flagellum:flagella
    labium:labia atrium:atria cranium:crania maximum:maxima
    minimum:minima optimum:optima extremum:extrema continuum:continua
    phylum:phyla serum:sera rostrum:rostra

    criterion:criteria phenomenon:phenomena automaton:automata
    noumenon:noumena prolegomenon:prolegomena ganglion:ganglia
    mitochondrion:mitochondria polyhedron:polyhedra

    alga:algae larva:larvae pupa:pupae vertebra:vertebrae alumna:alumnae
    nebula:nebulae supernova:supernovae antenna:antennae formula:formulas
    persona:personas minutia:minutiae patella:patellae tibia:tibiae
    fibula:fibulae scapula:scapulae clavicula:claviculae aorta:aortae

    stigma:stigmata stoma:stomata lemma:lemmas schema:schemas

    index:indices appendix:appendices matrix:matrices vertex:vertices
    vortex:vortices apex:apices cortex:cortices codex:codices
    helix:helices radix:radices cervix:cervices calix:calices
    calyx:calyces

    axis:axes crisis:crises testis:testes basis:bases oasis:oases
    ellipsis:ellipses emphasis:emphases

    cherub:cherubim seraph:seraphim kibbutz:kibbutzim
    beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux
    plateau:plateaus trousseau:trousseaux

    quiz:quizzes whiz:whizzes fez:fezzes gas:gases yes:yeses
    bus:buses plus:pluses

    echo:echoes hero:heroes potato:potatoes tomato:tomatoes
    torpedo:torpedoes veto:vetoes embargo:embargoes volcano:volcanoes
    tornado:tornadoes mosquito:mosquitoes buffalo:buffalo
    domino:dominoes mango:mangoes cargo:cargoes go:goes no:noes
    dingo:dingoes innuendo:innuendoes motto:mottoes
    desperado:desperadoes

    taxon:taxa graffito:graffiti paparazzo:paparazzi still-life:still-lifes
    passerby:passersby looker-on:lookers-on hanger-on:hangers-on
    runner-up:runners-up passer-by:passers-by
    court-martial:courts-martial attorney-general:attorneys-general
    notary-public:notaries-public poet-laureate:poets-laureate
    mr:messrs madame:mesdames monsieur:messieurs
    this:these that:those
""")

# Final element of a closed compound: "grandchild", "bookshelf", "dormouse".
_HEADS = _pairs("""
    child:children foot:feet tooth:teeth goose:geese mouse:mice woman:women knife:knives wife:wives shelf:shelves wolf:wolves
    leaf:leaves thief:thieves self:selves person:people
""")

# Words that merely look like one of the compounds above.
_FALSE_HEADS = _words("mongoose interleaf")

# Words ending in "man" that are not compounds of "man".
_MANS = _words("""
    human german roman norman shaman talisman ottoman caiman cayman walkman
    pullman brahman doberman dragoman atman hetman leman
    ataman firman
""")

# "ch" sounding like k takes a plain "s".
_HARD_CH = _words("""
    stomach monarch patriarch matriarch oligarch anarch epoch eunuch loch
    tech hierarch autarch tetrarch conch triptych diptych lich pibroch
    sassenach mach
""")

# Greek "-sis" nouns change to "-ses": analysis, thesis, diagnosis.
_SIS = re.compile(r".{2}sis$")


def _head_noun(word):
    """Pluralize compounds written with hyphens or spaces."""
    parts = re.split(r"([ -])", word)
    # "mother-in-law", "editor in chief", "man-of-war", "chief of staff"
    if len(parts) >= 5 and parts[2] in ("in", "of", "at", "de", "to"):
        parts[0] = pluralize(parts[0])
    elif len(parts) == 5 and parts[2] == "and":
        parts[-1] = pluralize(parts[-1])
    # "secretary-general"
    elif parts[-1] in ("general", "elect") and len(parts) == 3:
        parts[0] = pluralize(parts[0])
    else:
        parts[-1] = pluralize(parts[-1])
    return "".join(parts)


def pluralize(word):
    """Return the plural of an English singular noun given in lower case."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word
    if " " in word or "-" in word:
        return _head_noun(word)

    # Letters, digits and abbreviations.
    if len(word) == 1:
        return word + "'s"
    if not word[-1].isalpha():
        return word + "s"

    if word not in _FALSE_HEADS:
        for head, plural in _HEADS.items():
            if word.endswith(head):
                return word[: -len(head)] + plural

    # Families of unchanged words: "swordfish", "reindeer", "starcraft".
    if word.endswith(("fish", "sheep", "deer", "craft", "works", "ware")):
        return word
    if word.endswith("man"):
        return word + "s" if word in _MANS else word[:-3] + "men"
    if word.endswith("pox"):
        return word

    if word.endswith("sis") and _SIS.search(word):
        return word[:-2] + "es"
    if word.endswith("quiz"):
        return word + "zes"
    if word.endswith("ch") and word in _HARD_CH:
        return word + "s"
    if word.endswith(("s", "x", "z", "ch", "sh")):
        return word + "es"
    if re.search(r"(?:[^aeiou]|qu)y$", word):
        return word[:-1] + "ies"

    return word + "s"
