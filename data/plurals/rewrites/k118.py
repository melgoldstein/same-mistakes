"""Plurals of English nouns.

pluralize() takes a singular noun in lower case and returns its usual plural.
Where dictionaries allow several forms, the common modern one is chosen.

Lookup order: phrases and hyphenated compounds, whole-word tables,
compound endings, then spelling rules.
"""

import re

__all__ = ["pluralize"]


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Words whose plural is the same as the singular.
_UNCHANGED = _words("""
    sheep deer moose bison elk swine cod trout salmon pike squid shrimp
    reindeer caribou mackerel halibut haddock tuna carp bass grouse quail
    mahimahi wildebeest yak buffalofish
    series species means headquarters barracks crossroads gallows works
    innings shambles corps chassis debris rendezvous bourgeois faux pas
    patois precis apropos chamois mews
    scissors trousers pants jeans shorts pajamas pyjamas tights glasses
    binoculars pliers tweezers tongs shears clippers goggles clothes
    thanks savings earnings goods premises surroundings outskirts remains
    news mathematics physics economics politics ethics athletics gymnastics
    linguistics statistics electronics acoustics aerobics genetics optics
    measles mumps rabies diabetes rickets herpes shingles
    equipment information money rice furniture luggage baggage advice
    homework housework knowledge traffic machinery scenery jewelry
    jewellery feedback evidence research software hardware firmware
    malware spyware freeware shareware middleware cookware silverware
    glassware stoneware tableware kitchenware earthenware flatware
    aircraft spacecraft hovercraft watercraft
    offspring sushi sashimi pasta spaghetti music bravery courage
    mud dust pollution wheat garlic
    samurai ninja sioux swiss iroquois navajo inuit kiribati
    chinese japanese portuguese vietnamese lebanese sudanese maltese
    burmese nepalese siamese congolese senegalese taiwanese
""")

# Whole words with a plural that no rule below would produce.
_IRREGULAR = _pairs("""
    man:men woman:women child:children person:people ox:oxen
    foot:feet tooth:teeth goose:geese mouse:mice louse:lice die:dice
    penny:pennies brother:brothers

    calf:calves elf:elves half:halves leaf:leaves loaf:loaves self:selves
    shelf:shelves thief:thieves wolf:wolves knife:knives life:lives
    wife:wives midwife:midwives scarf:scarves hoof:hooves

    echo:echoes hero:heroes potato:potatoes tomato:tomatoes veto:vetoes
    torpedo:torpedoes embargo:embargoes volcano:volcanoes mosquito:mosquitoes
    buffalo:buffaloes domino:dominoes tornado:tornadoes cargo:cargoes
    go:goes no:noes do:dos mango:mangoes innuendo:innuendoes
    desperado:desperadoes superhero:superheroes antihero:antiheroes

    analysis:analyses axis:axes basis:bases crisis:crises
    diagnosis:diagnoses ellipsis:ellipses emphasis:emphases
    hypothesis:hypotheses oasis:oases parenthesis:parentheses
    synopsis:synopses synthesis:syntheses thesis:theses nemesis:nemeses
    neurosis:neuroses psychosis:psychoses prognosis:prognoses
    paralysis:paralyses catharsis:catharses metamorphosis:metamorphoses
    antithesis:antitheses cirrhosis:cirrhoses testis:testes
    psychoanalysis:psychoanalyses urinalysis:urinalyses
    prosthesis:prostheses periphrasis:periphrases

    alumnus:alumni bacillus:bacilli cactus:cacti fungus:fungi
    nucleus:nuclei radius:radii stimulus:stimuli syllabus:syllabi
    focus:focuses locus:loci terminus:termini bronchus:bronchi
    thesaurus:thesauri tumulus:tumuli calculus:calculi
    magus:magi homunculus:homunculi incubus:incubi succubus:succubi
    meniscus:menisci sarcophagus:sarcophagi oesophagus:oesophagi
    esophagus:esophagi streptococcus:streptococci
    staphylococcus:staphylococci coccus:cocci
    genus:genera opus:opuses corpus:corpora viscus:viscera

    bacterium:bacteria curriculum:curricula datum:data erratum:errata
    medium:media memorandum:memoranda millennium:millennia ovum:ova
    stratum:strata symposium:symposia addendum:addenda
    corrigendum:corrigenda desideratum:desiderata spectrum:spectra
    quantum:quanta continuum:continua ischium:ischia ileum:ilea
    atrium:atria septum:septa cilium:cilia flagellum:flagella
    labium:labia sacrum:sacra

    criterion:criteria phenomenon:phenomena automaton:automata
    ganglion:ganglia mitochondrion:mitochondria

    alga:algae alumna:alumnae antenna:antennas larva:larvae
    nebula:nebulae pupa:pupae vertebra:vertebrae supernova:supernovae
    persona:personas formula:formulas amoeba:amoebas

    appendix:appendices index:indexes matrix:matrices vertex:vertices
    apex:apexes vortex:vortices cortex:cortices codex:codices
    helix:helices cervix:cervices radix:radices calyx:calyces
    phalanx:phalanges larynx:larynges pharynx:pharynges
    meninx:meninges sphinx:sphinxes

    stigma:stigmas schema:schemas stoma:stomata
    cherub:cherubs seraph:seraphim kibbutz:kibbutzim
    beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux
    plateau:plateaus gateau:gateaux trousseau:trousseaux
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    libretto:librettos paparazzo:paparazzi graffito:graffiti

    quiz:quizzes whiz:whizzes fez:fezzes gas:gases yes:yeses
    bus:buses plus:pluses pus:puses

    mongoose:mongooses muskox:muskoxen

    talus:tali embolus:emboli thrombus:thrombi modulus:moduli villus:villi
    gladiolus:gladioli uterus:uteri humerus:humeri annulus:annuli
    minutia:minutiae taxon:taxa protozoon:protozoa
    mr:messrs ms:mses
""")

# Compound endings. The longest matching ending wins; an entry that maps a
# word to a regular plural protects it from a shorter, irregular ending.
_ENDINGS = _pairs("""
    man:men woman:women child:children
    person:people mouse:mice louse:lice tooth:teeth foot:feet
    goose:geese wife:wives knife:knives life:lives
    leaf:leaves shelf:shelves wolf:wolves thief:thieves
    calf:calves half:halves loaf:loaves self:selves

    fish:fish sheep:sheep deer:deer craft:craft ware:ware
    works:works

    human:humans german:germans roman:romans shaman:shamans
    talisman:talismans ottoman:ottomans caiman:caimans cayman:caymans
    walkman:walkmans pitman:pitmans
    mongoose:mongooses sabretooth:sabretooths sabertooth:sabertooths
    bigfoot:bigfoots tenderfoot:tenderfoots lightfoot:lightfoots
    still-life:still-lifes lowlife:lowlifes
""")

# "man" at the end of these is not the English word "man".
_PLAIN_MAN = _words("""
    human german roman shaman talisman ottoman caiman cayman walkman
    pitman dragoman leman hetman firman ataman atman brahman liman
    norman mussulman turkoman pullman doberman
""")

# Words in -fish that are not kinds of fish.
_PLAIN_FISH = {"selfish": "selfishes"}

# -o words usually take -s; the exceptions are in _IRREGULAR.
# -ch pronounced /k/ takes -s, not -es.
_HARD_CH = _words("""
    stomach monarch patriarch matriarch oligarch anarch epoch eunuch
    loch tech psych conch hierarch tetrarch heptarch mach
""")

# Phrases where the first word carries the plural.
_HEAD_FIRST = _words("""
    passer runner looker hanger onlooker listener goer maid
""")
_PARTICLES = _words("by up on in out off down over away")
_FIXED_PHRASE = _words("good out stick pick stay free will happy ne")
_LINKS = _words("in of at to de en la le du on under with from for by")
_POSTPOSITIVE = {
    ("attorney", "general"), ("surgeon", "general"), ("solicitor", "general"),
    ("postmaster", "general"), ("secretary", "general"),
    ("consul", "general"), ("governor", "general"), ("court", "martial"),
    ("notary", "public"), ("poet", "laureate"), ("heir", "apparent"),
    ("heir", "presumptive"), ("knight", "errant"), ("battle", "royal"),
}


def pluralize(word):
    """Return the plural of an English noun given in lower case."""
    if not word:
        return word
    if "-" in word or " " in word:
        return _compound(word)
    return _single(word)


def _compound(word):
    """Pluralize a hyphenated or spaced noun by finding its head word."""
    if word in _ENDINGS:
        return _ENDINGS[word]
    parts = re.split(r"([- ]+)", word)
    words = parts[::2]
    if not all(words):
        return word + "s"

    head = len(words) - 1
    if len(words) > 1:
        if tuple(words[:2]) in _POSTPOSITIVE:
            head = 0
        elif len(words) > 2 and words[1] in _LINKS:
            # mother-in-law, man-of-war, coat of arms, jack-of-all-trades;
            # but good-for-nothings and jack-in-the-boxes.
            if words[0] not in _FIXED_PHRASE and words[:2] != ["jack", "in"]:
                head = 0
        elif words[-1] in _PARTICLES:
            # passer-by, runner-up; but lean-tos, break-ins, grown-ups.
            stem = words[-2]
            if stem in _HEAD_FIRST or (len(stem) > 4 and stem.endswith("er")):
                head = len(words) - 2
            else:
                return word + "s"
    parts[2 * head] = _single(words[head])
    return "".join(parts)


def _single(word):
    """Pluralize a noun written as one word."""
    if word in _UNCHANGED:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _PLAIN_MAN:
        return word + "s"
    if word in _PLAIN_FISH:
        return _PLAIN_FISH[word]
    if word in ("passerby", "passersby"):
        return "passersby"

    # Compound endings, longest first. A prefix of at least two letters is
    # required so that short words are not mistaken for compounds.
    for start in range(len(word) - 2):
        ending = word[start:]
        if ending in _ENDINGS and (start == 0 or start >= 2):
            return word[:start] + _ENDINGS[ending]

    return _by_spelling(word)


def _by_spelling(word):
    """Apply the general spelling rules."""
    if len(word) == 1:
        return word + "'s"
    # spoonful -> spoonfuls
    if word.endswith("ful"):
        return word + "s"
    # Greek -sis: electrolysis, osmosis, fibrosis.
    if word.endswith(("lysis", "osis", "esis", "asis", "thesis", "opsis",
                      "iasis", "physis")):
        return word[:-2] + "es"
    if word.endswith(("coccus", "bacillus")):
        return word[:-2] + "i"
    if word.endswith(("bacterium", "plasmodium")):
        return word[:-2] + "a"
    if word in _HARD_CH:
        return word + "s"
    if word.endswith(("s", "x", "z", "ch", "sh")):
        return word + "es"
    # city -> cities, soliloquy -> soliloquies; day -> days.
    if word.endswith("y") and (word[-2] not in "aeiou" or word.endswith("quy")):
        return word[:-1] + "ies"
    return word + "s"
