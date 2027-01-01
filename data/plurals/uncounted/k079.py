"""English noun pluralisation.

pluralize(word) takes a lower-case singular noun and returns its plural.

A word is resolved in three steps:
  1. phrases and hyphenated compounds: find the head and pluralise that;
  2. exceptions: whole words first, then prefixed forms ("subphylum");
  3. spelling rules, chosen by the ending.
Where English allows several plurals, the commoner one in general use is given.
"""

import re


def _pairs(text):
    """Parse 'singular:plural singular:plural ...'."""
    return dict(item.split(":") for item in text.split())


def _swap(old, new, words):
    """Map each word to itself with the ending `old` replaced by `new`."""
    return {w: w[: len(w) - len(old)] + new for w in words.split()}


# --- Nouns with an unchanged plural ---------------------------------------

# These also hold behind a prefix: "miniseries", "subspecies".
_SAME = set("""
    bison buffalofish caribou chamois chassis corps deer elk gallows grouse
    haddock halibut hake headquarters herring mackerel moose offspring plaice
    reindeer salmon series sheep shrimp species squid sturgeon swine trout
    tuna turbot cod carp bass barracks crossroads means innings kudos
    sweepstakes shambles rendezvous bourgeois patois precis debris apropos
    sioux iroquois swiss inuit navajo apache cattle police poultry vermin
    livestock wildlife nightlife plankton
    hertz kilohertz megahertz gigahertz siemens yen yuan baht renminbi won
    aircraft spacecraft hovercraft watercraft rotorcraft seabass
    pants trousers jeans shorts tights leggings pyjamas pajamas scissors
    shears pliers tweezers tongs binoculars glasses spectacles goggles
    clothes thanks alms amends remains riches savings congratulations
    gasworks waterworks ironworks steelworks works woods mews news
    billiards darts rabies measles mumps rickets diabetes herpes
    molasses doldrums dregs smithereens knickers overalls
    dungarees breeches britches forceps biceps triceps quadriceps
    cat-o'-nine-tails samurai maori data
""".split())

# Mass nouns; matched only as whole words.
_MASS = set("""
    information equipment furniture luggage baggage advice homework housework
    software hardware machinery cutlery jewelry jewellery news music rice
    traffic knowledge evidence garbage rubbish mud scenery stationery
    underwear clothing electricity happiness feedback bedding footwear
    firmware malware freeware shareware silverware glassware kitchenware
    chess tennis weather sunshine ammunition camouflage spaghetti macaroni
    graffiti aluminium aluminum oxygen hydrogen nitrogen
""".split())

# --- Irregular nouns ------------------------------------------------------

_IRREGULAR = _pairs("""
    ox:oxen muskox:muskoxen die:dice person:people penny:pennies
    quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes
    myself:ourselves yourself:yourselves himself:themselves
    herself:themselves itself:themselves oneself:themselves
    this:these that:those
    passerby:passersby manservant:menservants womanservant:womenservants
    genus:genera corpus:corpora viscus:viscera opus:opuses
    stigma:stigmata stoma:stomata stemma:stemmata miasma:miasmas
    ephemeris:ephemerides epididymis:epididymides iris:irises
    arthritis:arthritides
    larynx:larynges pharynx:pharynges phalanx:phalanges meninx:meninges
    coccyx:coccyges calyx:calyces calx:calces
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    bijou:bijoux jeu:jeux prie-dieu:prie-dieux beau:beaux
    lied:lieder kibbutz:kibbutzim moshav:moshavim goy:goyim seraph:seraphim
    cyclops:cyclopes jinni:jinn djinni:djinn mujahid:mujahideen
    fedayee:fedayeen fellah:fellahin talib:taliban inuk:inuit
    lira:lire krone:kroner krona:kronor leu:lei lev:leva kuna:kune
    loti:maloti sente:lisente grosz:groszy eyrir:aurar stotinka:stotinki
    chili:chilies chilli:chillies alkali:alkalis
    cognoscente:cognoscenti literatus:literati
    lowlife:lowlifes standby:standbys layby:laybys flyby:flybys
    henry:henrys poly:polys goodby:goodbys
    tenderfoot:tenderfoots hotfoot:hotfoots bigfoot:bigfoots
    landau:landaus pancreas:pancreases
    mongoose:mongooses vamoose:vamooses blouse:blouses
""")

# Latin -us > -i
_IRREGULAR.update(_swap("us", "i", """
    alumnus cactus fungus nucleus radius stimulus syllabus focus terminus
    locus bacillus nucleolus calculus esophagus oesophagus sarcophagus
    gladiolus magus narcissus papyrus colossus emeritus incubus succubus
    humerus tumulus cumulus stratus villus torus thrombus embolus bronchus
    meniscus tarsus metatarsus carpus metacarpus modulus annulus thalamus
    homunculus talus uterus thesaurus nimbus bolus fundus sulcus gyrus
    ramus nevus naevus canaliculus glomerulus cirrus denarius aureus
    cestus tophus rhonchus acinus hilus umbilicus malleus
    coccus calcaneus convolvulus astragalus alveolus
"""))
# Latin -um > -a
_IRREGULAR.update(_swap("um", "a", """
    bacterium datum medium curriculum memorandum stratum erratum addendum
    ovum symposium millennium maximum minimum optimum extremum quantum
    spectrum momentum corrigendum desideratum candelabrum phylum honorarium
    labium septum consortium equilibrium dictum atrium ilium residuum
    operculum diverticulum mycelium endothelium epithelium flagellum cilium
    sporangium simulacrum colloquium effluvium infusorium pudendum
    cerebellum reticulum cribellum frustum infundibulum ischium
    tympanum sacrum scutum acetabulum capitulum vibraculum
    antheridium archegonium basidium conidium gametangium
    paramecium agendum bacteridium principium scholium
    speculum vinculum ostium omentum labrum rostellum haustellum
    vexillum velum perineum perichondrium
    periosteum pericardium endocardium myocardium endometrium
"""))
# Greek -on > -a
_IRREGULAR.update(_swap("on", "a", """
    criterion phenomenon automaton ganglion noumenon prolegomenon
    mitochondrion taxon perihelion aphelion spermatozoon protozoon
    entozoon metazoon epizoon hedron polyhedron tetrahedron octahedron
    hapteron hyperbaton
"""))
# Latin -a > -ae
_IRREGULAR.update(_swap("", "e", """
    alga larva alumna vertebra antenna nebula nova supernova pupa lacuna
    minutia papilla scapula fibula tibia hypha lamina axilla bursa trachea
    patella maxilla ulna seta exuvia fossa ampulla macula
    blastula gastrula trabecula pinna stria
    chela nympha zoea bulla vesicula mandibula lamella fimbria
"""))
# -ex, -ix > -ices
_IRREGULAR.update(_swap("ex", "ices", """
    index vertex vortex codex cortex pontifex caudex cimex apex
"""))
_IRREGULAR.update(_swap("ix", "ices", """
    appendix matrix helix cervix radix directrix cicatrix executrix
    administratrix testatrix calix varix bisectrix
"""))
# Italian -o > -i
_IRREGULAR.update(_swap("o", "i", """
    graffito paparazzo castrato mafioso panino biscotto raviolo soldo
    scampo sgraffito illuminato
"""))
# -o > -oes (other nouns in -o take -s)
_IRREGULAR.update(_swap("", "es", """
    potato tomato hero superhero antihero echo veto torpedo embargo negro
    mango volcano tornado mosquito buffalo domino cargo go no motto dado
    dingo jingo mulatto desperado innuendo grotto fresco portico calico
    bastinado undergo
    farrago virago outgo
    forego stucco lingo
"""))
# -ch pronounced /k/, and other endings that take a plain -s
_IRREGULAR.update(_swap("", "s", """
    monarch patriarch matriarch oligarch hierarch tetrarch squirearch
    exarch heresiarch stomach epoch loch eunuch tech czech mach conch
    triptych diptych polyptych pentateuch cromlech pibroch sumach
    plateau bureau portmanteau
"""))

# Left alone although they look like members of the groups above.
_IRREGULAR.update(_pairs("""
    hippopotamus:hippopotamuses octopus:octopuses platypus:platypuses
    biotech:biotechs fintech:fintechs
"""))

# --- Native nouns whose last element is irregular in every compound --------

_FINAL_ELEMENTS = (
    ("child", "children"), ("tooth", "teeth"), ("foot", "feet"),
    ("goose", "geese"), ("mouse", "mice"), ("louse", "lice"),
    ("person", "people"), ("man", "men"),
    ("shelf", "shelves"), ("knife", "knives"), ("wife", "wives"),
    ("life", "lives"), ("leaf", "leaves"), ("loaf", "loaves"),
    ("thief", "thieves"), ("half", "halves"), ("calf", "calves"),
    ("wolf", "wolves"), ("sheaf", "sheaves"), ("hoof", "hooves"),
    ("scarf", "scarves"), ("wharf", "wharves"), ("dwarf", "dwarves"),
    ("self", "selves"),
    ("coccus", "cocci"), ("bacillus", "bacilli"), ("hedron", "hedra"),
    ("fish", "fish"),
)

# Nouns in -man that are not compounds of "man".
_NOT_MAN = re.compile(r"""(?:.*human|german|roman|norman|ottoman|talisman|
    shaman|caiman|cayman|ataman|hetman|brahman|mussulman|turcoman|turkoman|
    desman|dolman|toman|leman|walkman|daman|pullman|ramman|
    burman|oman|soman|saman)$""", re.X)

# --- Phrases --------------------------------------------------------------

_PHRASES = _pairs("""
    still_life:still_lifes grand_prix:grands_prix faux_pas:faux_pas
    femme_fatale:femmes_fatales enfant_terrible:enfants_terribles
    agent_provocateur:agents_provocateurs nouveau_riche:nouveaux_riches
    cause_celebre:causes_celebres cause_célèbre:causes_célèbres
    chaise_longue:chaises_longues bete_noire:betes_noires
    bête_noire:bêtes_noires idee_fixe:idees_fixes idée_fixe:idées_fixes
    objet_trouve:objets_trouves objet_trouvé:objets_trouvés
    belle_epoque:belles_epoques bossa_nova:bossa_novas
    billet_doux:billets_doux carte_blanche:cartes_blanches
    magnum_opus:magnum_opuses modus_operandi:modi_operandi
    modus_vivendi:modi_vivendi alter_ego:alter_egos
    curriculum_vitae:curricula_vitae prima_donna:prima_donnas
    hors_d'oeuvre:hors_d'oeuvres hors_d'œuvre:hors_d'œuvres
    vis-a-vis:vis-a-vis vis-à-vis:vis-à-vis
    tete-a-tete:tete-a-tetes tête-à-tête:tête-à-têtes
    maitre_d':maitre_d's maître_d':maître_d's
    lord_lieutenant:lords_lieutenant president-elect:presidents-elect
    man-of-war:men-of-war out-of-towner:out-of-towners
    face-off:face-offs computer_mouse:computer_mice
    great_white:great_whites venus_flytrap:venus_flytraps
    will-o'-the-wisp:will-o'-the-wisps johnny-come-lately:johnny-come-latelies
    tam-o'-shanter:tam-o'-shanters jack-o'-lantern:jack-o'-lanterns
    jack-o-lantern:jack-o-lanterns
""")
_PHRASES = {k.replace("_", " "): v.replace("_", " ")
            for k, v in _PHRASES.items()}

# A noun is followed by one of these: the first noun is the head.
_LINKS = set("""of in de du des at to à a la from with about under without
    on for against out before behind over after""".split())
# Adjectives that follow their noun: "attorney general", "heir apparent".
_POSTPOSED = set("""general martial apparent presumptive laureate errant
    public royal politic designate emeritus elect regnant immemorial
    superior incarnate extraordinaire plenipotentiary regent
    aforethought simple manque manqué""".split())
_POSTPOSED_HEADS = {
    "general": set("""attorney secretary governor surgeon solicitor
        postmaster director inspector auditor consul advocate adjutant
        quartermaster comptroller paymaster procurator receiver
        agent registrar vicar""".split()),
    "martial": {"court"}, "public": {"notary"}, "superior": {"mother"},
    "royal": {"battle", "astronomer", "princess"},
    "regent": {"prince", "queen", "princess"},
    "simple": {"fee"}, "politic": {"body"},
    "elect": None, "emeritus": {"professor", "dean", "editor"},
}
# "runner-up", but not "cover-up" or "power-up".
_PARTICLES = {"up", "on", "by", "off", "in", "out"}
_DOERS = set("""runner hanger passer looker fixer picker washer listener
    diner goer caller stander
    tryer putter""".split())


def _pluralize_phrase(word):
    """Plural of a noun written with spaces or hyphens."""
    if word in _PHRASES:
        return _PHRASES[word]
    parts = re.split(r"([ -])", word)      # words at even indexes
    first, rest = parts[0], parts[2::2]
    hyphenated = "-" in word
    second, last = rest[0], rest[-1]

    head_first = False
    if len(rest) == 1:
        if last in _POSTPOSED:
            heads = _POSTPOSED_HEADS.get(last)
            head_first = heads is None or first in heads
        elif last in _PARTICLES:
            head_first = first in _DOERS
        elif last.startswith(("d'", "d’", "l'")):
            head_first = True
    elif second in _LINKS and first:
        # "jack-in-the-box" and "free-for-all" act as single words, and so
        # do phrases that open with a verb or an adjective.
        head_first = not (hyphenated and (
            second in {"for", "on", "out", "about", "over", "under", "a"}
            and first not in {"man", "woman"}
            or second in {"in", "to"} and rest[1] in {"the", "a"}))
        if first in {"up", "out", "well", "good", "ready"}:
            head_first = False
    elif second.startswith(("d'", "d’")):
        head_first = True

    if head_first:
        parts[0] = pluralize(first)
    elif last in _PARTICLES or last in {"go", "no", "not", "all", "be"} \
            or hyphenated and last in _MASS:
        # "lay-by", "close-up", "free-for-all", "stick-in-the-mud"
        parts[-1] = last + "s"
    elif last:
        parts[-1] = pluralize(last)
        # "woman doctor" > "women doctors"
        if len(rest) == 1 and first in {"woman", "gentleman"} \
                and last not in {"hater", "hour"}:
            parts[0] = pluralize(first)
    return "".join(parts)


# --- Single words ---------------------------------------------------------

def _from_exceptions(word):
    """Plural of an exceptional noun, or None if the noun is regular."""
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _SAME or word in _MASS:
        return word
    for ending, plural in _FINAL_ELEMENTS:
        if word.endswith(ending):
            if ending == "man" and _NOT_MAN.match(word):
                return word + "s"
            return word[: -len(ending)] + plural
    if word == "elf":
        return "elves"
    # Prefixed forms: "subphylum", "neocortex", "miniseries".  The longest
    # possible key wins; short keys would match by accident.
    for cut in range(2, len(word) - 4):
        tail = word[cut:]
        if tail in _IRREGULAR:
            return word[:cut] + _IRREGULAR[tail]
        if tail in _SAME:
            return word
    return None


def _from_spelling(word):
    """Plural by the regular spelling rules."""
    # Demonyms: japanese, portuguese (not cheese, diocese).
    if re.search(r"(?<!e)(?<!oc)ese$", word) and len(word) > 5:
        return word
    # Fields of study: physics, mathematics.
    if re.search(r"[a-z]{2}ics$", word):
        return word
    # Greek -sis and -xis: analysis, crisis, axis; also testis.
    if re.search(r"(?:[aeiouyplr]sis|axis|testis)$", word):
        return word[:-2] + "es"
    # French -eau.
    if word.endswith("eau"):
        return word + "x"
    if re.search(r"(?:[^aeiou]|qu)y$", word):
        return word[:-1] + "ies"
    if re.search(r"(?:s|x|z|ch|sh)$", word):
        return word + "es"
    return word + "s"


def pluralize(word):
    """Return the plural of `word`, a lower-case singular English noun."""
    if not word:
        return word
    if word in _SAME:
        return word
    if re.search(r"[^ -][ -]+[^ -]", word):
        return _pluralize_phrase(word)
    return _from_exceptions(word) or _from_spelling(word)
