"""English noun pluralisation: pluralize(word) -> plural form.

Order of lookup: exact irregulars, invariant nouns, multi-word and hyphenated
compounds, irregular endings, then the regular spelling rules.
Where two plurals are accepted, the one more common in general use is returned.
"""
import re


def _pairs(text):
    items = text.split()
    return dict(zip(items[::2], items[1::2]))


def _swap(text, old, new):
    return {w: w[:len(w) - len(old)] + new for w in text.split()}


# Unchanged in the plural (including mass nouns, which have no other plural).
_INVARIANT = set("""
sheep deer reindeer moose elk swine bison fish shrimp salmon trout cod carp
pike squid tuna halibut mackerel haddock plaice hake grouse caribou wildebeest
offspring aircraft spacecraft hovercraft watercraft rotorcraft
series species means headquarters barracks gallows crossroads innings shambles
kudos corps chassis rendezvous patois bourgeois chamois pince-nez debris
precis faux-pas sang-froid
congeries facies superficies rabies scabies caries sanies undies
biceps triceps quadriceps forceps herpes mumps measles rickets shingles
scissors pants trousers jeans shorts tights pliers tongs tweezers shears
binoculars glasses spectacles goggles pajamas pyjamas leggings overalls
clothes thanks remains belongings earnings savings surroundings proceeds
outskirts premises doldrums dregs amends smithereens alms news bellows
hertz megahertz kilohertz gigahertz siemens yen yuan won baht renminbi
swiss sioux iroquois inuit samurai sashimi sushi haiku tempura bonsai
kamikaze hoi-polloi cattle police people vermin livestock poultry
people data media dice mews diabetes molasses billiards darts dominoes
checkers draughts cards sheepshead insignia bric-a-brac
information equipment furniture luggage baggage rice sugar homework housework
advice evidence knowledge machinery music traffic wheat wildlife software
hardware firmware malware spyware jewelry jewellery cutlery garbage rubbish
electricity happiness research mathematics scenery stationery weather
underwear footwear clothing plankton shellfish legislation
""".split())

_IRREGULAR = _pairs("""
person people ox oxen muskox muskoxen child children goose geese die dice
louse lice mouse mice foot feet tooth teeth quiz quizzes fez fezzes
whiz whizzes biz bizzes showbiz showbizzes coz cozzes wiz wizzes swiz swizzes
passerby passersby hanger-on hangers-on chairperson chairpersons
manservant menservants womanservant womenservants
still-life still-lifes lowlife lowlifes
genus genera subgenus subgenera corpus corpora viscus viscera
opus opuses latus latera
foramen foramina numen numina nomen nomina praenomen praenomina
stigma stigmata stoma stomata zygoma zygomata
testis testes axis axes ephemeris ephemerides epididymis epididymides
iris irises chrysalis chrysalises cassis cassises sis sises sassis sassises
proboscis proboscises
cyclops cyclopes mons montes pons pontes glans glandes
larynx larynges pharynx pharynges nasopharynx nasopharynges
phalanx phalanges meninx meninges coccyx coccyges syrinx syringes calyx calyces
hallux halluces
appendix appendices index indices matrix matrices vertex vertices
vortex vortices codex codices cortex cortices neocortex neocortices
helix helices radix radices cervix cervices
varix varices murex murices pontifex pontifices caudex caudices
pollex pollices fornix fornices subindex subindices
seraph seraphim kibbutz kibbutzim goy goyim moshav moshavim mitzvah mitzvot
chalutz chalutzim
graffito graffiti paparazzo paparazzi literato literati castrato castrati
mafioso mafiosi panino panini biscotto biscotti
carabiniere carabinieri condottiere condottieri palazzo palazzi scudo scudi
soldo soldi putto putti cognoscente cognoscenti illuminato illuminati
spaghetto spaghetti raviolo ravioli zucchino zucchini timpano timpani
glitterato glitterati signore signori lazzarone lazzaroni
krone kroner krona kronor eyrir aurar loti maloti lev leva leu lei
markka markkaa pfennig pfennigs inuk inuit
djinni djinn jinni jinn
monsieur messieurs madame mesdames mademoiselle mesdemoiselles mister messrs
mr messrs mrs mesdames
no noes go goes yes yeses this these that those
i we he they she they it they myself ourselves himself themselves
herself themselves itself themselves yourself yourselves oneself oneselves
is are was were has have
money moneys talisman talismans
conch conchs loch lochs stomach stomachs epoch epochs eunuch eunuchs
broch brochs pibroch pibrochs cromlech cromlechs moloch molochs czech czechs
mach machs bach bachs pentateuch pentateuchs
quarto quartos dwarf dwarves
beau beaux chateau chateaux tableau tableaux gateau gateaux bandeau bandeaux
trousseau trousseaux rondeau rondeaux flambeau flambeaux rouleau rouleaux
jeu jeux bijou bijoux
nouveau-riche nouveaux-riches bon-vivant bons-vivants bon-mot bons-mots
bête-noire bêtes-noires bete-noire betes-noires femme-fatale femmes-fatales
enfant-terrible enfants-terribles agent-provocateur agents-provocateurs
grand-prix grands-prix ignis-fatuus ignes-fatui
curriculum-vitae curricula-vitae hapax-legomenon hapax-legomena
billet-doux billets-doux film-noir films-noirs roman-a-clef romans-a-clef
idee-fixe idees-fixes objet-d'art objets-d'art coup-d'etat coups-d'etat
coup-d'état coups-d'état prima-donna prima-donnas
double-entendre double-entendres vice-versa vice-versas
cause-celebre causes-celebres eminence-grise eminences-grises
trompe-l'oeil trompe-l'oeils terminus-ad-quem termini-ad-quem
""")

_IRREGULAR.update(_swap("""
alumnus fungus cactus nucleus radius stimulus locus focus bacillus terminus
torus gladiolus papyrus sarcophagus esophagus oesophagus cumulus villus
microvillus tumulus modulus thrombus embolus bronchus humerus thalamus
hypothalamus meniscus incubus succubus nimbus narcissus colossus magus annulus
calculus syllabus emeritus polypus tarsus metatarsus carpus metacarpus talus
sulcus gyrus ramus hippocampus denarius sestertius retiarius homunculus cirrus
stratus altostratus cirrostratus nimbostratus cumulonimbus altocumulus
cirrocumulus stratocumulus acinus nucleolus tylus uterus umbilicus alveolus
malleolus canaliculus fasciculus funiculus glomerulus calcaneus cuniculus
astragalus aureus naevus nevus limbus globus hamulus
nidus tophus cestus thesaurus coccus sorus thallus strobilus canthus
famulus fundus hilus loculus lituus
tribulus oculus digitus rectus gluteus dactylus
""", "us", "i"))

_IRREGULAR.update(_swap("""
alga larva alumna vertebra antenna nebula pupa minutia lacuna lamina tibia
fibula scapula supernova axilla papilla maxilla patella areola bursa
fovea trachea ulna ala ruga stria exuvia macula blastula gastrula hypha zoea
nympha bulla fossa costa chela seta pinna planula
trabecula lamella fimbria tessera micella
hydria exedra stela spicula radula morula cypsela
papula microalga macroalga plica
""", "a", "ae"))

_IRREGULAR.update(_swap("""
bacterium datum medium memorandum stratum substratum curriculum addendum
erratum ovum symposium millennium spectrum quantum maximum minimum
extremum desideratum corrigendum phylum subphylum cilium candelabrum agendum
atrium labium sporangium epithelium endothelium mycelium flagellum
ostium effluvium scholium
septum scutum operculum paramecium reticulum
labrum arboretum consortium
infimum supremum haustellum ischium ilium acetabulum hypogeum
perineum peritoneum myocardium endocardium perigonium
antheridium archegonium basidium conidium gonidium prothallium pallium
velum vexillum hymenium notum tergum pudendum
definiendum explanandum analysandum multimedium
quinquennium decennium hilum frenulum ovulum vinculum aspergillum
gynoecium androecium perithecium ascogonium
""", "um", "a"))
_IRREGULAR.update(_pairs("dictum dicta optimum optima"))

_IRREGULAR.update(_swap("""
criterion phenomenon epiphenomenon automaton ganglion mitochondrion taxon
prolegomenon noumenon organon asyndeton polysyndeton
ephemeron hyperbaton anacoluthon perispomenon protozoon entozoon epizoon
spermatozoon metazoon bryozoon legomenon paralipomenon etymon synchondrion
chondrion parhelion perihelion aphelion
""", "on", "a"))

# Consonant + o taking -es; every other -o noun takes plain -s.
_OES = set("""
potato tomato hero echo veto torpedo embargo mosquito mango volcano tornado
buffalo domino cargo negro mulatto motto innuendo dingo jingo lingo desperado
fresco grotto portico peccadillo bastinado farrago virago calico hobo
superhero antihero reecho re-echo vertigo bravado tornado
supercargo stucco outgo forego
""".split())

_MAN_REGULAR = set("""
human nonhuman superhuman subhuman inhuman prehuman german roman norman shaman
ottoman caiman cayman hetman ataman mussulman turkoman turcoman turkman dolman
toman desman brahman dragoman leman saman daman hanuman liman soman pullman
burman oman mahaman doberman yaman zaman caraman rahman ceriman naman
""".split())

_FOOT_REGULAR = {"bigfoot", "tenderfoot", "goosefoot", "hotfoot", "crowfoot",
                 "pussyfoot", "webfoot", "coltsfoot"}
_TOOTH_REGULAR = {"sabertooth", "sabretooth", "bluetooth"}

_VES = re.compile(
    r"(?:shelf|self|wolf|loaf|leaf|thief|sheaf|calf|half|hoof|scarf|wharf"
    r"|knife|life|wife|^elf)$")

# Hard-k -ch: plain -s.
_HARD_CH = re.compile(r"(?:tych|tech|stomach|epoch|[a-z]{2}arch)$")
_SOFT_ARCH = re.compile(r"(?:search|starch|march|larch|parch|overarch)$")

# "X of Y"-type compounds in which the last word is what changes.
_LAST_WORD = set("""
jack-in-the-box jack-in-the-pulpit forget-me-not merry-go-round
will-o'-the-wisp jack-o'-lantern jack-o-lantern ne'er-do-well good-for-nothing
stick-in-the-mud johnny-come-lately love-in-a-mist cat-o'-nine-tails
touch-me-not tete-a-tete tête-à-tête vis-a-vis vis-à-vis pick-me-up
hole-in-the-wall-gang face-to-face one-to-one toad-in-the-hole
hand-me-down know-it-all free-for-all shoot-em-up up-to-date hand-to-hand
out-of-towner back-to-back rock-and-roll will-of-the-wisp do-it-yourself
up-and-comer all-in-one out-take in-joke de-icer la-di-da
stay-at-home dyed-in-the-wool four-in-hand hide-and-seek two-by-four
four-by-four
""".split())
_LINKERS = set("""
of in de du des la le at to d'or o' for from with under without on upon by
""".split())

# Noun + postposed adjective: the noun changes.
_POST_ADJ = set("""
general martial laureate public major-general errant regnant emeritus designate
elect presumptive apparent royal politic simple-absolute extraordinaire
plenipotentiary immemorial aforethought incarnate galore manque manqué
""".split())
_POST_NOUNS = set("""
attorney secretary governor solicitor postmaster surgeon inspector consul
director auditor adjutant court poet notary knight queen professor president
heir princess battle body envoy minister ambassador governor-general
artist prince bishop chairman mayor comptroller paymaster quartermaster
astronomer sergeant advocate
""".split())


def pluralize(word):
    """Return the plural of a lower-case English singular noun."""
    if not word or not word.strip():
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _INVARIANT:
        return word
    if " " in word or "-" in word:
        return _compound(word)
    return _simple(word)


def _compound(word):
    dashed = word.replace(" ", "-")
    if dashed in _IRREGULAR:
        plural = _IRREGULAR[dashed]
        return plural.replace("-", " ") if "-" not in word else plural
    if dashed in _INVARIANT:
        return word
    parts = re.split(r"([ -])", word)      # words at even positions
    words = parts[::2]

    def change(i):
        new = parts[:]
        new[2 * i] = pluralize(words[i])
        return "".join(new)

    last = len(words) - 1
    if not words[0] or not words[last]:
        return word
    if dashed in _LAST_WORD:
        return change(last)
    # mother-in-law, man of war, cul-de-sac, coup d'etat
    for i in range(1, last + 1):
        w = words[i]
        if (i < last and w in _LINKERS) or w.startswith("d'"):
            return change(i - 1)
    # passer-by, runner-up, looker-on, but close-up, grown-up
    if last == 1 and words[1] in {"by", "up", "on", "in", "out", "off", "down",
                                  "through", "away", "over", "about"}:
        if re.search(r"(?:er|or)$", words[0]) and words[0] not in {"over", "under"}:
            return change(0)
        return word + ("es" if words[1].endswith("s") else "s")
    if last >= 1 and words[last] in _POST_ADJ and words[last - 1] in _POST_NOUNS:
        return change(last - 1)
    if words[last] == "major" and words[last - 1] == "sergeant":
        return change(last - 1)
    if last == 1 and words[0] in {"man", "woman"} and words[1] not in {
            "hour", "day", "year", "eater", "hater", "cave", "bun", "hole"}:
        return pluralize(words[0]) + parts[1] + pluralize(words[1])
    if words[last] == "life" and words[0] == "still":
        return word + "s"
    return change(last)


def _simple(w):
    # --- irregular endings -------------------------------------------------
    if w.endswith("man") and len(w) > 3 or w == "man":
        if w in _MAN_REGULAR:
            return w + "s"
        return w[:-3] + "men"
    if w.endswith("person"):
        return w[:-6] + "people"
    if w.endswith(("child", "grandchild")) and w != "fairchild":
        return w + "ren"
    if re.search(r"(?:^|[^b])louse$", w) or w.endswith("mouse"):
        return w[:-4] + "ice"
    if w.endswith("foot") and w not in _FOOT_REGULAR:
        return w[:-4] + "feet"
    if w.endswith("tooth") and w not in _TOOTH_REGULAR:
        return w[:-5] + "teeth"
    if w.endswith(("fish", "sheep", "deer", "craft")):
        if w.endswith("craft") and not re.search(
                r"(?:air|space|hover|water|rotor|land|sea|star|wind)craft$", w):
            return w + "s"
        return w
    if re.search(r"[a-z]{3}works$", w) or re.search(r"[a-z]{2}ics$", w):
        return w
    if w.endswith("ese") and w not in {"cheese", "geese", "obese", "diocese",
                                       "archdiocese", "these", "headcheese"}:
        return w
    if w.endswith("quarters") or w.endswith("species"):
        return w

    if _VES.match(w):
        return w[:-2] + "ves" if w.endswith("fe") else w[:-1] + "ves"

    # --- classical endings -------------------------------------------------
    if w.endswith("coccus"):
        return w[:-2] + "i"
    if w.endswith("bacterium"):
        return w[:-2] + "a"
    if w.endswith(("hedron", "zoon")):
        return w[:-2] + "a"
    if w.endswith("itis"):
        return w[:-1] + "des"
    if re.search(r"(?:[aeiouy]|[a-z]{2}[bclmnprt])[sx]is$", w):
        return w[:-2] + "es"
    if re.search(r"[a-z]trix$", w):
        return w[:-1] + "ces"

    # --- regular spelling --------------------------------------------------
    if w.endswith("ch"):
        if _HARD_CH.search(w) and not _SOFT_ARCH.search(w):
            return w + "s"
        return w + "es"
    if w.endswith(("s", "x", "z", "sh")):
        return w + "es"
    if w.endswith("y"):
        if re.search(r"(?:[^aeiou]|qu)y$", w):
            if re.search(r"(?:stand|fly|lay|drive)by$", w):
                return w + "s"
            return w[:-1] + "ies"
        return w + "s"
    if w.endswith("o") and w in _OES:
        return w + "es"
    return w + "s"
