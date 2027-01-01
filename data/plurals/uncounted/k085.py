"""English noun pluralization.

Lookup order: compound phrases, whole-word tables, irregular word endings,
then spelling rules. Where English allows two plurals, the one more usual in
current general writing is chosen.
"""


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Plurals that apply to the whole word only.
_IRREGULAR = _pairs("""
    man:men human:humans ox:oxen die:dice penny:pennies pence:pence
    person:people foot:feet tooth:teeth goose:geese mouse:mice louse:lice
    child:children brother:brothers quiz:quizzes fez:fezzes whiz:whizzes
    wiz:wizzes swiz:swizzes gas:gases yes:yeses pus:puses
    this:these that:those

    calf:calves elf:elves half:halves hoof:hooves scarf:scarves self:selves
    sheaf:sheaves shelf:shelves wharf:wharves wolf:wolves leaf:leaves
    loaf:loaves thief:thieves knife:knives life:lives wife:wives

    alumnus:alumni bacillus:bacilli bronchus:bronchi cactus:cacti
    calculus:calculi colossus:colossi fungus:fungi homunculus:homunculi
    locus:loci meniscus:menisci narcissus:narcissi nucleus:nuclei
    radius:radii stimulus:stimuli syllabus:syllabi terminus:termini
    thesaurus:thesauri tumulus:tumuli humerus:humeri embolus:emboli
    thrombus:thrombi gladiolus:gladioli sarcophagus:sarcophagi
    oesophagus:oesophagi esophagus:esophagi magus:magi coccus:cocci
    modulus:moduli annulus:annuli villus:villi alveolus:alveoli
    uterus:uteri glomerulus:glomeruli
    genus:genera opus:opuses corpus:corpora viscus:viscera

    addendum:addenda agendum:agenda bacterium:bacteria curriculum:curricula
    datum:data erratum:errata ovum:ova stratum:strata substratum:substrata
    memorandum:memoranda millennium:millennia spectrum:spectra
    symposium:symposia quantum:quanta medium:media desideratum:desiderata
    corrigendum:corrigenda candelabrum:candelabra septum:septa
    atrium:atria cilium:cilia flagellum:flagella labium:labia
    mycelium:mycelia paramecium:paramecia diverticulum:diverticula
    acetabulum:acetabula endometrium:endometria epithelium:epithelia
    ischium:ischia ilium:ilia sacrum:sacra scrotum:scrota phylum:phyla
    maximum:maxima minimum:minima optimum:optima

    criterion:criteria phenomenon:phenomena automaton:automata
    ganglion:ganglia mitochondrion:mitochondria noumenon:noumena
    prolegomenon:prolegomena organon:organa

    alga:algae alumna:alumnae antenna:antennae larva:larvae pupa:pupae
    nebula:nebulae vertebra:vertebrae supernova:supernovae nova:novae
    amoeba:amoebae persona:personas tibia:tibiae fibula:fibulae
    scapula:scapulae patella:patellae papilla:papillae aorta:aortae
    exuvia:exuviae seta:setae hypha:hyphae lamina:laminae

    index:indices appendix:appendices matrix:matrices vertex:vertices
    vortex:vortices apex:apexes cortex:cortices codex:codices
    helix:helices cervix:cervices radix:radices calyx:calyces
    latex:latexes murex:murices simplex:simplices

    axis:axes testis:testes pelvis:pelvises penis:penises iris:irises
    emphasis:emphases nemesis:nemeses mantis:mantises

    schema:schemata stigma:stigmas stoma:stomata lemma:lemmas
    bureau:bureaux tableau:tableaux beau:beaus chateau:chateaux
    plateau:plateaus gateau:gateaux trousseau:trousseaux

    cherub:cherubim seraph:seraphim kibbutz:kibbutzim goy:goyim
    matzo:matzos libretto:libretti paparazzo:paparazzi graffito:graffiti
    virtuoso:virtuosos tempo:tempos
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    mister:messrs larynx:larynges pharynx:pharynges phalanx:phalanxes
    sphinx:sphinxes octopus:octopuses platypus:platypuses
    passerby:passersby still-life:still-lifes
    praxis:praxes prophylaxis:prophylaxes
    pegasus:pegasuses
""")

# Same form in singular and plural.
_UNCHANGED = _words("""
    sheep deer moose bison elk swine fish cod salmon trout pike carp bass
    halibut haddock mackerel tuna squid shrimp krill plankton grouse quail
    buffalo caribou mahimahi offspring series species means headquarters
    barracks crossroads gallows works shambles innards
    aircraft watercraft hovercraft spacecraft
    chassis corps debris rendezvous precis faux pas patois bourgeois
    apropos mews
    scissors trousers pants jeans shorts pyjamas pajamas tweezers pliers
    tongs binoculars spectacles glasses clothes thanks goods remains
    news molasses measles mumps rabies scabies shingles herpes diabetes
    tennis bellows
    physics mathematics economics politics ethics athletics gymnastics
    linguistics electronics acoustics aerobics genetics statistics
    information equipment furniture luggage baggage advice rice knowledge
    homework housework evidence feedback research progress traffic weather
    music software hardware firmware malware middleware freeware shareware
    spyware jewelry jewellery machinery scenery pollen
    chinese japanese portuguese vietnamese lebanese sudanese burmese
    maltese siamese swiss samurai sushi kudos
    yen yuan won baht rand hertz siemens lux
""")

# Irregular endings that survive inside compounds (grandchild, bookshelf).
# Each entry lists whole words that merely happen to end the same way.
_ENDINGS = (
    ("child", "children", _words("")),
    ("tooth", "teeth", _words("")),
    ("foot", "feet", _words("tenderfoot bigfoot lightfoot")),
    ("goose", "geese", _words("mongoose")),
    ("mouse", "mice", _words("")),
    ("louse", "lice", _words("blouse")),
    ("person", "people", _words("")),
    ("knife", "knives", _words("")),
    ("wife", "wives", _words("")),
    ("life", "lives", _words("lowlife")),
    ("leaf", "leaves", _words("")),
    ("loaf", "loaves", _words("")),
    ("half", "halves", _words("behalf")),
    ("shelf", "shelves", _words("")),
    ("wolf", "wolves", _words("")),
    ("calf", "calves", _words("")),
    ("thief", "thieves", _words("")),
    ("yourself", "yourselves", _words("")),
    ("himself", "themselves", _words("")),
    ("herself", "themselves", _words("")),
    ("itself", "themselves", _words("")),
    ("myself", "ourselves", _words("")),
    ("fish", "fish", _words("")),
    ("sheep", "sheep", _words("")),
    ("deer", "deer", _words("")),
    ("craft", "craft", _words("craft handicraft witchcraft statecraft")),
    ("works", "works", _words("")),
)

# Words ending in "man" that are not a kind of man.
_MAN_TAKES_S = _words("""
    human german roman norman ottoman shaman talisman caiman cayman walkman
    pullman doberman dragoman brahman ataman hetman atman leman liman
    firman subhuman superhuman nonhuman prehuman ahriman
    turkoman mussulman
""")

_O_TAKES_ES = _words("""
    echo embargo veto torpedo volcano mosquito buffalo mango cargo domino go
    no dingo tornado motto outgo desperado innuendo
    peccadillo
""")
_O_ENDINGS_ES = ("potato", "tomato", "hero", "echo")

_CH_SOUNDS_K = _words("""
    stomach monarch patriarch matriarch oligarch anarch hierarch heptarch
    tetrarch autarch exarch epoch loch eunuch conch tech psych mach hautboch
    sassenach pibroch broch triptych diptych
""")


def _phrase(word):
    """Pluralize a hyphenated or spaced compound."""
    sep = "-" if "-" in word else " "
    parts = word.split(sep)

    # The head comes first: mother-in-law, man of war, passer-by.
    linkers = {"in", "of", "at", "on", "by", "to", "de", "en", "up", "off"}
    if len(parts) > 2 and parts[1] in linkers:
        # "jack-in-the-box" and "merry-go-round" pluralize at the end.
        if parts[2] != "the":
            parts[0] = pluralize(parts[0])
            return sep.join(parts)
    if len(parts) == 2 and parts[1] in {"by", "on", "up", "in"}:
        if parts[0].endswith(("er", "or")):
            parts[0] = pluralize(parts[0])
            return sep.join(parts)

    # Head noun followed by an adjective: attorney general.
    post = {"general", "martial", "public", "laureate", "elect", "errant",
            "apparent", "presumptive", "emeritus"}
    heads = {"attorney", "surgeon", "secretary", "postmaster", "consul",
             "court", "notary", "poet", "president", "governor", "heir",
             "knight", "director", "solicitor", "professor", "inspector"}
    if len(parts) == 2 and parts[1] in post and parts[0] in heads:
        parts[0] = pluralize(parts[0])
        return sep.join(parts)

    parts[-1] = pluralize(parts[-1])
    return sep.join(parts)


def pluralize(word):
    """Return the plural of a singular, lower-case English noun."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word
    if "-" in word or " " in word:
        return _phrase(word)

    for ending, plural, exceptions in _ENDINGS:
        if word.endswith(ending) and word not in exceptions:
            return word[: -len(ending)] + plural

    if word.endswith("man") and word not in _MAN_TAKES_S:
        return word[:-3] + "men"

    # Greek -sis: analysis, thesis, crisis.
    if word.endswith("sis") and len(word) > 4:
        return word[:-2] + "es"

    if word.endswith("o"):
        if word in _O_TAKES_ES or word.endswith(_O_ENDINGS_ES):
            return word + "es"
        return word + "s"

    if word.endswith("y"):
        before = word[:-1]
        if before.endswith("qu") or (before and before[-1] not in "aeiou"):
            return before + "ies"
        return word + "s"

    if word.endswith("ch") and word in _CH_SOUNDS_K:
        return word + "s"

    if word.endswith(("s", "x", "z", "ch", "sh")):
        return word + "es"

    return word + "s"
