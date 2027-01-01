"""English noun pluralisation.

    >>> pluralize("city")
    'cities'
    >>> pluralize("mother-in-law")
    'mothers-in-law'

How a word is resolved, first match wins:

1. phrases and hyphenated compounds: find the head noun, pluralise that;
2. whole-word tables: invariant nouns, then irregular nouns;
3. closed compounds ending in an irregular noun (grandchild, dormouse);
4. regular spelling rules.

Where usage allows several plurals, the commonest one in general modern
English is chosen (cacti and syllabi, but forums, stadiums and octopuses).
"""

__all__ = ["pluralize"]


def _pairs(text):
    """Parse 'singular:plural' items separated by whitespace."""
    return dict(item.split(":") for item in text.split())


# --------------------------------------------------------------------------
# Nouns whose plural equals the singular
# --------------------------------------------------------------------------

_INVARIANT = frozenset("""
    sheep deer moose elk bison swine reindeer caribou wildebeest
    fish cod salmon trout tuna mackerel halibut haddock plaice squid shrimp
    bream carp pike hake turbot grouse krill plankton offspring cattle
    livestock poultry vermin wildfowl waterfowl

    aircraft spacecraft hovercraft watercraft rotorcraft
    series species subspecies means crossroads headquarters barracks gallows
    shambles kennels innings alms bellows sweepstakes gasworks waterworks
    steelworks ironworks glassworks brickworks works golf-links
    chassis corps rendezvous precis bourgeois faux-pas pince-nez patois
    chamois debris kudos

    scissors trousers pants shorts jeans tights leggings pajamas pyjamas
    knickers panties overalls dungarees slacks breeches britches briefs
    boxers glasses eyeglasses sunglasses spectacles goggles binoculars
    tweezers pliers tongs pincers shears clippers forceps secateurs
    clothes thanks congratulations remains riches surroundings belongings
    earnings savings outskirts premises proceeds whereabouts arms amends
    odds credentials genitals dregs suds smithereens shenanigans doldrums
    victuals valuables groceries people police folk

    news mathematics physics economics politics ethics athletics gymnastics
    linguistics statistics electronics aerobics acoustics genetics
    mechanics optics thermodynamics dynamics robotics phonetics semantics
    logistics obstetrics pediatrics paediatrics geriatrics classics
    hysterics civics ergonomics aeronautics analytics informatics
    billiards darts dominoes draughts checkers skittles

    measles mumps rickets shingles diabetes herpes scabies
    tuberculosis

    advice equipment furniture information luggage baggage homework
    housework knowledge software hardware firmware freeware shareware
    malware spyware middleware stemware silverware glassware
    earthenware music rice machinery scenery traffic jewelry jewellery
    cutlery
    applause garlic spaghetti macaroni ravioli feedback
    legislation progress
    broccoli
    merchandise stationery sunshine underwear footwear headgear
    knitwear sportswear swimwear menswear womenswear nightwear
    hertz megahertz kilohertz gigahertz siemens lux
    yen yuan renminbi baht won rand ringgit pence quid
    samurai sashimi sushi tempura
    chinese japanese portuguese vietnamese lebanese maltese burmese
    taiwanese sudanese senegalese congolese nepalese sinhalese siamese
    cantonese javanese balinese pekingese milanese viennese swiss
    sioux iroquois
    underpants sweatpants hotpants boxershorts smallclothes wildlife
    rabies prix vis-a-vis vis-à-vis précis herring mullet
    dice data graffiti paparazzi
""".split())
# "craft" alone is far more often the skill (crafts) than the vessel.

# --------------------------------------------------------------------------
# Irregular nouns matched as whole words only
# --------------------------------------------------------------------------

_IRREGULAR = _pairs("""
    ox:oxen die:dice child:children
    person:people man:men woman:women
    foot:feet goose:geese tooth:teeth mouse:mice louse:lice
    passerby:passersby hanger-on:hangers-on runner-up:runners-up
    looker-on:lookers-on onlooker:onlookers listener-in:listeners-in
    manservant:menservants
    court-martial:courts-martial whippersnapper:whippersnappers
    man-of-war:men-of-war talisman:talismans
    jack-in-the-box:jack-in-the-boxes
    will-o'-the-wisp:will-o'-the-wisps ne'er-do-well:ne'er-do-wells
    forget-me-not:forget-me-nots merry-go-round:merry-go-rounds
    good-for-nothing:good-for-nothings johnny-come-lately:johnny-come-latelies
    jack-o'-lantern:jack-o'-lanterns cul-de-sac:cul-de-sacs
    stick-in-the-mud:stick-in-the-muds hole-in-one:holes-in-one
    tete-a-tete:tete-a-tetes
    up-and-comer:up-and-comers free-for-all:free-for-alls
    pick-me-up:pick-me-ups editor-in-chief:editors-in-chief
    aide-de-camp:aides-de-camp fleur-de-lis:fleurs-de-lis
    coup:coups agent-provocateur:agents-provocateurs
    femme-fatale:femmes-fatales bete-noire:betes-noires
    nouveau-riche:nouveaux-riches hors-d'oeuvre:hors-d'oeuvres
    curriculum-vitae:curricula-vitae
    bar-mitzvah:bar-mitzvahs bat-mitzvah:bat-mitzvahs
    out-of-towner:out-of-towners pied-a-terre:pieds-a-terre
    pied-à-terre:pieds-à-terre roman-a-clef:romans-a-clef
    roman-à-clef:romans-à-clef enfant-terrible:enfants-terribles
    muskox:muskoxen cyclops:cyclopes mythos:mythoi topos:topoi

    quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes biz:bizzes
    swiz:swizzes topaz:topazes showbiz:showbizzes
    gas:gases bus:buses minibus:minibuses omnibus:omnibuses
    trolleybus:trolleybuses yes:yeses plus:pluses bias:biases
    canvas:canvases atlas:atlases
    ski:skis taxi:taxis

    alumnus:alumni alumna:alumnae alga:algae larva:larvae pupa:pupae
    vertebra:vertebrae antenna:antennae nebula:nebulae formula:formulas
    supernova:supernovae nova:novae persona:personas minutia:minutiae
    lacuna:lacunae papilla:papillae patella:patellae scapula:scapulae
    fibula:fibulae tibia:tibiae bursa:bursae fossa:fossae
    trachea:tracheae areola:areolae axilla:axillae maxilla:maxillae
    mandibula:mandibulae cornea:corneas retina:retinas
    aorta:aortas placenta:placentas uvula:uvulas vagina:vaginas
    amoeba:amoebas ameba:amebas hydra:hydras lamina:laminae
    lamella:lamellae exuvia:exuviae chela:chelae seta:setae
    nympha:nymphae hypha:hyphae ulna:ulnae costa:costae
    trabecula:trabeculae fovea:foveae macula:maculae medulla:medullae
    fistula:fistulas stria:striae tessera:tesserae ala:alae
    cicada:cicadas abscissa:abscissas

    cactus:cacti fungus:fungi nucleus:nuclei radius:radii
    stimulus:stimuli locus:loci focus:foci syllabus:syllabi thesaurus:thesauri
    bacillus:bacilli streptococcus:streptococci
    staphylococcus:staphylococci pneumococcus:pneumococci
    gonococcus:gonococci meningococcus:meningococci coccus:cocci
    torus:tori calculus:calculi humerus:humeri uterus:uteri
    villus:villi thallus:thalli tumulus:tumuli cumulus:cumuli
    stratus:strati nimbus:nimbi cirrus:cirri nautilus:nautiluses
    sarcophagus:sarcophagi esophagus:esophagi oesophagus:oesophagi
    thrombus:thrombi embolus:emboli bronchus:bronchi
    alveolus:alveoli annulus:annuli modulus:moduli
    gladiolus:gladioli narcissus:narcissi papyrus:papyri
    colossus:colossi homunculus:homunculi magus:magi
    incubus:incubi succubus:succubi hippocampus:hippocampi
    hypothalamus:hypothalami thalamus:thalami nucleolus:nucleoli
    fundus:fundi ramus:rami sulcus:sulci gyrus:gyri
    rhombus:rhombuses hippopotamus:hippopotamuses octopus:octopuses
    platypus:platypuses abacus:abacuses terminus:termini
    emeritus:emeriti literatus:literati tarsus:tarsi carpus:carpi
    metatarsus:metatarsi metacarpus:metacarpi malleus:mallei
    acinus:acini canaliculus:canaliculi lactobacillus:lactobacilli
    glomerulus:glomeruli bolus:boluses discus:discuses
    tophus:tophi umbilicus:umbilici denarius:denarii
    genius:geniuses radix:radices
    genus:genera subgenus:subgenera opus:opuses corpus:corpora
    viscus:viscera

    bacterium:bacteria datum:data medium:media stratum:strata
    substratum:substrata erratum:errata addendum:addenda
    corrigendum:corrigenda ovum:ova curriculum:curricula
    memorandum:memoranda referendum:referendums symposium:symposia
    millennium:millennia spectrum:spectra quantum:quanta
    desideratum:desiderata agendum:agenda candelabrum:candelabra
    cerebellum:cerebella cerebrum:cerebra cranium:crania
    dictum:dicta effluvium:effluvia emporium:emporiums
    equilibrium:equilibria flagellum:flagella cilium:cilia
    labium:labia sternum:sternums scrotum:scrotums ileum:ilea
    ilium:ilia ischium:ischia atrium:atria bacteriophage:bacteriophages
    honorarium:honoraria moratorium:moratoriums aquarium:aquariums
    planetarium:planetariums mycelium:mycelia endometrium:endometria
    epithelium:epithelia endothelium:endothelia ganglium:ganglia
    paramecium:paramecia phylum:phyla subphylum:subphyla plectrum:plectrums
    pudendum:pudenda rostrum:rostrums septum:septa serum:serums
    simulacrum:simulacra speculum:specula sputum:sputa
    residuum:residua continuum:continua momentum:momenta
    maximum:maxima minimum:minima optimum:optima
    extremum:extrema infimum:infima supremum:suprema
    compendium:compendia crematorium:crematoria consortium:consortia trapezium:trapeziums
    arboretum:arboretums ovarium:ovaria sporangium:sporangia
    reticulum:reticula diverticulum:diverticula operculum:opercula
    vinculum:vincula frenulum:frenula pericardium:pericardia
    archaeum:archaea animalculum:animalcula
    principium:principia sanatorium:sanatoriums colloquium:colloquia
    vivarium:vivariums haustorium:haustoria
    cognomen:cognomens velum:vela sacrum:sacra duodenum:duodenums
    acetabulum:acetabula antrum:antra hilum:hila

    criterion:criteria phenomenon:phenomena automaton:automata
    ganglion:ganglia polyhedron:polyhedra tetrahedron:tetrahedra
    octahedron:octahedra dodecahedron:dodecahedra icosahedron:icosahedra
    hexahedron:hexahedra rhombohedron:rhombohedra
    prolegomenon:prolegomena mitochondrion:mitochondria
    organon:organa noumenon:noumena oxymoron:oxymorons
    spermatozoon:spermatozoa protozoon:protozoa protozoan:protozoa
    hapax-legomenon:hapax-legomena taxon:taxa epizoon:epizoa
    asyndeton:asyndeta hyperbaton:hyperbata perihelion:perihelia
    aphelion:aphelia parhelion:parhelia chondrion:chondria
    entozoon:entozoa

    index:indices appendix:appendices matrix:matrices vertex:vertices
    vortex:vortices apex:apexes codex:codices cortex:cortices
    helix:helices cervix:cervixes calyx:calyxes ibex:ibexes
    simplex:simplices directrix:directrices dominatrix:dominatrices
    executrix:executrices testatrix:testatrices cicatrix:cicatrices
    caudex:caudices pontifex:pontifices ilex:ilexes murex:murices
    subindex:subindices varix:varices
    larynx:larynges pharynx:pharynges phalanx:phalanges
    meninx:meninges syrinx:syringes coccyx:coccyges
    salpinx:salpinges onyx:onyxes

    stigma:stigmata stoma:stomata schema:schemas dogma:dogmas
    lemma:lemmas enigma:enigmas trauma:traumas
    carcinoma:carcinomas edema:edemas gumma:gummata

    bureau:bureaus plateau:plateaus chateau:chateaux beau:beaux
    tableau:tableaux gateau:gateaux trousseau:trousseaux
    portmanteau:portmanteaus eau:eaux bandeau:bandeaux
    rouleau:rouleaux nouveau:nouveaux flambeau:flambeaux
    chapeau:chapeaux fabliau:fabliaux adieu:adieus milieu:milieus
    lieu:lieus bijou:bijoux jeu:jeux
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    madam:madams mister:misters mr:messrs mrs:mesdames
    bonhomme:bonshommes gentilhomme:gentilshommes

    seraph:seraphim cherub:cherubim kibbutz:kibbutzim
    goy:goyim moshav:moshavim mitzvah:mitzvot hasid:hasidim
    chasid:chasidim matzo:matzos
    fellah:fellahin mujahid:mujahideen talib:taliban
    inuk:inuit

    virtuoso:virtuosos libretto:librettos paparazzo:paparazzi
    graffito:graffiti concerto:concertos tempo:tempos
    castrato:castrati cognoscente:cognoscenti illuminato:illuminati
    dilettante:dilettantes mafioso:mafiosi panino:panini
    biscotto:biscotti zucchino:zucchini literato:literati
    spaghetto:spaghetti raviolo:ravioli gnocco:gnocchi
    signor:signori signora:signore lira:lire maestro:maestros
    capo:capos carabiniere:carabinieri condottiere:condottieri
    ripieno:ripienos bambino:bambinos soprano:sopranos solo:solos
    contrabasso:contrabassos

    krone:kroner krona:kronor eyrir:aurar ore:ores
    markka:markkaa pfennig:pfennigs lev:leva leu:lei
    zloty:zlotys groschen:groschen sen:sen sou:sous loti:maloti
    lied:lieder ubermensch:ubermenschen
    blitz:blitzes

    sphinx:sphinxes lynx:lynxes minx:minxes jinx:jinxes
    iris:irises pelvis:pelvises penis:penises clitoris:clitorises
    trellis:trellises tennis:tennises metropolis:metropolises
    necropolis:necropolises acropolis:acropolises
    megalopolis:megalopolises cannabis:cannabises ibis:ibises
    mantis:mantises portcullis:portcullises epidermis:epidermises
    dermis:dermises glottis:glottises epiglottis:epiglottises
    chrysalis:chrysalises marquis:marquises
    proboscis:proboscises tigris:tigrises brewis:brewises
    haggis:haggises clematis:clematises cutis:cutises
    amaryllis:amaryllises bronchitis:bronchitises pubis:pubes
    syphilis:syphilises dais:daises pastis:pastises loris:lorises
    arthritis:arthritides kris:krises
    ephemeris:ephemerides epididymis:epididymides
    basis:bases oasis:oases crisis:crises axis:axes testis:testes
    thesis:theses praxis:praxes chris:chrises
    sis:sises unguis:ungues orchis:orchises
    coreopsis:coreopsises propolis:propolises cassis:cassises
    appendicitis:appendicitises caddis:caddises
    tamaris:tamarises arris:arrises orris:orrises
    verdigris:verdigrises ambergris:ambergrises

    beautiful:beautifuls bourgeoisie:bourgeoisies
    lens:lenses summons:summonses mews:mews gens:gentes
    dens:dentes glans:glandes sans:sans cons:conses
    rhinoceros:rhinoceroses albatross:albatrosses cosmos:cosmoses
    asbestos:asbestoses thermos:thermoses pancreas:pancreases
    christmas:christmases alias:aliases
    caries:caries congeries:congeries
    abatis:abatis hives:hives biceps:biceps triceps:triceps
    quadriceps:quadriceps pubes:pubes
    foramen:foramina stamen:stamens lumen:lumens
    numen:numina abdomen:abdomens specimen:specimens
    nomen:nomina omen:omens semen:semens

    staff:staffs still-life:still-lifes lowlife:lowlifes
    sauropod:sauropods
    soliloquy:soliloquies colloquy:colloquies obloquy:obloquies
    octopod:octopods money:moneys
    blastema:blastemas miasma:miasmas magma:magmas
    chrysanthemum:chrysanthemums museum:museums album:albums
    forum:forums stadium:stadiums gymnasium:gymnasiums
""")

# --------------------------------------------------------------------------
# Irregular nouns that keep their plural at the end of closed compounds.
# Longest suffix first. Look-alikes that stay regular are listed below.
# --------------------------------------------------------------------------

_COMPOUND_TAILS = (
    ("grandchild", "grandchildren"),
    ("person", "people"),
    ("child", "children"),
    ("woman", "women"),
    ("tooth", "teeth"),
    ("goose", "geese"),
    ("mouse", "mice"),
    ("louse", "lice"),
    ("foot", "feet"),
    ("craft", "craft"),
    ("fish", "fish"),
    ("sheep", "sheep"),
    ("deer", "deer"),
    ("works", "works"),
    ("man", "men"),
)

_TAIL_EXCEPTIONS = frozenset("""
    mongoose blouse delouse
    witchcraft handicraft woodcraft stagecraft statecraft needlecraft
    handcraft bushcraft minecraft tradecraft lovecraft kraft leathercraft
    swordcraft wordcraft
    human superhuman subhuman nonhuman inhuman german roman ottoman
    shaman talisman caiman cayman norman brahman mussulman
    ataman hetman walkman toman desman saman turcoman
    turkoman pullman hanuman dolman dragoman leman
    soman zaman ceriman
    bigfoot tenderfoot hotfoot pussyfoot
""".split())

# -f / -fe nouns that become -ves (also at the end of compounds).
_VES = _pairs("""
    calf:calves half:halves elf:elves shelf:shelves self:selves
    wolf:wolves knife:knives life:lives wife:wives leaf:leaves
    loaf:loaves thief:thieves sheaf:sheaves scarf:scarves wharf:wharves
    hoof:hooves dwarf:dwarves
""")
# Those that also end closed compounds (bookshelf, housewife).
_VES_TAILS = ("shelf", "self", "wolf", "knife", "life", "wife", "leaf",
              "loaf", "thief", "sheaf", "calf", "half", "hoof", "wharf",
              "scarf")

# Consonant + o nouns that take -es.  Everything else in -o takes -s.
_OES = frozenset("""
    potato tomato hero superhero antihero echo veto torpedo embargo negro
    mosquito tornado volcano mango mulatto domino buffalo cargo desperado
    peccadillo bastinado farrago portico calico dingo fresco grotto jingo
    go no
""".split())

# Words in -ch that is pronounced /k/.
_HARD_CH = ("stomach", "monarch", "patriarch", "matriarch", "oligarch",
            "eunuch", "epoch", "loch", "tech", "hierarch", "tetrarch",
            "heresiarch", "pentateuch", "czech", "mach", "bach", "pibroch",
            "exarch", "triptych", "diptych", "polyptych",
            "anarch", "almanach", "sumach", "cromlech")

# Greek nouns in -is that take -es; the other -is nouns take -ises.
_GREEK_IS = ("sis", "xis")

# Adjectives that follow their noun in fixed two-word titles.
_POSTPOSITIVE = frozenset("""
    general martial elect laureate emeritus apparent presumptive errant
    designate royal regnant politic immemorial
    incarnate militant triumphant aforethought
    extraordinaire manque
""".split())
# "attorney general" -> "attorneys general", but ranks: "major generals".
_RANKS = frozenset("""
    major brigadier lieutenant colonel consul
    captain
""".split())
_POST_HEADS = {
    "general": frozenset("""attorney solicitor postmaster secretary
        governor surgeon inspector director auditor comptroller
        paymaster""".split()),
    "royal": frozenset(["princess", "prince", "battle"]),
    "major": frozenset(["sergeant"]),
    "public": frozenset(["notary"]),
    "simple": frozenset(["fee"]),
    "politic": frozenset(["body"]),
}

# Words that introduce a trailing modifier: "mother-in-law", "man of war".
_LINKS = frozenset("""
    in of at on by to from de du des la with for and up down out off over
    under through away about around d'
""".split())
_PARTICLES = frozenset("""
    in on by up down out off over under through away about around back
    together along between
""".split())


def _spell(word):
    """Apply the regular spelling rules to a single word."""
    last, two = word[-1:], word[-2:]

    if last == "y":
        # Vowel + y keeps the y, except "quy" (soliloquy).
        if word.endswith("quy") or (len(word) > 1 and two[0] not in "aeiou"):
            return word[:-1] + "ies"
        return word + "s"

    if last == "o":
        return word + ("es" if word in _OES else "s")

    if two == "ch":
        return word + ("s" if word.endswith(_HARD_CH) else "es")

    if two == "is" and len(word) > 4 and word.endswith(_GREEK_IS):
        return word[:-2] + "es"

    if last == "z":
        # One short vowel + single z doubles it: quiz, fez.
        if len(word) <= 4 and len(word) > 2 and two[0] in "aeiou" \
                and word[-3] not in "aeiou":
            return word + "zes"
        return word + "es"

    if last in "sx" or two == "sh":
        return word + "es"

    if word.endswith("eau"):
        return word + "x"

    return word + "s"


def _single(word):
    """Pluralise one word that has no space or hyphen in it."""
    if word in _INVARIANT:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _VES:
        return _VES[word]

    if word not in _TAIL_EXCEPTIONS:
        for tail, plural in _COMPOUND_TAILS:
            if word.endswith(tail) and len(word) > len(tail):
                return word[:-len(tail)] + plural

    for tail in _VES_TAILS:
        if word.endswith(tail):
            return word[:-len(tail)] + _VES[tail]

    # Scientific endings that are reliable in any word this long.
    if len(word) > 6:
        for tail, plural in (("coccus", "cocci"), ("bacillus", "bacilli"),
                             ("bacterium", "bacteria"), ("hedron", "hedra"),
                             ("zoon", "zoa"), ("thelium", "thelia"),
                             ("vertebra", "vertebrae"), ("trix", "trices"),
                             ("ceps", "ceps"), ("itis", "itises"),
                             ("polis", "polises"),
                             ("ics", "ics")):
            if word.endswith(tail):
                return word[:-len(tail)] + plural

    return _spell(word)


def _compound(word, sep):
    """Pluralise the head of a phrase whose parts are joined by sep."""
    parts = word.split(sep)
    if not all(parts):                       # stray separator
        cut = word.rstrip(sep)
        return pluralize(cut) + word[len(cut):] if cut else word

    first, last = parts[0], parts[-1]

    # man/woman as a gender marker: both halves change (women doctors).
    if len(parts) == 2 and first in ("man", "woman") \
            and last in ("servant", "doctor", "teacher"):
        return _single(first) + sep + _single(last)

    # noun + preposition + ...: mother-in-law, commander in chief
    for i, part in enumerate(parts[1:-1], 1):
        if part in _LINKS and part != "and":
            head = sep.join(parts[:i])
            return pluralize(head) + sep + sep.join(parts[i:])

    if len(parts) == 2:
        # agent noun + particle: runner-up, passer-by (but: grown-ups)
        if last in _PARTICLES and first.endswith("er") and first not in ("over", "cover", "power"):
            return _single(first) + sep + last
        # coup d'etat, objet d'art
        if last.startswith(("d'", "d’")):
            return _single(first) + sep + last
        # noun + adjective: attorney general, poet laureate
        heads = _POST_HEADS.get(last)
        if (first in heads) if heads is not None else (
                last in _POSTPOSITIVE and first not in _RANKS):
            return _single(first) + sep + last

    return sep.join(parts[:-1]) + sep + _single(last)


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word or not word.strip():
        return word
    if word in _INVARIANT:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    for sep in (" ", "-"):
        if sep in word:
            # A phrase and its hyphenated spelling share table entries.
            twin = word.replace(" ", "-")
            if twin in _INVARIANT:
                return word
            if sep == " " and twin in _IRREGULAR:
                plural = _IRREGULAR[twin]
                if plural.count("-") == twin.count("-"):
                    return plural.replace("-", " ")
            return _compound(word, sep)
    return _single(word)
