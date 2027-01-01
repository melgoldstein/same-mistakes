"""English noun pluralization.

pluralize(word) takes a lower-case singular noun and returns its plural.

The lookup goes from specific to general:
  1. whole words and set phrases with an unpredictable plural;
  2. phrases and hyphenated compounds, where the head noun is inflected;
  3. nouns that do not change;
  4. families that share an ending (fireman, bookshelf, neocortex);
  5. the ordinary spelling rules (-s, -es, -ies).

Where English allows several plurals, the tables hold the one judged most
usual in general writing (cacti, but octopuses and stadiums).
"""

import re


def _pairs(text):
    """Parse 'singular:plural' items separated by commas or newlines."""
    items = (item.strip() for item in re.split(r"[,\n]", text))
    return dict(item.split(":") for item in items if item)


def _swap(old, new, words):
    """Map each word ending in `old` to the same word ending in `new`."""
    table = {}
    for word in words.split():
        if not word.endswith(old):
            raise ValueError(f"{word!r} does not end in {old!r}")
        table[word] = word[: len(word) - len(old)] + new
    return table


# --- 1. Whole words and set phrases ---------------------------------------

_WHOLE = _pairs("""
    person:people, ox:oxen, muskox:muskoxen, die:dice, penny:pennies
    quiz:quizzes, whiz:whizzes, wiz:wizzes, fez:fezzes, biz:bizzes
    money:monies, why:whys, by:bys, zloty:zlotys, trilby:trilbys
    standby:standbys, layby:laybys, flyby:flybys, passerby:passersby
    louse:lice, woodlouse:woodlice, booklouse:booklice
    elf:elves, self:selves, half:halves, behalf:behalves
    lowlife:lowlifes, manservant:menservants, womanservant:womenservants
    genus:genera, subgenus:subgenera, corpus:corpora, viscus:viscera
    foramen:foramina, numen:numina, nomen:nomina, cognomen:cognomina
    praenomen:praenomina, stigma:stigmata, stoma:stomata
    nova:novae, supernova:supernovae, hypernova:hypernovae
    axis:axes, testis:testes, cyclops:cyclopes, aphis:aphides
    ephemeris:ephemerides, glans:glandes, pons:pontes, mons:montes
    paterfamilias:patresfamilias, materfamilias:matresfamilias
    larynx:larynges, pharynx:pharynges, phalanx:phalanges
    calyx:calyces, calix:calices
    beau:beaux, chateau:chateaux, château:châteaux, gateau:gateaux
    gâteau:gâteaux, tableau:tableaux, trousseau:trousseaux
    bandeau:bandeaux, rondeau:rondeaux, eau:eaux
    monsieur:messieurs, madame:mesdames, mademoiselle:mesdemoiselles
    mister:messrs, bonhomme:bonshommes
    kibbutz:kibbutzim, moshav:moshavim, cherub:cherubim, seraph:seraphim
    hasid:hasidim, lied:lieder, leu:lei, lev:leva, krone:kroner
    krona:kronor, loti:maloti
    graffito:graffiti, paparazzo:paparazzi, castrato:castrati
    mafioso:mafiosi, panino:panini, biscotto:biscotti, palazzo:palazzi
    putto:putti, literato:literati, illuminato:illuminati
    cognoscente:cognoscenti, carabiniere:carabinieri
    condottiere:condottieri, timpano:timpani, libretto:libretti
    agent provocateur:agents provocateurs, bete noire:betes noires
    bête noire:bêtes noires, billet-doux:billets-doux, bon mot:bons mots
    bon vivant:bons vivants, cause celebre:causes celebres
    cause célèbre:causes célèbres, enfant terrible:enfants terribles
    fait accompli:faits accomplis, femme fatale:femmes fatales
    idee fixe:idees fixes, idée fixe:idées fixes, grand prix:grands prix
    mot juste:mots justes, nouveau riche:nouveaux riches
    objet d'art:objets d'art, coup d'etat:coups d'etat
    coup d'état:coups d'état, maitre d'hotel:maitres d'hotel
    maître d'hôtel:maîtres d'hôtel, charge d'affaires:charges d'affaires
    chargé d'affaires:chargés d'affaires, roman a clef:romans a clef
    roman à clef:romans à clef, pied-a-terre:pieds-a-terre
    pied-à-terre:pieds-à-terre, curriculum vitae:curricula vitae
    modus operandi:modi operandi, modus vivendi:modi vivendi
    persona non grata:personae non gratae, locum tenens:locum tenentes
    professor emeritus:professors emeriti, magnum opus:magnum opuses
    still life:still lifes, landing craft:landing craft
    sea bass:sea bass, musk ox:musk oxen, no-no:no-nos
    court martial:courts martial, court-martial:courts-martial
    summing-up:summings-up, dressing-down:dressings-down
    bossa nova:bossa novas
""")

# --- 3. Nouns that do not change ------------------------------------------

_UNCHANGED = set("""
    sheep moose elk bison swine cod salmon trout squid shrimp grouse plaice
    halibut mackerel carp tuna pike krill cattle offspring koi
    series species means crossroads headquarters barracks gallows shambles
    sweepstakes innings kudos bellows mews alms news molasses
    biceps triceps quadriceps forceps herpes diabetes measles mumps rickets
    billiards aborigines
    scissors trousers pants jeans shorts tights knickers leggings pajamas
    pyjamas overalls dungarees glasses eyeglasses spectacles sunglasses
    goggles binoculars tweezers pliers tongs shears clippers pincers
    clothes thanks goods remains surroundings earnings savings proceeds
    outskirts premises belongings riches dregs odds amends genitals
    chassis corps rendezvous patois chamois bourgeois précis precis debris
    apropos roux sioux iroquois swiss samurai inuit yen yuan won baht rand
    renminbi sen satang haiku hertz megahertz kilohertz gigahertz
    information equipment furniture luggage baggage rice homework housework
    advice knowledge software hardware firmware malware jewelry jewellery
    machinery scenery traffic weather music evidence dice people children
    vis-a-vis vis-à-vis cat-o'-nine-tails mother-of-pearl
""".split()) | {"faux pas", "homo sapiens", "lapsus linguae"}

_CHANGING_CRAFTS = set("""
    craft handicraft handcraft witchcraft woodcraft stagecraft needlecraft
    statecraft
""".split())

_CHANGING_ESE = {"cheese", "diocese", "archdiocese", "headcheese"}


def _is_unchanged(word):
    if word in _UNCHANGED:
        return True
    if word.endswith(("fish", "deer", "sheep", "ics", "ies", "ois")):
        return True
    if word.endswith("craft"):
        return word not in _CHANGING_CRAFTS
    if word.endswith("ese"):  # japanese, portuguese
        return word not in _CHANGING_ESE
    if word.endswith("works"):  # waterworks, gasworks
        return True
    return word.endswith("fowl") and word != "fowl"


# --- 4. Families sharing an ending ----------------------------------------

# Native heads: any word formed on them follows them, bar the exceptions.
_HEADS = _pairs("""
    man:men, person:people, child:children, foot:feet, tooth:teeth
    goose:geese, mouse:mice, knife:knives, wife:wives, life:lives
    leaf:leaves, sheaf:sheaves, loaf:loaves, thief:thieves, wolf:wolves
    calf:calves, shelf:shelves, self:selves, scarf:scarves, wharf:wharves
    hoof:hooves
""")

_HEAD_EXCEPTIONS = set("""
    german roman norman ottoman shaman talisman caiman cayman brahman
    ataman hetman mussulman turcoman turkoman desman toman daman dolman
    dragoman leman hanuman walkman
    mongoose bigfoot tenderfoot hotfoot behoof
""".split())

# Learned words. Long ones also cover prefixed forms (cyano+bacterium).
_LEARNED = {
    **_swap("us", "i", """
        alumnus bacillus cactus fungus focus locus nucleus radius stimulus
        syllabus terminus torus villus coccus esophagus oesophagus
        sarcophagus narcissus papyrus nimbus cumulus stratus cirrus calculus
        tumulus modulus annulus incubus succubus magus gladiolus homunculus
        colossus bronchus embolus thrombus tarsus metatarsus carpus
        metacarpus meniscus obolus denarius sestertius humerus talus sulcus
        gyrus fundus hippocampus thalamus acinus canaliculus
        glomerulus nucleolus cumulonimbus tophus emeritus
    """),
    **_swap("um", "a", """
        bacterium datum medium erratum addendum corrigendum memorandum ovum
        stratum symposium curriculum millennium spectrum quantum desideratum
        candelabrum equilibrium maximum minimum optimum extremum infimum
        supremum consortium honorarium crematorium atrium cilium flagellum
        labium phylum septum scholium mycelium epithelium endothelium
        mesothelium sporangium arboretum momentum continuum dictum effluvium
        simulacrum residuum speculum pericardium ischium ilium hilum
        capitulum operculum reticulum diverticulum frenulum
        agendum paramecium plectrum involucrum haustorium
        antheridium archegonium basidium conidium pseudopodium sacrum
        cerebrum acetabulum tympanum
        interregnum triclinium spiculum
    """),
    **_swap("on", "a", """
        criterion phenomenon ganglion automaton hedron mitochondrion taxon
        spermatozoon protozoon noumenon prolegomenon organon perihelion
        aphelion parhelion asyndeton hyperbaton ephemeron
    """),
    **_swap("a", "ae", """
        alga larva antenna vertebra nebula alumna minutia lamina papilla
        fibula tibia scapula hypha pupa ulna areola bursa fistula lacuna
        trachea patella axilla maxilla macula ruga stria costa fossa cloaca
        fovea conjunctiva ampulla blastula gastrula morula seta chela
        trabecula ligula radula lamella
    """),
    **_swap("ex", "ices", "index vertex vortex codex cortex"),
    **_swap("ix", "ices", """
        appendix matrix helix directrix dominatrix radix cicatrix executrix
        testatrix
    """),
}
_LEARNED_ENDINGS = sorted(
    (w for w in _LEARNED if len(w) >= 6), key=len, reverse=True)


def _family_plural(word):
    """Return the plural for a word in a known family, else None."""
    if word in _LEARNED:
        return _LEARNED[word]
    if word not in _HEAD_EXCEPTIONS and not word.endswith("human"):
        for head, plural in _HEADS.items():
            if word.endswith(head):
                return word[: -len(head)] + plural
    for ending in _LEARNED_ENDINGS:
        if word.endswith(ending) and len(word) >= len(ending) + 2:
            return word[: -len(ending)] + _LEARNED[ending]
    return None


# --- 5. Spelling rules ----------------------------------------------------

_OES = tuple("""
    hero potato tomato echo veto torpedo embargo volcano mosquito tornado
    mango buffalo cargo domino desperado dingo jingo calico fresco grotto
    portico peccadillo negro mulatto bastinado
""".split())


def _has_hard_ch(word):
    """True if the final -ch is pronounced /k/ and so takes a plain -s."""
    if word.endswith("arch"):
        return re.search(
            r"(mon|olig|patri|matri|hier|tetr|ex|heresi|an)arch$", word
        ) is not None
    return word.endswith((
        "stomach", "epoch", "eunuch", "tech", "czech", "tych", "loch",
        "broch", "cromlech", "sumach", "sassenach", "pentateuch",
    )) or word == "mach"


def _regular_plural(word):
    if word.endswith("ch"):
        return word + ("s" if _has_hard_ch(word) else "es")
    if word.endswith(("sis", "xis")):  # crisis, synthesis, praxis
        return word[:-2] + "es"
    if word.endswith(("s", "sh", "x", "z")):
        return word + "es"
    if re.search(r"([^aeiou]|qu)y$", word):
        return word[:-1] + "ies"
    if word in ("go", "no") or word.endswith(_OES):
        return word + "es"
    return word + "s"


# --- 2. Phrases and hyphenated compounds ----------------------------------

_LINKERS = set("in of at de du to on by about with without for".split())
_LINKERS |= {"von", "along", "la", "under"}

# First elements that are not the head noun, so the end is inflected.
_NOT_HEADS = set("""
    stay free ready out up back good forget hand face one two three
    jack johnny will ne'er do go be know have pick head well built close
    over down made run sit pay stick
""".split())

_PARTICLES = {"by", "on", "up", "in", "out", "off", "down"}
_NOT_AGENTS = {"cover", "power", "higher", "over", "under", "after"}

_POSTNOMINAL = set("""
    laureate elect apparent errant emeritus designate regnant royal public
    martial extraordinaire presumptive militant
""".split())

_GENERAL_HEADS = set("""
    attorney secretary governor postmaster solicitor surgeon consul director
    inspector auditor adjutant procurator comptroller
""".split())


def _head_is_first(parts):
    first, second = parts[0], parts[1]
    if len(parts) == 2:
        if second in _PARTICLES:  # runner-up, hanger-on; not close-up
            return first.endswith(("er", "or")) and first not in _NOT_AGENTS
        if second == "general":
            return first in _GENERAL_HEADS
        return second in _POSTNOMINAL and first not in ("general", "joe")
    if first == "jack":  # jack-of-all-trades, but jack-in-the-box
        return second == "of"
    return second in _LINKERS and first not in _NOT_HEADS


def _compound_plural(word):
    pieces = re.split(r"([ -]+)", word)  # words at even positions
    parts = pieces[::2]
    if not all(parts):
        return _regular_plural(word)
    target = 0 if _head_is_first(parts) else -1
    pieces[target] = pluralize(pieces[target])
    return "".join(pieces)


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word:
        return word
    if word in _WHOLE:
        return _WHOLE[word]
    if word in _UNCHANGED:
        return word
    if " " in word or "-" in word:
        return _compound_plural(word)
    if _is_unchanged(word):
        return word
    return _family_plural(word) or _regular_plural(word)
