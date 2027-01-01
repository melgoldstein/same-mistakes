"""English noun pluralization using only the standard library."""

__all__ = ["pluralize"]


def _words(text):
    return frozenset(text.split())


# Whole-word irregular plurals (checked before any rule).
_IRREGULAR = dict(pair.split(":") for pair in """
child:children person:people man:men woman:women human:humans ox:oxen
foot:feet tooth:teeth goose:geese mouse:mice louse:lice die:dice penny:pennies
brother-in-arms:brothers-in-arms passerby:passersby looker-on:lookers-on
hanger-on:hangers-on runner-up:runners-up passer-by:passers-by
quiz:quizzes whiz:whizzes fez:fezzes biz:bizzes swiz:swizzes sis:sises
missis:missises manservant:menservants man-servant:menservants
woman-servant:women-servants stand-by:stand-bys lay-by:lay-bys gas:gases yes:yeses
bus:buses plus:pluses pus:puses
criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra taxon:taxa noumenon:noumena phylum:phyla ilium:ilia
sacrum:sacra ischium:ischia maxilla:maxillae testatrix:testatrices
executrix:executrices aviatrix:aviatrices dominatrix:dominatrices
paterfamilias:patresfamilias materfamilias:matresfamilias
datum:data bacterium:bacteria medium:media curriculum:curricula
memorandum:memoranda millennium:millennia stratum:strata ovum:ova
erratum:errata addendum:addenda corrigendum:corrigenda desideratum:desiderata
spectrum:spectra quantum:quanta symposium:symposia septum:septa
atrium:atria bacillus:bacilli cilium:cilia flagellum:flagella
mitochondrion:mitochondria ganglion:ganglia
labium:labia scrotum:scrota diverticulum:diverticula
alumnus:alumni stimulus:stimuli nucleus:nuclei radius:radii fungus:fungi
cactus:cacti syllabus:syllabi focus:foci locus:loci bronchus:bronchi
thesaurus:thesauri terminus:termini calculus:calculi embolus:emboli
thrombus:thrombi meniscus:menisci sarcophagus:sarcophagi
esophagus:esophagi oesophagus:oesophagi humerus:humeri femur:femurs
gladiolus:gladioli narcissus:narcissi magus:magi tumulus:tumuli
homunculus:homunculi annulus:annuli modulus:moduli uterus:uteri
villus:villi coccus:cocci streptococcus:streptococci
staphylococcus:staphylococci alveolus:alveoli glomerulus:glomeruli
genus:genera opus:opera corpus:corpora viscus:viscera
alumna:alumnae larva:larvae pupa:pupae vertebra:vertebrae alga:algae
antenna:antennae nebula:nebulae supernova:supernovae nova:novae
patella:patellae scapula:scapulae tibia:tibiae fibula:fibulae
ulna:ulnae clavicula:claviculae aorta:aortae hypha:hyphae lacuna:lacunae
exuvia:exuviae minutia:minutiae persona:personas formula:formulas
index:indexes appendix:appendices matrix:matrices vertex:vertices
vortex:vortices apex:apexes cortex:cortices codex:codices latex:latexes
helix:helices cervix:cervices radix:radices calyx:calyces
thorax:thoraxes larynx:larynges pharynx:pharynges phalanx:phalanges
sphinx:sphinxes
axis:axes testis:testes pelvis:pelvises iris:irises penis:penises
clitoris:clitorises trellis:trellises tennis:tennis
stigma:stigmas stoma:stomata schema:schemas lemma:lemmas
corpus-delicti:corpora-delicti
monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
mister:misters mr:messrs mrs:mesdames ms:mses
seraph:seraphim cherub:cherubs kibbutz:kibbutzim goy:goyim
libretto:librettos tempo:tempos virtuoso:virtuosos
graffito:graffiti paparazzo:paparazzi
beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux plateau:plateaus
trousseau:trousseaux gateau:gateaux rondeau:rondeaux bandeau:bandeaux
portmanteau:portmanteaus flambeau:flambeaux
corps:corps
""".split())

# Same form in singular and plural.
_UNCHANGED = _words("""
sheep deer fish moose swine bison salmon trout cod pike carp tuna halibut
mackerel haddock bream turbot flounder whitebait shrimp squid offal
aircraft spacecraft hovercraft watercraft
series species means headquarters barracks crossroads gallows innings
chassis debris rendezvous bourgeois faux-pas patois pince-nez
precis apropos mews shambles kudos
scissors trousers pants jeans shorts pliers tweezers binoculars forceps
spectacles pajamas pyjamas clothes tongs shears
news mathematics physics economics politics ethics athletics gymnastics
linguistics measles mumps rabies diabetes herpes billiards
offspring salmon information equipment rice furniture luggage baggage software hardware
firmware malware feedback knowledge advice homework
swiss
sioux iroquois grouse quail elk reindeer wildebeest
yen yuan won baht rand
samurai sushi
""")

# Endings that stay unchanged (compounds of the words above).
_UNCHANGED_ENDINGS = (
    "sheep", "deer", "fish", "craft", "moose", "works", "series", "species",
    "ese",
)
# Words ending in "ese" that are ordinary count nouns.
_ESE_REGULAR = _words("""
cheese geese obese these diocese manganese rhese frieze reese sleaze
""")
_CRAFT_REGULAR = _words("craft handicraft witchcraft woodcraft statecraft")

# Words ending in "man" that simply take "s".
_MAN_REGULAR = _words("""
human german roman shaman talisman ottoman caiman cayman dragoman walkman
norman brahman mussulman hetman atman dolman leman liman firman ataman
hanuman pullman truman doberman desman ceriman superhuman subhuman nonhuman
prehuman inhuman
""")

# -f / -fe words that change to -ves.
_VES_WHOLE = dict(pair.split(":") for pair in """
calf:calves half:halves elf:elves self:selves shelf:shelves wolf:wolves
leaf:leaves loaf:loaves thief:thieves sheaf:sheaves knife:knives
life:lives wife:wives midwife:midwives scarf:scarves hoof:hooves
dwarf:dwarfs wharf:wharves beef:beefs
""".split())
# Endings safe to apply to compounds (bookshelf, werewolf, penknife...).
_VES_ENDINGS = ("shelf", "wolf", "leaf", "loaf", "thief", "knife", "wife",
                "calf", "half", "sheaf", "scarf", "hoof", "wharf")
_VES_COMPOUNDS = dict(pair.split(":") for pair in """
himself:themselves herself:themselves itself:themselves myself:ourselves
yourself:yourselves ourself:ourselves mantelshelf:mantelshelves
afterlife:afterlives lowlife:lowlifes still-life:still-lifes
""".split())

# -o words that take "es" (the rest take "s").
_O_ES = _words("""
potato tomato hero echo veto torpedo embargo mosquito buffalo volcano
tornado domino cargo mango go no undergo forego outgo desperado innuendo
motto superhero antihero dingo calico mato haloo
""")

# -ch words with a hard "k" sound take "s".
_HARD_CH = _words("""
stomach monarch patriarch matriarch oligarch anarch hierarch tetrarch
heptarch autarch exarch epoch eunuch loch conch triptych diptych pibroch
sassenach tech mach
""")

# Greek/Latin -is -> -es endings.
_IS_ENDINGS = ("sis", "xis")

# Compounds of these Latin and Greek roots.
_SUFFIX_IRREGULAR = (
    ("bacterium", "bacteria"), ("bacillus", "bacilli"),
    ("coccus", "cocci"), ("mycosis", "mycoses"),
)

# "-man" style endings for compounds.
_COMPOUND_ENDINGS = (
    ("woman", "women"), ("man", "men"), ("foot", "feet"), ("tooth", "teeth"),
    ("goose", "geese"), ("mouse", "mice"), ("louse", "lice"),
    ("child", "children"), ("person", "people"),
)
_COMPOUND_REGULAR = _words("mongoose tenderfoot bigfoot sabretooth sabertooth")

# Head nouns that come first: "attorney general", "court martial".
_POSTPOSITIVE = _words("""
attorney surgeon postmaster solicitor consul inspector secretary notary
""")
_POST_ADJECTIVES = _words("general martial public")
_PARTICLES = _words("""
in of on at to by up de du la le en a-la with from for off out over under
and au aux
""")
# Hyphenated words whose first part is the head noun.
_HEAD_FIRST = _words("""
mother father brother sister son daughter parent passer hanger looker runner
editor commander maid man lady aide chief coat right bill jack
""")


def _match_suffix(word, suffix):
    return len(word) > len(suffix) and word.endswith(suffix)


def _phrase(word):
    """Pluralize an open or hyphenated compound."""
    sep = " " if " " in word else "-"
    parts = word.split(sep)
    head = len(parts) - 1
    if len(parts) > 2 and parts[1] in _PARTICLES:
        head = 0
    elif len(parts) == 2 and (
        (parts[0] in _POSTPOSITIVE and parts[1] in _POST_ADJECTIVES)
        or word in ("court martial", "court-martial", "poet laureate",
                    "poet-laureate", "knight errant", "knight-errant",
                    "heir apparent", "heir-apparent", "notary public")
    ):
        head = 0
    elif len(parts) == 2 and parts[1] in _PARTICLES and parts[0] in _HEAD_FIRST:
        head = 0  # passer-by, hanger-on, runner-up
    parts[head] = pluralize(parts[head])
    return sep.join(parts)


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word
    if word in _VES_COMPOUNDS:
        return _VES_COMPOUNDS[word]
    if " " in word or "-" in word:
        return _phrase(word)
    if word.endswith("'s"):
        return word + "es"

    # Unchanged compounds: swordfish, reindeer, spacecraft, waterworks.
    for end in _UNCHANGED_ENDINGS:
        if _match_suffix(word, end):
            if end == "ese" and (word in _ESE_REGULAR or word.endswith("cheese")):
                break
            if end == "craft" and word in _CRAFT_REGULAR:
                break
            return word

    # Compounds of irregular nouns.
    if word not in _COMPOUND_REGULAR and word not in _MAN_REGULAR:
        for end, plural in _COMPOUND_ENDINGS:
            if _match_suffix(word, end):
                if end == "person":
                    if word in ("salesperson", "businessperson"):
                        return word[:-6] + "people"
                    return word + "s"
                return word[:-len(end)] + plural
    for end, plural in _SUFFIX_IRREGULAR:
        if _match_suffix(word, end):
            return word[:-len(end)] + plural

    # f / fe -> ves
    if word in _VES_WHOLE:
        return _VES_WHOLE[word]
    for end in _VES_ENDINGS:
        if _match_suffix(word, end):
            return word[:-len(end)] + _VES_WHOLE[end]

    # Greek -is -> -es: analysis, crisis, thesis, diagnosis.
    if word.endswith(_IS_ENDINGS):
        return word[:-2] + "es"

    if word.endswith("z"):
        return word + "es"
    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith(("s", "x", "sh")):
        return word + "es"

    if word.endswith("y"):
        # consonant + y, or "quy" as in soliloquy
        if len(word) > 1 and (word[-2] not in "aeiou" or
                              (word.endswith("quy"))):
            return word[:-1] + "ies"
        return word + "s"

    if word.endswith("o"):
        return word + ("es" if word in _O_ES else "s")

    return word + "s"
