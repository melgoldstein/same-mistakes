"""English pluralization of singular, lower-case nouns (standard library only)."""
import re

__all__ = ["pluralize"]


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Words matched exactly.
_IRREGULAR = _pairs("""
man:men human:humans person:people child:children ox:oxen die:dice penny:pennies
foot:feet tooth:teeth goose:geese mouse:mice louse:lice
brother:brothers cow:cows staff:staff

cactus:cacti fungus:fungi nucleus:nuclei radius:radii stimulus:stimuli syllabus:syllabi
alumnus:alumni bacillus:bacilli locus:loci bronchus:bronchi thesaurus:thesauri
terminus:termini calculus:calculi tumulus:tumuli meniscus:menisci thrombus:thrombi
embolus:emboli coccus:cocci streptococcus:streptococci staphylococcus:staphylococci
sarcophagus:sarcophagi oesophagus:oesophagi esophagus:esophagi magus:magi
humerus:humeri villus:villi alveolus:alveoli gladiolus:gladioli homunculus:homunculi
incubus:incubi succubus:succubi uterus:uteri
opus:opuses corpus:corpora genus:genera viscus:viscera

alumna:alumnae larva:larvae pupa:pupae alga:algae vertebra:vertebrae nebula:nebulae
supernova:supernovae antenna:antennae hypha:hyphae lamina:laminae patella:patellae
scapula:scapulae tibia:tibiae fibula:fibulae ulna:ulnae papilla:papillae
exuvia:exuviae persona:personas

bacterium:bacteria datum:data erratum:errata ovum:ova stratum:strata substratum:substrata
addendum:addenda corrigendum:corrigenda memorandum:memoranda curriculum:curricula
medium:media spectrum:spectra symposium:symposia quantum:quanta continuum:continua
millennium:millennia phylum:phyla septum:septa cilium:cilia flagellum:flagella
desideratum:desiderata labium:labia atrium:atria ileum:ilea diverticulum:diverticula
mycelium:mycelia inoculum:inocula

criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra tetrahedron:tetrahedra octahedron:octahedra
dodecahedron:dodecahedra icosahedron:icosahedra mitochondrion:mitochondria
ganglion:ganglia noumenon:noumena

axis:axes analysis:analyses basis:bases crisis:crises diagnosis:diagnoses
thesis:theses hypothesis:hypotheses parenthesis:parentheses synthesis:syntheses
synopsis:synopses ellipsis:ellipses oasis:oases nemesis:nemeses testis:testes
prosthesis:prostheses metamorphosis:metamorphoses antithesis:antitheses
prognosis:prognoses neurosis:neuroses psychosis:psychoses catharsis:catharses
paralysis:paralyses emphasis:emphases periphrasis:periphrases amanuensis:amanuenses
iris:irises

index:indexes appendix:appendices matrix:matrices vertex:vertices vortex:vortices
apex:apexes cortex:cortices codex:codices helix:helices radix:radices
cervix:cervices calyx:calyces larynx:larynges pharynx:pharynges phalanx:phalanges
sphinx:sphinxes murex:murices

stigma:stigmata schema:schemata stoma:stomata lemma:lemmas
seraph:seraphim cherub:cherubim kibbutz:kibbutzim
libretto:libretti paparazzo:paparazzi graffito:graffiti virtuoso:virtuosos
tempo:tempos
beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux plateau:plateaus
gateau:gateaux trousseau:trousseaux
monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
corps:corps

quiz:quizzes whiz:whizzes fez:fezzes gas:gases yes:yeses bus:buses plus:pluses
pus:puses lens:lenses

passerby:passersby looker-on:lookers-on hanger-on:hangers-on runner-up:runners-up
passer-by:passers-by
court-martial:courts-martial attorney-general:attorneys-general
notary-public:notaries-public poet-laureate:poets-laureate
""")

# Same form in the plural.
_UNCHANGED = set("""
sheep deer fish moose bison elk swine cod trout salmon pike carp bass halibut mackerel
haddock tuna squid shrimp plankton krill offspring series species means headquarters
barracks crossroads gallows aircraft spacecraft hovercraft watercraft craft hertz
chassis debris rendezvous faux-pas patois bourgeois apropos samurai sushi
chinese japanese portuguese swiss vietnamese lebanese maltese sudanese burmese
scissors trousers pants jeans shorts pliers tongs tweezers binoculars goggles
pajamas pyjamas clothes pincers shears spectacles thanks
information equipment rice money furniture advice luggage baggage knowledge
news mathematics physics economics measles mumps rabies diabetes
reindeer grouse quail mullet flounder sturgeon mahimahi wildebeest
""".split())

# Compounds of these take the same irregular ending.
_SUFFIXES = [
    # (suffix, plural, words that merely happen to end that way)
    ("woman", "women", ()),
    ("man", "men", (
        "human", "german", "roman", "norman", "shaman", "talisman", "caiman", "cayman",
        "ottoman", "walkman", "pitman", "atman", "dragoman", "firman", "hetman",
        "leman", "brahman", "ataman", "desman", "liman", "pullman",
        "prehuman", "subhuman", "superhuman", "nonhuman", "inhuman", "mussulman",
        "turkoman", "hanuman")),
    ("child", "children", ()),
    ("tooth", "teeth", ()),
    ("foot", "feet", ("bigfoot",)),
    ("goose", "geese", ("mongoose",)),
    ("mouse", "mice", ()),
    ("louse", "lice", ("blouse",)),
    ("person", "people", ()),
    ("fish", "fish", ()),
    ("sheep", "sheep", ()),
    ("deer", "deer", ()),
    ("craft", "craft", ("handicraft", "witchcraft")),
    ("works", "works", ()),
    ("wife", "wives", ()),
    ("knife", "knives", ()),
    ("life", "lives", ()),
    ("leaf", "leaves", ()),
    ("loaf", "loaves", ()),
    ("thief", "thieves", ()),
    ("shelf", "shelves", ()),
    ("half", "halves", ()),
    ("wolf", "wolves", ()),
    ("calf", "calves", ()),
    ("scarf", "scarves", ()),
]

# -f / -fe words that change to -ves (others just add -s).
_VES = _pairs("""
calf:calves elf:elves self:selves scarf:scarves hoof:hooves
ourself:ourselves yourself:yourselves himself:themselves herself:themselves
""")

# -o words that take -es (most just take -s).
_O_ES = set("""
hero superhero antihero potato tomato echo veto torpedo embargo mosquito buffalo
volcano tornado domino go no mango cargo motto desperado innuendo bingo
dingo  outgo undergo forgo
""".split())

# -ch pronounced /k/: add only -s.
_HARD_CH = set("""
stomach epoch monarch patriarch matriarch oligarch anarch hierarch tetrarch
loch conch eunuch psych triptych diptych mach
""".split())

# Heads of compounds such as "mother-in-law" or "man-of-war".
_LINK = re.compile(r"^(.+?)([- ])((?:in|of|at|on|to|de|en|a|au|aux)(?:[- ]).+)$")
_HEADS_AFTER = re.compile(r"^(.+?)([- ])(general|martial|elect|royal)$")


def pluralize(word):
    """Return the plural of an English singular noun given in lower case."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word
    if word in _VES:
        return _VES[word]

    # Compounds: pluralize the head noun.
    m = _LINK.match(word)
    if m:
        return pluralize(m.group(1)) + m.group(2) + m.group(3)
    m = _HEADS_AFTER.match(word)
    if m and m.group(1) not in ("major", "lieutenant", "brigadier"):
        return pluralize(m.group(1)) + m.group(2) + m.group(3)
    m = re.match(r"^(.*[- ])([^- ]+)$", word)
    if m:
        return m.group(1) + pluralize(m.group(2))

    for suffix, plural, exceptions in _SUFFIXES:
        if word.endswith(suffix) and word not in exceptions:
            return word[:-len(suffix)] + plural

    # Greek -sis -> -ses; -itis -> -itises.
    if word.endswith(("sis", "xis")) and len(word) > 4:
        return word[:-2] + "es"

    # "-quiz" and similar doubling.
    if word.endswith("quiz"):
        return word + "zes"

    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"

    if word.endswith("y"):
        # consonant + y, or "-quy"
        if len(word) > 1 and (word[-2] not in "aeiou" or word.endswith("quy")):
            return word[:-1] + "ies"
        return word + "s"

    if word.endswith("o"):
        return word + ("es" if word in _O_ES else "s")

    return word + "s"
