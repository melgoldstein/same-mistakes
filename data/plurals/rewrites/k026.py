"""English noun pluralisation.

pluralize(word) takes a singular, lower-case noun and returns its usual plural.

Lookup order:
  1. exact words (irregular forms and words that do not change);
  2. phrases and hyphenated compounds, by inflecting the head noun;
  3. endings shared by whole families of compounds (-man, -mouse, -fish ...);
  4. regular spelling rules.

Where English allows two plurals, the one more usual in general writing wins.
"""

import re


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Irregular plurals that apply to the exact word only.
_IRREGULAR = _pairs("""
    man:men human:humans ox:oxen child:children person:people foot:feet
    tooth:teeth goose:geese mouse:mice louse:lice die:dice penny:pennies

    criterion:criteria phenomenon:phenomena automaton:automata
    noumenon:noumena prolegomenon:prolegomena asyndeton:asyndeta
    hyperbaton:hyperbata polyhedron:polyhedra tetrahedron:tetrahedra
    octahedron:octahedra dodecahedron:dodecahedra icosahedron:icosahedra

    datum:data bacterium:bacteria curriculum:curricula memorandum:memoranda
    addendum:addenda corrigendum:corrigenda erratum:errata ovum:ova
    stratum:strata substratum:substrata desideratum:desiderata
    millennium:millennia spectrum:spectra quantum:quanta medium:media
    symposium:symposia candelabrum:candelabra labium:labia atrium:atria
    septum:septa cilium:cilia flagellum:flagella phylum:phyla
    maximum:maxima minimum:minima optimum:optima extremum:extrema
    infimum:infima supremum:suprema effluvium:effluvia scriptorium:scriptoria
    sanatorium:sanatoria diverticulum:diverticula endometrium:endometria
    epithelium:epithelia mycelium:mycelia bronchium:bronchia ischium:ischia
    ilium:ilia sacrum:sacra cerebellum:cerebella equilibrium:equilibria
    colloquium:colloquia compendium:compendia honorarium:honoraria

    alumnus:alumni bacillus:bacilli bronchus:bronchi cactus:cacti
    calculus:calculi coccus:cocci streptococcus:streptococci
    staphylococcus:staphylococci focus:foci fungus:fungi locus:loci
    nucleus:nuclei radius:radii stimulus:stimuli syllabus:syllabi
    terminus:termini thesaurus:thesauri uterus:uteri villus:villi
    bacchus:bacchi magus:magi modulus:moduli annulus:annuli
    tumulus:tumuli cumulus:cumuli stratus:strati nimbus:nimbi
    meniscus:menisci sarcophagus:sarcophagi esophagus:esophagi
    oesophagus:oesophagi homunculus:homunculi obolus:oboli
    embolus:emboli thrombus:thrombi talus:tali humerus:humeri
    genius:geniuses genus:genera opus:opera corpus:corpora viscus:viscera

    alga:algae alumna:alumnae larva:larvae pupa:pupae vertebra:vertebrae
    nebula:nebulae supernova:supernovae antenna:antennae tibia:tibiae
    fibula:fibulae scapula:scapulae patella:patellae clavicula:claviculae
    lamina:laminae papilla:papillae

    index:indices appendix:appendices matrix:matrices vertex:vertices
    vortex:vortices apex:apexes cortex:cortices codex:codices
    helix:helices cervix:cervices radix:radices latex:latexes
    calyx:calyces larynx:larynges pharynx:pharynges phalanx:phalanges
    sphinx:sphinxes

    stigma:stigmata stoma:stomata schema:schemas lemma:lemmas

    axis:axes testis:testes axe:axes

    cherub:cherubim seraph:seraphim kibbutz:kibbutzim goy:goyim

    beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux
    plateau:plateaus trousseau:trousseaux gateau:gateaux
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles

    tempo:tempos libretto:libretti paparazzo:paparazzi graffito:graffiti
    virtuoso:virtuosos

    quiz:quizzes whiz:whizzes fez:fezzes

    looey:looies groupie:groupies this:these that:those he:they she:they
    it:they i:we
""")

# Words with the same form in the plural, including mass nouns.
_UNCHANGED = _words("""
    advice aircraft ammunition ammo anime bison bourgeoisie bream buffalo
    cannon carp chassis clothing cod commerce corps debris deer diabetes
    elk equipment evidence expertise feedback firmware flounder furniture
    gallows garbage gymnastics hardware headquarters herpes homework
    housework information jeans knowledge kudos luggage machinery mackerel
    mail malware manga mathematics measles mews middleware moose mud mumps
    music news offspring pants personnel physics pike plankton pliers
    police pollution premises rabies research rice salmon scissors series
    sewage shambles sheep shrimp shorts software species staff sugar
    swine tennis traffic trousers trout tuna wheat wildebeest wildlife
    pokemon pokémon sushi karate judo chess bellows innards means barracks
    crossroads gasworks ironworks waterworks samurai ninja sioux swiss
    tweezers binoculars pajamas pyjamas scenery poultry cattle
    economics politics athletics analytics acoustics
""")

# -f / -fe words that take -ves. Matched as endings, so compounds follow.
_VES_ENDINGS = (
    "knife", "wife", "midlife", "leaf", "loaf", "wolf", "shelf", "thief",
    "calf", "half",
)
_VES_EXACT = _pairs("""
    life:lives afterlife:afterlives lowlife:lowlifes still-life:still-lifes
    self:selves yourself:yourselves myself:ourselves himself:themselves
    herself:themselves itself:themselves oneself:oneselves elf:elves
    scarf:scarves hoof:hooves dwarf:dwarves wharf:wharves behalf:behalves
""")

# -o words that take -es; every other -o word takes -s.
_OES = _words("""
    hero superhero antihero potato tomato echo veto embargo torpedo
    volcano tornado mosquito domino go cargo mango motto desperado
    dingo innuendo no do tally-ho hobo forgo outgo lingo fresco grotto
""")

# -ch words with a hard "k" sound take -s only.
_HARD_CH = _words("""
    stomach monarch matriarch patriarch oligarch anarch epoch eunuch loch
    conch tech hierarch autarch heptarch tetrarch exarch polymath
    pibroch sassenach
""")

# Ordinary words ending in -man whose plural is just -mans.
_MAN_REGULAR = _words("""
    human superhuman subhuman nonhuman german roman norman ottoman
    talisman shaman caiman cayman dragoman walkman pitman mussulman
    brahman hetman ataman firman leman toman yeman desman
""")

# Compounds of these keep their irregular plural: (ending, plural ending).
_COMPOUND_ENDINGS = (
    ("child", "children"),
    ("dormouse", "dormice"),
    ("shrewmouse", "shrewmice"),
    ("mouse", "mice"),
    ("woodlouse", "woodlice"),
    ("tooth", "teeth"),
    ("foot", "feet"),
)
# Compounds that look like the above but are regular.
_COMPOUND_REGULAR = _words("""
    bigfoot tenderfoot lightfoot sabretooth sabertooth mongoose
""")

# Endings of animals and objects that do not change.
_UNCHANGED_ENDINGS = (
    "fish", "sheep", "deer", "craft", "ware", "pox", "works",
)
_FISH_REGULAR = _words("selfish")
_WARE_UNCHANGED = _words("""
    hardware software firmware malware middleware freeware shareware
    spyware glassware silverware kitchenware tableware earthenware
    stoneware cookware flatware ransomware adware
""")

# First word of a phrase is the head: "mother-in-law", "passer-by".
_PARTICLES = _words("in of at by on to de du en à")
_POST_PARTICLES = _words("up by on in off out")
# Titles with a trailing adjective: "attorney general".
_POSTPOSED = {
    "general": _words("attorney secretary solicitor postmaster surgeon "
                      "consul inspector governor director"),
    "martial": _words("court"),
    "laureate": _words("poet"),
    "apparent": _words("heir"),
    "presumptive": _words("heir"),
    "emeritus": _words("professor"),
}


def _compound(word):
    """Pluralise the head of a phrase or hyphenated word, else None."""
    parts = re.split(r"([ -])", word)
    if len(parts) < 3 or not parts[0] or not parts[-1]:
        return None
    words = parts[::2]

    head = len(words) - 1
    if words[1] in _PARTICLES and len(words) > 2:
        head = 0
    elif words[0] in ("passer", "runner", "hanger", "looker", "onlooker") \
            and words[-1] in _POST_PARTICLES:
        head = 0
    elif len(words) == 2 and words[0] in _POSTPOSED.get(words[1], ()):
        head = 0
    elif words[-1] in _POST_PARTICLES:
        # "check-in", "break-up": the whole word takes the ending.
        return word + "s"

    parts[head * 2] = pluralize(parts[head * 2])
    return "".join(parts)


def pluralize(word):
    """Return the plural of a singular, lower-case English noun."""
    if not word:
        return word

    for table in (_IRREGULAR, _VES_EXACT):
        if word in table:
            return table[word]
    if word in _UNCHANGED:
        return word

    compound = _compound(word)
    if compound is not None:
        return compound

    if word in _COMPOUND_REGULAR:
        return word + "s"

    # Families of compounds.
    if word.endswith("man") and len(word) > 3:
        if word in _MAN_REGULAR:
            return word + "s"
        return word[:-3] + "men"
    for ending, plural in _COMPOUND_ENDINGS:
        if word.endswith(ending):
            return word[:-len(ending)] + plural
    if word.endswith(_UNCHANGED_ENDINGS):
        if word.endswith("ware"):
            return word if word in _WARE_UNCHANGED else word + "s"
        if word not in _FISH_REGULAR:
            return word
    if word.endswith(_VES_ENDINGS):
        stem = word[:-2] if word.endswith("fe") else word[:-1]
        return stem + "ves"

    # Nationalities: "japanese", "portuguese" (but "cheese", "obese").
    if re.search(r"(an|in|on|al|ol|lt|ro|gu|m|nam)ese$", word):
        return word

    # Greek -sis: "analysis" -> "analyses".
    if word.endswith("sis"):
        return word[:-2] + "es"
    if word.endswith("itis"):
        return word + "es"

    # Sibilants.
    if word.endswith("ch") and word in _HARD_CH:
        return word + "s"
    if word.endswith(("s", "x", "z", "ch", "sh")):
        return word + "es"

    # Consonant (or "qu") before y.
    if re.search(r"([^aeiou]|qu)y$", word):
        return word[:-1] + "ies"

    if word in _OES:
        return word + "es"

    return word + "s"
