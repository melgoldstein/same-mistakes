"""English noun pluralization (singular, lower case -> plural)."""

import re


def _pairs(text):
    """Parse 'singular:plural' tokens."""
    return dict(token.split(":") for token in text.split())


# Whole-word irregulars.
_IRREGULAR = _pairs("""
i:we me:us he:they she:they it:they this:these that:those
a:as an:ans is:ises was:wases his:hises yes:yeses
person:people child:children ox:oxen die:dice brother:brothers
man:men human:humans
foot:feet tooth:teeth goose:geese mouse:mice louse:lice
penny:pennies quiz:quizzes fez:fezzes whiz:whizzes gas:gases bus:buses
plus:pluses pus:puses
sis:sises

leaf:leaves loaf:loaves thief:thieves sheaf:sheaves calf:calves half:halves
elf:elves self:selves shelf:shelves wolf:wolves life:lives knife:knives
wife:wives scarf:scarves hoof:hooves

echo:echoes hero:heroes potato:potatoes tomato:tomatoes torpedo:torpedoes
veto:vetoes embargo:embargoes mosquito:mosquitoes volcano:volcanoes
tornado:tornadoes buffalo:buffaloes domino:dominoes mango:mangoes
go:goes no:noes do:dos cargo:cargoes desperado:desperadoes
innuendo:innuendoes motto:mottoes dingo:dingoes
bingo:bingos superhero:superheroes antihero:antiheroes

cactus:cacti fungus:fungi nucleus:nuclei syllabus:syllabi stimulus:stimuli
alumnus:alumni bacillus:bacilli radius:radii focus:foci locus:loci
terminus:termini bronchus:bronchi thesaurus:thesauri calculus:calculi
tumulus:tumuli sarcophagus:sarcophagi esophagus:esophagi
oesophagus:oesophagi homunculus:homunculi annulus:annuli cumulus:cumuli
stratus:strati nimbus:nimbi meniscus:menisci magus:magi uterus:uteri
thrombus:thrombi embolus:emboli gladiolus:gladioli narcissus:narcissi
modulus:moduli villus:villi coccus:cocci glomerulus:glomeruli
corpus:corpora genus:genera opus:opuses viscus:viscera

alumna:alumnae larva:larvae vertebra:vertebrae pupa:pupae alga:algae
nebula:nebulae supernova:supernovae antenna:antennae formula:formulas
persona:personas vita:vitae patella:patellae scapula:scapulae
tibia:tibiae fibula:fibulae ulna:ulnae aorta:aortas hypha:hyphae
exuvia:exuviae minutia:minutiae amoeba:amoebae lacuna:lacunae
papilla:papillae trachea:tracheae bursa:bursae medulla:medullae

bacterium:bacteria datum:data curriculum:curricula memorandum:memoranda
millennium:millennia addendum:addenda erratum:errata ovum:ova
stratum:strata medium:media spectrum:spectra symposium:symposia
quantum:quanta corrigendum:corrigenda desideratum:desiderata
septum:septa atrium:atria labium:labia cilium:cilia flagellum:flagella
mycelium:mycelia inoculum:inocula ileum:ilea ischium:ischia
sacrum:sacra cerebellum:cerebella diverticulum:diverticula
epithelium:epithelia endothelium:endothelia phylum:phyla ostium:ostia scriptorium:scriptoria

criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra tetrahedron:tetrahedra octahedron:octahedra
dodecahedron:dodecahedra icosahedron:icosahedra ganglion:ganglia
mitochondrion:mitochondria prolegomenon:prolegomena noumenon:noumena

index:indices appendix:appendices matrix:matrices vertex:vertices
vortex:vortices apex:apexes codex:codices cortex:cortices helix:helices
cervix:cervices radix:radices latex:latices murex:murices
simplex:simplices calyx:calyces larynx:larynges pharynx:pharynges
phalanx:phalanges sphinx:sphinxes thorax:thoraxes

axis:axes testis:testes pelvis:pelvises penis:penises
iris:irises clitoris:clitorises glottis:glottises epiglottis:epiglottises
metropolis:metropolises chassis:chassis

schema:schemata stigma:stigmata stoma:stomata lemma:lemmas
seraph:seraphim cherub:cherubim kibbutz:kibbutzim goy:goyim
tableau:tableaux beau:beaux bureau:bureaus chateau:chateaux
plateau:plateaus gateau:gateaux trousseau:trousseaux bijou:bijoux

monsieur:messieurs madame:mesdames madam:madams
mademoiselle:mesdemoiselles
virtuoso:virtuosos libretto:libretti paparazzo:paparazzi
graffito:graffiti

runner-up:runners-up passerby:passersby passer-by:passers-by
looker-on:lookers-on hanger-on:hangers-on onlooker:onlookers
court-martial:courts-martial man-of-war:men-of-war
jack-in-the-box:jack-in-the-boxes
forget-me-not:forget-me-nots
will-o'-the-wisp:will-o'-the-wisps
still-life:still-lifes lowlife:lowlifes
manservant:menservants woman-servant:women-servants
talisman:talismans
""")

# Nouns whose plural is the same as the singular.
_SAME = set("""
sheep deer fish moose swine bison salmon trout cod pike carp tuna mackerel
halibut haddock herring elk caribou reindeer squid shrimp aircraft
spacecraft watercraft hovercraft craft series species means offspring
headquarters crossroads gallows barracks scissors trousers pants jeans
pliers shears tweezers binoculars goggles news mathematics physics
economics politics athletics gymnastics measles mumps rabies shingles
diabetes corps chassis debris rendezvous faux-pas pas precis chamois
equipment information rice furniture luggage baggage software hardware
firmware middleware malware shareware freeware feedback advice
knowledge homework traffic money evidence sushi samurai ninja yen yuan
won baht ringgit rand kine grouse quail mahimahi bream flounder
sturgeon whitefish swordfish catfish starfish jellyfish shellfish
blowfish cuttlefish goldfish monkfish dogfish crayfish bass perch
buckshot police cattle clothes thanks dozen innings
chinese japanese portuguese vietnamese lebanese sudanese maltese
siamese burmese swiss sioux iroquois apropos insignia
biceps triceps quadriceps forceps gasworks ironworks waterworks
steelworks works kudos ethics acoustics aerobics genetics linguistics
tennis bourgeois faux patois
logistics optics robotics statistics tactics electronics
""".split())

# Compound endings that keep the same form (e.g. 'blackfish', 'reindeer').
_SAME_SUFFIX = ("fish", "sheep", "deer", "craft", "works")
_SAME_SUFFIX_EXCEPT = {"selfish"}

# Words ending in -man that just add -s.
_MAN_REGULAR = set("""
human german roman shaman talisman ottoman caiman cayman dragoman walkman
pitman atman brahman doberman leman hetman firman ataman cumin
superhuman subhuman nonhuman prehuman inhuman norman burman
pullman boche liman desman ceriman
""".split())

# -ch pronounced /k/ takes -s.
_HARD_CH = set("""
stomach epoch monarch patriarch matriarch oligarch anarch tetrarch
hierarch autarch heptarch loch conch eunuch triptych
diptych polyptych psych mach lich pibroch sassenach
""".split())

# -f / -fe compounds that change to -ves (matched as endings).
_VES_SUFFIX = ("knife", "wife", "life", "leaf", "loaf", "half", "shelf",
               "wolf", "thief", "calf", "self", "elf")
# Words that merely end in one of those strings.
_F_REGULAR = {"pelf", "delf"}

# -o words that take -es, including compounds.
_OES_SUFFIX = ("potato", "tomato", "hero", "volcano", "tornado", "mosquito",
               "buffalo", "torpedo", "domino", "mango", "echo", "cargo")

# -man compounds are regular; -goose/-tooth/-foot/-mouse compounds change.
_COMPOUND = (("woman", "women"), ("man", "men"), ("tooth", "teeth"),
             ("goose", "geese"), ("mouse", "mice"), ("louse", "lice"),
             ("foot", "feet"), ("child", "children"))
_COMPOUND_REGULAR = {"mongoose": "mongooses", "tenderfoot": "tenderfoots",
                     "bigfoot": "bigfoots", "blouse": "blouses",
                     "flouse": "flouses"}

# Heads of phrases such as 'attorney general' or 'mother-in-law'.
_POSTPOSITIVE = {"general": {"attorney", "secretary", "postmaster", "surgeon",
                             "solicitor", "consul", "inspector", "director",
                             "paymaster", "quartermaster", "comptroller"},
                 "martial": {"court"},
                 "laureate": {"poet"},
                 "public": {"notary"},
                 "apparent": {"heir"},
                 "presumptive": {"heir"},
                 "elect": set()}
_PREPOSITIONS = ("-in-", "-of-", "-at-", "-on-", "-de-", "-en-",
                 " in ", " of ", " at ", " on ", " de ", " en ")


def _phrase(word):
    """Handle multiword and hyphenated nouns, or return None."""
    for prep in _PREPOSITIONS:
        if prep in word:
            head, rest = word.split(prep, 1)
            return pluralize(head) + prep + rest
    parts = re.split(r"([ -])", word)
    first, last = parts[0], parts[-1]
    if last == "law" or (len(parts) == 3 and last in ("elect", "by", "on")
                         and first.endswith(("er", "ident", "or"))):
        return pluralize(first) + "".join(parts[1:])
    if len(parts) == 3 and first in _POSTPOSITIVE.get(last, ()):
        return pluralize(first) + parts[1] + last
    if last in ("up", "in", "out", "off", "over", "back", "down", "away"):
        # 'runner-up' -> 'runners-up', but 'check-in' -> 'check-ins'.
        if len(parts) == 3 and first.endswith("er"):
            return pluralize(first) + parts[1] + last
        return word + "s"
    return "".join(parts[:-1]) + pluralize(last)


def pluralize(word):
    """Return the plural of an English singular noun given in lower case."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _SAME:
        return word
    if word == "still life":
        return "still lifes"
    if " " in word or "-" in word:
        return _phrase(word)

    # Letters, numbers and abbreviations.
    if len(word) == 1:
        return word + "'s"
    if word.endswith("."):
        return word[:-1] + "s."

    if word in _COMPOUND_REGULAR:
        return _COMPOUND_REGULAR[word]
    if word.endswith(_SAME_SUFFIX) and word not in _SAME_SUFFIX_EXCEPT:
        return word
    if word.endswith("man") and word in _MAN_REGULAR:
        return word + "s"
    for singular, plural in _COMPOUND:
        if word.endswith(singular):
            return word[:-len(singular)] + plural
    if word == "chairperson":
        return "chairpersons"
    if word.endswith("person"):
        return word[:-6] + "people"

    if word.endswith(_VES_SUFFIX) and word not in _F_REGULAR:
        if word.endswith("fe"):
            return word[:-2] + "ves"
        return word[:-1] + "ves"
    if word.endswith(_OES_SUFFIX):
        return word + "es"
    if word.endswith("ful"):
        return word + "s"

    # Greek and Latin endings.
    if word.endswith("sis"):
        return word[:-2] + "es"          # analysis, crisis, thesis
    if word.endswith("xis"):
        return word[:-2] + "es"          # praxis, taxis
    if word.endswith("itis"):
        return word[:-4] + "itides" if word == "arthritis" else word + "es"
    if word.endswith("trix") and len(word) > 5:
        return word[:-1] + "ces"         # executrix, dominatrix
    if word.endswith(("ococcus", "bacillus")):
        return word[:-2] + "i"

    if word.endswith("z"):
        if re.search(r"(^|[^aeiou])[aeiou]z$", word) and len(word) <= 4:
            return word + "zes"
        return word + "es"
    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith(("s", "x", "sh")):
        return word + "es"
    if word.endswith("y"):
        if len(word) > 1 and (word[-2] not in "aeiou" or word.endswith("quy")):
            return word[:-1] + "ies"
        return word + "s"
    return word + "s"
