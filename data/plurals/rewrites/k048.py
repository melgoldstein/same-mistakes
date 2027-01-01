"""Plural forms of English nouns (standard library only).

pluralize(word) takes a singular noun in lower case and returns its plural.
Where English allows several plurals, the most usual one is returned.
"""


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Whole words with a plural that no rule below would give.
_IRREGULAR = _pairs("""
man:men woman:women child:children person:people foot:feet tooth:teeth
goose:geese mouse:mice louse:lice ox:oxen die:dice penny:pennies

leaf:leaves loaf:loaves thief:thieves wolf:wolves half:halves calf:calves
self:selves shelf:shelves elf:elves knife:knives life:lives wife:wives
midwife:midwives sheaf:sheaves scarf:scarves hoof:hooves

criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra

datum:data bacterium:bacteria curriculum:curricula memorandum:memoranda
erratum:errata addendum:addenda ovum:ova stratum:strata
corrigendum:corrigenda desideratum:desiderata spectrum:spectra
quantum:quanta millennium:millennia septum:septa atrium:atria
bacillus:bacilli

alumnus:alumni alumna:alumnae stimulus:stimuli nucleus:nuclei
radius:radii fungus:fungi cactus:cacti syllabus:syllabi locus:loci
focus:focuses bronchus:bronchi thesaurus:thesauri calculus:calculi
meniscus:menisci tarsus:tarsi carpus:carpi humerus:humeri femur:femurs
embolus:emboli thrombus:thrombi alveolus:alveoli gladiolus:gladioli
sarcophagus:sarcophagi oesophagus:oesophagi esophagus:esophagi
villus:villi annulus:annuli torus:tori modulus:moduli tumulus:tumuli
bacchus:bacchi magus:magi uterus:uteri corpus:corpora genus:genera
opus:opera viscus:viscera

larva:larvae vertebra:vertebrae antenna:antennae nebula:nebulae
supernova:supernovae pupa:pupae alga:algae formula:formulas
patella:patellae scapula:scapulae tibia:tibiae fibula:fibulae
aorta:aortae lacuna:lacunae exuvia:exuviae vita:vitae
stigma:stigmas schema:schemas

index:indices matrix:matrices vertex:vertices appendix:appendices
apex:apexes vortex:vortices cortex:cortices codex:codices
latex:latexes helix:helices cervix:cervices radix:radices
calyx:calyces

phalanx:phalanges larynx:larynges pharynx:pharynges meninx:meninges
coccyx:coccyges

axis:axes analysis:analyses basis:bases crisis:crises thesis:theses
testis:testes

stoma:stomata lemma:lemmas corps:corps
libretto:librettos tempo:tempos virtuoso:virtuosos
cherub:cherubs seraph:seraphim kibbutz:kibbutzim
beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux
plateau:plateaus trousseau:trousseaux gateau:gateaux
monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles

quiz:quizzes whiz:whizzes fez:fezzes gas:gases yes:yeses
bus:buses plus:pluses pus:puses
schmo:schmoes
passerby:passersby hanger-on:hangers-on looker-on:lookers-on
runner-up:runners-up passer-by:passers-by
court-martial:courts-martial attorney-general:attorneys-general
poet-laureate:poets-laureate notary-public:notaries-public
""")

# Nouns that do not change.
_UNCHANGED = _words("""
sheep deer moose elk bison swine fish salmon trout cod halibut mackerel
tuna carp pike squid shrimp bream haddock pollock hake flounder sturgeon
mahi-mahi grouse quail series species means headquarters barracks
crossroads gallows chassis debris rendezvous corps faux-pas patois
precis bourgeois aircraft spacecraft hovercraft watercraft craft offspring
information equipment rice furniture luggage baggage advice knowledge
software hardware firmware malware middleware shareware
news mathematics physics economics politics ethics athletics gymnastics
measles mumps rabies diabetes shingles scissors pants trousers jeans
shorts pliers tweezers binoculars spectacles clothes
chinese japanese portuguese swiss vietnamese lebanese sudanese maltese
burmese sioux iroquois samurai sushi kudos
yen yuan won baht rand
""")

# Words ending in "man" that simply take "s".
_MAN_S = _words("""
human german roman shaman talisman ottoman caiman cayman walkman pitman
atman dragoman leman desman hanuman brahman liman firman
ataman doberman pullman norman mussulman ceriman
""")

# Words ending in "f"/"fe" inside compounds that change to "ves".
_VES_ENDINGS = (
    "leaf", "loaf", "thief", "wolf", "half", "calf", "shelf", "knife",
    "wife", "housewife", "bookshelf", "werewolf",
)

# Consonant + "o" words that take "es".
_O_ES = _words("""
potato tomato hero echo embargo veto torpedo volcano mosquito buffalo
domino tornado mango cargo innuendo desperado go no do undergo
forgo outdo superhero antihero dingo lingo
""")

# "ch" pronounced "k" takes only "s".
_HARD_CH = _words("""
stomach monarch patriarch matriarch oligarch anarch epoch eunuch loch
conch tech hierarch heptarch tetrarch autarch exarch
pibroch sassenach triptych diptych
""")

# Words in "-is" that take "es" after the "s" (not Greek "-is" -> "-es").
_IS_ISES = _words("""
iris tennis penis clitoris epidermis metropolis chrysalis
portcullis mantis trellis ibis
""")

# Greek "-is" -> "-es".
_SIS_ENDINGS = ("sis", "xis")

# Endings that decide the plural also inside longer words.
_COMPOUND_ENDINGS = (
    ("woman", "women"),
    ("grandchild", "grandchildren"),
    ("child", "children"),
    ("tooth", "teeth"),
    ("foot", "feet"),
    ("dormouse", "dormice"),
    ("mouse", "mice"),
    ("louse", "lice"),
)

_UNCHANGED_ENDINGS = (
    "fish", "sheep", "deer", "craft", "ware", "works", "moose",
)

# Endings from the list above that are regular in these words.
_ENDING_EXCEPTIONS = _words("""
tenderfoot bigfoot lightfoot blouse spouse
""")


def _match_compound(word):
    """Return the plural of a hyphenated or spaced compound, or None."""
    for sep in ("-", " "):
        if sep not in word:
            continue
        parts = word.split(sep)
        if len(parts) > 1 and all(parts):
            # mother-in-law, editor-in-chief, man-of-war, coat of arms
            if len(parts) > 2 and parts[1] in (
                    "in", "of", "at", "de", "on", "by", "to"):
                parts[0] = pluralize(parts[0])
            # attorney general, secretary general, court martial
            elif parts[-1] in ("general", "martial", "laureate", "elect",
                               "emeritus") and parts[0] not in (
                                   "major", "lieutenant", "brigadier"):
                parts[0] = pluralize(parts[0])
            else:
                parts[-1] = pluralize(parts[-1])
            return sep.join(parts)
    return None


def pluralize(word):
    """Return the plural of an English noun given in lower-case singular."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word

    compound = _match_compound(word)
    if compound is not None:
        return compound

    if len(word) == 1:
        return word + "'s"

    if word not in _ENDING_EXCEPTIONS:
        for singular, plural in _COMPOUND_ENDINGS:
            if word.endswith(singular) and word != "mongoose":
                return word[:-len(singular)] + plural
        if word.endswith(_UNCHANGED_ENDINGS):
            return word

    if word.endswith("man"):
        return word + "s" if word in _MAN_S else word[:-3] + "men"

    if word.endswith(_VES_ENDINGS):
        stem = word[:-2] if word.endswith("fe") else word[:-1]
        return stem + "ves"

    # Greek and Latin endings.
    if word.endswith(_SIS_ENDINGS):
        return word[:-2] + "es"
    if word.endswith("itis"):
        return word[:-2] + "ides"

    if word.endswith("z"):
        # waltz -> waltzes, buzz -> buzzes, quiz -> quizzes
        if word.endswith("quiz"):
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

    if word.endswith("o"):
        return word + ("es" if word in _O_ES else "s")

    return word + "s"
