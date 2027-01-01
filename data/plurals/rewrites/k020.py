"""Plural of an English noun (singular, lower case)."""
import re

__all__ = ["pluralize"]


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Whole words whose plural follows no usable rule.
_IRREGULAR = _pairs("""
man:men woman:women child:children person:people foot:feet tooth:teeth
goose:geese mouse:mice louse:lice ox:oxen die:dice penny:pennies
brother:brothers cow:cows human:humans
this:these that:those he:they she:they it:they i:we me:us him:them her:them
himself:themselves herself:themselves itself:themselves myself:ourselves
yourself:yourselves
quiz:quizzes fez:fezzes whiz:whizzes wiz:wizzes swiz:swizzes gas:gases
yes:yeses bus:buses plus:pluses

leaf:leaves loaf:loaves thief:thieves wolf:wolves half:halves calf:calves
self:selves shelf:shelves elf:elves knife:knives life:lives wife:wives
midwife:midwives housewife:housewives sheaf:sheaves scarf:scarves
hoof:hooves

criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra tetrahedron:tetrahedra octahedron:octahedra
dodecahedron:dodecahedra icosahedron:icosahedra noumenon:noumena
prolegomenon:prolegomena organon:organa

datum:data bacterium:bacteria curriculum:curricula memorandum:memoranda
addendum:addenda erratum:errata stratum:strata ovum:ova
millennium:millennia symposium:symposia spectrum:spectra
corrigendum:corrigenda desideratum:desiderata agendum:agenda
quantum:quanta atrium:atria septum:septa cilium:cilia flagellum:flagella
epithelium:epithelia endothelium:endothelia mycelium:mycelia
bacterium:bacteria protozoon:protozoa candelabrum:candelabra
sanatorium:sanatoria labium:labia ileum:ilea ischium:ischia
sacrum:sacra cerebellum:cerebella pudendum:pudenda reredos:reredoses
effluvium:effluvia exordium:exordia compendium:compendia
emporium:emporia maximum:maxima minimum:minima optimum:optima
momentum:momenta vacuum:vacuums forum:forums album:albums
medium:media rostrum:rostra honorarium:honoraria gymnasium:gymnasiums
referendum:referendums stadium:stadiums aquarium:aquariums
phylum:phyla infundibulum:infundibula velum:vela

alumnus:alumni stimulus:stimuli fungus:fungi nucleus:nuclei
radius:radii cactus:cacti syllabus:syllabi focus:foci locus:loci
bacillus:bacilli bronchus:bronchi thesaurus:thesauri terminus:termini
calculus:calculi modulus:moduli annulus:annuli tumulus:tumuli
cumulus:cumuli stratus:strati nimbus:nimbi cirrus:cirri
cumulonimbus:cumulonimbi altocumulus:altocumuli
gladiolus:gladioli magus:magi embolus:emboli thrombus:thrombi
meniscus:menisci sarcophagus:sarcophagi oesophagus:oesophagi
esophagus:esophagi narcissus:narcissi uterus:uteri villus:villi
coccus:cocci streptococcus:streptococci staphylococcus:staphylococci
pneumococcus:pneumococci gonococcus:gonococci meningococcus:meningococci
hippocampus:hippocampi humerus:humeri talus:tali tarsus:tarsi
carpus:carpi ramus:rami sulcus:sulci gyrus:gyri fundus:fundi
hypothalamus:hypothalami thalamus:thalami acinus:acini
alveolus:alveoli nidus:nidi rhombus:rhombuses torus:tori
famulus:famuli denarius:denarii solidus:solidi abacus:abacuses
genius:geniuses corpus:corpora genus:genera opus:opuses viscus:viscera
octopus:octopuses platypus:platypuses

larva:larvae alumna:alumnae antenna:antennae vertebra:vertebrae
formula:formulas nebula:nebulae supernova:supernovae nova:novae
pupa:pupae alga:algae amoeba:amoebae hypha:hyphae lamina:laminae
patella:patellae scapula:scapulae tibia:tibiae fibula:fibulae
ulna:ulnae trachea:tracheae aorta:aortae bursa:bursae
minutia:minutiae exuvia:exuviae persona:personas vagina:vaginas
papilla:papillae maxilla:maxillae clavicula:claviculae
fossa:fossae cornea:corneas seta:setae tesla:teslas
stigma:stigmas schema:schemata stoma:stomata lemma:lemmas
soma:somata stemma:stemmata dogma:dogmas

index:indices appendix:appendices matrix:matrices vertex:vertices
vortex:vortices apex:apexes cortex:cortices codex:codices
cervix:cervices helix:helices radix:radices latex:latices
simplex:simplices pontifex:pontifices varix:varices calyx:calyces
larynx:larynges pharynx:pharynges phalanx:phalanges sphinx:sphinxes
coccyx:coccyges thorax:thoraxes

axis:axes oasis:oases basis:bases ellipsis:ellipses
iris:irises pelvis:pelvises penis:penises clitoris:clitorises
epidermis:epidermises
testis:testes pubis:pubes amanuensis:amanuenses

libretto:libretti graffito:graffiti paparazzo:paparazzi
virtuoso:virtuosos tempo:tempos
cherub:cherubim seraph:seraphim kibbutz:kibbutzim goy:goyim
matzo:matzos
beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux
château:châteaux plateau:plateaus trousseau:trousseaux
gateau:gateaux gâteau:gâteaux bijou:bijoux
monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
signor:signori signora:signore
valkyrie:valkyries
salesperson:salespeople spokesperson:spokespeople
townsperson:townspeople tradesperson:tradespeople
businessperson:businesspeople manservant:menservants
still-life:still-lifes lowlife:lowlifes sabretooth:sabretooths
sabertooth:sabertooths
""")

# Same form in the plural, or normally not inflected.
_SAME = frozenset("""
sheep fish deer moose swine bison salmon trout cod pike carp 
halibut mackerel haddock herring mullet tuna shrimp squid
elk reindeer caribou grouse quail bream brill turbot
whitebait flounder plaice pollock sturgeon swordfish wildebeest
aircraft spacecraft hovercraft watercraft 
series species means offspring headquarters barracks crossroads gallows
shambles innings chassis corps debris diabetes rabies scabies measles
mumps shingles rickets herpes news mathematics physics economics ethics
politics athletics gymnastics linguistics electronics genetics billiards
checkers draughts tidings
scissors trousers pants jeans shorts pajamas pyjamas pliers tweezers
binoculars spectacles tongs shears clothes goods thanks
surroundings premises earnings savings remains riches proceeds
information equipment furniture rice advice luggage baggage homework
knowledge evidence software hardware firmware malware spyware shareware
middleware freeware stoneware earthenware silverware glassware kitchenware
music traffic feedback research progress weather wheat
samurai ninja sushi yen yuan won baht rand ringgit
renminbi hertz lux siemens
chinese japanese portuguese vietnamese burmese lebanese sudanese
maltese swiss iroquois sioux 
faux-pas pas rendezvous patois bourgeois chamois précis precis
apropos biceps triceps quadriceps forceps mews kudos
police cattle poultry vermin livestock
""".split())

# Endings that inflect like the word they end in (compounds).
# Each maps a suffix to its plural.
_SUFFIXES = _pairs("""
woman:women tooth:teeth foot:feet goose:geese louse:lice
fish:fish sheep:sheep deer:deer craft:craft
wife:wives knife:knives life:lives leaf:leaves loaf:loaves
thief:thieves wolf:wolves shelf:shelves half:halves
mouse:mice child:children
""")

# Words that end in "man" but take a plain -s.
_MAN_S = frozenset("""
human german roman shaman talisman ottoman caiman cayman dragoman
walkman leman hetman firman ataman atman brahman
mussulman norman pullman doberman boman liman
desman cormoran sherman truman hanuman saman
prehuman subhuman nonhuman inhuman protohuman
""".split())

# Words that end in a compound suffix without being that compound.
_NOT_COMPOUND = frozenset("""
mongoose behalf
""".split())

# Words in -ch pronounced /k/.
_HARD_CH = frozenset("""
stomach monarch patriarch matriarch oligarch anarch autarch tetrarch
heptarch hierarch exarch epoch eunuch loch triptych diptych polyptych
conch lech pibroch sassenach masoch czech psych
hemistich distich tristich stich aurochs
""".split())

# -o words taking -es.
_O_ES = frozenset("""
potato tomato hero echo veto embargo torpedo mosquito buffalo volcano
tornado domino mango cargo motto go no do goto outgo undergo dingo 
innuendo desperado mulatto negro superhero antihero
peccadillo
lingo forego bilbo hobo mango
""".split())

# Heads of "X of Y" / "X-in-law" style compounds and post-positive adjectives.
_PREPOSITIONS = frozenset("in of on at by to for from with de du en à au aux "
                          "und von van di da della del".split())
_POSTPOSITIVE = frozenset("general martial laureate apparent presumptive "
                          "plenipotentiary errant emeritus elect royal "
                          "extraordinaire politic designate".split())
# Words before "general" etc. which show that the last word is the noun.
_GENERAL_IS_NOUN = frozenset("brigadier lieutenant major a the "
                             "drum sergeant".split())
_PARTICLES = frozenset("by up on off out in over down away about around "
                       "back through".split())
_AGENTS = ("passer", "hanger", "looker", "runner", "on-looker", "diner",
           "listener", "goer", "picker", "filler", "washer", "holder",
           "puller", "dropper", "stander", "carryer")


def _compound(word):
    """Handle multiword and hyphenated nouns; return None if not one."""
    parts = re.split(r"([ \-])", word)
    if len(parts) < 3:
        return None
    words = parts[0::2]
    if not all(words):
        return None
    if words == ["still", "life"]:
        return word + "s"

    def build(i):
        new = list(parts)
        new[2 * i] = pluralize(words[i])
        return "".join(new)

    # mother-in-law, commander in chief, bird of prey
    for i in range(1, len(words) - 1):
        if words[i] in _PREPOSITIONS:
            # "jack-in-the-box", "forget-me-not": plural goes at the end
            if words[0] in ("jack", "stick", "good", "merry", "will"):
                return build(len(words) - 1)
            return build(i - 1)
    # passer-by, hanger-on
    if len(words) == 2 and words[1] in _PARTICLES:
        if words[0].endswith(("er", "or")) or words[0] in ("looker", "goer"):
            return build(0)
        return build(1)
    # attorney general, court martial, poet laureate
    if words[-1] in _POSTPOSITIVE and words[-2] not in _GENERAL_IS_NOUN:
        return build(len(words) - 2)
    if words[0] in ("notary",) and words[-1] == "public":
        return build(0)
    # woman doctor -> women doctors
    if len(words) == 2 and parts[1] == " " and words[0] in ("man", "woman"):
        return f"{pluralize(words[0])} {pluralize(words[1])}"
    return build(len(words) - 1)


def pluralize(word):
    """Return the plural of an English noun given in lower-case singular."""
    w = word.strip()
    if not w:
        return word
    if w in _SAME:
        return w
    if w in _IRREGULAR:
        return _IRREGULAR[w]

    special = _compound(w)
    if special is not None:
        return special

    # passerby, hangeron written solid
    for tail in ("by", "on"):
        stem = w[:-len(tail)]
        if w.endswith(tail) and stem in _AGENTS:
            return stem + "s" + tail

    # Single letters, digits, abbreviations.
    if len(w) == 1:
        return w + "'s" if w.isalpha() else w + "s"
    if w.endswith("."):
        return w + "s"

    if w not in _NOT_COMPOUND:
        for suffix, plural in _SUFFIXES.items():
            if w.endswith(suffix) and len(w) > len(suffix):
                return w[:-len(suffix)] + plural

    # fireman -> firemen (but human -> humans)
    if w.endswith("man") and len(w) > 4:
        return w + "s" if w in _MAN_S else w[:-3] + "men"
    # Greek -sis -> -ses
    if w.endswith(("sis", "xis")) and len(w) > 4:
        return w[:-2] + "es"
    if w.endswith("itis"):
        return w + "es"

    if w.endswith("trix") and len(w) > 5:
        return w[:-1] + "ces"

    # -ese nationalities
    if w.endswith("ese") and w[:-3] in ("chin japan portugu vietnam burm leban "
                                        "sudan malt congol nepal taiwan "
                                        "senegal gabon tirol").split():
        return w

    if w.endswith("zoon"):
        return w[:-2] + "a"

    if w.endswith("ch"):
        return w + ("s" if w in _HARD_CH else "es")
    if w.endswith(("s", "x", "sh", "zz")):
        return w + "es"
    if w.endswith("z"):
        return w + "es"

    if w.endswith("y"):
        if len(w) > 1 and (w[-2] not in "aeiou" or w.endswith("quy")):
            # solid compounds of "by" keep the y
            if w in ("standby", "layby"):
                return w + "s"
            return w[:-1] + "ies"
        return w + "s"

    if w.endswith("o"):
        return w + ("es" if w in _O_ES else "s")

    return w + "s"
