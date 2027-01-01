"""Form the plural of a singular, lower-case English noun: pluralize(word).

Lookup goes from the most specific knowledge to the most general:

1. whole-word tables (irregular and unchanging nouns, classical plurals);
2. multi-word and hyphenated nouns, where the head noun is inflected;
3. endings that carry an irregular plural into compounds (-man, -wife, ...);
4. known irregular nouns behind a common prefix (micro-, super-, ...);
5. ordinary spelling rules.

Where usage is divided, the more common modern form is preferred.
"""

import re

__all__ = ["pluralize"]


def _pairs(text):
    """Read 'singular:plural' items separated by whitespace."""
    return dict(item.split(":") for item in text.split())


def _swap(ending, replacement, words):
    """Map each word to itself with `ending` replaced by `replacement`."""
    return {w: w[: len(w) - len(ending)] + replacement for w in words.split()}


# --- Nouns with the same form in singular and plural -----------------------

_UNCHANGED = set("""
    sheep deer moose bison swine elk grouse quail fish salmon trout cod carp
    pike squid shrimp plaice halibut mackerel haddock tuna bream turbot hake
    whitebait krill kudu wildebeest cattle poultry vermin livestock
    aircraft spacecraft hovercraft watercraft rotorcraft
    offspring series species means headquarters barracks crossroads gallows
    innings corps rendezvous chassis debris patois chamois bourgeois faux-pas
    sweepstakes shambles kudos bellows mews precis apropos undies
    scissors trousers pants shorts jeans pliers tongs tweezers binoculars
    glasses spectacles goggles pajamas pyjamas tights leggings knickers
    overalls shears clippers secateurs forceps biceps triceps quadriceps
    clothes thanks alms amends riches remains surroundings congratulations
    news measles mumps rabies diabetes herpes rickets shingles molasses
    billiards dominoes doldrums smithereens suds dregs
    people police folk gentry clergy
    swiss sioux iroquois inuit maori samurai sashimi sushi jinn
    yen yuan renminbi baht won rand kwacha ringgit quid sen satang
    hertz siemens lux gross
    information equipment furniture luggage baggage homework housework
    software hardware firmware malware freeware shareware spyware glassware
    silverware tableware kitchenware earthenware
    advice evidence knowledge machinery scenery jewelry jewellery underwear
    footwear music traffic weather wildlife mankind humankind rice garbage
    rubbish luck progress research feedback electricity happiness bread
    butter mud
""".split())

# --- Irregular nouns -------------------------------------------------------

_IRREGULAR = _pairs("""
    ox:oxen child:children foot:feet goose:geese tooth:teeth mouse:mice
    louse:lice man:men woman:women person:people die:dice penny:pennies
    quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes biz:bizzes swiz:swizzes
    myself:ourselves yourself:yourselves himself:themselves
    herself:themselves itself:themselves oneself:oneselves
    passerby:passersby manservant:menservants
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    gentleman:gentlemen
    corpus:corpora genus:genera viscus:viscera
    larynx:larynges pharynx:pharynges coccyx:coccyges calyx:calyces
    meninx:meninges syrinx:syringes phalanx:phalanxes
    ephemeris:ephemerides cyclops:cyclopes sphinx:sphinxes
    stigma:stigmata stoma:stomata stemma:stemmata
    seraph:seraphim kibbutz:kibbutzim goy:goyim moshav:moshavim
    chateau:chateaux tableau:tableaux gateau:gateaux rondeau:rondeaux
    flambeau:flambeaux nouveau:nouveaux
    graffito:graffiti paparazzo:paparazzi castrato:castrati
    mafioso:mafiosi cognoscente:cognoscenti literato:literati
    panino:panini biscotto:biscotti
    krone:kroner krona:kronor lev:leva eyrir:aurar loti:maloti
    jinni:jinn djinni:djinn
    tipstaff:tipstaves
    lowlife:lowlifes still-life:still-lifes
    tenderfoot:tenderfoots bigfoot:bigfoots
    sabertooth:sabertooths bluetooth:bluetooths
    muskox:muskoxen bijou:bijoux billet-doux:billets-doux talus:tali
""")

_CLASSICAL = {
    **_swap("us", "i", """
        alumnus cactus focus fungus nucleus radius stimulus syllabus bacillus
        locus terminus thesaurus colossus cumulus stratus cirrus magus papyrus
        sarcophagus esophagus oesophagus modulus calculus incubus succubus
        tumulus torus villus gladiolus narcissus hypothalamus thalamus
        thrombus embolus humerus homunculus annulus bronchus tarsus
        metatarsus carpus metacarpus meniscus nevus naevus
        sulcus gyrus fundus hamulus malleolus glomerulus canaliculus
        nucleolus tophus umbilicus oculus famulus cumulonimbus
        lactobacillus acinus alveolus limbus ramus abacus
        cestus denarius sestertius volvulus discobolus
    """),
    **_swap("um", "a", """
        bacterium datum medium memorandum erratum ovum stratum substratum
        addendum curriculum symposium millennium spectrum quantum momentum
        desideratum candelabrum corrigendum honorarium consortium cranium
        paramecium septum labium sporangium phylum subphylum maximum minimum
        optimum extremum equilibrium flagellum cilium cerebellum dictum
        epithelium endothelium mycelium agendum effluvium ilium ischium
        atrium myocardium pericardium endocardium haustorium antheridium
        archegonium prothallium basidium conidium operculum reticulum
        cerebrum infusorium continuum compendium
        residuum gynoecium androecium perineum peritoneum
        hilum ostium velum triclinium scholium simulacrum
        rostrum aerarium quinquennium triennium biennium
    """),
    **_swap("on", "a", """
        phenomenon epiphenomenon criterion automaton ganglion mitochondrion
        noumenon prolegomenon taxon organon chondrion parhelion perihelion
        aphelion hyperbaton asyndeton
    """),
    **_swap("a", "ae", """
        alga larva alumna vertebra antenna nebula pupa minutia lacuna
        supernova nova hypha tibia fibula scapula patella bursa papilla
        maxilla trachea ulna stria axilla exuvia fossa lamina lamella
        costa seta scala chela tessera macula cypsela
        ala ampulla aureola bulla intima glabella
        trabecula tegula blastula gastrula morula planula
    """),
    **_swap("ex", "ices", """
        index vertex vortex codex cortex simplex caudex pontifex murex apex
        subindex
    """),
    **_swap("ix", "ices", "appendix helix radix calix varix matrix"),
    **_swap("is", "es", "axis testis neuraxis"),
}

_F_TO_VES = {
    **_swap("f", "ves", """
        calf half elf self shelf wolf leaf loaf thief sheaf hoof scarf wharf
        dwarf behalf
    """),
    **_swap("fe", "ves", "knife life wife"),
}

_O_TO_OES = _swap("", "es", """
    potato tomato hero echo veto torpedo embargo mosquito buffalo domino
    mango volcano tornado cargo negro mulatto motto desperado peccadillo
    bastinado go no jingo dingo farrago virago stucco calico innuendo
    portico fresco magnifico grotto bilbo lingo dado
    supercargo bravado undergo forego
""")

_EXACT = {**_F_TO_VES, **_O_TO_OES, **_CLASSICAL, **_IRREGULAR}

# --- Phrases ---------------------------------------------------------------

# Written with spaces here; hyphenated spellings are matched as well.
_PHRASES = dict(line.strip().split(" > ") for line in """
    faux pas > faux pas
    vis a vis > vis a vis
    cat o' nine tails > cat o' nine tails
    homo sapiens > homo sapiens
    court martial > courts martial
    attorney general > attorneys general
    solicitor general > solicitors general
    surgeon general > surgeons general
    secretary general > secretaries general
    governor general > governors general
    director general > directors general
    inspector general > inspectors general
    postmaster general > postmasters general
    auditor general > auditors general
    consul general > consuls general
    sergeant major > sergeants major
    notary public > notaries public
    poet laureate > poets laureate
    heir apparent > heirs apparent
    heir presumptive > heirs presumptive
    princess royal > princesses royal
    knight errant > knights errant
    body politic > bodies politic
    professor emeritus > professors emeriti
    president elect > presidents elect
    governor elect > governors elect
    mayor elect > mayors elect
    battle royal > battles royal
    time immemorial > times immemorial
    fee simple > fees simple
    hors d'oeuvre > hors d'oeuvres
    femme fatale > femmes fatales
    bete noire > betes noires
    bête noire > bêtes noires
    cause celebre > causes celebres
    cause célèbre > causes célèbres
    enfant terrible > enfants terribles
    agent provocateur > agents provocateurs
    objet d'art > objets d'art
    coup d'etat > coups d'etat
    coup d'état > coups d'état
    coup de grace > coups de grace
    grand prix > grands prix
    nouveau riche > nouveaux riches
    cul de sac > cul de sacs
    curriculum vitae > curricula vitae
    modus operandi > modi operandi
    modus vivendi > modi vivendi
    persona non grata > personae non gratae
    locum tenens > locum tenentes
    lapsus linguae > lapsus linguae
    gluteus maximus > glutei maximi
    lord chancellor > lord chancellors
    still life > still lifes
    tete a tete > tete a tetes
    roman a clef > romans a clef
    man servant > men servants
    woman doctor > women doctors
    bride to be > brides to be
    mother to be > mothers to be
    father to be > fathers to be
    good for nothing > good for nothings
    free for all > free for alls
    stick in the mud > stick in the muds
    jack in the box > jack in the boxes
    jack in the pulpit > jack in the pulpits
    jack o' lantern > jack o' lanterns
    will o' the wisp > will o' the wisps
    hole in the wall > hole in the walls
    love in a mist > love in a mists
    ne'er do well > ne'er do wells
""".strip().splitlines())

# "mother-in-law", "man-of-war", "aide-de-camp": the first noun is the head.
_HEAD_FIRST = re.compile(
    r"^([^\s-]+)([\s-](?:in|of|at|de|du|des|en|to|for|on|under|over|by|"
    r"with|without|about|after|out)[\s-].+)$")
# "runner-up", "hanger-on", "passer-by": agent noun followed by a particle.
_AGENT_PARTICLE = re.compile(
    r"^([^\s-]+(?:er|or))([\s-](?:up|on|by|in|out|off|down|through|away))$")
_NOT_A_HEAD = set("up down out off on in over well face day end one two "
                  "back hand good free cover power lower".split())

# --- Endings ---------------------------------------------------------------

# Nouns in -man that are not compounds of "man".
_MAN_REGULAR = set("""
    human superhuman subhuman nonhuman inhuman prehuman protohuman german
    roman norman shaman ottoman talisman caiman cayman brahman mussulman
    turkoman turcoman ataman hetman desman dragoman toman daman saman soman
    pullman walkman hanuman burman oman
""".split())

_ESE_REGULAR = ("cheese", "headcheese", "diocese", "archdiocese")

# (ending, plural ending, words to leave alone)
_COMPOUND_ENDINGS = [
    ("man", "men", _MAN_REGULAR),
    ("person", "people", ()),
    ("child", "children", ()),
    ("mouse", "mice", ()),
    ("louse", "lice", ("blouse", "overblouse")),
    ("foot", "feet", ()),
    ("tooth", "teeth", ()),
    ("goose", "geese", ("mongoose",)),
    ("wife", "wives", ()),
    ("knife", "knives", ()),
    ("life", "lives", ()),
    ("wolf", "wolves", ()),
    ("shelf", "shelves", ()),
    ("self", "selves", ()),
    ("leaf", "leaves", ()),
    ("loaf", "loaves", ()),
    ("thief", "thieves", ()),
    ("calf", "calves", ()),
    ("quiz", "quizzes", ()),
    ("penny", "pennies", ()),
    ("fish", "fish", ()),
    ("deer", "deer", ()),
    ("sheep", "sheep", ()),
    ("ics", "ics", ()),
    ("ese", "ese", _ESE_REGULAR),
    ("coccus", "cocci", ()),
    ("bacterium", "bacteria", ()),
    ("hedron", "hedra", ()),
    ("zoon", "zoa", ()),
    ("zoan", "zoans", ()),
    ("trix", "trices", ()),
    ("sis", "ses", ("sis", "cassis")),
]

_PREFIX = re.compile(
    r"^(?:anti|arch|auto|bio|co|counter|cyber|demi|electro|endo|epi|exo|extra|"
    r"fore|hyper|hypo|infra|inter|intra|macro|mega|meta|micro|mid|mini|mis|"
    r"mono|multi|nano|neo|non|out|over|para|photo|poly|post|pre|proto|pseudo|"
    r"re|semi|sub|super|tele|trans|tri|ultra|un|under|uni)-?(.{4,})$")

# -ch pronounced /k/ (or /x/) takes a plain -s.
_HARD_CH = re.compile(
    r"(?:stomach|eunuch|pentateuch|sumach|almanach|czech|cromlech|(?<!o)och|"
    r"ych|tech|mach|bach|"
    r"(?:mon|patri|matri|olig|hier|tetr|ex|gen|heresi|squire|ethn|poly|tri|"
    r"an|top)arch)$")

_SIBILANT = re.compile(r"(?:s|x|z|ch|sh)$")


def _phrase(word):
    """Plural of a hyphenated or multi-word noun, or None for a solid word."""
    if " " not in word and "-" not in word:
        return None
    spaced = word.replace("-", " ")
    if spaced in _PHRASES:
        plural = _PHRASES[spaced]
        separators = iter(re.findall(r"[ -]", word))
        return re.sub(" ", lambda _: next(separators, " "), plural)
    match = _AGENT_PARTICLE.match(word) or _HEAD_FIRST.match(word)
    if match and match.group(1) not in _NOT_A_HEAD:
        return pluralize(match.group(1)) + match.group(2)
    cut = max(word.rfind(" "), word.rfind("-")) + 1
    if not word[cut:]:
        return None
    # A particle at the end is not the noun "go", "no", "in", ...
    if "-" in word and word[cut:] in ("go", "no"):
        return word + "s"
    return word[:cut] + pluralize(word[cut:])


def _regular(word):
    """Apply ordinary English spelling rules."""
    if word.endswith("y"):
        if re.search(r"(?:[^aeiou]|qu)y$", word) and len(word) > 1:
            return word[:-1] + "ies"
        return word + "s"
    if _SIBILANT.search(word) and not _HARD_CH.search(word):
        return word + "es"
    return word + "s"


def pluralize(word):
    """Return the plural of `word`, a singular English noun in lower case."""
    if not word:
        return word
    if word in _UNCHANGED:
        return word
    if word in _EXACT:
        return _EXACT[word]

    plural = _phrase(word)
    if plural is not None:
        return plural

    for ending, replacement, exceptions in _COMPOUND_ENDINGS:
        if word.endswith(ending) and word not in exceptions:
            return word[: -len(ending)] + replacement

    match = _PREFIX.match(word)
    if match and match.group(1) in _EXACT:
        base = match.group(1)
        return word[: -len(base)] + _EXACT[base]

    return _regular(word)
