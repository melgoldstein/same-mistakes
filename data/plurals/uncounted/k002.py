"""English noun pluralisation.

pluralize(word) takes a lower-case singular noun and returns its plural.

Lookup order: whole-word tables, multi-word compounds, compound endings
("-man", "-wolf", ...), classical endings ("-sis", "-coccus", ...), and
finally the regular spelling rules.  Where usage allows several plurals, the
one that seems most common in general English is returned.
"""

__all__ = ["pluralize"]


def _pairs(text):
    """Parse 'singular:plural singular:plural ...' into a dict."""
    return dict(item.split(":") for item in text.split())


def _swap(old, new, text):
    """Map each listed word to itself with the ending `old` turned to `new`."""
    return {w: w[: len(w) - len(old)] + new for w in text.split()}


# --- Nouns whose plural equals the singular --------------------------------

_UNCHANGED = set("""
    sheep deer moose elk bison swine salmon trout cod squid shrimp grouse
    plaice halibut mackerel haddock tuna carp pike bass caribou offspring
    cattle vermin poultry hake bream turbot whiting kine
    aircraft spacecraft hovercraft watercraft rotorcraft
    warcraft landcraft wildlife
    barracks gallows headquarters crossroads means news innings kudos
    shambles doldrums sweepstakes alms amends biceps triceps quadriceps
    forceps bellows billiards dominoes draughts molasses mews links
    undies smithereens dregs whereabouts proceeds remains riches thanks
    congratulations surroundings belongings outskirts premises
    scissors shears tweezers pliers tongs pincers clippers secateurs
    binoculars spectacles glasses sunglasses goggles eyeglasses
    trousers pants jeans shorts tights leggings knickers panties briefs
    boxers overalls dungarees pyjamas pajamas breeches slacks clothes
    underpants longjohns suspenders
    series species facies superficies chassis corps chamois bourgeois
    patois rendezvous precis debris sassafras pince-nez marginalia
    measles mumps rabies rickets herpes diabetes shingles scabies
    mathematics physics economics politics ethics athletics gymnastics
    linguistics statistics electronics acoustics genetics aerobics
    aesthetics mechanics dynamics thermodynamics optics robotics
    equipment information furniture luggage baggage homework machinery
    software hardware middleware firmware freeware shareware malware spyware
    hertz kilohertz megahertz gigahertz siemens lux baht yen yuan renminbi
    won rand sen satang ringgit
    swiss sioux iroquois french dutch british irish english spanish welsh
    scottish cornish inuit
    insignia paraphernalia regalia memorabilia genitalia
    cat-o'-nine-tails samurai
""".split())

_UNCHANGED_ENDINGS = ("fish", "deer", "sheep", "species", "series", "works",
                      "headquarters")

# --- Whole-word irregulars -------------------------------------------------

_IRREGULAR = {}
_IRREGULAR.update(_pairs("""
    ox:oxen muskox:muskoxen goose:geese die:dice person:people
    chairperson:chairpersons penny:pennies money:monies
    that:those this:these i:we he:they she:they it:they
    myself:ourselves yourself:yourselves himself:themselves
    herself:themselves itself:themselves oneself:themselves
    manservant:menservants passerby:passersby passer-by:passers-by
    runner-up:runners-up hanger-on:hangers-on looker-on:lookers-on
    listener-in:listeners-in onlooker:onlookers
    court-martial:courts-martial knight-errant:knights-errant
    governor-general:governors-general secretary-general:secretaries-general
    attorney-general:attorneys-general solicitor-general:solicitors-general
    cul-de-sac:cul-de-sacs
    no:noes yes:yeses
    quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes coz:cozzes
    schnoz:schnozzes swiz:swizzes biz:bizzes cuz:cuzzes
    genus:genera subgenus:subgenera corpus:corpora opus:opuses
    viscus:viscera ulcus:ulcera
    testis:testes ephemeris:ephemerides epididymis:epididymides
    foramen:foramina numen:numina nomen:nomina praenomen:praenomina
    caput:capita glans:glandes pons:pontes mons:montes
    meninx:meninges coccyx:coccyges phalanx:phalanges
    salpinx:salpinges
    stoma:stomata stigma:stigmata gumma:gummata
    lied:lieder beau:beaux bijou:bijoux monsieur:messieurs madame:mesdames
    mademoiselle:mesdemoiselles
    kibbutz:kibbutzim moshav:moshavim cherub:cherubs seraph:seraphim
    goy:goyim midrash:midrashim
    krona:kronor krone:kroner leu:lei lev:leva eyrir:aurar loti:maloti
    stotinka:stotinki sente:lisente
    mujahid:mujahideen fedayee:fedayeen talib:taliban inuk:inuit
    jinni:jinn djinni:djinn genie:genies
    insigne:insignia cognoscente:cognoscenti carabiniere:carabinieri
    condottiere:condottieri
    tenderfoot:tenderfoots hotfoot:hotfoots bigfoot:bigfoots
    lowlife:lowlifes oaf:oafs
    mongoose:mongooses blouse:blouses
    marquis:marquises
    standby:standbys layby:laybys flyby:flybys
    conch:conches
"""))
# f / fe -> ves where the word must match completely
_IRREGULAR.update(_swap("f", "ves", "elf scarf headscarf wharf dwarf"))

# consonant + o -> oes
_IRREGULAR.update(_swap("", "es", """
    potato tomato hero superhero antihero echo torpedo veto embargo mosquito
    mango tornado volcano supervolcano buffalo domino cargo negro dingo go
    jingo lingo mulatto desperado innuendo grotto peccadillo portico
    bastinado calico fresco farrago stucco virago
"""))

# Latin / Greek / Italian / French whole words
_IRREGULAR.update(_swap("us", "i", """
    alumnus cactus fungus nucleus radius stimulus locus focus bacillus
    thrombus embolus bronchus magus calculus modulus
    annulus tumulus cumulus stratus cirrus villus
    sarcophagus hypothalamus thalamus humerus
    tarsus metatarsus carpus metacarpus ramus
    gladiolus colossus nucleolus malleolus gyrus sulcus
    homunculus succubus canaliculus tophus coccus acinus
    alveolus fundus hilus naevus nevus meniscus
    papyrus terminus denarius aureus solidus sestertius emeritus
    literatus discobolus dactylus digitus
    glomerulus globulus
    calamus canthus famulus loculus tylus oculus obolus
"""))

_IRREGULAR.update(_swap("um", "a", """
    bacterium datum stratum substratum superstratum erratum addendum ovum
    medium curriculum memorandum symposium millennium spectrum quantum
    consortium equilibrium disequilibrium cilium labium ischium ilium
    septum maximum minimum optimum extremum infimum supremum momentum
    continuum colloquium phylum subphylum desideratum corrigendum
    candelabrum scriptorium simulacrum trivium quadrivium effluvium
    sputum haustorium dictum scutum tergum labrum operculum reticulum
    speculum vinculum frenulum diverticulum capitulum flagellum
    scholium mycelium atrium cranium sacrum jejunum duodenum
    agendum definiendum explanandum analysandum
    ostium tympanum hymenium archegonium antheridium basidium conidium
    gynoecium androecium pericranium acetabulum ovulum infusorium
    principium biennium triennium quinquennium perineum
    peritoneum periosteum coelum sebum velum pudendum
    compluvium impluvium arcanum residuum menstruum
    rostrum notum pericardium plasmodium
    aspergillum
"""))

_IRREGULAR.update(_swap("on", "a", """
    criterion phenomenon epiphenomenon automaton ganglion taxon noumenon
    prolegomenon organon hyperbaton mitochondrion perichondrion
    hypochondrion parhelion perihelion aphelion
    anacoluthon ephemeron
"""))

_IRREGULAR.update(_swap("", "e", """
    larva alga alumna antenna vertebra nebula supernova nova hypernova
    minutia pupa lamina papilla maxilla fossa bursa hypha trachea scapula
    axilla ulna lacuna ala seta stria chela costa faecula macula
    fibula tibia patella areola nympha exuvia fovea medulla mamma mammilla
    cypsela zoea lamella tessera ligula radula rachilla
    fimbria trabecula pinna spica vena bulla cauda
    ampulla cloaca theca spermatheca ootheca glabella
    facula nympha sequela blastula
    gastrula morula planula
"""))

_IRREGULAR.update(_swap("ex", "ices", """
    index subindex vertex vortex codex cortex neocortex pontifex caudex
    subvertex
"""))
_IRREGULAR.update(_swap("ix", "ices", """
    appendix matrix submatrix helix radix varix cicatrix directrix
    dominatrix executrix administratrix testatrix aviatrix
    generatrix bisectrix separatrix mediatrix calix
"""))
_IRREGULAR.update(_swap("", "x", """
    chateau ch\u00e2teau tableau gateau g\u00e2teau trousseau bandeau
    rouleau chapeau
"""))
_IRREGULAR.update(_swap("o", "i", """
    graffito paparazzo castrato mafioso putto palazzo literato
    illuminato panino timpano scudo soldo sgraffito biscotto
"""))

# "ch" pronounced /k/ simply takes -s
_HARD_CH = set("stomach eunuch czech mach almanach cromlech tech "
               "distich hemistich pentateuch bach".split())
_HARD_CH_ENDINGS = ("triarch", "monarch", "igarch", "erarch", "trarch",
                    "xarch", "narch", "iarch", "ptych", "tech", "stich")

# --- Compound endings: (ending, plural ending, exceptions) -----------------

_NOT_MAN = frozenset("""
    human superhuman subhuman nonhuman inhuman protohuman transhuman german
    roman norman shaman talisman ottoman caiman cayman ataman hetman
    dragoman mussulman brahman turkoman turcoman desman saman toman soman
    daman leman ceriman firman burman hanuman musulman
""".split())

_ENDINGS = (
    ("man", "men", _NOT_MAN),
    ("person", "people", frozenset()),
    ("child", "children", frozenset()),
    ("foot", "feet", frozenset()),
    ("tooth", "teeth", frozenset()),
    ("mouse", "mice", frozenset()),
    ("louse", "lice", frozenset()),
    ("knife", "knives", frozenset()),
    ("wife", "wives", frozenset()),
    ("life", "lives", frozenset()),
    ("leaf", "leaves", frozenset()),
    ("loaf", "loaves", frozenset()),
    ("sheaf", "sheaves", frozenset()),
    ("thief", "thieves", frozenset()),
    ("shelf", "shelves", frozenset()),
    ("self", "selves", frozenset()),
    ("wolf", "wolves", frozenset()),
    ("calf", "calves", frozenset()),
    ("half", "halves", frozenset()),
    ("hoof", "hooves", frozenset()),
    # classical
    ("sis", "ses", frozenset(["sis"])),
    ("axis", "axes", frozenset()),
    ("itis", "itides", frozenset()),
    ("coccus", "cocci", frozenset()),
    ("bacillus", "bacilli", frozenset()),
    ("hedron", "hedra", frozenset()),
    ("zoon", "zoa", frozenset()),
    ("thelium", "thelia", frozenset()),
    ("cardium", "cardia", frozenset()),
    ("angium", "angia", frozenset()),
    ("metrium", "metria", frozenset()),
)

# --- Multi-word nouns ------------------------------------------------------

# Function words that mark the first word as the head: mother-in-law.
_LINKS = frozenset("in of at de du des to by for from on with "
                   "under between".split())

# Phrases with a link word that nevertheless inflect at the end.
_TAIL_INFLECTED = frozenset("""
    jack-in-the-box jack-in-the-pulpit stick-in-the-mud good-for-nothing
    four-in-hand stay-at-home free-for-all two-by-four face-to-face
    toad-in-the-hole up-to-date go-to-meeting work-to-rule stand-in-line
    pain-au-chocolat son-et-lumiere fin-de-siecle
    out-of-towner cul-de-sac cul-de-four
""".split())

# Adjectives that follow their noun: attorney general, heir apparent.
_POSTPOSITIVE = {
    "general": "attorney secretary governor solicitor surgeon postmaster "
               "inspector director consul auditor adjutant procurator "
               "comptroller paymaster",
    "apparent": "heir", "presumptive": "heir", "laureate": "poet",
    "public": "notary", "politic": "body", "errant": "knight",
    "martial": "court", "royal": "battle princess", "elect":
    "president governor mayor senator bride chairman",
    "emeritus": "professor", "designate": "ambassador minister",
    "templar": "knight",
    "regnant": "queen", "simple": "fee", "tail": "fee",
}
_POSTPOSITIVE = {k: frozenset(v.split()) for k, v in _POSTPOSITIVE.items()}

_PHRASES = {
    "femme fatale": "femmes fatales", "bon mot": "bons mots",
    "bon vivant": "bons vivants", "faux pas": "faux pas",
    "bete noire": "betes noires", "nouveau riche": "nouveaux riches",
    "still life": "still lifes", "auto-da-fe": "autos-da-fe",
    "coup d'etat": "coups d'etat", "coup d'\u00e9tat": "coups d'\u00e9tat",
    "agent provocateur": "agents provocateurs", "enfant terrible":
    "enfants terribles", "objet d'art": "objets d'art",
    "magnum opus": "magnum opuses", "curriculum vitae": "curricula vitae",
    "alter ego": "alter egos", "prima donna": "prima donnas",
    "alma mater": "alma maters", "charge d'affaires": "charges d'affaires",
    "charg\u00e9 d'affaires": "charg\u00e9s d'affaires",
    "computer mouse": "computer mice", "no one": "no ones",
    "manservant": "menservants", "sabre-tooth": "sabre-tooths",
    "ignis fatuus": "ignes fatui", "terminus ad quem": "termini ad quem",
    "aide memoire": "aides memoire", "aide-memoire": "aides-memoire",
    "persona non grata": "personae non gratae",
    "homo sapiens": "homo sapiens", "roman a clef": "romans a clef",
    "cause celebre": "causes celebres", "fait accompli": "faits accomplis",
    "idee fixe": "idees fixes", "tete-a-tete": "tete-a-tetes",
    "mother superior": "mothers superior",
}

# Final particles of phrasal nouns (close-up, drive-by) just take -s.
_PARTICLES = frozenset("by up in on off out over down away go no so to "
                       "through not be".split())


# Agent nouns that stay the head before a particle: runner-up, passer-by.
_AGENTS = frozenset("passer hanger looker runner listener washer picker "
                    "filler caller goer".split())


def _compound(word):
    """Plural of a hyphenated or spaced noun, or None if not a compound."""
    if word in _PHRASES:
        return _PHRASES[word]
    sep_at = max(word.rfind(" "), word.rfind("-"))
    if sep_at <= 0 or sep_at == len(word) - 1:
        return None

    first_end = min(i for i in (word.find(" "), word.find("-")) if i >= 0)
    first, rest = word[:first_end], word[first_end:]
    middle = rest.replace("-", " ").split()
    dashed = word.replace(" ", "-")
    if dashed != word and dashed in _IRREGULAR:
        return _IRREGULAR[dashed].replace("-", " ")

    if first and len(middle) > 1 and dashed not in _TAIL_INFLECTED:
        if middle[0] in _LINKS:
            return pluralize(first) + rest
        # "sergeant at arms" style, but with a modifier before the head:
        # "brown bill of sale" -> inflect the word before "of".
        for i, part in enumerate(middle[1:], 1):
            if part == "of" and i < len(middle) - 1:
                cut = max(word.find(" of "), word.find("-of-"))
                if cut > 0:
                    return pluralize(word[:cut]) + word[cut:]

    head, sep, last = word[:sep_at], word[sep_at], word[sep_at + 1:]
    head_noun = head.replace("-", " ").split()[-1:] or [""]
    if head_noun[0] in _POSTPOSITIVE.get(last, ()):
        return pluralize(head) + sep + last
    if sep == "-" and last in _PARTICLES:
        if head in _AGENTS:
            return pluralize(head) + sep + last
        return word + "s"
    return head + sep + pluralize(last)


def _regular(word):
    """Ordinary spelling rules."""
    if word.endswith("y"):
        if word.endswith("quy") or word[-2:-1] not in tuple("aeiou"):
            return word[:-1] + "ies" if len(word) > 1 else word + "s"
        return word + "s"
    if word.endswith("ch"):
        hard = (word in _HARD_CH or word.endswith(_HARD_CH_ENDINGS)
                or (word.endswith("och") and not word.endswith("ooch")))
        return word + ("s" if hard else "es")
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"
    return word + "s"


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word:
        return word
    if word in _UNCHANGED:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]

    compound = _compound(word)
    if compound is not None:
        return compound

    if word.endswith(_UNCHANGED_ENDINGS):
        return word
    # chinese, portuguese, journalese - but not cheese or diocese
    if word.endswith("ese") and not word.endswith(("eese", "cese")):
        return word

    for ending, plural, exceptions in _ENDINGS:
        if word.endswith(ending) and word not in exceptions:
            return word[: -len(ending)] + plural

    return _regular(word)
