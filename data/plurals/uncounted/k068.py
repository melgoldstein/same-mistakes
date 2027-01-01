"""English noun pluralization using only the standard library."""


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Whole-word irregulars (exact match only).
_IRREGULAR = _pairs("""
ox:oxen child:children person:people die:dice penny:pennies
louse:lice mouse:mice goose:geese tooth:teeth foot:feet
man:men woman:women human:humans
brother:brothers cow:cows
bigfoot:bigfoots tenderfoot:tenderfoots flatfoot:flatfoots
sabertooth:sabertooths still-life:still-lifes lowlife:lowlifes

alumnus:alumni alumna:alumnae alga:algae larva:larvae pupa:pupae
nebula:nebulae vertebra:vertebrae antenna:antennae formula:formulas
persona:personas minutia:minutiae exuvia:exuviae

stimulus:stimuli fungus:fungi nucleus:nuclei radius:radii cactus:cacti
syllabus:syllabi bacillus:bacilli locus:loci terminus:termini
bronchus:bronchi calculus:calculi thesaurus:thesauri tumulus:tumuli
homunculus:homunculi sarcophagus:sarcophagi esophagus:esophagi
oesophagus:oesophagi thrombus:thrombi embolus:emboli gladiolus:gladioli
magus:magi uterus:uteri villus:villi coccus:cocci
genus:genera corpus:corpora opus:opuses viscus:viscera

bacterium:bacteria datum:data erratum:errata ovum:ova
memorandum:memoranda addendum:addenda corrigendum:corrigenda
curriculum:curricula stratum:strata substratum:substrata
millennium:millennia spectrum:spectra quantum:quanta
phylum:phyla desideratum:desiderata agendum:agenda
atrium:atria septum:septa ileum:ilea labium:labia
cilium:cilia flagellum:flagella mycelium:mycelia
medium:media symposium:symposia

criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra noumenon:noumena organon:organa
ganglion:ganglia mitochondrion:mitochondria

index:indices appendix:appendices matrix:matrices vertex:vertices
vortex:vortices apex:apexes cortex:cortices codex:codices
helix:helices radix:radices cervix:cervices calyx:calyces
latex:latices simplex:simplices murex:murices pontifex:pontifices

axis:axes basis:bases crisis:crises analysis:analyses thesis:theses
oasis:oases testis:testes pelvis:pelvises iris:irises
penis:penises mantis:mantises

stigma:stigmata schema:schemata stoma:stomata lemma:lemmas
carcinoma:carcinomas

phalanx:phalanges larynx:larynges pharynx:pharynges meninx:meninges
coccyx:coccyges sphinx:sphinxes

libretto:libretti virtuoso:virtuosos paparazzo:paparazzi
graffito:graffiti
cherub:cherubs seraph:seraphs kibbutz:kibbutzim
beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux
plateau:plateaus trousseau:trousseaux
monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles

quiz:quizzes whiz:whizzes fez:fezzes gas:gases yes:yeses
bus:buses plus:pluses pus:puses
this:these that:those
passerby:passersby hanger-on:hangers-on looker-on:lookers-on
runner-up:runners-up passer-by:passers-by
""")

# Same form in singular and plural.
_INVARIANT = _words("""
sheep deer fish moose swine bison salmon trout cod halibut mackerel pike
carp tuna shrimp squid elk caribou reindeer antelope grouse quail
aircraft spacecraft hovercraft watercraft craft offspring series species
means headquarters crossroads barracks gallows chassis corps debris
rendezvous bourgeois patois faux pas precis
news information equipment rice money furniture luggage baggage advice
knowledge homework wildlife research software hardware feedback traffic
scissors trousers pants jeans shorts pliers tweezers binoculars
pyjamas pajamas clothes goggles spectacles
mathematics physics economics politics ethics measles mumps rabies
diabetes herpes rickets shingles
japanese chinese portuguese swiss vietnamese lebanese sudanese
maltese burmese siamese
sku insignia
""")

# Endings that make a compound invariant (starfish, reindeer, spacecraft).
_INVARIANT_SUFFIX = ("fish", "sheep", "deer", "craft", "series", "species",
                     "works", "ware", "moose", "swine", "bison", "trout",
                     "salmon")

# Compounds with these endings are regular despite the suffix above.
_SUFFIX_REGULAR = _words("selfish")

# -man words that simply take -s.
_MAN_REGULAR = _words("""
german roman human shaman talisman ottoman caiman cayman dolman
pitman walkman brahman atman hetman leman firman doberman
norman pullman
""")

# -f / -fe words that change to -ves.
_VES = _pairs("""
calf:calves half:halves elf:elves self:selves shelf:shelves leaf:leaves
loaf:loaves thief:thieves wolf:wolves life:lives knife:knives wife:wives
scarf:scarves hoof:hooves
""")
_VES_SUFFIX = ("shelf", "leaf", "loaf", "thief", "wolf", "knife", "wife",
               "life", "half", "calf", "self")

# -o words that take -es; all others take -s.
_O_ES = _words("""
hero potato tomato echo veto embargo torpedo mosquito buffalo volcano
tornado cargo domino mango motto go no do desperado innuendo
superhero antihero
dingo outgo undergo forgo lingo vertigo
""")
_O_ES_SUFFIX = ("potato", "tomato", "hero", "echo")

# -ch pronounced "k" takes -s.
_HARD_CH = _words("""
stomach monarch patriarch matriarch oligarch anarch epoch eunuch
loch conch tech psych hierarch tetrarch heptarch exarch
""")

# -is words that change to -es by suffix.
_IS_SUFFIX = ("sis", "xis")

# Head-first compounds: pluralize the first part.
_HEADS = _words("""
mother father sister brother son daughter passer hanger looker runner
editor attorney commander secretary notary surgeon postmaster
court knight man woman
""")
_PARTICLES = _words("in of at to on by up de en a au aux off out")
_POSTPOSITIVE = _words("general martial")


def _regular(word):
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"
    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if len(word) > 1 and word.endswith("y"):
        if word[-2] not in "aeiou" or word.endswith("quy"):
            return word[:-1] + "ies"
    return word + "s"


def _single(word):
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _INVARIANT:
        return word
    if word in _VES:
        return _VES[word]
    if len(word) == 1:
        return word + "'s"

    if word not in _SUFFIX_REGULAR and word.endswith(_INVARIANT_SUFFIX):
        return word

    if word.endswith("man") and word not in _MAN_REGULAR \
            and not word.endswith("human"):
        return word[:-3] + "men"
    for singular, plural in (
        ("child", "children"), ("tooth", "teeth"), ("foot", "feet"),
        ("goose", "geese"), ("mouse", "mice"), ("louse", "lice"),
        ("person", "people"),
    ):
        # "mongoose" and "blouse" are not compounds of goose / louse.
        if word.endswith(singular) and word not in ("mongoose", "blouse"):
            return word[:-len(singular)] + plural

    for suffix in _VES_SUFFIX:
        if word.endswith(suffix):
            return word[:-len(suffix)] + _VES[suffix]

    if word.endswith("sis") or word.endswith(("taxis", "praxis")):
        return word[:-2] + "es"
    if word.endswith("itis"):
        return word + "es"

    if word.endswith("o"):
        if word in _O_ES or word.endswith(_O_ES_SUFFIX):
            return word + "es"
        return word + "s"

    return _regular(word)


def pluralize(word):
    """Return the plural of an English noun given in lower-case singular."""
    if not word:
        return word
    if word in _IRREGULAR or word in _INVARIANT:
        return _single(word)

    if "-" in word or " " in word:
        sep = "-" if "-" in word else " "
        parts = word.split(sep)
        if len(parts) > 1 and all(parts):
            if (parts[1] in _PARTICLES and len(parts) > 2
                    or parts[0] in _HEADS and parts[1] in _PARTICLES
                    or parts[-1] in _POSTPOSITIVE):
                parts[0] = _single(parts[0])
            else:
                parts[-1] = pluralize(parts[-1])
            return sep.join(parts)

    return _single(word)
