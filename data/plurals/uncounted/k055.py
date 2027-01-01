"""Pluralize English nouns given in the singular, in lower case."""

import re

__all__ = ["pluralize"]


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Whole words whose plural follows no usable rule.
_IRREGULAR = _pairs("""
person:people human:humans ox:oxen child:children brainchild:brainchildren
die:dice pence:pence penny:pennies quiz:quizzes whiz:whizzes fez:fezzes
gas:gases yes:yeses bus:buses plus:pluses minus:minuses
foot:feet tooth:teeth goose:geese mouse:mice louse:lice
man:men woman:women
this:these that:those myself:ourselves yourself:yourselves
himself:themselves herself:themselves itself:themselves
behalf:behalfs lowlife:lowlifes still-life:still-lifes
bigfoot:bigfoots tenderfoot:tenderfoots sabertooth:sabertooths
salesperson:salespeople he:they she:they it:they i:we
criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra
datum:data bacterium:bacteria erratum:errata ovum:ova
addendum:addenda corrigendum:corrigenda desideratum:desiderata
stratum:strata substratum:substrata septum:septa atrium:atria
labium:labia cilium:cilia flagellum:flagella
medium:media spectrum:spectra curriculum:curricula memorandum:memoranda
millennium:millennia
alumnus:alumni alumna:alumnae alga:algae larva:larvae pupa:pupae
vertebra:vertebrae nebula:nebulae antenna:antennae supernova:supernovae
persona:personas formula:formulas
cactus:cacti fungus:fungi nucleus:nuclei radius:radii stimulus:stimuli
syllabus:syllabi bacillus:bacilli locus:loci focus:foci terminus:termini
bronchus:bronchi alveolus:alveoli thesaurus:thesauri
magus:magi
genus:genera opus:opuses corpus:corpora viscus:viscera
index:indices appendix:appendices matrix:matrices vertex:vertices
vortex:vortices apex:apexes codex:codices cortex:cortices
helix:helices cervix:cervices
axis:axes testis:testes pelvis:pelvises iris:irises
larynx:larynges pharynx:pharynges phalanx:phalanges
schema:schemata stigma:stigmata stoma:stomata
cherub:cherubim seraph:seraphim kibbutz:kibbutzim
tableau:tableaux beau:beaux chateau:chateaux plateau:plateaus
bureau:bureaus trousseau:trousseaux
corps:corps madame:mesdames monsieur:messieurs
mr:messrs
graffito:graffiti paparazzo:paparazzi
passerby:passersby looker-on:lookers-on hanger-on:hangers-on
runner-up:runners-up passer-by:passers-by
court-martial:courts-martial attorney-general:attorneys-general
notary-public:notaries-public poet-laureate:poets-laureate
jack-in-the-box:jack-in-the-boxes forget-me-not:forget-me-nots
will-o'-the-wisp:will-o'-the-wisps
""")

# Same form in singular and plural, including mass nouns.
_UNCHANGED = set("""
sheep deer fish moose swine bison salmon trout cod pike carp halibut
mackerel tuna elk caribou reindeer shrimp squid aircraft watercraft
spacecraft hovercraft series species means headquarters barracks crossroads
gallows offspring chassis debris rendezvous bourgeois faux-pas patois
information equipment furniture rice money news advice knowledge luggage
baggage homework research evidence traffic software hardware firmware
middleware malware feedback jewelry jewellery machinery scenery
wildlife mathematics physics economics politics athletics gymnastics
measles mumps rabies diabetes scissors pliers tweezers trousers
pants jeans shorts pajamas pyjamas binoculars tongs clothes thanks
police cattle poultry sushi bedouin swiss japanese chinese portuguese
vietnamese lebanese sudanese maltese samurai kudos
""".split())

# Words that keep their form also as the last part of a compound.
_UNCHANGED_TAILS = (
    "sheep", "deer", "fish", "craft", "ware", "works", "series", "species",
)

# Look like compounds of "fish", "ware" etc. but are ordinary nouns.
_NOT_UNCHANGED = set("craft handicraft aware".split())

# Words ending in -man that are not compounds of "man".
_MAN_S = set("""
human german roman shaman talisman ottoman caiman cayman walkman pitman
dragoman doberman norman brahman leman hetman atman ataman firman
desman
""".split())

_CH_HARD = set("""
stomach monarch patriarch matriarch oligarch anarch epoch eunuch loch
tech conch hierarch tetrarch heptarch exarch pibroch sassenach
""".split())

_F_TO_VES = set("""
calf half elf self shelf wolf leaf loaf thief sheaf knife life wife midwife
""".split())
# Compound tails that change f to v (bookshelf, penknife, werewolf).
_VES_TAILS = (
    "shelf", "knife", "wife", "life", "wolf", "leaf", "loaf", "calf",
    "half", "thief", "self",
)

_O_ES = set("""
potato tomato hero echo veto torpedo embargo mosquito buffalo domino
volcano tornado cargo mango motto go no undergo outgo forego
desperado innuendo superhero antihero tally-ho
""".split())
_O_ES_TAILS = ("potato", "tomato", "hero")

# Heads of hyphenated or spaced compounds that take the plural themselves.
_HEADS = set("""
mother father sister brother son daughter man woman editor commander
secretary aide maid lady knight hanger looker passer runner
""".split())
_LINKS = set("in of at on to de a la en".split())


def _regular(word):
    if re.search(r"(s|x|z|ch|sh)$", word):
        return word + "es"
    if re.search(r"([^aeiou]|qu)y$", word):
        return word[:-1] + "ies"
    return word + "s"


def pluralize(word):
    """Return the plural of the English singular noun *word*."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word

    # Compounds written with hyphens or spaces.
    parts = re.split(r"([- ])", word)
    if len(parts) > 1 and parts[0] and parts[-1]:
        words = parts[::2]
        head_first = len(words) > 2 and words[1] in _LINKS
        head_first = head_first or words[-1] in ("general", "elect", "law")
        if head_first or (len(words) == 2 and words[0] in _HEADS
                          and words[1] in ("on", "by", "up")):
            parts[0] = pluralize(parts[0])
        else:
            parts[-1] = pluralize(parts[-1])
        return "".join(parts)

    # Letters, digits and abbreviations.
    if len(word) == 1:
        return word + "'s" if word.isalpha() else word + "s"

    if word not in _NOT_UNCHANGED and any(
            word.endswith(t) and len(word) > len(t) + 1
            for t in _UNCHANGED_TAILS):
        return word

    # man -> men
    if word.endswith("man"):
        if word in _MAN_S or word.endswith("human"):
            return word + "s"
        return word[:-3] + "men"
    if word.endswith("person"):
        return word + "s"
    if word.endswith(("child", "grandchild")):
        return word + "ren"
    for tail, plural in (("foot", "feet"), ("tooth", "teeth"),
                         ("goose", "geese")):
        if word.endswith(tail) and word != "mongoose":
            return word[:-len(tail)] + plural
    if word.endswith(("mouse", "woodlouse")):
        return word[:-4] + "ice"

    # f / fe -> ves
    if word in _F_TO_VES or any(word.endswith(t) for t in _VES_TAILS):
        if word.endswith("fe"):
            return word[:-2] + "ves"
        return word[:-1] + "ves"

    if word.endswith("o"):
        if word in _O_ES or word.endswith(_O_ES_TAILS):
            return word + "es"
        return word + "s"

    # Greek -sis / -xis: analysis -> analyses. Other -is words add -es.
    if word.endswith(("sis", "xis")):
        return word[:-2] + "es"

    if word.endswith("ch") and word in _CH_HARD:
        return word + "s"

    return _regular(word)
