"""English noun pluralisation.

pluralize(word) takes a lower-case singular noun and returns its plural.

A word goes through these steps; the first one that gives an answer wins:

1. set phrases and compounds ("mother-in-law", "attorney general"), which
   are reduced to the one part that takes the plural;
2. the lexicon: nouns with an unpredictable plural or none at all;
3. patterns for productive endings ("-man", "-sis", "-hedron");
4. the regular spelling rules for -s, -es and -ies.

Where dictionaries allow several plurals, one common form is returned.
"""

import re

__all__ = ["pluralize"]


# --------------------------------------------------------------- lexicon

def _pairs(text):
    """Parse 'singular:plural' items separated by white space."""
    return dict(item.split(":") for item in text.split())


def _swap(old, new, text):
    """Map each word of text, which ends in old, to the form ending in new."""
    table = {}
    for word in text.split():
        if not word.endswith(old):
            raise ValueError(f"{word!r} does not end in {old!r}")
        table[word] = word[:len(word) - len(old)] + new
    return table


# Same form in the singular and the plural. Compounds inherit this
# ("subspecies", "kilohertz", "waterworks").
_INVARIANT = """
    sheep deer moose elk bison swine grouse trout salmon cod squid shrimp
    plaice mackerel haddock halibut bream whitebait carp tuna krill
    aircraft spacecraft hovercraft watercraft rotorcraft
    series species means offspring headquarters barracks crossroads gallows
    works innings kudos shambles hertz gross counsel
    chassis corps patois chamois rendezvous bourgeois sassafras precis
    debris apropos biceps triceps quadriceps forceps
    yen yuan renminbi baht won ringgit quid sen kwacha dong satang
    samurai sushi sashimi manga anime dim-sum bric-a-brac vis-a-vis
    cat-o'-nine-tails insignia
    swiss inuit sioux iroquois
    scissors shears pliers tweezers tongs pincers binoculars goggles
    spectacles glasses sunglasses eyeglasses trousers pants underpants
    shorts jeans tights leggings knickers panties pyjamas pajamas overalls
    dungarees slacks breeches britches clothes thanks alms amends remains
    riches odds oats dregs doldrums smithereens belongings earnings
    surroundings outskirts genitalia genitals paraphernalia regalia
    memorabilia marginalia bacchanalia trivia
    cattle vermin livestock poultry people police folk clergy
"""

# Mass nouns that have no plural in ordinary use. Matched exactly, because
# compounds may be countable ("sweetbread").
_MASS = """
    information furniture equipment luggage baggage homework housework
    news advice rice software hardware firmware malware freeware shareware
    spyware jewelry jewellery machinery scenery stationery cutlery
    evidence knowledge progress research traffic weather rubbish garbage
    trash electricity happiness sadness wildlife music mud
    wheat feedback chess tennis golf measles mumps rabies
    diabetes rickets shingles herpes billiards draughts darts
    cannabis fun luck patience headway aerobics
    applause chaos bread butter milk flour gold helium oxygen hydrogen
    nitrogen sunshine lightning thunder
"""

_IRREGULAR = _pairs("""
    man:men child:children ox:oxen muskox:muskoxen person:people die:dice
    chairperson:chairpersons
    goose:geese mongoose:mongooses tooth:teeth foot:feet
    mouse:mice louse:lice penny:pennies money:monies
    quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes biz:bizzes
    swiz:swizzes yes:yeses bus:buses gas:gases
    passerby:passersby hanger-on:hangers-on
    manservant:menservants
    testis:testes pubis:pubes ephemeris:ephemerides epididymis:epididymides
    corpus:corpora genus:genera viscus:viscera
    foramen:foramina numen:numina nomen:nomina cognomen:cognomina
    glans:glandes vas:vasa caput:capita quale:qualia
    stoma:stomata stigma:stigmata zygoma:zygomata
    cyclops:cyclopes stele:stelae
    topos:topoi kouros:kouroi kore:korai logos:logoi
    larynx:larynges pharynx:pharynges phalanx:phalanges meninx:meninges
    coccyx:coccyges calyx:calyces calix:calices
    kibbutz:kibbutzim moshav:moshavim goy:goyim mitzvah:mitzvot
    mujahid:mujahideen fellah:fellahin jinni:jinn djinni:djinn
    lied:lieder loti:maloti krone:kroner krona:kronor
    lira:lire carabiniere:carabinieri condottiere:condottieri
    cognoscente:cognoscenti signore:signori signora:signore
    sis:sises taxi:taxis standby:standbys layby:laybys flyby:flybys
    poly:polys chilli:chillies chili:chilies
    lowlife:lowlifes tenderfoot:tenderfoots bigfoot:bigfoots
    bijou:bijoux jeu:jeux milieu:milieux monsieur:messieurs
    madame:mesdames mademoiselle:mesdemoiselles gentilhomme:gentilshommes
    talisman:talismans
""")

# -f / -fe -> -ves
_IRREGULAR.update(_swap("f", "ves", """
    calf half elf self shelf leaf sheaf loaf thief wolf scarf wharf hoof
    dwarf behalf
"""))
_IRREGULAR.update(_swap("fe", "ves", "knife life wife"))

# -o -> -oes
_IRREGULAR.update(_swap("o", "oes", """
    potato tomato hero echo veto torpedo embargo negro mosquito tornado
    volcano mango cargo buffalo domino desperado go no jingo dingo
    bastinado peccadillo calico farrago fresco grotto portico stucco
    vertigo bilbo innuendo mulatto
"""))

# Italian -o -> -i
_IRREGULAR.update(_swap("o", "i", """
    graffito sgraffito paparazzo mafioso castrato literato panino biscotto
    putto scudo soldo palazzo cicisbeo
"""))

# Latin and Greek
_IRREGULAR.update(_swap("us", "i", """
    alumnus cactus fungus nucleus nucleolus radius stimulus locus focus
    bacillus syllabus modulus calculus gladiolus tumulus cumulus stratus
    cirrus terminus torus thesaurus incubus succubus humerus uterus
    esophagus oesophagus sarcophagus colossus coccus papyrus phallus
    narcissus emeritus magus tarsus metatarsus metacarpus carpus villus
    thrombus embolus bronchus thalamus hypothalamus hippocampus annulus
    gyrus sulcus meniscus umbilicus denarius sestertius aureus homunculus
    acinus alveolus fundus limbus ramus talus malleus obelus tophus
    bronchiolus canaliculus glomerulus fasciculus utriculus sacculus
    cumulonimbus hilus
"""))
_IRREGULAR.update(_swap("um", "a", """
    bacterium datum medium stratum erratum corrigendum addendum curriculum
    memorandum symposium ovum spectrum quantum millennium desideratum
    candelabrum phylum maximum minimum optimum extremum infimum supremum
    momentum atrium cranium cerebrum cerebellum honorarium consortium
    equilibrium effluvium encomium colloquium mycelium sporangium
    endothelium epithelium flagellum cilium labium labrum septum sacrum
    vivarium trapezium interregnum residuum continuum
    agendum arboretum ilium ischium haustellum scutellum scutum sputum
    dictum ostium omentum capitulum reticulum speculum perineum peritoneum
    hymenium basidium conidium gametangium pseudopodium
    spiculum tympanum simulacrum
"""))
_IRREGULAR.update(_swap("on", "a", """
    phenomenon criterion automaton ganglion mitochondrion noumenon taxon
    perihelion aphelion prolegomenon asyndeton hyperbaton organon
    spermatozoon protozoon entozoon metazoon
"""))
_IRREGULAR.update(_swap("a", "ae", """
    alga larva vertebra alumna antenna nebula lacuna minutia pupa nova
    supernova patella scapula fibula tibia ulna trachea uvula fovea papilla
    maxilla axilla bulla bursa areola hypha lamina lamella seta stria fossa
    concha costa tessera stela blastula gastrula fimbria trabecula macula
    scintilla exuvia ala
"""))
_IRREGULAR.update(_swap("ex", "ices", """
    index vertex vortex codex cortex pontifex auspex haruspex caudex murex
"""))
_IRREGULAR.update(_swap("ix", "ices", """
    appendix matrix helix radix varix fornix spadix
"""))

# French -eau -> -eaux (the default is -eaus: "bureaus", "plateaus")
_IRREGULAR.update(_swap("eau", "eaux", """
    beau chateau tableau gateau trousseau bandeau rondeau fricandeau
    flambeau bateau
"""))
_IRREGULAR.update({"château": "châteaux", "gâteau": "gâteaux"})

for _word in _INVARIANT.split():
    _IRREGULAR[_word] = _word

_EXACT = dict(_IRREGULAR)
for _word in _MASS.split():
    _EXACT[_word] = _word

# Lexicon nouns that end closed compounds: "grandchild", "bookshelf",
# "staphylococcus". Short ones would match by accident ("elk" in "whelk"),
# so from those only a chosen few take part.
_SHORT_HEADS = {"foot", "calf", "half", "self", "leaf", "loaf", "wolf",
                "hoof", "wife", "life", "deer", "hero", "zoon"}
_HEADS = {w: p for w, p in _IRREGULAR.items()
          if len(w) >= 5 or w in _SHORT_HEADS}

# Words that end like one of the heads but are not compounds of it.
_NOT_COMPOUND = {"pelf", "delf", "flagon", "vamoose", "papoose", "caboose"}


# -------------------------------------------------------------- patterns

# -man words that are not compounds of "man".
_MANS = re.compile(
    r"(?:human|german|roman|shaman|ottoman|norman|caiman|cayman|brahman"
    r"|turkoman|turcoman|mussulman|dragoman|hetman|ataman|desman|dolman"
    r"|doberman|walkman|firman|toman|burman|leman|talisman|liman|daman)$")

# -ch pronounced /k/ takes a plain -s.
_HARD_CH = re.compile(
    r"(?:stomach|(?:mon|tri|tetr|olig|hier|patri|matri|ex|hept|gyn)arch"
    r"|eunuch|epoch|loch|tech|czech|conch|mach|pibroch|broch|sassenach"
    r"|moloch|[iy]ptych|cromlech|pentateuch|bach)$")

_PATTERNS = [
    (re.compile(p), r) for p, r in (
        (r"(?<=.)man$", "men"),
        (r"(?<=[a-z]{2})fish$|^fish$", "fish"),
        # Nationalities: "japanese". Not "cheese".
        (r"(?<=[a-df-z])ese$", "ese"),
        # Fields of study: "physics".
        (r"(?<=[a-z]{2})ics$", "ics"),
        # Greek: "crisis", "axis".
        (r"(?<=[a-z])([sx])is$", r"\1es"),
        (r"hedron$", "hedra"),
        (r"(?<=[a-z]{2})zoon$", "zoa"),
        (r"(?<=[a-z]{2})trix$", "trices"),
    )
]


def _regular(word):
    if word.endswith("ch") and _HARD_CH.search(word):
        return word + "s"
    if re.search(r"(?:s|x|z|ch|sh)$", word):
        return word + "es"
    if re.search(r"(?:[^aeiou]|qu)y$", word) and len(word) > 1:
        return word[:-1] + "ies"
    return word + "s"


def _simple(word):
    """Plural of a word without spaces or hyphens."""
    if word in _EXACT:
        return _EXACT[word]
    if word not in _NOT_COMPOUND:
        # Longest head first; at least two letters must come before it, which
        # keeps "blouse" away from "louse".
        for start in range(2, len(word) - 3):
            head = _HEADS.get(word[start:])
            if head is not None:
                return word[:start] + head
    if not _MANS.search(word):
        for pattern, replacement in _PATTERNS:
            if pattern.search(word):
                return pattern.sub(replacement, word)
    return _regular(word)


# ------------------------------------------------------------- compounds

# Phrases in which more than one part changes, or an unexpected one.
_PHRASES = {
    "femme fatale": "femmes fatales",
    "agent provocateur": "agents provocateurs",
    "enfant terrible": "enfants terribles",
    "nouveau riche": "nouveaux riches",
    "cause celebre": "causes celebres",
    "idee fixe": "idees fixes",
    "bon mot": "bons mots",
    "bon vivant": "bons vivants",
    "petit four": "petits fours",
    "petit bourgeois": "petits bourgeois",
    "grand prix": "grands prix",
    "chaise longue": "chaises longues",
    "objet trouve": "objets trouves",
    "billet doux": "billets doux",
    "roman a clef": "romans a clef",
    "pied a terre": "pieds a terre",
    "aide memoire": "aide memoire",
    "faux pas": "faux pas",
    "dim sum": "dim sum",
    "magnum opus": "magnum opuses",
    "modus operandi": "modi operandi",
    "modus vivendi": "modi vivendi",
    "curriculum vitae": "curricula vitae",
    "bar mitzvah": "bar mitzvahs",
    "bat mitzvah": "bat mitzvahs",
    "son of a bitch": "sons of bitches",
    "still life": "still lifes",
    "cloven hoof": "cloven hooves",
    "gentleman farmer": "gentlemen farmers",
    "woman doctor": "women doctors",
    "bric a brac": "bric a brac",
    "vis a vis": "vis a vis",
    "cat o' nine tails": "cat o' nine tails",
}

# The first part is not a noun here, so the plural goes at the very end.
_END_PLURAL = {
    "jack in the box", "jack in the pulpit", "stick in the mud",
    "good for nothing", "free for all", "two by four", "four by four",
    "tete a tete", "out of towner", "out of stater", "merry go round",
    "stay at home", "pick me up",
}

_LINKS = {"of", "in", "at", "de", "du", "des", "en", "to", "for", "on",
          "with", "from", "by", "la", "a", "under", "over", "without"}

# Adjectives (and particles after an agent noun) that follow their noun.
_AFTER_NOUN = {"elect", "emeritus", "apparent", "presumptive", "laureate",
               "errant", "martial", "politic", "designate", "royal",
               "extraordinaire", "manque", "regnant", "militant",
               "immemorial", "incarnate", "aforethought"}
_GENERAL = {"attorney", "solicitor", "surgeon", "governor", "postmaster",
            "secretary", "director", "inspector", "consul", "auditor",
            "comptroller", "controller", "paymaster", "procurator",
            "advocate", "agent", "receiver", "registrar"}
_PARTICLES = {"by", "up", "on", "in", "out", "off", "down", "away", "over",
              "through"}


def _head_position(parts):
    """Index of the part of a compound that takes the plural."""
    last = len(parts) - 1
    first, final = parts[0], parts[last]
    if " ".join(parts) in _END_PLURAL:
        return last
    for i in range(1, last):
        # "mother in law"; "and" is no link, so "gin and tonic" ends in -s.
        if parts[i] in _LINKS or parts[i].startswith("d'"):
            return i - 1
    if final.startswith("d'") and final != "d'oeuvre":
        return last - 1
    if final in _AFTER_NOUN:
        return last - 1
    before = parts[last - 1]
    if final == "general" and before in _GENERAL:
        return last - 1
    if final == "public" and before == "notary":
        return last - 1
    if final == "simple" and before == "fee":
        return last - 1
    # "runner-up", "passer-by", "summing-up"; but "check-in", "grown-up".
    if last == 1 and final in _PARTICLES and re.search(
            r"(?:[^aeiou]er|ing)$", first) and first != "over":
        return 0
    return last


def pluralize(word):
    """Return the plural of a lower-case English singular noun."""
    if not word or word in _EXACT:
        return _EXACT.get(word, word)

    pieces = re.split(r"([ -]+)", word)     # parts at even indexes
    parts = pieces[::2]
    if len(parts) == 1 or not all(parts):
        return _simple(word)

    separators = pieces[1::2]
    phrase = _PHRASES.get(" ".join(parts))
    if phrase is not None:
        parts = phrase.split(" ")
    else:
        i = _head_position(parts)
        parts[i] = _simple(parts[i])
    result = parts[0]
    for separator, part in zip(separators, parts[1:]):
        result += separator + part
    return result
