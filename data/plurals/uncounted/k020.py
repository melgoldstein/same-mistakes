"""English pluralization of singular, lower-case nouns (standard library only)."""

import re


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Whole-word irregular and foreign plurals.
_IRREGULAR = _pairs("""
man:men human:humans ox:oxen child:children person:people die:dice penny:pennies
foot:feet tooth:teeth goose:geese mouse:mice louse:lice

afterlife:afterlives midlife:midlives stilllife:stilllifes
leaf:leaves loaf:loaves thief:thieves wolf:wolves half:halves calf:calves
self:selves elf:elves shelf:shelves knife:knives life:lives wife:wives sheaf:sheaves
hoof:hooves scarf:scarves wharf:wharves dwarf:dwarfs staff:staff

quiz:quizzes whiz:whizzes fez:fezzes gas:gases bus:buses plus:pluses yes:yeses
pus:puses canvas:canvases atlas:atlases alias:aliases bias:biases lens:lenses
iris:irises pelvis:pelvises metropolis:metropolises chassis:chassis
gallows:gallows

potato:potatoes tomato:tomatoes hero:heroes echo:echoes veto:vetoes embargo:embargoes
torpedo:torpedoes mosquito:mosquitoes volcano:volcanoes tornado:tornadoes
buffalo:buffalo domino:dominoes mango:mangoes cargo:cargoes go:goes no:noes
dingo:dingoes desperado:desperadoes innuendo:innuendoes motto:mottoes
superhero:superheroes antihero:antiheroes

cactus:cacti focus:focuses fungus:fungi nucleus:nuclei radius:radii stimulus:stimuli
syllabus:syllabi alumnus:alumni bacillus:bacilli locus:loci bronchus:bronchi
thesaurus:thesauri terminus:termini tumulus:tumuli calculus:calculi
thrombus:thrombi embolus:emboli meniscus:menisci sarcophagus:sarcophagi
oesophagus:oesophagi esophagus:esophagi streptococcus:streptococci
staphylococcus:staphylococci coccus:cocci gladiolus:gladioli magus:magi
uterus:uteri villus:villi alveolus:alveoli annulus:annuli modulus:moduli
corpus:corpora genus:genera opus:opuses viscus:viscera

datum:data bacterium:bacteria curriculum:curricula memorandum:memoranda
addendum:addenda erratum:errata ovum:ova stratum:strata millennium:millennia
spectrum:spectra symposium:symposia quantum:quanta medium:media
desideratum:desiderata corrigendum:corrigenda septum:septa atrium:atria
cilium:cilia flagellum:flagella labium:labia ischium:ischia ilium:ilia
sacrum:sacra scrotum:scrota diverticulum:diverticula epithelium:epithelia
mycelium:mycelia

criterion:criteria phenomenon:phenomena automaton:automata
ganglion:ganglia mitochondrion:mitochondria noumenon:noumena
prolegomenon:prolegomena organon:organa

larva:larvae alga:algae vertebra:vertebrae alumna:alumnae nebula:nebulae
pupa:pupae antenna:antennae formula:formulas supernova:supernovae
amoeba:amoebae patella:patellae scapula:scapulae tibia:tibiae fibula:fibulae
ulna:ulnae aorta:aortae hypha:hyphae lamina:laminae papilla:papillae
persona:personas stigma:stigmas schema:schemata stoma:stomata

index:indices matrix:matrices vertex:vertices appendix:appendices apex:apexes
cortex:cortices vortex:vortices codex:codices helix:helices cervix:cervices
radix:radices calyx:calyces latex:latexes

axis:axes analysis:analyses basis:bases crisis:crises thesis:theses
diagnosis:diagnoses hypothesis:hypotheses parenthesis:parentheses
synopsis:synopses oasis:oases ellipsis:ellipses emphasis:emphases
neurosis:neuroses psychosis:psychoses synthesis:syntheses nemesis:nemeses
testis:testes

madame:mesdames monsieur:messieurs mademoiselle:mesdemoiselles
beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux plateau:plateaus
portmanteau:portmanteaus gateau:gateaux trousseau:trousseaux
libretto:libretti paparazzo:paparazzi graffito:graffiti virtuoso:virtuosos
tempo:tempos concerto:concertos
cherub:cherubs seraph:seraphim kibbutz:kibbutzim
matzo:matzos goy:goyim
schnoz:schnozzes spaghetto:spaghetti
this:these that:those
""")

# Same form in singular and plural, or mass nouns normally left unchanged.
_UNCHANGED = _words("""
sheep deer moose bison elk swine boar salmon trout cod pike carp halibut
mackerel tuna shrimp squid plankton krill grouse quail pheasant wildebeest
fish aircraft spacecraft hovercraft watercraft rotorcraft
series species means headquarters barracks crossroads gallows innings corps
chassis debris rendezvous apropos faux pas precis bourgeois patois
scissors trousers pants jeans shorts pliers tweezers binoculars spectacles
glasses clothes pajamas pyjamas tongs shears thanks goods premises
information equipment rice money furniture luggage baggage advice knowledge
homework housework research evidence software hardware firmware malware
middleware feedback traffic scenery machinery jewelry jewellery
news mathematics physics economics politics athletics gymnastics measles
mumps rabies diabetes billiards
offspring counsel samurai sushi yen yuan won baht rand
chinese japanese portuguese vietnamese lebanese sudanese swiss
sioux iroquois hertz lux siemens
""")

# Words ending in -man that simply take -s.
_MAN_S = _words("""
human german roman shaman talisman ottoman caiman cayman walkman pitman
brahman dragoman firman hetman ataman leman desman atman
norman pullman mussulman turkoman doberman
""")

# Endings whose final -f/-fe becomes -ves (also in compounds: bookshelf, penknife).
_F_TO_VES_ENDINGS = (
    "leaf", "loaf", "thief", "wolf", "calf", "half", "shelf", "knife", "wife",
    "elf",
)
# Words ending in one of those strings that are regular.
_F_REGULAR = _words("pelf delf")

# -ch pronounced /k/.
_HARD_CH = _words("""
stomach monarch patriarch matriarch oligarch anarch epoch eunuch loch
conch tech psych triptych diptych hierarch autarch tetrarch heptarch
pibroch sassenach
""")

# Greek -is endings (-is -> -es).
_GREEK_IS = ("sis", "xis")
_PREPOSITIONS = _words("in of at on to de by with")
_POSTPOSITIVE = _words("general martial laureate apparent presumptive elect")


def _compound_heads(word):
    """Irregular heads that carry over to longer words. Return None if no match."""
    # -man -> -men
    if word.endswith("man") and len(word) > 3:
        if word in _MAN_S or word.endswith("human"):
            return word + "s"
        return word[:-3] + "men"
    if word.endswith("child"):
        return word + "ren"
    if word.endswith("person"):
        return word[:-6] + "people"
    if word.endswith("mouse"):
        return word[:-5] + "mice"
    if word.endswith("louse") and word != "blouse":
        return word[:-5] + "lice"
    if word.endswith("tooth"):
        return word[:-5] + "teeth"
    if word.endswith("foot") and word not in ("bigfoot", "tenderfoot"):
        return word[:-4] + "feet"
    if word.endswith("goose") and word != "mongoose":
        return word[:-5] + "geese"
    if word.endswith(("fish", "sheep", "deer", "craft", "works")):
        # "craft" on its own and "crafts" such as handicraft are regular.
        if word in ("craft", "handicraft", "witchcraft", "statecraft"):
            return word + "s"
        return word
    if word.endswith("wife"):
        return word[:-2] + "ves"
    if word.endswith(_F_TO_VES_ENDINGS) and word not in _F_REGULAR:
        return word[:-2 if word.endswith("fe") else -1] + "ves"
    if word.endswith("life"):
        # "still life" -> "still lifes"; "wildlife" is a mass noun.
        return word if word == "wildlife" else word + "s"
    # Longer words built on an irregular base.
    for base in ("basis", "analysis", "thesis", "bacterium", "criterion",
                 "phenomenon", "nucleus", "coccus", "bacillus", "matrix",
                 "vertex", "axis", "potato", "tomato"):
        if word.endswith(base) and word != base:
            return word[: -len(base)] + _IRREGULAR[base]
    return None


def pluralize(word):
    """Return the plural of an English singular noun given in lower case."""
    if not word:
        return word

    if word in ("still life", "still-life"):
        return word + "s"

    # Phrases and hyphenated compounds: pluralize the head.
    if " " in word or "-" in word:
        parts = re.split(r"([ -])", word)
        names = parts[::2]
        head = len(names) - 1
        for i in range(1, len(names)):
            if names[i] in _PREPOSITIONS:
                # "mother-in-law", but not "add-on" or "drive-in".
                if i < len(names) - 1 and names[i - 1] not in ("drive", "add"):
                    head = i - 1
                    break
        else:
            if len(names) > 1 and names[-1] in _POSTPOSITIVE:
                head = len(names) - 2
            elif names[-1] in ("by", "on", "up", "in") and names[0].endswith(("er", "or")):
                head = 0  # passer-by, hanger-on
        parts[head * 2] = pluralize(parts[head * 2])
        return "".join(parts)

    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word
    if word in ("passerby", "hangeron", "lookeron"):
        return word[:-2] + "s" + word[-2:]

    compound = _compound_heads(word)
    if compound is not None:
        return compound

    if word.endswith(_GREEK_IS) and len(word) > 4:
        return word[:-2] + "es"
    if word.endswith("itis"):
        return word[:-2] + "ides"
    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"
    if word.endswith("y"):
        if len(word) > 1 and (word[-2] not in "aeiou" or word.endswith("quy")):
            return word[:-1] + "ies"
        return word + "s"
    return word + "s"
