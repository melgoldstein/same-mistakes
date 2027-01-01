"""English pluralization of singular, lower-case nouns (standard library only)."""


def _words(text):
    return frozenset(text.split())


# Irregular or otherwise unpredictable plurals, matched on the whole word.
_IRREGULAR = dict(pair.split(":") for pair in """
child:children person:people ox:oxen die:dice brother:brothers
foot:feet tooth:teeth goose:geese mouse:mice louse:lice
man:men woman:women penny:pennies quiz:quizzes whiz:whizzes fez:fezzes
gas:gases bus:buses yes:yeses
criterion:criteria phenomenon:phenomena automaton:automata
polyhedron:polyhedra
datum:data bacterium:bacteria curriculum:curricula memorandum:memoranda
addendum:addenda erratum:errata ovum:ova stratum:strata millennium:millennia
spectrum:spectra symposium:symposia corrigendum:corrigenda
desideratum:desiderata minutia:minutiae vita:vitae quantum:quanta septum:septa cilium:cilia
flagellum:flagella atrium:atria labium:labia scrotum:scrota
alumnus:alumni stimulus:stimuli nucleus:nuclei radius:radii fungus:fungi
cactus:cacti syllabus:syllabi focus:foci bacillus:bacilli locus:loci
terminus:termini thesaurus:thesauri calculus:calculi bronchus:bronchi
alveolus:alveoli embolus:emboli thrombus:thrombi meniscus:menisci
sarcophagus:sarcophagi oesophagus:oesophagi esophagus:esophagi
gladiolus:gladioli uterus:uteri tarsus:tarsi carpus:carpi
genus:genera cannoli:cannoli behalf:behalves corpus:corpora opus:opera viscus:viscera
alumna:alumnae larva:larvae vertebra:vertebrae alga:algae nebula:nebulae
pupa:pupae antenna:antennae formula:formulas supernova:supernovae
persona:personas tibia:tibiae fibula:fibulae scapula:scapulae
patella:patellae aorta:aortas bursa:bursae
index:indices appendix:appendices matrix:matrices vertex:vertices
apex:apices vortex:vortices cortex:cortices codex:codices helix:helices
cervix:cervices radix:radices calyx:calyces thorax:thoraces
larynx:larynges pharynx:pharynges phalanx:phalanges sphinx:sphinxes
axis:axes testis:testes pelvis:pelvises iris:irises
schema:schemata stigma:stigmata stoma:stomata lemma:lemmas
libretto:libretti paparazzo:paparazzi graffito:graffiti
tempo:tempos virtuoso:virtuosos
bureau:bureaus tableau:tableaux plateau:plateaus chateau:chateaux
beau:beaux trousseau:trousseaux
cherub:cherubs seraph:seraphim kibbutz:kibbutzim
madame:mesdames monsieur:messieurs mademoiselle:mesdemoiselles
runner-up:runners-up passerby:passersby hanger-on:hangers-on
looker-on:lookers-on onlooker:onlookers
passer-by:passers-by court-martial:courts-martial
attorney-general:attorneys-general notary-public:notaries-public
""".split())

# Words whose plural equals the singular.
_UNCHANGED = _words("""
sheep deer moose bison elk swine trout salmon pike carp cod halibut haddock
mackerel tuna bass perch squid shrimp fish shellfish
series species means headquarters barracks crossroads gallows innings
shambles chassis corps debris rendezvous patois bourgeois faux pas
aircraft spacecraft hovercraft watercraft offspring
chinese japanese portuguese vietnamese lebanese swiss sioux
information equipment furniture rice advice knowledge luggage baggage
software hardware firmware feedback news mathematics physics economics
scissors trousers pants jeans glasses pliers tongs shorts pyjamas pajamas
binoculars clothes thanks
measles mumps rabies diabetes kudos
samurai sushi
""")

# Endings that mark an unchanged plural in compounds (e.g. reindeer, swordfish).
_UNCHANGED_SUFFIXES = (
    "sheep", "deer", "fish", "craft", "works", "series", "species",
)

# Compounds of these irregular heads inflect like the head.
_HEAD_SUFFIXES = {
    "tooth": "teeth", "foot": "feet", "goose": "geese",
    "child": "children", "mouse": "mice", "louse": "lice",
}
_NOT_COMPOUND = _words("mongoose sabretooth sabertooth bigfoot tenderfoot lightfoot")

# Words ending in "man" that are not compounds of "man".
_MAN_REGULAR = _words("""
human shaman talisman caiman cayman ottoman german roman norman pitman
walkman desman dolman firman hetman leman ataman brahman dragoman
birman doberman pullman talesman ceriman
""")

# "-f"/"-fe" words that change to "-ves".
_F_TO_VES = _words("""
leaf loaf thief calf half self shelf wolf elf knife life wife sheaf
hoof scarf
""")
_F_COMPOUND_SUFFIXES = (
    "leaf", "loaf", "thief", "shelf", "wolf", "knife", "wife", "calf", "half",
    "self", "hoof",
)
_F_SPECIAL = {
    "midlife": "midlives", "afterlife": "afterlives", "lowlife": "lowlifes",
    "still-life": "still-lifes",
}

# "-o" words that take "-es"; all others take "-s".
_O_ES = _words("""
potato tomato hero echo veto torpedo embargo mosquito buffalo volcano tornado
domino cargo go no do bongo dingo flamingo bingo desperado innuendo mango
motto halo outgo superhero antihero forego tally-ho
""")

# "-ch" pronounced /k/, taking "-s".
_HARD_CH = _words("""
stomach epoch monarch patriarch matriarch oligarch anarch hierarch tetrarch
loch eunuch conch triptych diptych psych tech fintech biotech mach
""")

# "-man"/"-us"/"-is" handling.
_IS_REGULAR = _words("""
iris pelvis tennis penis mantis metropolis epidermis ibis trellis portcullis
clitoris glottis epiglottis cannabis acropolis necropolis chrysalis
""")

# Words doubling a final "s" or "z".
_DOUBLE = {"wiz": "wizzes", "swiz": "swizzes"}

# Compounds whose first element is the head: "mother-in-law", "man of war".
_PARTICLES = _words("in of on to at de au a la en by")


def pluralize(word):
    """Return the plural of an English singular noun given in lower case."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word
    if word in _F_SPECIAL:
        return _F_SPECIAL[word]

    # Multi-word and hyphenated compounds.
    for sep in (" ", "-"):
        if sep in word:
            parts = word.split(sep)
            if len(parts) > 2 and parts[1] in _PARTICLES:
                parts[0] = pluralize(parts[0])
            elif len(parts) == 2 and parts[1] in ("general", "martial", "elect",
                                                 "laureate", "emeritus"):
                parts[0] = pluralize(parts[0])
            else:
                parts[-1] = pluralize(parts[-1])
            return sep.join(parts)

    if word in _DOUBLE:
        return _DOUBLE[word]
    if word.endswith(_UNCHANGED_SUFFIXES):
        return word

    if word not in _NOT_COMPOUND:
        for head, plural in _HEAD_SUFFIXES.items():
            if word.endswith(head):
                return word[:-len(head)] + plural

    if word.endswith("man") and word not in _MAN_REGULAR:
        return word[:-3] + "men"
    if word.endswith("person"):
        return word[:-6] + "people"

    # f / fe
    if word in _F_TO_VES or word.endswith(_F_COMPOUND_SUFFIXES):
        stem = word[:-2] if word.endswith("fe") else word[:-1]
        return stem + "ves"

    # o
    if word.endswith("o"):
        return word + ("es" if word in _O_ES else "s")

    # y
    if word.endswith("y"):
        consonant_before = len(word) > 1 and word[-2] not in "aeiou"
        if consonant_before or word.endswith("quy"):
            return word[:-1] + "ies"
        return word + "s"

    # Greek and Latin endings
    if word.endswith("sis") and word not in _IS_REGULAR:
        return word[:-2] + "es"
    if word.endswith("xis") and word not in _IS_REGULAR:
        return word[:-2] + "es"
    if word.endswith("itis"):
        return word + "es"

    # Sibilants
    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"

    return word + "s"
