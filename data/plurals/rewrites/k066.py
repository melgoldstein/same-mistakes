"""Plural forms of English nouns.

pluralize(word) takes a singular noun in lower case and returns its plural.
Where English allows two plurals, the one more usual in general writing is
returned.  Lookup order: compounds, whole-word tables, compound endings,
spelling rules.
"""
import re

__all__ = ["pluralize"]


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Words whose plural cannot be derived from their spelling.
_IRREGULAR = _pairs("""
    man:men woman:women child:children person:people foot:feet tooth:teeth
    goose:geese mouse:mice louse:lice ox:oxen die:dice brother:brothers
    penny:pennies quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes
    gas:gases yes:yeses pus:puses by:bys

    axis:axes testis:testes praxis:praxes

    index:indices appendix:appendices matrix:matrices vertex:vertices
    vortex:vortices apex:apices cortex:cortices codex:codices helix:helices
    radix:radices cervix:cervices calyx:calyces latex:latices
    simplex:simplices

    criterion:criteria phenomenon:phenomena automaton:automata
    polyhedron:polyhedra tetrahedron:tetrahedra

    stigma:stigmata stoma:stomata lemma:lemmas

    genus:genera opus:opera corpus:corpora viscus:viscera

    cherub:cherubim seraph:seraphim kibbutz:kibbutzim
    beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux
    château:châteaux plateau:plateaus trousseau:trousseaux
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    mr:messrs mrs:mesdames
    paparazzo:paparazzi graffito:graffiti virtuoso:virtuosos
""")

# Latin and Greek loans, grouped by how the ending changes.
_US_TO_I = _words("""
    alumnus bacillus bronchus cactus calculus coccus colossus fungus locus
    nimbus nucleus radius stimulus stylus syllabus terminus thesaurus
    cumulus stratus tumulus uterus oesophagus esophagus sarcophagus
    meniscus thrombus embolus gladiolus narcissus hippocampus annulus
    modulus streptococcus staphylococcus pneumococcus magus
""")
_UM_TO_A = _words("""
    addendum agendum bacterium corrigendum curriculum datum desideratum
    erratum memorandum millennium ovum stratum substratum symposium
    spectrum quantum maximum minimum optimum extremum continuum effluvium
    septum atrium cranium epithelium endothelium mycelium diverticulum
    acetabulum labium scriptorium sanatorium
""")
_A_TO_AE = _words("""
    alga alumna larva pupa vertebra nebula antenna patella 
    fibula scapula amoeba papilla axilla lamina
    exuvia hypha seta vulva bursa fossa conjunctiva sequela
    supernova nova 
""")

# Nouns that are the same in both numbers, or have no everyday plural.
_UNCHANGED = _words("""
    sheep deer moose bison swine fish salmon trout cod pike bream carp
    halibut mackerel tuna shrimp squid elk reindeer caribou grouse quail
    mullet
    series species means headquarters crossroads barracks gallows innings
    shambles corps chassis debris rendezvous faux-pas patois bourgeois
    apropos

    aircraft spacecraft hovercraft watercraft offspring counsel

    chinese japanese portuguese vietnamese lebanese sudanese maltese
    burmese nepalese senegalese congolese swiss sioux iroquois

    equipment information money rice furniture luggage baggage advice
    knowledge homework housework research evidence software hardware
    firmware feedback traffic scenery machinery jewellery jewelry
    clothing bedding livestock wildlife poultry cattle police
    music mathematics physics economics politics news measles mumps
    diabetes rabies scabies herpes billiards

    jeans trousers pants shorts scissors pliers tweezers binoculars
    pyjamas pajamas tongs shears goggles spectacles
""")

# Endings that keep their meaning inside longer words: "grandchild",
# "snowman", "bookshelf".  Each maps the ending of the singular to that of
# the plural.
_ENDINGS = _pairs("""
    child:children woman:women man:men person:people mouse:mice
    woodlouse:woodlice booklouse:booklice tooth:teeth foot:feet
    goose:geese

    knife:knives wife:wives life:lives leaf:leaves loaf:loaves half:halves
    calf:calves shelf:shelves self:selves wolf:wolves thief:thieves

    fish:fish sheep:sheep deer:deer craft:craft
""")

# Longer words that merely happen to end like one of the above.
_PLAIN = _words("""
    human superhuman subhuman prehuman inhuman german roman norman ottoman
    talisman shaman caiman cayman dragoman leman atman hetman brahman
    walkman pullman mongoose bigfoot tenderfoot lightfoot sabretooth
    sabertooth still-life lowlife highlife
""")

# Words in -f, -fe whose compounds do not follow (handled whole).
_F_TO_VES = _words("elf sheaf scarf hoof wharf")

_O_TAKES_ES = _words("""
    potato tomato hero superhero antihero echo veto torpedo embargo cargo
    mosquito buffalo volcano tornado domino go mango innuendo
    desperado bingo dingo no
""")

# "ch" pronounced as k takes a bare "s".
_HARD_CH = _words("""
    stomach monarch epoch loch patriarch matriarch oligarch anarch eunuch
    conch tech hierarch heptarch tetrarch autarch exarch pibroch
    sassenach
""")

# Compounds whose first part takes the plural.
_HEAD_FIRST = re.compile(
    r"""^(?P<head>[^\s-]+)
        (?P<tail>(?:[\s-](?:in|at)[\s-]law)
               | (?:[\s-](?:of|de|du|von)[\s-].+)
               | (?:[\s-](?:in[\s-](?:chief|waiting)|(?:in|at)[\s-]arms))
               | (?:[\s-](?:general|martial|royal|laureate|emeritus))
               | (?:(?<=er)|(?<=or)|(?<=ing))-(?:by|on|up))$""",
    re.VERBOSE,
)
# These look like the pattern above but pluralize at the end.
_END_COMPOUNDS = _words("""
    jack-in-the-box jack-of-all-trades will-o'-the-wisp stick-in-the-mud
""")
# Heads that stay put: "lieutenant general" is a kind of general.
_RANKS = _words("lieutenant major brigadier")


def pluralize(word):
    """Return the plural of the English noun ``word``."""
    if not word:
        return word
    if word in _UNCHANGED:
        return word
    if word == "passerby":
        return "passersby"

    if " " in word or "-" in word:
        return _compound(word)

    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _US_TO_I:
        return word[:-2] + "i"
    if word in _UM_TO_A:
        return word[:-2] + "a"
    if word in _A_TO_AE:
        return word + "e"
    if word in _F_TO_VES:
        return word[:-1] + "ves"
    if word in _O_TAKES_ES:
        return word + "es"
    if word in _HARD_CH or word in _PLAIN:
        return word + "s"

    # Longest ending first, so that "woman" wins over "man".
    for ending in sorted(_ENDINGS, key=len, reverse=True):
        if word.endswith(ending):
            return word[:-len(ending)] + _ENDINGS[ending]

    return _by_spelling(word)


def _compound(word):
    """Pluralize a hyphenated or spaced compound."""
    if word not in _END_COMPOUNDS:
        match = _HEAD_FIRST.match(word)
        if match and match["head"] not in _RANKS:
            return pluralize(match["head"]) + match["tail"]
    if word in _PLAIN:
        return word + "s"
    start, separator, last = re.match(r"^(.*)([\s-])(.*)$", word, re.S).groups()
    return start + separator + pluralize(last)


def _by_spelling(word):
    """Apply the ordinary rules of English spelling."""
    # analysis, thesis, crisis, diagnosis, ellipsis
    if re.search(r"(?:[aeiouy]sis|[lr]sis|psis|ysis)$", word):
        return word[:-2] + "es"
    if word.endswith(("s", "x", "z", "ch", "sh")):
        return word + "es"
    # city, soliloquy; but day, key, guy
    if re.search(r"(?:[^aeiou]|qu)y$", word):
        return word[:-1] + "ies"
    return word + "s"
