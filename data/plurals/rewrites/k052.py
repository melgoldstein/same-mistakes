"""English noun pluralization.

pluralize(word) takes a lower-case singular noun and returns its plural.

A word is resolved in this order:
  1. whole-word tables (irregular, foreign and invariant nouns);
  2. phrases and hyphenated compounds, where the head noun is inflected;
  3. compounds ending in a known irregular noun (grandchild, substratum);
  4. spelling rules.

Where several plurals are in use, one common form is returned
(octopuses, formulas, stadiums, but cacti, appendices, bacteria).
"""

import re

__all__ = ["pluralize"]


def _pairs(text):
    """Parse 'singular:plural singular:plural ...'."""
    return dict(item.split(":") for item in text.split())


def _swap(old, new, text):
    """Map each listed word to itself with the ending old replaced by new."""
    table = {}
    for word in text.split():
        assert word.endswith(old), word
        table[word] = word[: len(word) - len(old)] + new
    return table


# --------------------------------------------------------------------------
# Whole-word tables
# --------------------------------------------------------------------------

_IRREGULAR = {
    # Native and miscellaneous
    **_pairs("""
        man:men woman:women child:children person:people ox:oxen muskox:muskoxen
        foot:feet tooth:teeth goose:geese mouse:mice louse:lice die:dice
        manservant:menservants chairperson:chairpersons
        myself:ourselves yourself:yourselves himself:themselves
        herself:themselves itself:themselves oneself:themselves
        elf:elves lowlife:lowlifes whoof:whoofs money:moneys
        quiz:quizzes whiz:whizzes fez:fezzes biz:bizzes cuz:cuzzes wiz:wizzes
        sis:sises lens:lenses summons:summonses yes:yeses
        passerby:passersby standby:standbys layby:laybys flyby:flybys poly:polys
        stomach:stomachs monarch:monarchs patriarch:patriarchs
        matriarch:matriarchs oligarch:oligarchs hierarch:hierarchs
        tetrarch:tetrarchs exarch:exarchs eparch:eparchs heresiarch:heresiarchs
        eunuch:eunuchs czech:czechs mach:machs tech:techs biotech:biotechs
        fintech:fintechs cromlech:cromlechs sumach:sumachs almanach:almanachs
        pentateuch:pentateuchs
    """),
    # Latin
    **_swap("us", "i", """
        alumnus cactus fungus nucleus nucleolus radius stimulus syllabus focus
        terminus locus bacillus lactobacillus uterus esophagus oesophagus
        sarcophagus colossus incubus succubus calculus cumulus tumulus stratus
        cirrus nimbus hippocampus thrombus embolus bronchus humerus torus modulus
        homunculus gladiolus narcissus papyrus magus villus acinus coccus thalamus
        hypothalamus meniscus emeritus annulus fundus sulcus gyrus tarsus
        metatarsus carpus metacarpus malleus nevus naevus tophus ramus denarius
        sestertius aureus solidus alveolus canaliculus limbus loculus ascus
        glomerulus tubulus umbilicus nidus bolus rhombus thallus cauliculus
        discobolus tribulus fasciculus talus condylus
    """),
    "bolus": "boluses", "umbilicus": "umbilici",
    **_pairs("""
        corpus:corpora genus:genera viscus:viscera crus:crura pons:pontes
        mons:montes dens:dentes glans:glandes caput:capita foramen:foramina
        numen:numina nomen:nomina praenomen:praenomina vas:vasa
        cyclops:cyclopes stigma:stigmata stoma:stomata
    """),
    **_swap("um", "a", """
        datum bacterium stratum erratum addendum corrigendum ovum medium
        memorandum curriculum symposium spectrum quantum phylum desideratum
        candelabrum cerebellum cerebrum sternum septum minimum maximum optimum
        extremum equilibrium consortium compendium crematorium honorarium
        effluvium sacrum ilium labium atrium epithelium endothelium mesothelium
        mycelium sporangium flagellum cilium operculum momentum agendum scholium
        tympanum antrum capitulum reticulum hilum ileum jejunum duodenum
        perineum peritoneum dictum simulacrum sputum colloquium principium
        pseudopodium plasmodium planetarium paramecium ischium
        acetabulum infundibulum diverticulum frenulum speculum vinculum
        continuum residuum vivarium sudatorium triclinium
        gynoecium androecium prothallium basidium conidium antheridium
        archegonium perithecium sclerotium coagulum exordium
        interregnum marsupium ostium puparium pericardium endocardium myocardium
        perichondrium periosteum endometrium omentum mediastinum
        velum proscenium podetium
    """),
    "planetarium": "planetariums", "interregnum": "interregnums",
    "speculum": "speculums",
    **_swap("a", "ae", """
        alga larva vertebra alumna antenna nebula nova supernova minutia pupa
        lamina lacuna papilla maxilla axilla fibula tibia scapula ulna patella
        trachea areola hypha seta bursa macula fovea penumbra medusa stela
        tessera costa coxa cypsela fossa fimbria lamella mamilla nympha ligula
        scala zoaea zoea pinna planula blastula gastrula trabecula tunica
        trochlea vena vesica cochlea chela
    """),
    **_swap("ex", "ices", """
        index vertex vortex apex cortex codex caudex pontifex haruspex pollex
        culex murex
    """),
    **_swap("ix", "ices", """
        appendix matrix helix radix calix cervix cicatrix fornix varix spadix
    """),
    **_swap("nx", "nges", "larynx pharynx phalanx meninx salpinx"),
    **_pairs("calyx:calyces coccyx:coccyges hallux:halluces anthrax:anthraces"),
    # Greek
    **_swap("on", "a", """
        criterion phenomenon automaton ganglion mitochondrion organon noumenon
        prolegomenon legomenon etymon taxon perihelion aphelion parhelion
        ephemeron asyndeton hyperbaton scholion eukaryon
    """),
    **_swap("os", "oi", """
        kouros tholos topos logos pithos lekythos naos omphalos mythos telos
    """),
    **_swap("is", "es", "axis testis pubis naris unguis"),
    **_swap("is", "ides", """
        ephemeris apsis epididymis cantharis ascaris
    """),
    **_pairs("kore:korai hetaira:hetairai polis:poleis"),
    # French
    **_pairs("""
        bureau:bureaus plateau:plateaus portmanteau:portmanteaus
        tonneau:tonneaus jeu:jeux bijou:bijoux madame:mesdames
        monsieur:messieurs mademoiselle:mesdemoiselles
        monseigneur:messeigneurs
    """),
    # Italian
    **_swap("o", "i", """
        graffito sgraffito paparazzo castrato literato illuminato mafioso
        biscotto panino raviolo gnocco cannolo putto palazzo timpano spaghetto
        scudo
    """),
    **_pairs("""
        cognoscente:cognoscenti condottiere:condottieri lira:lire
        carabiniere:carabinieri cicerone:ciceroni
    """),
    # Hebrew, Arabic, Slavic, Germanic and others
    **_pairs("""
        seraph:seraphim kibbutz:kibbutzim goy:goyim moshav:moshavim
        hasid:hasidim chasid:chasidim haredi:haredim mujahid:mujahideen
        talib:taliban fellah:fellahin inuk:inuit lev:leva stotinka:stotinki
        krone:kroner krona:kronor eyrir:aurar penni:pennia litas:litai leu:lei
        markka:markkaa grosz:groszy loti:maloti sente:lisente
        sastruga:sastrugi blin:blini pirog:pirogi lied:lieder
        ubermensch:ubermenschen weltanschauung:weltanschauungen
    """),
    # -o nouns that take -es
    **{w: w + "es" for w in """
        potato tomato hero echo veto torpedo embargo mosquito buffalo domino
        volcano tornado mango cargo negro mulatto innuendo desperado go no
        jingo calico grotto fresco portico peccadillo bastinado bravado
        farrago
    """.split()},
}

# Same form in singular and plural, or without a normal plural.
# (Most nouns ending in consonant + s, or in -es, are covered by a rule.)
_INVARIANT = frozenset("""
    sheep deer moose swine bison salmon trout cod carp squid shrimp tuna halibut
    mackerel herring plaice pike bass haddock hake grouse elk caribou quail krill
    plankton pollock turbot sturgeon perch bream whitebait offspring
    aircraft spacecraft hovercraft watercraft rotorcraft airspacecraft
    cattle vermin poultry livestock police people
    chassis glacis debris bourgeois chamois patois rendezvous precis
    kudos pajamas pyjamas pampas vis-a-vis pince-nez cat-o'-nine-tails
    hoi-polloi triceratops biceps triceps quadriceps forceps
    yen yuan baht won renminbi rand quid ringgit dong kip satang sen
    swiss iroquois sioux
    information equipment furniture luggage baggage homework housework software
    hardware firmware malware wildlife music advice rice knowledge
    traffic evidence scenery machinery jewelry jewellery cutlery stationery
    weather electricity garbage rubbish trash underwear footwear
    clothing progress luck fun mud happiness
    tennis graffiti spaghetti macaroni ravioli confetti paparazzi zucchini
    data media dice bacteria samurai ninja maori inuit
""".split())

# --------------------------------------------------------------------------
# Compound endings
# --------------------------------------------------------------------------

# Words that only look like compounds of the endings below.
_REGULAR = frozenset("""
    human superhuman nonhuman subhuman german roman shaman talisman ottoman
    caiman cayman norman brahman mussulman turcoman hetman ataman desman toman
    blouse mongoose bigfoot crowfoot tenderfoot hotfoot pussyfoot coltsfoot
    goosefoot flatfoot sabertooth sabretooth bluetooth
""".split())

_ENDINGS = [
    ("man", "men"), ("child", "children"), ("person", "people"),
    ("foot", "feet"), ("tooth", "teeth"), ("goose", "geese"),
    ("mouse", "mice"), ("louse", "lice"),
    # -f / -fe nouns that change to -ves
    *((w, re.sub("fe?$", "ves", w)) for w in """
        calf half self shelf wolf leaf sheaf loaf thief knife life wife
        scarf wharf hoof dwarf
    """.split()),
    # Greek and Latin families
    ("zoon", "zoa"), ("hedron", "hedra"), ("ennium", "ennia"),
    ("coccus", "cocci"), ("genus", "genera"), ("trix", "trices"),
    ("itis", "itides"), ("sis", "ses"),
    # Hard -ch
    ("tych", "tychs"),
    # Animals
    ("fish", "fish"), ("deer", "deer"), ("sheep", "sheep"),
    ("hero", "heroes"),
    # French
    ("eau", "eaux"),
]
# Longer irregular nouns are safe to recognise inside a compound as well.
_ENDINGS += sorted(
    ((s, p) for s, p in _IRREGULAR.items() if len(s) >= 6),
    key=lambda pair: -len(pair[0]),
)

# --------------------------------------------------------------------------
# Phrases
# --------------------------------------------------------------------------

_PHRASES = {
    "son of a bitch": "sons of bitches",
    "still life": "still lifes",
    "bon mot": "bons mots",
    "bon vivant": "bons vivants",
    "femme fatale": "femmes fatales",
    "agent provocateur": "agents provocateurs",
    "professor emeritus": "professors emeriti",
    "nouveau riche": "nouveaux riches",
    "enfant terrible": "enfants terribles",
    "cause celebre": "causes celebres",
    "hors d'oeuvre": "hors d'oeuvres",
    "faux pas": "faux pas",
    "hapax legomenon": "hapax legomena",
}

# The noun comes first and an adjective follows it.
_NOUN_FIRST = frozenset("""
    attorney/general governor/general secretary/general surgeon/general
    postmaster/general solicitor/general director/general auditor/general
    consul/general inspector/general adjutant/general court/martial
    notary/public heir/apparent heir/presumptive poet/laureate sergeant/major
    knight/errant knight/templar queen/regnant queen/consort prince/consort
    prince/regent battle/royal mother/superior body/politic fee/simple
    pound/sterling lord/temporal lord/spiritual chaise/longue
    letter/patent
""".split())

_LINKS = frozenset(
    "of in at de du des to on about for from with without under à a la".split())
_PARTICLES = frozenset("by on up in out off down over through".split())

# Compounds with a linking word that are nevertheless inflected at the end.
_END_INFLECTED = frozenset("""
    jack/in/the/box stick/in/the/mud good/for/nothing free/for/all
    johnny/on/the/spot three/in/one two/in/one tete/a/tete cul/de/four
    love/in/a/mist up/to/date papier/mache pick/me/up higher/up
    ready/to/wear
""".split())


def _pluralize_phrase(word):
    spaced = word.replace("-", " ")
    if spaced in _PHRASES:
        plural = _PHRASES[spaced]
        return plural if " " in word else plural.replace(" ", "-")

    parts = re.split(r"([ -]+)", word)  # words at even positions
    tokens = parts[::2]
    key = "/".join(tokens)

    head = len(tokens) - 1
    if key in _NOUN_FIRST or tokens[-1] == "elect":
        head = 0 if key in _NOUN_FIRST else head - 1
    elif key not in _END_INFLECTED and tokens[0]:
        # mother-in-law, coup d'etat; not face-to-face or drive-in
        for i, token in enumerate(tokens[1:-1], 1):
            if token in _LINKS:
                if tokens[i - 1] != tokens[i + 1]:
                    head = i - 1
                break
        else:
            if tokens[-1].startswith("d'"):
                head = len(tokens) - 2
            elif tokens[-1] in _PARTICLES:
                if len(tokens) == 2 and tokens[0].endswith("er"):
                    head = 0  # runner-up, passer-by
                else:
                    return word + "s"  # close-up, lay-by

    if not tokens[head]:
        return word + "s"
    # man/woman as the first element is inflected too: women doctors
    if head == 1 and len(tokens) == 2 and tokens[0] == "woman":
        parts[0] = "women"
    parts[2 * head] = pluralize(tokens[head])
    return "".join(parts)


# --------------------------------------------------------------------------
# Spelling rules
# --------------------------------------------------------------------------

_NOT_DEMONYM = ("cheese", "geese", "diocese", "obese")


def _by_spelling(word):
    if len(word) == 1 and word.isalpha():
        return word + "'s"
    if word.endswith("ese") and not word.endswith(_NOT_DEMONYM):
        return word  # japanese
    if re.search(r"([bcdfghjklmnpqrtvwxz]|e)s$", word):
        return word  # scissors, physics, series
    if re.search(r"([^aeiou]|qu)y$", word):
        return word[:-1] + "ies"
    if re.search(r"(^|[^o])och$", word):
        return word + "s"  # epoch, loch; not brooch
    if re.search(r"(s|x|z|ch|sh)$", word):
        return word + "es"
    return word + "s"


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word:
        return word
    if word in _INVARIANT:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if " " in word or "-" in word:
        return _pluralize_phrase(word)
    if word not in _REGULAR:
        for ending, plural in _ENDINGS:
            if word.endswith(ending):
                return word[: len(word) - len(ending)] + plural
    return _by_spelling(word)
