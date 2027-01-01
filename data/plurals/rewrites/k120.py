"""Plural forms of English nouns."""

__all__ = ["pluralize"]


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Whole-word irregular plurals.
_IRREGULAR = _pairs("""
man:men woman:women child:children person:people foot:feet tooth:teeth
goose:geese mouse:mice louse:lice ox:oxen die:dice penny:pennies
brother:brothers sheriff:sheriffs
quiz:quizzes whiz:whizzes fez:fezzes gas:gases yes:yeses bus:buses
plus:pluses pus:puses

leaf:leaves loaf:loaves thief:thieves wolf:wolves half:halves calf:calves
self:selves shelf:shelves elf:elves knife:knives life:lives wife:wives
midwife:midwives sheaf:sheaves scarf:scarves hoof:hooves

hero:heroes potato:potatoes tomato:tomatoes echo:echoes veto:vetoes
embargo:embargoes torpedo:torpedoes mosquito:mosquitoes buffalo:buffaloes
volcano:volcanoes tornado:tornadoes cargo:cargoes domino:dominoes
go:goes no:noes mango:mangoes innuendo:innuendos desperado:desperadoes
superhero:superheroes antihero:antiheroes

cactus:cacti fungus:fungi nucleus:nuclei radius:radii stimulus:stimuli
syllabus:syllabi alumnus:alumni bacillus:bacilli locus:loci focus:foci
terminus:termini bronchus:bronchi thesaurus:thesauri calculus:calculi
tumulus:tumuli sarcophagus:sarcophagi oesophagus:oesophagi
esophagus:esophagi meniscus:menisci embolus:emboli thrombus:thrombi
villus:villi alveolus:alveoli gladiolus:gladioli magus:magi uterus:uteri
coccus:cocci streptococcus:streptococci staphylococcus:staphylococci
homunculus:homunculi narcissus:narcissi
genus:genera opus:opuses corpus:corpora viscus:viscera

alumna:alumnae larva:larvae pupa:pupae alga:algae vertebra:vertebrae
antenna:antennae nebula:nebulae supernova:supernovae amoeba:amoebae
persona:personas formula:formulas lacuna:lacunae papilla:papillae
patella:patellae scapula:scapulae tibia:tibiae fibula:fibulae
ulna:ulnae aorta:aortas hypha:hyphae exuvia:exuviae

bacterium:bacteria datum:data medium:media curriculum:curricula
memorandum:memoranda millennium:millennia stratum:strata ovum:ova
addendum:addenda erratum:errata corrigendum:corrigenda
desideratum:desiderata spectrum:spectra quantum:quanta symposium:symposia
septum:septa labium:labia cilium:cilia flagellum:flagella
atrium:atria phylum:phyla rostrum:rostra
effluvium:effluvia minutia:minutiae

criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra ganglion:ganglia mitochondrion:mitochondria
noumenon:noumena organon:organa prolegomenon:prolegomena

index:indices appendix:appendices matrix:matrices vertex:vertices
vortex:vortices apex:apexes codex:codices cortex:cortices
latex:latices helix:helices cervix:cervices radix:radices
calyx:calyces larynx:larynges pharynx:pharynges phalanx:phalanges
sphinx:sphinxes thorax:thoraxes

axis:axes basis:bases crisis:crises oasis:oases iris:irises
analysis:analyses thesis:theses testis:testes penis:penises
pelvis:pelvises metropolis:metropolises

stigma:stigmas schema:schemata stoma:stomata lemma:lemmas

cherub:cherubim seraph:seraphim kibbutz:kibbutzim
libretto:libretti graffito:graffiti paparazzo:paparazzi
tempo:tempos virtuoso:virtuosos
beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux
plateau:plateaus gateau:gateaux trousseau:trousseaux
monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles

stomach:stomachs epoch:epochs monarch:monarchs patriarch:patriarchs
matriarch:matriarchs oligarch:oligarchs anarch:anarchs loch:lochs
eunuch:eunuchs conch:conchs tech:techs triptych:triptychs
matriarch:matriarchs

mongoose:mongooses walkman:walkmans lowlife:lowlifes still-life:still-lifes
sabretooth:sabretooths sabertooth:sabertooths aviatrix:aviatrices
dominatrix:dominatrices executrix:executrices
jack-in-the-box:jack-in-the-boxes two-by-four:two-by-fours
will-o'-the-wisp:will-o'-the-wisps
""")

# Nouns whose plural equals the singular.
_UNCHANGED = set("""
sheep deer fish moose swine bison elk salmon trout cod pike carp halibut
mackerel tuna shrimp squid offspring species series aircraft spacecraft
hovercraft watercraft craft means headquarters crossroads barracks gallows
scissors trousers pants jeans shorts pajamas pyjamas tweezers pliers
binoculars glasses spectacles clothes news mathematics physics economics
politics ethics athletics gymnastics measles mumps rabies diabetes
rhinoceros chassis corps debris rendezvous faux bourgeois patois
information equipment rice furniture luggage baggage software hardware
firmware middleware feedback advice knowledge homework evidence sushi
chinese japanese portuguese vietnamese lebanese swiss sudanese maltese
burmese sioux samurai yen yuan won baht rand
grouse quail reindeer wildebeest hake haddock flounder plankton krill
mullet bream perch sturgeon whitefish shellfish
""".split())

# Endings that keep their form in compounds (e.g. "swordfish", "reindeer").
_UNCHANGED_SUFFIXES = (
    "fish", "sheep", "deer", "craft", "works", "series", "species",
    "ware", "moose",
)
# "-ware" and "-works" words that are ordinary countable nouns.
_UNCHANGED_SUFFIX_EXCEPTIONS = set("beware aware".split())

# Words ending in "man" that simply add "s".
_MAN_REGULAR = set("""
human german roman shaman talisman ottoman caiman cayman walkman pitman
leman atman hetman ataman brahman norman mussulman firman doberman pullman
""".split())

# Compounds that take an irregular ending.
_COMPOUND_ENDINGS = (
    ("woman", "women"), ("man", "men"), ("child", "children"),
    ("tooth", "teeth"), ("foot", "feet"), ("goose", "geese"),
    ("mouse", "mice"), ("louse", "lice"), ("knife", "knives"),
    ("wife", "wives"), ("life", "lives"), ("leaf", "leaves"),
    ("loaf", "loaves"), ("shelf", "shelves"), ("half", "halves"),
    ("wolf", "wolves"), ("thief", "thieves"), ("person", "people"),
)

# "-ch" words pronounced with a "k" sound take only "s".
# (Words ending in "-o" take "s" unless listed as irregular above.)
_HARD_CH_SUFFIXES = ("stomach", "monarch", "epoch", "tech", "loch")

# Head word comes first in these compounds.
_HEAD_FIRST_TAILS = (
    "general", "martial", "laureate", "elect", "emeritus",
)
_PARTICLES = set("in of by on at to de du en a la le up off out".split())


def pluralize(word):
    """Return the plural of a singular, lower-case English noun."""
    if not word:
        return word
    if word == "still life":
        return "still lifes"
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word
    if " " in word or "-" in word:
        return _compound(word)
    return _single(word)


def _compound(word):
    sep = "-" if "-" in word else " "
    parts = word.split(sep)
    if len(parts) > 1 and all(parts):
        # mother-in-law, editor-in-chief, man-of-war, passer-by
        for i in range(1, len(parts)):
            if parts[i] in _PARTICLES:
                # "break-in", "grown-up": the particle is last.
                if i == len(parts) - 1 and not parts[i - 1].endswith(
                        ("er", "or")):
                    break
                parts[i - 1] = pluralize(parts[i - 1])
                return sep.join(parts)
        if parts[-1] in _HEAD_FIRST_TAILS:
            parts[0] = pluralize(parts[0])
            return sep.join(parts)
        parts[-1] = pluralize(parts[-1])
        return sep.join(parts)
    return _single(word)


def _single(word):
    if word.endswith(_UNCHANGED_SUFFIXES) \
            and word not in _UNCHANGED_SUFFIX_EXCEPTIONS:
        return word

    for ending, plural in _COMPOUND_ENDINGS:
        if word.endswith(ending) and len(word) > len(ending):
            if ending == "man" and word in _MAN_REGULAR:
                break
            return word[:-len(ending)] + plural

    # Greek "-sis" -> "-ses" (diagnosis, hypothesis, parenthesis).
    if word.endswith(("sis", "xis")):
        return word[:-2] + "es"
    if word.endswith(("ch", "sh", "s", "x", "z")):
        if word.endswith(_HARD_CH_SUFFIXES):
            return word + "s"
        return word + "es"

    if word.endswith("y"):
        if len(word) > 1 and (word[-2] not in "aeiou"
                              or word.endswith("quy")):
            return word[:-1] + "ies"
        return word + "s"

    return word + "s"
