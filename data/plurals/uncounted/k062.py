"""English noun pluralization.

pluralize(word) takes a lower-case singular noun and returns its plural.

How a word is handled, first match wins:
  1. multi-word and hyphenated nouns: find the head word and pluralize that;
  2. whole-word tables: invariant nouns, irregular nouns, Latin/Greek/etc.;
  3. compound endings (grand+child, were+wolf, fire+man, gold+fish);
  4. productive classical endings (-sis, -coccus, -hedron, -trix);
  5. ordinary spelling rules (-s, -es, -ies).

Where English accepts several plurals, the more usual one in general writing
is chosen (cacti/cactuses -> cacti, octopuses/octopi -> octopuses).
"""

import re


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# --------------------------------------------------------------- invariant

_INVARIANT = _words("""
    sheep deer moose elk bison swine cattle poultry vermin livestock offspring
    fish salmon trout cod haddock halibut mackerel plaice tuna squid shrimp
    grouse carp hake turbot whiting krill plankton
    aircraft spacecraft hovercraft watercraft rotorcraft
    series species chassis corps rendezvous patois chamois bourgeois
    crossroads headquarters barracks gallows means innings shambles sweepstakes
    kudos bellows ironworks steelworks gasworks waterworks glassworks
    waterfowl wildfowl counsel
    swiss french british english irish welsh dutch spanish danish swedish
    finnish scottish sioux iroquois navajo inuit maori
    yen yuan won baht renminbi rand hertz gigahertz megahertz kilohertz
    siemens quid
    scissors trousers pants jeans shorts tights leggings knickers panties
    overalls dungarees pyjamas pajamas glasses eyeglasses sunglasses
    spectacles goggles binoculars tweezers pliers tongs shears clippers
    pincers forceps clothes thanks goods belongings earnings savings surroundings
    outskirts remains riches proceeds premises suds dregs news measles mumps
    rabies rickets shingles billiards diabetes herpes molasses alms amends
    genitals bowels congratulations tidings doldrums whereabouts
    information equipment furniture luggage baggage money cash rice
    advice evidence knowledge homework housework machinery mail music
    traffic weather wildlife bread butter garbage rubbish trash litter
    software hardware firmware malware spyware shareware freeware middleware
    silverware glassware kitchenware tableware earthenware stoneware cookware
    footwear underwear sportswear menswear womenswear knitwear eyewear outerwear
    jewelry jewellery scenery stationery cutlery clothing bedding
    electricity progress lightning feedback spaghetti
    police people folk aids data media graffiti
    these those they
""")

# --------------------------------------------------------------- irregular

_IRREGULAR = _pairs("""
    man:men woman:women child:children person:people ox:oxen
    foot:feet tooth:teeth goose:geese mouse:mice louse:lice die:dice
    elf:elves
    zloty:zlotys krone:kroner krona:kronor leu:lei lev:leva loti:maloti
    manservant:menservants
    passerby:passersby chairperson:chairpersons
    myself:ourselves yourself:yourselves himself:themselves
    herself:themselves itself:themselves oneself:themselves
    this:these that:those i:we he:they she:they it:they
    is:are was:were has:have

    genus:genera subgenus:subgenera corpus:corpora viscus:viscera
    graffito:graffiti paparazzo:paparazzi biscotto:biscotti panino:panini
    mafioso:mafiosi literato:literati illuminato:illuminati
    cognoscente:cognoscenti dilettante:dilettantes castrato:castrati
    zucchetto:zucchettos cicerone:cicerones raviolo:ravioli gnocco:gnocchi
    seraph:seraphim kibbutz:kibbutzim goy:goyim mitzvah:mitzvahs
    kibbutznik:kibbutzniks
    beau:beaux chateau:chateaux tableau:tableaux gateau:gateaux
    trousseau:trousseaux bandeau:bandeaux rondeau:rondeaux
    flambeau:flambeaux nouveau:nouveaux morceau:morceaux
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    bijou:bijoux

    stigma:stigmata stoma:stomata miasma:miasmas
    iris:irises epididymis:epididymides clitoris:clitorises
    ephemeris:ephemerides
    testis:testes axis:axes praxis:praxes taxis:taxes
    larynx:larynges pharynx:pharynges phalanx:phalanges syrinx:syringes
    calyx:calyces calix:calices appendix:appendices index:indices
    subindex:subindices matrix:matrices
    submatrix:submatrices vertex:vertices vortex:vortices
    cortex:cortices neocortex:neocortices codex:codices
    helix:helices radix:radices cicatrix:cicatrices
    cervix:cervixes simplex:simplices varix:varices caudex:caudices
    ibex:ibexes pontifex:pontifices

    quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes biz:bizzes
    showbiz:showbizzes
    lens:lenses yes:yeses gas:gases bus:buses
    go:goes no:noes
    lowlife:lowlifes tenderfoot:tenderfoots
    bigfoot:bigfoots mongoose:mongooses
    sabretooth:sabretooths sabertooth:sabertooths bluetooth:bluetooths
    blouse:blouses overblouse:overblouses
""")
_IRREGULAR["château"] = "châteaux"
_IRREGULAR["gâteau"] = "gâteaux"

# -us -> -i
_US_TO_I = _words("""
    alumnus cactus stimulus nucleus radius fungus syllabus locus terminus
    bacillus lactobacillus sarcophagus esophagus oesophagus hypothalamus
    thalamus thrombus embolus humerus modulus torus cumulus stratus
    altostratus cirrus tumulus villus microvillus meniscus narcissus
    gladiolus papyrus magus incubus succubus homunculus colossus annulus
    oculus tarsus metatarsus carpus metacarpus talus ramus fundus glomerulus
    canaliculus acinus alveolus malleus nevus naevus umbilicus denarius
    sestertius aureus solidus gyrus sulcus bronchus hippocampus calculus
    nucleolus cumulonimbus dracunculus emeritus famulus gluteus rectus
    sartorius uncus hamulus utriculus sacculus ventriculus astragalus
    calcaneus convolvulus ranunculus polypus anulus fasciculus loculus
    cuniculus funiculus volvulus tophus digitus coccus echinus
""")

# -um -> -a
_UM_TO_A = _words("""
    datum bacterium cyanobacterium mycobacterium medium multimedium
    memorandum curriculum stratum substratum superstratum erratum addendum
    corrigendum ovum symposium millennium spectrum desideratum quantum
    candelabrum maximum minimum optimum extremum septum cilium
    flagellum mycelium epithelium endothelium mesothelium labium atrium
    cerebellum cerebrum ileum ischium ostium phylum subphylum scholium
    sputum plectrum cranium pericardium endocardium myocardium perineum
    peritoneum periosteum acetabulum diverticulum reticulum baculum
    operculum pudendum rostrum velum simulacrum arboretum equilibrium
    principium effluvium sporangium archegonium antheridium basidium
    ascidium conidium gonidium hymenium agendum trivium quadrivium menstruum
    infundibulum tergum notum ovarium capitulum frenulum vestigium speculum
    aspergillum sacrum triclinium
""")

# -on -> -a  (-hedron is handled as an ending)
_ON_TO_A = _words("""
    criterion phenomenon epiphenomenon automaton ganglion mitochondrion
    prolegomenon noumenon organon hyperbaton spermatozoon protozoon
    metazoon entozoon ectozoon asyndeton etymon taxon perikaryon acromion
    synkaryon
""")

# -a -> -ae
_A_TO_AE = _words("""
    larva alga alumna vertebra nebula antenna minutia lacuna supernova
    hypernova kilonova pupa papilla maxilla axilla scapula bursa trachea
    areola fossa lamina nova nympha lamella tunica macula fovea ala lunula
    stria spicula cypsela ruga hypha seta radula exedra cloaca fimbria costa
""")

# --------------------------------------------------------------- -o -> -oes

_O_TO_OES = _words("""
    potato tomato hero superhero antihero echo veto torpedo embargo mosquito
    buffalo domino mango volcano tornado cargo desperado dingo lingo jingo
    innuendo motto grotto mulatto negro bastinado calico portico peccadillo
    fresco stucco bravado supercargo farrago virago reecho
""")

# ------------------------------------------------------------------ -ch /k/

_HARD_CH = _words("""
    stomach monarch patriarch matriarch oligarch hierarch tetrarch exarch
    eparch heresiarch anarch squirearch plutarch eunuch epoch loch tech
    biotech fintech edtech nanotech conch pentateuch triptych diptych
    polyptych pibroch broch cromlech moloch mach czech almanach bach sumach
    pentarch ethnarch autarch
""")

# ---------------------------------------------------------------- compounds

# Longest applicable ending first; tables above have already caught exceptions.
_COMPOUND_ENDINGS = (
    ("child", "children"),
    ("person", "people"),
    ("woman", "women"),
    ("mouse", "mice"),
    ("louse", "lice"),
    ("tooth", "teeth"),
    ("goose", "geese"),
    ("foot", "feet"),
    ("penny", "pennies"),
    ("knife", "knives"),
    ("life", "lives"),
    ("wife", "wives"),
    ("leaf", "leaves"),
    ("sheaf", "sheaves"),
    ("loaf", "loaves"),
    ("shelf", "shelves"),
    ("self", "selves"),
    ("half", "halves"),
    ("calf", "calves"),
    ("wolf", "wolves"),
    ("thief", "thieves"),
    ("hoof", "hooves"),
    ("scarf", "scarves"),
    ("wharf", "wharves"),
    ("dwarf", "dwarves"),
)

# These end in the letters "man" but are not compounds of "man".
_NOT_MAN = _words("""
    pullman walkman human superhuman subhuman nonhuman protohuman
    transhuman german roman
    norman shaman talisman ottoman caiman cayman mussulman brahman dragoman
    hetman ataman toman desman daman saman turkoman turcoman leman hanuman
    ceriman soman zaman pacman oman
""")

# ------------------------------------------------------------ multi-word nouns

# The plural goes on the last word although a preposition follows the first.
_LAST_WORD_PLURAL = _words("""
    jack-in-the-box jack-in-the-pulpit stick-in-the-mud will-o'-the-wisp
    jack-o'-lantern good-for-nothing cul-de-sac tam-o'-shanter
    head-to-head one-to-one
    love-in-a-mist tête-à-tête tete-a-tete vis-a-vis
    face-to-face
""")
_FIXED_PHRASES = {
    "higher-up": "higher-ups",
    "hors d'oeuvre": "hors d'oeuvres",
    "hors d'œuvre": "hors d'œuvres",
    "vis-a-vis": "vis-a-vis",
    "vis-à-vis": "vis-à-vis",
    "bric-a-brac": "bric-a-brac",
    "cat-o'-nine-tails": "cat-o'-nine-tails",
    "love-in-idleness": "love-in-idleness",
    "faux pas": "faux pas",
    "fleur-de-lis": "fleurs-de-lis",
    "fleur-de-lys": "fleurs-de-lys",
    "coup d'etat": "coups d'etat",
    "coup d'état": "coups d'état",
    "still life": "still lifes",
    "bon mot": "bons mots",
    "bête noire": "bêtes noires",
    "bete noire": "betes noires",
    "nouveau riche": "nouveaux riches",
    "femme fatale": "femmes fatales",
    "enfant terrible": "enfants terribles",
    "objet d'art": "objets d'art",
    "grand prix": "grands prix",
    "bon vivant": "bons vivants",
    "agent provocateur": "agents provocateurs",
    "modus operandi": "modi operandi",
    "magnum opus": "magnum opuses",
    "pied-a-terre": "pieds-a-terre",
    "pied-à-terre": "pieds-à-terre",
    "computer mouse": "computer mice",
}
_LINK_WORDS = _words("""
    of in de du des la at to for from with on under without about by d'
    à au aux
""")
_TRAILING_PARTICLES = _words("by on up in out off down over through away")
# Adjectives that follow the noun they describe.
_POSTPOSED = _words("""
    general martial laureate public royal errant elect apparent
    presumptive extraordinary plenipotentiary politic designate emeritus
    regnant
""")
_POSTPOSED_HEADS = _words("""
    attorney solicitor governor postmaster surgeon secretary inspector
    adjutant auditor comptroller consul director paymaster quartermaster
    court poet notary knight heir president mayor chairman
    bishop professor ambassador minister envoy princess prince
    queen astronomer senator treasurer vicar judge
""")

_SPLIT = re.compile(r"([\s-]+)")


def _pluralize_phrase(phrase):
    """Pluralize a noun written with spaces or hyphens."""
    if phrase in _FIXED_PHRASES:
        return _FIXED_PHRASES[phrase]
    if phrase.replace("-", " ") in _FIXED_PHRASES:      # femme-fatale
        return _FIXED_PHRASES[phrase.replace("-", " ")].replace(" ", "-")

    parts = _SPLIT.split(phrase)      # word, separator, word, separator, ...
    words = parts[0::2]
    first, last = words[0], words[-1]
    head = len(words) - 1

    if "-".join(words) not in _LAST_WORD_PLURAL and first:
        link = next(
            (i for i, w in enumerate(words)
             if 0 < i < len(words) - 1
             and (w in _LINK_WORDS or w.startswith("d'"))),
            None,
        )
        if link is not None:
            # mother-in-law, man-of-war, lady in waiting, chief of staff
            if not _is_verb_phrase(words):
                head = link - 1
        elif len(words) > 1 and last.startswith("d'"):
            head = len(words) - 2
        elif len(words) == 2 and last in _TRAILING_PARTICLES:
            # Agent nouns: runner-up, passer-by, hanger-on.  Not: close-up.
            if first.endswith(("er", "or")) and first not in ("over", "power"):
                head = 0
        elif len(words) >= 2 and last in _POSTPOSED:
            if words[-2] in _POSTPOSED_HEADS or last in ("elect", "designate"):
                head = len(words) - 2
        elif len(words) == 2 and last == "major" and first == "sergeant":
            head = 0

    if not words[head]:
        return phrase + "s"
    if head == len(words) - 1 and words[head] in _TRAILING_PARTICLES | {"go"}:
        words[head] += "s"            # sit-ins, close-ups
    else:
        words[head] = _pluralize_word(words[head])
        # woman doctor -> women doctors, but man-eater -> man-eaters
        if (len(words) == 2 and head == 1 and first == "woman"):
            words[0] = "women"
    parts[0::2] = words
    return "".join(parts)


def _is_verb_phrase(words):
    """merry-go-round, forget-me-not, pay-to-play, free-for-all ..."""
    return words[0] in {
        "merry", "forget", "free", "pay", "stay", "hole", "go", "pick",
        "good", "well", "made", "drive", "walk", "run", "stand", "step",
        "follow", "back", "out", "up", "down", "all", "one", "two",
    } and words[1:2] != ["of"] and words[:3] != ["hole", "in", "one"]


# ---------------------------------------------------------------- single words

_CONSONANT_Y = re.compile(r"([^aeiou]|qu)y$")
_SIBILANT = re.compile(r"(s|x|z|sh|ch)$")
_NATIONALITY_ESE = re.compile(
    r"(chin|japan|vietnam|portugu|leban|sudan|malt|burm|siam|nepal|taiwan|"
    r"congol|senegal|ceylon|balin|bengal|gabon|togol|guyan|benin|javan|"
    r"assam|canton|milan|vienn|geno|pekin|surinam|bhutan|timor|tyrol|"
    r"legal|journal)ese$"
)


def _pluralize_word(word):
    if word in _INVARIANT:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _US_TO_I:
        return word[:-2] + "i"
    if word in _UM_TO_A:
        return word[:-2] + "a"
    if word in _ON_TO_A:
        return word[:-2] + "a"
    if word in _A_TO_AE:
        return word + "e"
    if word in _O_TO_OES:
        return word + "es"
    if word in _HARD_CH:
        return word + "s"

    # Compounds of irregular nouns.
    if word.endswith("man") and word not in _NOT_MAN:
        return word[:-3] + "men"
    for ending, plural in _COMPOUND_ENDINGS:
        if word.endswith(ending):
            return word[:-len(ending)] + plural
    if word.endswith(("fish", "sheep", "deer")):
        return word

    # Productive learned endings.
    if word.endswith("coccus") or word.endswith("bacillus"):
        return word[:-2] + "i"
    if word.endswith("hedron"):
        return word[:-2] + "a"
    if word.endswith("sis") and len(word) > 4:
        return word[:-2] + "es"
    if word.endswith("trix"):
        return word[:-1] + "ces"
    if word.endswith("bacterium"):
        return word[:-2] + "a"
    if word.endswith("ics") and len(word) > 5:
        return word                   # mathematics, politics
    if _NATIONALITY_ESE.search(word):
        return word

    # Regular spelling.
    if _CONSONANT_Y.search(word):
        return word[:-1] + "ies"
    if _SIBILANT.search(word):
        return word + "es"
    return word + "s"


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word:
        return word
    if _SPLIT.search(word):
        return _pluralize_phrase(word)
    return _pluralize_word(word)
