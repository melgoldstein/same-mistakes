"""English noun pluralization (singular, lower case -> plural)."""


def _words(text):
    return text.split()


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Whole-word irregulars (no compound matching).
_IRREGULAR = _pairs("""
child:children person:people man:men human:humans ox:oxen
foot:feet tooth:teeth goose:geese mouse:mice louse:lice die:dice
penny:pennies quiz:quizzes whiz:whizzes fez:fezzes gas:gases
yes:yeses bus:buses plus:pluses pus:puses
brother:brothers blouse:blouses talisman:talismans pox:pox smallpox:smallpox cowpox:cowpox chickenpox:chickenpox
runner-up:runners-up hanger-up:hangers-up looker-on:lookers-on
sis:sises superhero:superheroes antihero:antiheroes

leaf:leaves loaf:loaves thief:thieves wolf:wolves calf:calves half:halves
elf:elves self:selves shelf:shelves knife:knives life:lives wife:wives
hoof:hooves scarf:scarves sheaf:sheaves

potato:potatoes tomato:tomatoes hero:heroes echo:echoes veto:vetoes
embargo:embargoes torpedo:torpedoes mosquito:mosquitoes buffalo:buffaloes
volcano:volcanoes tornado:tornadoes domino:dominoes mango:mangoes
go:goes no:noes do:dos cargo:cargoes innuendo:innuendoes desperado:desperadoes

cactus:cacti fungus:fungi nucleus:nuclei syllabus:syllabi radius:radii
stimulus:stimuli alumnus:alumni bacillus:bacilli locus:loci
terminus:termini focus:foci magus:magi
corpus:corpora genus:genera opus:opuses viscus:viscera

alumna:alumnae larva:larvae pupa:pupae alga:algae vertebra:vertebrae
nebula:nebulae antenna:antennae formula:formulas minutia:minutiae
persona:personas supernova:supernovae

datum:data bacterium:bacteria curriculum:curricula memorandum:memoranda
erratum:errata addendum:addenda stratum:strata ovum:ova millennium:millennia
spectrum:spectra symposium:symposia desideratum:desiderata
corrigendum:corrigenda quantum:quanta septum:septa labium:labia
candelabrum:candelabra

criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra

index:indices appendix:appendices matrix:matrices vertex:vertices
vortex:vortices apex:apexes codex:codices cortex:cortices helix:helices
cervix:cervices radix:radices calyx:calyces
larynx:larynges pharynx:pharynges phalanx:phalanges sphinx:sphinxes

axis:axes crisis:crises thesis:theses analysis:analyses basis:bases
diagnosis:diagnoses hypothesis:hypotheses oasis:oases parenthesis:parentheses
synopsis:synopses synthesis:syntheses ellipsis:ellipses nemesis:nemeses
prognosis:prognoses emphasis:emphases neurosis:neuroses psychosis:psychoses
testis:testes iris:irises pelvis:pelvises

schema:schemas stigma:stigmas lemma:lemmas
cherub:cherubim seraph:seraphim kibbutz:kibbutzim
beau:beaus bureau:bureaus tableau:tableaux plateau:plateaus
chateau:chateaux trousseau:trousseaux
monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
stomach:stomachs epoch:epochs monarch:monarchs patriarch:patriarchs
matriarch:matriarchs oligarch:oligarchs anarch:anarchs eunuch:eunuchs
loch:lochs conch:conchs tech:techs
taxon:taxa noumenon:noumena ganglion:ganglia mitochondrion:mitochondria
protozoon:protozoa phylum:phyla bronchus:bronchi thrombus:thrombi
embolus:emboli coccus:cocci tarsus:tarsi meniscus:menisci calculus:calculi
uterus:uteri villus:villi sarcophagus:sarcophagi oesophagus:oesophagi
esophagus:esophagi thesaurus:thesauri
fibula:fibulae tibia:tibiae scapula:scapulae patella:patellae
medulla:medullae lacuna:lacunae
femur:femurs cranium:craniums aquarium:aquariums
femme:femmes basis:bases ellipsis:ellipses
graffito:graffiti paparazzo:paparazzi
cul-de-sac:culs-de-sac jack-in-the-box:jack-in-the-boxes
will-o'-the-wisp:will-o'-the-wisps forget-me-not:forget-me-nots
merry-go-round:merry-go-rounds go-between:go-betweens
grown-up:grown-ups drive-in:drive-ins sit-in:sit-ins stand-in:stand-ins
lean-to:lean-tos add-on:add-ons
passerby:passersby hanger-on:hangers-on
""")

# Nouns whose plural equals the singular.
_INVARIANT = set(_words("""
sheep deer fish moose swine bison salmon trout cod pike carp halibut mackerel
tuna shrimp squid elk caribou reindeer species series means aircraft
spacecraft hovercraft watercraft offspring headquarters crossroads barracks
gallows corps chassis debris rendezvous bourgeois patois faux pas
scissors pliers trousers pants jeans shorts glasses binoculars tweezers
clothes thanks news information equipment rice advice furniture luggage
baggage software hardware firmware feedback homework knowledge
mathematics physics economics politics athletics gymnastics measles
mumps rabies diabetes sushi samurai ninja sioux swiss chinese japanese
portuguese vietnamese lebanese sudanese maltese yen yuan won bream grouse quail deer wildlife livestock cattle police
evidence music traffic feces alms pliers shears pyjamas pajamas
"""))

# Irregular endings that also apply to compounds (grandchild, bookshelf).
_SUFFIXES = _pairs("""
child:children tooth:teeth foot:feet goose:geese mouse:mice louse:lice
knife:knives wife:wives life:lives leaf:leaves shelf:shelves wolf:wolves
loaf:loaves half:halves thief:thieves
person:people
fish:fish sheep:sheep deer:deer craft:craft works:works
""")

# Words ending in "man" that are not compounds of "man".
_MAN_REGULAR = set(_words("""
human german roman shaman talisman caiman cayman ottoman walkman pullman
atman dragoman leman brahman norman hetman firman
"""))

# Endings in -foot/-tooth/-leaf and similar that stay regular.
_SUFFIX_REGULAR = _pairs("""
sabretooth:sabretooths tenderfoot:tenderfoots bigfoot:bigfoots
still-life:still-lifes lowlife:lowlifes mongoose:mongooses
titmouse:titmice behalf:behalves
cloverleaf:cloverleafs flyleaf:flyleaves
""")

# -ch pronounced "k" takes plain -s.
_HARD_CH = ("stomach", "epoch", "tech", "loch", "eunuch", "triptych",
            "diptych", "matriarch", "patriarch", "monarch", "oligarch")

# -o words that take -es are listed above; the rest take -s.

# -is words that follow the Greek -es pattern by ending.
_GREEK_IS = ("sis", "xis")


def pluralize(word):
    """Return the plural of an English noun given in lower-case singular."""
    if not word:
        return word

    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _INVARIANT:
        return word
    if word in _SUFFIX_REGULAR:
        return _SUFFIX_REGULAR[word]

    # Phrases: "mother-in-law", "attorney general", "man of war".
    for sep in ("-", " "):
        if sep in word:
            parts = word.split(sep)
            for prep in ("in", "of", "at", "de", "on", "to"):
                if prep in parts[1:]:
                    i = parts.index(prep, 1) - 1
                    break
            else:
                if len(parts) > 1 and parts[-1] in ("general", "martial", "laureate", "elect"):
                    i = len(parts) - 2
                elif len(parts) > 1 and parts[-1] in ("by", "on"):
                    i = 0
                else:
                    i = len(parts) - 1
            parts[i] = pluralize(parts[i])
            return sep.join(parts)

    if word.endswith("man") and word not in _MAN_REGULAR:
        return word[:-3] + "men"

    for suffix, plural in _SUFFIXES.items():
        if word.endswith(suffix):
            return word[: -len(suffix)] + plural

    if word.endswith(_GREEK_IS):
        return word[:-2] + "es"
    if word.endswith("itis"):
        return word + "es"

    if word.endswith("quiz"):
        return word + "zes"
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"
    if word.endswith("ch"):
        return word + ("s" if word.endswith(_HARD_CH) else "es")

    if word.endswith("y"):
        if len(word) > 1 and (word[-2] not in "aeiou" or word.endswith("quy")):
            return word[:-1] + "ies"
        return word + "s"

    return word + "s"
