"""English pluralisation of singular, lower-case nouns.

Lookup order:
  1. phrases and hyphenated compounds (pluralise the head word)
  2. exact exceptions (irregular, unchanging, classical)
  3. compounds built on an irregular word ("firefly" is regular, "dormouse" is not)
  4. spelling rules
When English accepts two plurals, the one more usual in modern use is returned.
"""

import re

__all__ = ["pluralize"]


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Words whose plural cannot be derived by rule.
_IRREGULAR = _pairs("""
    man:men woman:women child:children person:people foot:feet tooth:teeth
    goose:geese mouse:mice louse:lice ox:oxen die:dice quiz:quizzes whiz:whizzes fez:fezzes
    gas:gases yes:yeses bus:buses plus:pluses pus:puses gnu:gnus

    this:these that:those i:we he:they she:they it:they
    myself:ourselves yourself:yourselves himself:themselves
    herself:themselves itself:themselves

    criterion:criteria phenomenon:phenomena automaton:automata
    noumenon:noumena polyhedron:polyhedra tetrahedron:tetrahedra
    prolegomenon:prolegomena organon:organa

    bacterium:bacteria datum:data erratum:errata ovum:ova
    addendum:addenda corrigendum:corrigenda desideratum:desiderata
    curriculum:curricula memorandum:memoranda millennium:millennia
    stratum:strata substratum:substrata spectrum:spectra quantum:quanta
    symposium:symposia agendum:agenda candelabrum:candelabra
    ilium:ilia septum:septa sanctum:sancta labium:labia cilium:cilia
    flagellum:flagella mycelium:mycelia endothelium:endothelia
    epithelium:epithelia atrium:atria

    alumnus:alumni bacillus:bacilli bronchus:bronchi cactus:cacti
    fungus:fungi stimulus:stimuli nucleus:nuclei radius:radii
    syllabus:syllabi locus:loci terminus:termini thesaurus:thesauri
    calculus:calculi tumulus:tumuli meniscus:menisci coccus:cocci
    streptococcus:streptococci staphylococcus:staphylococci
    gladiolus:gladioli uterus:uteri thrombus:thrombi embolus:emboli
    alveolus:alveoli annulus:annuli modulus:moduli nimbus:nimbi
    cumulus:cumuli stratus:strati magus:magi
    genus:genera opus:opera corpus:corpora viscus:viscera

    alumna:alumnae larva:larvae pupa:pupae vertebra:vertebrae alga:algae
    nebula:nebulae antenna:antennas formula:formulas persona:personas
    lacuna:lacunae exuvia:exuviae patella:patellae scapula:scapulae
    tibia:tibiae fibula:fibulae aorta:aortas

    index:indexes appendix:appendices matrix:matrices vertex:vertices
    vortex:vortices apex:apexes codex:codices cortex:cortices
    cervix:cervices helix:helices radix:radices latex:latices
    calyx:calyces larynx:larynges pharynx:pharynges phalanx:phalanges
    sphinx:sphinxes

    axis:axes testis:testes iris:irises penis:penises pelvis:pelvises
    clitoris:clitorises

    stigma:stigmata stoma:stomata schema:schemas lemma:lemmas

    seraph:seraphim cherub:cherubim kibbutz:kibbutzim
    tableau:tableaux beau:beaus bureau:bureaus chateau:chateaux
    plateau:plateaus gateau:gateaux trousseau:trousseaux
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles

    manservant:menservants still-life:still-lifes

    passerby:passersby hanger-on:hangers-on runner-up:runners-up
    looker-on:lookers-on onlooker:onlookers
""")

# Same form in singular and plural.
_UNCHANGED = _words("""
    sheep deer moose bison elk caribou reindeer swine cattle
    fish salmon trout cod pike carp bream halibut haddock mackerel tuna
    flounder sturgeon shrimp squid plankton krill whiting
    wildebeest grouse quail

    aircraft spacecraft hovercraft watercraft craft
    series species means headquarters barracks crossroads gallows works
    chassis corps debris rendezvous faux-pas bourgeois patois precis apropos
    shambles innings oats scissors pliers trousers jeans pants shorts
    binoculars tweezers pyjamas pajamas clothes premises thanks

    information equipment advice furniture luggage baggage homework
    housework software hardware firmware knowledge research evidence
    feedback music news traffic rice wheat
    machinery scenery jewelry pollution sewage
    mathematics physics economics politics athletics gymnastics
    wildlife tennis manganese
    measles mumps rabies diabetes herpes rickets
    chess billiards darts

    samurai sushi sake yen yuan won
""")

# Ends in -man but is not a compound of "man".
_MAN_TAKES_S = _words("""
    human shaman talisman ottoman caiman cayman german roman norman
    brahman walkman pitman hetman leman dolman firman
    ataman atman desman
""")

# -f / -fe words that change to -ves.
_F_TO_VES = _words("""
    calf half elf self shelf leaf loaf thief wolf sheaf
    knife life wife midwife hoof scarf wharf
""")
# Endings that mark a compound of one of those ("bookshelf", "penknife").
_F_COMPOUND = re.compile(
    r"(calf|half|shelf|leaf|loaf|thief|wolf|knife|wife|werewolf)$|"
    r"^(after|low|high|still|wild)life$|(?<=my|ur|im|er)self$"
)

# Consonant + o words that take -es (the rest take -s).
_O_TAKES_ES = _words("""
    potato tomato hero superhero antihero echo veto embargo torpedo volcano
    tornado mosquito buffalo domino cargo mango motto desperado dingo
    innuendo go no do foo outgo forgo undergo
""")

# "ch" pronounced /k/, so only -s.
_HARD_CH = _words("""
    stomach monarch patriarch matriarch oligarch anarch epoch eunuch loch
    conch hierarch tetrarch heptarch exarch autarch pibroch sassenach
    triptych diptych
""")

# -is words that simply take -es.
_IS_TAKES_ES = _words("""
    iris pelvis penis clitoris metropolis acropolis necropolis chrysalis
    mantis glottis epiglottis trellis portcullis ibis aegis cannabis
    marquis
""")

# Heads of compounds whose plural is irregular.
_COMPOUND_HEADS = (
    ("woman", "women"), ("child", "children"), ("tooth", "teeth"),
    ("foot", "feet"), ("goose", "geese"), ("mouse", "mice"),
    ("louse", "lice"), ("person", "people"),
)
# Words that merely end in one of those heads.
_FALSE_COMPOUNDS = {
    "mongoose": "mongooses",
    "blouse": "blouses",
    "tenderfoot": "tenderfoots",
    "bigfoot": "bigfoots",
    "chairperson": "chairpersons",
    "salesperson": "salespeople",
}

_PREPOSITIONS = _words("in of on at to by de en au aux")
# In these titles the first word is the noun.
_HEAD_FIRST = _words("""
    attorney-general secretary-general postmaster-general surgeon-general
    solicitor-general governor-general court-martial notary-public
    poet-laureate heir-apparent heir-presumptive knight-errant
""")


def _compound(word):
    """Pluralise a hyphenated or spaced compound, or return None."""
    parts = re.split(r"([ -])", word)
    if len(parts) < 3 or not parts[0] or not parts[-1]:
        return None
    names = parts[0::2]
    head = len(parts) - 1
    if "-".join(names) in _HEAD_FIRST:
        head = 0
    else:
        for i in range(2, len(parts) - 1, 2):
            if parts[i] in _PREPOSITIONS:
                head = i - 2
                break
        else:
            # "passer-by", "runner-up", "hanger-on"
            if names[-1] in {"by", "up", "on"} and names[-2].endswith("er"):
                head -= 2
    parts[head] = pluralize(parts[head])
    return "".join(parts)


def pluralize(word):
    """Return the plural of a singular, lower-case English noun."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED:
        return word
    if " " in word or "-" in word:
        result = _compound(word)
        if result is not None:
            return result
    if word in _FALSE_COMPOUNDS:
        return _FALSE_COMPOUNDS[word]

    # Compounds of irregular and unchanging words.
    for head, plural in _COMPOUND_HEADS:
        if word.endswith(head):
            return word[: -len(head)] + plural
    if word.endswith("man") and word not in _MAN_TAKES_S:
        return word[:-3] + "men"
    if word.endswith(("fish", "sheep", "deer", "craft", "pox", "works")):
        return word
    # Nationalities: "japanese", "portuguese" (but "cheese", "obese").
    if word.endswith(("nese", "guese", "maltese", "lese", "mese")) and word != "manganese":
        return word

    # -f, -fe
    if word in _F_TO_VES or _F_COMPOUND.search(word):
        stem = word[:-2] if word.endswith("fe") else word[:-1]
        return stem + "ves"

    # -o
    if word.endswith("o"):
        return word + ("es" if word in _O_TAKES_ES else "s")

    # -y
    if word.endswith("y"):
        if word.endswith("quy") or (len(word) > 1 and word[-2] not in "aeiou"):
            return word[:-1] + "ies"
        return word + "s"

    # Greek -sis: "analysis", "crisis", "thesis".
    if word.endswith("sis"):
        return word[:-2] + "es"
    if word in _IS_TAKES_ES:
        return word + "es"
    if word.endswith("itis"):
        return word[:-2] + "ides"

    # Sibilant endings.
    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"

    return word + "s"
