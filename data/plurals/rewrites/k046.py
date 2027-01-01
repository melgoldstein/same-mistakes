"""English noun pluralisation.

pluralize(word) takes a singular, lower-case noun and returns its most usual
plural. Where dictionaries allow both a classical and a regular plural, the one
more common in everyday writing is chosen.

Lookup order: phrases, whole-word exceptions, compound endings, Latin/Greek
word lists, general spelling rules.
"""

__all__ = ["pluralize"]


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Plural identical to the singular (includes mass nouns and pluralia tantum).
_INVARIANT = _words("""
    sheep deer moose bison elk swine salmon trout cod halibut mackerel pike
    carp tuna squid shrimp grouse quail reindeer caribou wildebeest mahimahi
    fish series species means headquarters barracks gallows crossroads
    shambles innings chassis corps debris rendezvous bourgeois patois faux
    pas chamois precis apropos sioux swiss aircraft spacecraft hovercraft
    watercraft offspring kudos

    equipment information rice money furniture luggage baggage advice
    knowledge traffic homework housework software hardware firmware
    malware freeware shareware middleware feedback research evidence music
    weather news progress pasta pollution
    electricity
    machinery scenery jewelry jewellery stationery livestock wildlife
    clothing mathematics physics economics politics ethics gymnastics
    athletics linguistics electronics acoustics aerobics genetics logistics
    measles mumps rabies diabetes herpes rickets shingles billiards
    checkers draughts

    jeans pants trousers shorts scissors pliers tweezers binoculars glasses
    pajamas pyjamas clothes goggles tongs shears

    japanese chinese portuguese vietnamese lebanese sudanese maltese
    burmese senegalese
""")

# Words that fit no rule (or would be caught by the wrong one).
_IRREGULAR = _pairs("""
    child:children person:people man:men woman:women foot:feet tooth:teeth
    goose:geese mouse:mice louse:lice ox:oxen die:dice penny:pennies
    brother-in-arms:brothers-in-arms

    cactus:cacti focus:focuses fungus:fungi nucleus:nuclei radius:radii
    stimulus:stimuli syllabus:syllabi alumnus:alumni bacillus:bacilli
    locus:loci terminus:termini calculus:calculi thesaurus:thesauri
    magus:magi tumulus:tumuli sarcophagus:sarcophagi oesophagus:oesophagi
    esophagus:esophagi bronchus:bronchi embolus:emboli thrombus:thrombi
    meniscus:menisci uterus:uteri gladiolus:gladioli
    narcissus:narcissi

    corpus:corpora genus:genera opus:opuses viscus:viscera

    alga:algae larva:larvae pupa:pupae vertebra:vertebrae alumna:alumnae
    antenna:antennae nebula:nebulae supernova:supernovae vita:vitae
    persona:personas

    bacterium:bacteria datum:data erratum:errata ovum:ova
    stratum:strata substratum:substrata addendum:addenda
    corrigendum:corrigenda curriculum:curricula memorandum:memoranda
    millennium:millennia spermatozoon:spermatozoa desideratum:desiderata
    quantum:quanta atrium:atria septum:septa labium:labia
    cilium:cilia flagellum:flagella mycelium:mycelia
    phenomenon:phenomena criterion:criteria automaton:automata
    noumenon:noumena

    axis:axes testis:testes pelvis:pelvises iris:irises
    appendix:appendices matrix:matrices vertex:vertices index:indices
    apex:apexes vortex:vortices cortex:cortices codex:codices
    helix:helices cervix:cervices radix:radices latex:latices
    simplex:simplices

    schema:schemata stigma:stigmata lemma:lemmas
    cherub:cherubim seraph:seraphim kibbutz:kibbutzim
    beau:beaux bureau:bureaus tableau:tableaux chateau:chateaux
    plateau:plateaus trousseau:trousseaux gateau:gateaux
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles

    quiz:quizzes whiz:whizzes fez:fezzes gas:gases yes:yeses
    bus:buses plus:pluses

    stomach:stomachs epoch:epochs monarch:monarchs patriarch:patriarchs
    matriarch:matriarchs oligarch:oligarchs anarch:anarchs eunuch:eunuchs
    loch:lochs conch:conchs tech:techs psych:psychs

    human:humans german:germans roman:romans shaman:shamans
    talisman:talismans caiman:caimans cayman:caymans ottoman:ottomans
    walkman:walkmans pitman:pitmans
    ataman:atamans hetman:hetmans leman:lemans firman:firmans norman:normans mussulman:mussulmans
    dragoman:dragomans

    goof:goofs
    mongoose:mongooses
    hoof:hooves scarf:scarves dwarf:dwarfs

    passerby:passersby hanger-on:hangers-on looker-on:lookers-on
    runner-up:runners-up passer-by:passers-by
""")

# Compounds built on these nouns inflect like the noun itself
# ("grandchild", "bigfoot", "dormouse", "policewoman").
_COMPOUND_HEADS = ("child", "woman", "tooth", "mouse", "louse", "goose",
                   "foot", "fish", "sheep", "deer", "craft", "person")
_COMPOUND_EXCEPTIONS = _pairs(
    "mongoose:mongooses tenderfoot:tenderfoots")
_OX_COMPOUNDS = _words("musk-ox muskox")

# -f / -fe words that change to -ves (matched as whole word or compound end).
_F_TO_VES = _words("""
    calf half elf self shelf leaf loaf thief wolf knife life wife midwife
    sheaf
""")
_VES_PREFIXED = ("shelf", "leaf", "loaf", "thief", "wolf", "knife", "wife",
                 "life", "self", "calf", "half")

# -o words that take -es; all other -o words take -s.
_O_TAKES_ES = _words("""
    hero potato tomato echo veto torpedo embargo mosquito volcano tornado
    buffalo cargo domino mango motto go no do dingo innuendo mato flamingo
    superhero antihero desperado outgo forgo undergo bingo lingo
""")

# -is words that are not Greek-style (others become -es).
_IS_REGULAR = _words("""
    tennis clitoris epidermis metropolis acropolis necropolis
    megalopolis trellis mantis ibis portcullis penis bronchitis
""")

# Words ending in "ch" pronounced /k/.
_HARD_CH_ENDINGS = ("stomach", "monarch", "epoch", "eunuch", "triarch",
                    "oligarch",
                    "monastich", "hemistich", "distich")

_PREPOSITIONAL = _words("in of at to on de en a")
_PARTICLES = _words("by on up in out off over back down away")
_POSTPOSITIVE_HEADS = _words(
    "attorney notary secretary surgeon postmaster governor consul")
_POSTPOSITIVE_TAILS = _words("general martial public royal laureate elect")


def pluralize(word):
    """Return the plural of the singular, lower-case English noun *word*."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _INVARIANT:
        return word
    if " " in word:
        return _phrase(word, " ")
    if "-" in word:
        return _phrase(word, "-")
    return _single(word)


def _phrase(word, sep):
    """Pluralise the head of a spaced or hyphenated compound."""
    parts = word.split(sep)
    head = len(parts) - 1
    if len(parts) > 2 and parts[1] in _PREPOSITIONAL:
        head = 0                      # mother-in-law, bird of prey
    elif len(parts) == 2 and head:
        first, last = parts
        if first in _POSTPOSITIVE_HEADS and last in _POSTPOSITIVE_TAILS:
            head = 0                  # attorney general
        elif last in _PARTICLES and first.endswith("er"):
            head = 0                  # passer-by
        elif first == "court" and last == "martial":
            head = 0
    if parts[head]:
        parts[head] = pluralize(parts[head])
    return sep.join(parts)


def _single(word):
    if len(word) == 1:
        return word + "'s"

    if word in _COMPOUND_EXCEPTIONS:
        return _COMPOUND_EXCEPTIONS[word]
    if word in _OX_COMPOUNDS:
        return word + "en"
    for head in _COMPOUND_HEADS:
        if word.endswith(head) and len(word) > len(head):
            prefix = word[:-len(head)]
            if head in _INVARIANT or head == "craft":
                return word
            if head == "person":
                return prefix + "people"
            return prefix + _IRREGULAR[head]
    if word.endswith("human"):
        return word + "s"
    if word.endswith("man"):
        return word[:-3] + "men"     # exceptions are in _IRREGULAR

    if word in _F_TO_VES or word.endswith(_VES_PREFIXED):
        if word.endswith("fe"):
            return word[:-2] + "ves"
        if word.endswith("f"):
            return word[:-1] + "ves"

    if word.endswith("o"):
        return word + ("es" if word in _O_TAKES_ES else "s")

    if word.endswith("is"):
        if word in _IS_REGULAR or word.endswith("itis"):
            return word + "es"
        return word[:-2] + "es"      # analysis, crisis, thesis

    if word.endswith("trix"):
        return word[:-1] + "ces"     # executrix, aviatrix

    if word.endswith("y"):
        vowel_before = word[-2] in "aeiou" and not word.endswith("quy")
        return word + "s" if vowel_before else word[:-1] + "ies"

    if word.endswith("ch"):
        return word + ("s" if word.endswith(_HARD_CH_ENDINGS) else "es")

    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"

    return word + "s"
