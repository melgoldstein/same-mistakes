"""English noun pluralisation.

    >>> pluralize("mother-in-law")
    'mothers-in-law'

A word is resolved in this order:
  1. fixed phrases and multi-part words (inflect the part that is the head);
  2. nouns that do not change;
  3. irregular nouns, also when they end a longer word (cyanobacterium);
  4. patterns (-man, -sis, -hedron ...);
  5. regular spelling rules (-s, -es, -ies).

Where several plurals are accepted, the one judged more usual is returned.
"""

import re
import unicodedata

__all__ = ["pluralize"]


def _pairs(text):
    """Parse 'singular:plural' entries separated by whitespace."""
    return dict(item.split(":") for item in text.split())


def _swap(ending, replacement, text):
    """Map each listed word to itself with `ending` replaced."""
    return {w: w[: len(w) - len(ending)] + replacement for w in text.split()}


# --- Nouns that do not change ----------------------------------------------

_UNCHANGED = frozenset("""
    sheep deer reindeer moose elk bison swine caribou grouse fish salmon trout
    cod carp pike plaice halibut mackerel haddock bream squid shrimp tuna
    herring cattle livestock poultry vermin offspring waterfowl
    aircraft spacecraft hovercraft watercraft rotorcraft
    series species means headquarters crossroads barracks gallows innings
    shambles sweepstakes kudos news mews bellows corps chassis rendezvous
    patois chamois bourgeois precis sassafras undies biceps triceps
    quadriceps forceps pincers pliers scissors shears tweezers tongs
    binoculars glasses eyeglasses sunglasses spectacles goggles pants trousers
    jeans shorts tights leggings pajamas pyjamas knickers slacks overalls
    dungarees breeches panties briefs clothes thanks alms mumps measles
    rickets shingles rabies scabies diabetes herpes tennis billiards darts
    amends remains proceeds goods premises outskirts surroundings savings
    earnings belongings congratulations odds riches doldrums smithereens
    works waterworks ironworks steelworks gasworks fireworks roadworks
    clockworks brickworks glassworks gentry police dice data bacteria
    samurai swiss sioux iroquois inuit
    hertz kilohertz megahertz gigahertz siemens lux
    yen yuan renminbi baht won rand ringgit quid
    information equipment furniture luggage baggage rice wheat homework
    housework software hardware firmware malware freeware shareware spyware
    knowledge advice traffic music evidence research machinery scenery
    jewelry jewellery garbage rubbish trash mud
    electricity weather butter wildlife moonlight sunshine lightning
    thunder happiness feedback legislation cutlery stationery silverware
    underwear footwear sportswear countryside bread chess gold
    counsel insignia vis-a-vis cat-o'-nine-tails
""".split())

# --- Irregular nouns ---------------------------------------------------------

_IRREGULAR = {
    # Old English and assorted borrowings
    **_pairs("""
        ox:oxen musk-ox:musk-oxen muskox:muskoxen die:dice person:people
        brother:brothers mensch:mensches manservant:menservants
        womanservant:womenservants gentlewoman:gentlewomen
        passerby:passersby hangeron:hangerson runnerup:runnersup
        himself:themselves herself:themselves itself:themselves
        myself:ourselves yourself:yourselves oneself:themselves
        this:these that:those
        quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes biz:bizzes
        showbiz:showbizzes swiz:swizzes coz:cozzes cuz:cuzzes spaz:spazzes
        standby:standbys layby:laybys flyby:flybys zloty:zlotys poly:polys
        genus:genera corpus:corpora viscus:viscera
        foramen:foramina numen:numina stamen:stamens
        ephemeris:ephemerides epididymis:epididymides testis:testes
        pubis:pubes naris:nares cyclops:cyclopes glans:glandes
        larynx:larynges pharynx:pharynges coccyx:coccyges
        salpinx:salpinges meninx:meninges phalanx:phalanges
        topos:topoi logos:logoi mythos:mythoi kouros:kouroi
        seraph:seraphim cherub:cherubim kibbutz:kibbutzim goy:goyim
        moshav:moshavim fellah:fellahin mujahid:mujahideen talib:taliban
        lied:lieder krone:kroner lira:lire
        monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
        cognoscente:cognoscenti carabiniere:carabinieri
        condottiere:condottieri bijou:bijoux jeu:jeux
        beau:beaux
    """),
    **_swap("us", "i", """
        alumnus cactus fungus nucleus radius stimulus syllabus locus focus
        terminus bacillus coccus thesaurus uterus esophagus oesophagus
        sarcophagus gladiolus narcissus hippocampus calculus modulus torus
        thrombus embolus bronchus humerus villus tumulus cumulus stratus
        papyrus colossus magus incubus succubus denarius homunculus annulus
        tarsus carpus meniscus nevus naevus acinus alveolus
        cirrus thalamus hypothalamus tophus nimbus obolus
        limbus fundus ramus talus malleolus glomerulus canaliculus
        nucleolus strombus umbilicus emeritus
    """),
    **_swap("um", "a", """
        bacterium datum medium curriculum memorandum erratum addendum ovum
        stratum symposium millennium spectrum quantum consortium honorarium
        crematorium maximum minimum optimum extremum momentum desideratum
        candelabrum equilibrium phylum labium atrium flagellum
        cilium septum agendum corrigendum effluvium
        epithelium endothelium mesothelium mycelium sporangium operculum
        dictum colloquium cerebellum pudendum
        ilium ischium acetabulum capitulum reticulum diverticulum infundibulum
        scholium gametangium archegonium antheridium perithecium hypogeum
        plasmodium residuum continuum simulacrum arcanum
    """),
    **_swap("on", "a", """
        criterion phenomenon automaton ganglion mitochondrion taxon noumenon
        organon spermatozoon protozoon metazoon entozoon epizoon
    """),
    **_swap("a", "ae", """
        alga larva alumna vertebra antenna nebula supernova pupa minutia
        lacuna fibula scapula papilla maxilla trachea hypha ulna tibia patella
        bursa areola axilla fovea lamina lamella vita fossa macula
        spatha exuvia nympha tessera zooea
    """),
    **_swap("a", "ata", "stigma stoma schema"),
    **_swap("ex", "ices", """
        index vertex vortex codex cortex pontifex haruspex auspex caudex
    """),
    **_swap("ix", "ices", """
        appendix matrix helix cervix radix directrix cicatrix varix
        dominatrix executrix testatrix aviatrix bisectrix fornix
    """),
    **_swap("yx", "yces", "calyx"),
    **_swap("o", "oes", """
        potato tomato hero superhero antihero echo veto torpedo embargo
        mosquito volcano tornado buffalo domino mango negro cargo motto
        desperado mulatto grotto jingo lingo dingo go no hobo peccadillo
        portico bastinado calico fresco farrago virago outgo
    """),
    **_swap("o", "i", """
        graffito paparazzo castrato literato mafioso illuminato panino
        biscotto putto
    """),
    **_swap("", "x", """
        chateau tableau gateau trousseau bandeau rondeau flambeau
        rouleau chapeau
    """),
}

# --- Native patterns that also end compounds ---------------------------------

# Words ending in one of these take the plural ending shown.
_COMPOUND_ENDINGS = [
    ("mouse", "mice"), ("tooth", "teeth"), ("foot", "feet"),
    ("goose", "geese"), ("child", "children"), ("person", "people"),
    ("woman", "women"),
    ("shelf", "shelves"), ("self", "selves"), ("wolf", "wolves"),
    ("calf", "calves"), ("half", "halves"), ("leaf", "leaves"),
    ("loaf", "loaves"), ("sheaf", "sheaves"), ("thief", "thieves"),
    ("knife", "knives"), ("wife", "wives"), ("life", "lives"),
    ("scarf", "scarves"), ("wharf", "wharves"), ("dwarf", "dwarves"),
    ("hoof", "hooves"),
    ("polis", "polises"), ("hedron", "hedra"), ("coccus", "cocci"),
    ("itis", "itides"),
]
# ... and these only as whole words or in the forms listed.
_WHOLE = _pairs("""
    elf:elves louse:lice woodlouse:woodlice booklouse:booklice
    man:men
""")
_REGULAR_ANYWAY = frozenset("""
    mongoose bigfoot lowlife behoof
    human superhuman subhuman nonhuman german roman norman shaman talisman
    ottoman caiman cayman brahman mussulman desman dragoman toman ataman
    hetman turkoman saman daman
""".split())

# --- Regular spelling helpers -------------------------------------------------

# -ch pronounced /k/ (or /x/), so a plain -s is added.
_HARD_CH = re.compile(
    r"(stomach|[gilnrtx]arch|epoch|eunuch|\bloch|broch|moloch|czech|tech"
    r"|\bmach|tych|cromlech|sumach|almanach)$"
)
_SOFT_ARCH = frozenset("arch larch march starch search research".split())

# --- Phrases ------------------------------------------------------------------

_PHRASES = {
    "son of a bitch": "sons of bitches",
    "son-of-a-bitch": "sons-of-bitches",
    "still life": "still lifes",
    "femme fatale": "femmes fatales",
    "bete noire": "betes noires",
    "nouveau riche": "nouveaux riches",
    "agent provocateur": "agents provocateurs",
    "enfant terrible": "enfants terribles",
    "chaise longue": "chaises longues",
    "grand prix": "grands prix",
    "faux pas": "faux pas",
    "next of kin": "next of kin",
    "hors d'oeuvre": "hors d'oeuvres",
    "roman a clef": "romans a clef",
    "pied-a-terre": "pieds-a-terre",
    "cul-de-sac": "cul-de-sacs",
    "curriculum vitae": "curricula vitae",
    "magnum opus": "magnum opuses",
    "modus operandi": "modi operandi",
    "genius loci": "genii loci",
    "lapsus linguae": "lapsus linguae",
    "in-law": "in-laws",
    "jack-of-all-trades": "jacks-of-all-trades",
    "fleur-de-lis": "fleurs-de-lis",
    "lily of the valley": "lilies of the valley",
    "stick-in-the-mud": "sticks-in-the-mud",
}
# "X of Y": the noun before one of these is the head.
_LINKS = frozenset("of in at about de du des for".split())
# ... unless the phrase starts with something that is not such a head.
_NOT_HEADS = frozenset("""
    out jack stay good well one two three up down off all johnny love free
""".split())
# Adjectives that follow their noun.
_TRAILING_ADJECTIVES = frozenset("""
    elect martial laureate apparent presumptive politic errant emeritus
    royal designate extraordinaire manque regnant superior aforethought
    public incarnate
""".split())
_ADJECTIVE_ONLY_AFTER = {
    "public": {"notary"},
    "superior": {"mother"},
    "royal": {"battle", "princess", "astronomer", "prince"},
}
_BEFORE_GENERAL = frozenset("""
    attorney secretary governor solicitor surgeon postmaster consul director
    auditor inspector procurator advocate registrar comptroller receiver
    paymaster quartermaster vicar
""".split())
_AGENTS = frozenset("""
    passer runner hanger looker listener washer picker diner dropper
    filler finisher
""".split())
_PARTICLES = frozenset("by up on in out".split())


def _fold(text):
    """Remove accents, keeping one character per input character."""
    out = []
    for ch in text:
        base = unicodedata.normalize("NFD", ch)[0]
        out.append({"\u2019": "'"}.get(base, base))
    return "".join(out)


def _restore(original, plural):
    """Put accents of `original` back on the unchanged start of `plural`."""
    kept = 0
    for a, b in zip(_fold(original), plural):
        if a != b:
            break
        kept += 1
    return original[:kept] + plural[kept:]


def _regular(word):
    if word.endswith("quy") or re.search(r"[^aeiou]y$", word):
        return word[:-1] + "ies"
    if word.endswith("ch"):
        soft = word in _SOFT_ARCH or word.endswith(("search", "starch"))
        return word + ("s" if _HARD_CH.search(word) and not soft else "es")
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"
    return word + "s"


def _single(word):
    """Plural of a word without spaces or hyphens (accents removed)."""
    if word in _UNCHANGED:
        return word
    if word in _REGULAR_ANYWAY:
        return _regular(word)
    if word in _WHOLE:
        return _WHOLE[word]
    if word in _IRREGULAR:
        return _IRREGULAR[word]

    # Unchanged families: jellyfish, japanese, mathematics, spacecraft.
    if word.endswith(("fish", "ics", "craft")):
        if word.endswith("craft") and not re.search(
            r"(air|space|water|hover|rotor|land|sea|star)craft$", word
        ):
            return word + "s"
        return word
    if word.endswith(("nese", "guese", "mese", "lese")):
        return word
    if word.endswith(("sheep", "deer")):
        return word

    for ending, plural in _COMPOUND_ENDINGS:
        if word.endswith(ending):
            return word[: -len(ending)] + plural
    # Prefixed forms of an irregular noun; the longest match wins.
    for start in range(1, len(word) - 4):
        tail = word[start:]
        if tail in _IRREGULAR:
            return word[:start] + _IRREGULAR[tail]

    if word.endswith("man"):
        return word[:-3] + "men"
    if len(word) > 4 and word.endswith(("sis", "xis")) or word == "axis":
        return word[:-2] + "es"
    return _regular(word)


def _split_head(parts):
    """Return the index of the part of a phrase that takes the plural."""
    last = len(parts) - 1
    first, final = parts[0], parts[-1]
    if last >= 2 and first not in _NOT_HEADS:
        for i in range(1, last):
            if parts[i] in _LINKS:
                return i - 1
    for i in range(1, last + 1):
        if parts[i].startswith("d'"):
            return i - 1
    if final in _PARTICLES and parts[last - 1] in _AGENTS:
        return last - 1
    if final == "general" and parts[last - 1] in _BEFORE_GENERAL:
        return last - 1
    if final in _TRAILING_ADJECTIVES:
        allowed = _ADJECTIVE_ONLY_AFTER.get(final)
        if allowed is None or parts[last - 1] in allowed:
            return last - 1
    return last


def pluralize(word):
    """Return the plural of a lower-case, singular English noun."""
    word = unicodedata.normalize("NFC", word.strip())
    if not word:
        return word
    plain = _fold(word)

    if plain in _UNCHANGED:
        return word
    if plain in _PHRASES:
        old, new = re.split(r"([ -])", word), re.split(r"([ -])", _PHRASES[plain])
        if len(old) != len(new):
            return _PHRASES[plain]
        return "".join(map(_restore, old, new))

    pieces = re.split(r"([ -]+)", word)  # words at even places
    parts = [_fold(p) for p in pieces[::2]]
    if len(parts) == 1:
        return _restore(word, _single(plain))

    head = _split_head(parts)
    # A particle or other function word at the end is simply given an -s.
    if head == len(parts) - 1 and parts[head] in {"by", "go", "no", "this", "that"}:
        plural = parts[head] + "s"
    else:
        plural = _single(parts[head])
    pieces[2 * head] = _restore(pieces[2 * head], plural)
    # woman doctor -> women doctors
    if len(parts) == 2 and " " in pieces[1] and parts[0] == "woman":
        pieces[0] = "women"
    return "".join(pieces)
