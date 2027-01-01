"""English noun pluralisation.

    >>> pluralize("city"), pluralize("mother-in-law"), pluralize("criterion")
    ('cities', 'mothers-in-law', 'criteria')

A word is resolved in this order:
  1. multi-part nouns ("man-of-war") are reduced to the part that inflects;
  2. whole-word exceptions, also behind a common prefix ("subspecies");
  3. endings that inflect irregularly in every compound ("housewife");
  4. the regular spelling rules.
Where English allows several plurals, one common dictionary form is returned.
"""

import re

__all__ = ["pluralize"]


# --- Whole-word exceptions -------------------------------------------------

_UNCHANGED = """
    sheep deer reindeer moose elk bison swine caribou grouse aurochs
    fish salmon trout cod carp pike bass haddock halibut mackerel perch tuna
    squid shrimp plaice turbot plankton krill
    aircraft spacecraft hovercraft watercraft rotorcraft seacraft landcraft
    series species congeries offspring cattle livestock poultry vermin
    police kin counsel
    headquarters crossroads barracks gallows means innings shambles mews alms
    thanks amends bellows sweepstakes kudos news links doldrums remains
    smithereens dregs odds earnings savings proceeds surroundings belongings
    scissors trousers pants jeans tongs pliers tweezers shears shorts tights
    pajamas pyjamas binoculars goggles spectacles glasses knickers panties
    overalls leggings slacks breeches clothes secateurs clippers undies
    measles mumps rabies diabetes molasses billiards shingles rickets
    herpes scabies caries schnapps pampas
    biceps triceps quadriceps forceps
    corps chassis rendezvous debris chamois patois bourgeois precis roux faux
    apropos sangfroid
    yen yuan baht won renminbi rand ringgit satang sen
    samurai bonsai haiku origami sashimi sushi ikebana sumo
    hertz siemens
    chinese japanese portuguese vietnamese burmese sudanese lebanese maltese
    taiwanese nepalese senegalese siamese balinese javanese cantonese
    congolese viennese milanese sinhalese swiss
    inuit sioux iroquois
    equipment information furniture luggage baggage advice homework housework
    software hardware firmware malware spyware freeware shareware silverware
    glassware tableware kitchenware rice wheat traffic music electricity
    knowledge evidence garbage rubbish trash mud feedback footwear underwear sportswear
    menswear womenswear knitwear swimwear eyewear weather
    happiness wildlife progress jewelry jewellery machinery scenery
    cutlery bread butter sugar cash gold luck
    vis-a-vis
"""

# "singular plural" pairs that follow no reusable pattern.
_PAIRS = """
    ox oxen  muskox muskoxen  goose geese  die dice  person people
    mouse mice  louse lice  dormouse dormice  titmouse titmice
    woodlouse woodlice  fieldmouse fieldmice  booklouse booklice
    chairperson chairpersons
    quiz quizzes  whiz whizzes  wiz wizzes  biz bizzes  fez fezzes
    swiz swizzes  coz cozzes  adz adzes
    passerby passersby  by bys  blowby blowbys
    zloty zlotys  layby laybys  standby standbys  flyby flybys
    bialy bialys  poly polys  goodby goodbys  why whys
    manservant menservants  womanservant womenservants
    lowlife lowlifes  cloverleaf cloverleafs
    tenderfoot tenderfoots  bigfoot bigfoots  crowfoot crowfoots
    hotfoot hotfoots  sabertooth sabertooths  bluetooth bluetooths

    corpus corpora  genus genera  opus opuses  viscus viscera  ulcus ulcera
    glomus glomera  crus crura  vas vasa  caput capita  occiput occipita
    foramen foramina  numen numina  nomen nomina  praenomen praenomina
    glans glandes  mons montes  dens dentes  pons pontes
    paterfamilias patresfamilias  materfamilias matresfamilias
    insigne insignia  cyclops cyclopes  testudo testudines  imago imagines
    larynx larynges  pharynx pharynges  phalanx phalanges  meninx meninges
    salpinx salpinges  syrinx syringes  coccyx coccyges
    ephemeris ephemerides  epididymis epididymides  apsis apsides
    ascaris ascarides  cantharis cantharides  iritis iritides
    axis axes  testis testes  cutis cutes  pubis pubes  neuraxis neuraxes
    polis poleis  sis sises  cassis cassises
    topos topoi  logos logoi  kouros kouroi  kore korai
    stigma stigmata  stoma stomata  stemma stemmata  chiasma chiasmata
    soma somata

    graffito graffiti  paparazzo paparazzi  mafioso mafiosi
    castrato castrati  literato literati  illuminato illuminati
    cognoscente cognoscenti  biscotto biscotti  panino panini
    pentimento pentimenti  carabiniere carabinieri  condottiere condottieri
    signore signori  lira lire  palazzo palazzi  putto putti  scudo scudi
    soldo soldi  tondo tondi  cicerone ciceroni  contadino contadini
    raviolo ravioli  spaghetto spaghetti  zingaro zingari

    chateau chateaux  tableau tableaux  gateau gateaux  bandeau bandeaux
    trousseau trousseaux  rondeau rondeaux  flambeau flambeaux
    fabliau fabliaux  bijou bijoux  beau beaux  jeu jeux
    monsieur messieurs  madame mesdames  mademoiselle mesdemoiselles
    monseigneur messeigneurs  bonhomme bonshommes  gentilhomme gentilshommes

    seraph seraphim  cherub cherubim  kibbutz kibbutzim  moshav moshavim
    goy goyim  hasid hasidim  chasid chasidim  hassid hassidim
    ashkenazi ashkenazim  sephardi sephardim
    mujahid mujahideen  fellah fellahin  talib taliban  jinni jinn
    djinni djinn  inuk inuit
    krone kroner  krona kronor  eyrir aurar  lev leva  leu lei
    markka markkaa  stotinka stotinki  loti maloti
    lied lieder  ubermensch ubermenschen  blin blini
    bildungsroman bildungsromane
"""

# Latin and Greek nouns, listed by the ending that is exchanged.
_CLASSICAL = {
    ("us", "i"): """
        alumnus cactus fungus nucleus radius locus focus syllabus terminus
        uterus bacillus colossus incubus succubus thesaurus torus sarcophagus
        esophagus oesophagus papyrus magus hippocampus humerus narcissus
        nimbus villus thrombus embolus rhombus phallus bronchus meniscus
        tarsus metatarsus carpus metacarpus acinus stylus umbilicus denarius
        sestertius solidus nevus naevus talus malleus gluteus caduceus uraeus
        cirrus stratus emeritus fundus ramus sulcus gyrus thalamus
        hypothalamus pileus echinus limbus tophus canthus iambus gladiolus
        nucleolus alveolus malleolus obelus retiarius
        hilus dactylus digitus nidus cumulonimbus
        altocumulus villus abomasus fucus
        euripus discobolus mythus
        """,
    ("a", "ae"): """
        alumna larva antenna alga vertebra nebula nova supernova lacuna pupa
        lamina ulna tibia fibula patella scapula maxilla axilla hypha trachea
        areola fovea bursa papilla exuvia coxa seta stria ala ruga macula
        zoaea minutia costa fossa ampulla cypsela
        palea fimbria bulla tessera theca chela mandibula
        tenia taenia cochlea vesicula trabecula lamella faecula
        facula pinnula radula furcula nympha zona tunica
        """,
    ("um", "a"): """
        bacterium datum medium addendum erratum ovum stratum substratum
        superstratum memorandum curriculum symposium agendum desideratum
        quantum spectrum honorarium crematorium candelabrum sacrum phylum
        subphylum labium cilium mycelium consortium equilibrium momentum
        maximum minimum optimum extremum supremum infimum corrigendum
        epithelium endothelium mesothelium atrium ilium ischium operculum
        septum scutum simulacrum arboretum dictum colloquium residuum
        continuum velum flagellum labellum scutellum capitulum
        reticulum vinculum frenulum frenum incunabulum animalculum ovulum
        bacteridium spiculum tergum rostellum vallum
        compluvium impluvium triclinium tepidarium caldarium frigidarium
        columbarium effluvium plasmodium pericardium
        endocardium myocardium perineum peritoneum periosteum
        propylaeum gynoecium androecium hymenium prothallium
        antependium hypogeum speculum jugum vexillum
        definiendum explanandum novum notandum
        punctum pudendum principium acetabulum sestertium
        coagulum diverticulum tentaculum hibernaculum tenaculum
        paramecium indusium pallium
        """,
    ("on", "a"): """
        criterion phenomenon epiphenomenon automaton ganglion noumenon
        prolegomenon organon mitochondrion perihelion aphelion taxon
        etymon asyndeton polysyndeton hyperbaton anacoluthon encephalon
        ephemeron rhyton legomenon acroterion parhelion
        """,
    ("ex", "ices"): """
        index vertex vortex codex cortex neocortex pontifex murex caudex
        auspex haruspex cimex vertex
        """,
    ("ix", "ices"): """
        appendix helix cervix radix calix varix fornix cicatrix matrix
        """,
}

# Nouns in consonant + o that take -es (the rest just take -s).
_OES = """
    potato tomato hero antihero superhero echo veto torpedo embargo mosquito
    volcano tornado buffalo domino mango cargo negro mulatto motto no go
    jingo lingo dingo desperado innuendo grotto peccadillo portico farrago
    virago calico bastinado fresco magnifico stucco vertigo reecho
    supervolcano
"""

# ch pronounced /k/ or /x/: plain -s.
_HARD_CH = """
    stomach epoch loch broch pibroch moloch eunuch pentateuch tech biotech
    fintech edtech czech mach sumach sassenach coronach cromlech reich
    almanach conch bach clarsach hightech nanotech
"""


# Endings that inflect the same way in (nearly) every compound.
_COMPOUND_ENDINGS = {
    "woman": "women", "child": "children", "tooth": "teeth", "foot": "feet",
    "person": "people", "mouse": "mice", "wife": "wives", "life": "lives",
    "knife": "knives", "self": "selves", "shelf": "shelves",
    "wolf": "wolves", "calf": "calves", "half": "halves", "loaf": "loaves",
    "leaf": "leaves", "thief": "thieves", "sheaf": "sheaves",
    "scarf": "scarves", "wharf": "wharves", "hoof": "hooves",
    "dwarf": "dwarves", "elf": "elves",
    "fish": "fish", "works": "works",
    # Latin / Greek word-formation elements
    "coccus": "cocci", "ennium": "ennia", "hedron": "hedra", "zoon": "zoa",
    "angium": "angia", "gonium": "gonia", "nidium": "nidia",
    "culum": "cula", "culus": "culi", "mulus": "muli", "dulus": "duli",
    "nulus": "nuli", "trix": "trices", "itis": "itides",
    "sis": "ses", "ics": "ics", "hertz": "hertz",
}
_COMPOUND_ENDING_EXCEPTIONS = frozenset(["pelf", "delf"])

# Nouns in -man that are not compounds of "man".
_MAN_PLUS_S = frozenset("""
    human superhuman subhuman nonhuman german roman norman ottoman shaman
    talisman caiman cayman brahman mussulman desman dragoman hetman ataman
    toman saman daman turcoman turkoman hanuman doberman burman leman
    ceriman liman
    pullman walkman
""".split())

# -arch is /k/ in "monarch" but not in these.
_SOFT_ARCH = ("march", "larch", "starch", "search", "parch")

# Prefixes that leave the plural of the rest of the word unchanged.
_PREFIXES = (
    "sub", "super", "supra", "micro", "macro", "mini", "mega", "multi",
    "anti", "non", "proto", "pseudo", "semi", "inter", "intra", "under",
    "over", "out", "counter", "ultra", "hyper", "hypo", "meta", "para",
    "photo", "bio", "geo", "neo", "post", "pre", "co", "eigen", "step",
    "great", "grand", "arch", "endo", "ecto", "exo", "peri", "retro",
    "cyber", "electro", "neuro", "tele", "up", "down", "fore", "sea", "tri",
)


# --- Multi-part nouns ------------------------------------------------------

# "editor-in-chief", "man-of-war": what precedes one of these is the head.
_LINKERS = frozenset(
    "of in at de du des la le to on by for with under over from upon"
    " aux au a en".split()
)

# Phrases that are felt as one unit and take the ending at the very end.
_FROZEN = frozenset("""
    jack-in-the-box jack-in-the-pulpit jack-of-the-lantern jack-o-lantern
    will-o-the-wisp will-of-the-wisp good-for-nothing johnny-come-lately
    love-in-a-mist cat-o-nine-tails tete-a-tete pick-me-up
    stay-at-home stand-in-the-way go-to how-to lean-to
    set-to face-to-face one-on-one free-for-all heart-to-heart write-in
    two-by-four out-of-towner ready-to-wear well-to-do up-and-comer
    a-la-carte trompe-loeil hand-me-down
""".split())

# Phrases with an idiosyncratic plural.
_PHRASES = {
    "hors d'oeuvre": "hors d'oeuvres", "still life": "still lifes",
    "still-life": "still-lifes", "faux pas": "faux pas",
    "nouveau riche": "nouveaux riches", "grand prix": "grands prix",
    "enfant terrible": "enfants terribles", "bon mot": "bons mots",
    "femme fatale": "femmes fatales", "cause celebre": "causes celebres",
    "idee fixe": "idees fixes", "bete noire": "betes noires",
    "agent provocateur": "agents provocateurs",
    "eminence grise": "eminences grises", "nom de plume": "noms de plume",
    "curriculum vitae": "curricula vitae", "magnum opus": "magnum opuses",
    "terminus ad quem": "termini ad quem",
}

# Adverbs that can follow an agent noun ("runner-up") or a verb ("grown-up").
_PARTICLES = frozenset(
    "up on by in out off down over away through about along back".split()
)

# Adjectives placed after the noun, with the nouns they are used with
# (None: any noun).
_POSTPOSED = {
    "general": frozenset("""
        attorney solicitor governor secretary postmaster consul inspector
        director auditor surgeon advocate comptroller procurator paymaster
        adjutant quartermaster receiver registrar agent vicar
        """.split()),
    "martial": frozenset(["court"]),
    "laureate": None, "emeritus": None, "elect": None, "designate": None,
    "errant": None, "apparent": None, "presumptive": None,
    "extraordinaire": None, "plenipotentiary": None, "regnant": None,
    "royal": frozenset(["battle", "princess", "astronomer"]),
    "politic": frozenset(["body"]),
    "public": frozenset(["notary"]),
    "simple": frozenset(["fee"]),
    "major": frozenset(["sergeant", "drum", "trumpet"]),
    "militant": frozenset(["church"]),
    "templar": frozenset(["knight"]),
    "manque": None,
}


def _build_exceptions():
    table = {w: w for w in _UNCHANGED.split()}
    for (old, new), text in _CLASSICAL.items():
        for w in text.split():
            table[w] = w[: -len(old)] + new
    table.update((w, w + "es") for w in _OES.split())
    table.update((w, w + "s") for w in _HARD_CH.split())
    pairs = _PAIRS.split()
    table.update(zip(pairs[::2], pairs[1::2]))
    return table


_EXCEPTIONS = _build_exceptions()


def _multi_part(word):
    """Pluralise a noun with hyphens or spaces."""
    parts = re.split(r"([ -])", word)          # words at even positions
    names = parts[::2]
    head = len(names) - 1

    if word.replace("'", "").replace(" ", "-") not in _FROZEN:
        second = names[1]
        if names[-1] in _POSTPOSED and (
            _POSTPOSED[names[-1]] is None
            or names[-2] in _POSTPOSED[names[-1]]
        ):
            head -= 1
        elif len(names) == 2:
            if second in _PARTICLES and names[0].endswith(("er", "or")) \
                    and names[0] not in ("over", "under"):
                head = 0
            elif re.match(r"d['\u2019]", second):          # "objet d'art"
                head = 0
        else:
            for i in range(1, len(names) - 1):
                if names[i] in _LINKERS:
                    head = i - 1
                    break
                if re.match(r"d['\u2019]", names[i]):
                    head = i - 1
                    break

    if head < 0 or not names[head]:
        return word + "s"
    parts[2 * head] = pluralize(names[head])
    # "woman doctor", "man-child": both halves inflect.
    if len(names) == 2 and head == 1 and (
        names[0] == "woman"
        or word.replace(" ", "-") in ("man-child", "gentleman-farmer",
                                      "man-servant")
    ):
        parts[0] = pluralize(names[0])
    return "".join(parts)


def _irregular(word):
    """Return an irregular plural of a one-part noun, or None."""
    if word in _EXCEPTIONS:
        return _EXCEPTIONS[word]
    for prefix in _PREFIXES:
        rest = word[len(prefix):]
        if len(rest) >= 4 and word.startswith(prefix) and rest in _EXCEPTIONS:
            return prefix + _EXCEPTIONS[rest]

    if word.endswith("man"):
        return word + "s" if word in _MAN_PLUS_S else word[:-3] + "men"
    if word not in _COMPOUND_ENDING_EXCEPTIONS:
        for start in range(max(0, len(word) - 6), len(word) - 2):
            new = _COMPOUND_ENDINGS.get(word[start:])
            if new:
                return word[:start] + new
    return None


def _regular(word):
    """Apply the ordinary spelling rules."""
    if word.endswith("y"):
        if re.search(r"([^aeiou]|qu)y$", word):
            return word[:-1] + "ies"
        return word + "s"
    if word.endswith("arch"):
        soft = word == "arch" or word.endswith(_SOFT_ARCH)
        return word + ("es" if soft else "s")
    if word.endswith("ych"):                   # triptych
        return word + "s"
    if word.endswith(("s", "x", "z", "ch", "sh")):
        return word + "es"
    return word + "s"


def pluralize(word):
    """Return the plural of a lower-case, singular English noun."""
    if not word:
        return word
    if word in _EXCEPTIONS:
        return _EXCEPTIONS[word]
    if word in _PHRASES:
        return _PHRASES[word]
    if re.search(r"[^ -][ -]+[^ -]", word):
        return _multi_part(word)
    return _irregular(word) or _regular(word)
