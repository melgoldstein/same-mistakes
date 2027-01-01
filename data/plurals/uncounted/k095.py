"""English noun pluralisation.

pluralize(word) takes a lower-case singular noun and returns its plural.

A word is resolved in this order:
  1. whole-word exceptions (irregular, foreign and unchanging nouns);
  2. phrases and hyphenated compounds, which are reduced to their head noun;
  3. closed-compound endings (grandCHILD, policeMAN, bookSHELF);
  4. spelling rules for the last letters.
Where English allows several plurals, the one most usual in general writing
is preferred.
"""

import re

__all__ = ["pluralize"]


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    """Parse 'singular:plural' entries."""
    return dict(entry.split(":") for entry in text.split())


def _swap(old, new, text):
    """Map each word ending in `old` to the same word ending in `new`."""
    table = {}
    for word in text.split():
        if not word.endswith(old):
            raise ValueError(f"{word!r} does not end in {old!r}")
        table[word] = word[: -len(old)] + new
    return table


# --- Nouns whose plural equals the singular --------------------------------

_UNCHANGED = _words("""
    sheep deer moose elk swine bison caribou grouse
    salmon trout cod carp pike tuna squid shrimp plaice halibut haddock
    mackerel hake turbot sturgeon bream
    aircraft spacecraft hovercraft watercraft rotorcraft
    offspring counsel kin
    barracks gallows headquarters crossroads shambles means kudos innings
    chassis corps rendezvous patois chamois bourgeois precis debris pince-nez
    sweepstakes doldrums whereabouts smithereens
    scissors shears pliers tweezers tongs binoculars glasses spectacles
    eyeglasses sunglasses goggles trousers pants jeans shorts tights knickers
    pyjamas pajamas overalls leggings slacks breeches dungarees clothes thanks
    remains proceeds amends alms riches earnings savings surroundings
    belongings outskirts news billiards measles mumps rickets shingles
    diabetes herpes molasses dominoes
    swiss sioux iroquois inuit
    yen yuan baht won rand renminbi quid ringgit
    samurai hoi-polloi vis-a-vis cat-o'-nine-tails
    cat-o-nine-tails
    police cattle people livestock poultry vermin
    information equipment furniture luggage baggage homework housework
    software hardware firmware malware traffic advice knowledge rice
    evidence machinery jewelry jewellery scenery garbage cutlery cash
    music electricity mud weather bread butter wheat wildlife
""")

# Unchanging by ending; the counterexamples are handled in _ends_unchanged.
_UNCHANGED_ENDINGS = ("fish", "deer", "sheep", "ceps", "ies", "ics",
                      "hertz", "works", "ese", "craft")
_NOT_UNCHANGED = _words("""
    cheese headcheese craft handicraft witchcraft handcraft needlecraft
    stagecraft statecraft woodcraft priestcraft tradecraft reese
""")

# --- Irregular nouns -------------------------------------------------------

_IRREGULAR = {
    **_pairs("""
        ox:oxen die:dice person:people child:children brethren:brethren
        this:these that:those
        quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes biz:bizzes
        swiz:swizzes showbiz:showbizzes
        mongoose:mongooses bigfoot:bigfoots tenderfoot:tenderfoots
        hotfoot:hotfoots flatfoot:flatfoots crowfoot:crowfoots
        pussyfoot:pussyfoots sabertooth:sabertooths
        lowlife:lowlifes still-life:still-lifes chairperson:chairpersons
        elf:elves scarf:scarves headscarf:headscarves hoof:hooves
        wharf:wharves dwarf:dwarves
        louse:lice woodlouse:woodlice booklouse:booklice
        passerby:passersby manservant:menservants
        by:bys no-go:no-gos standby:standbys layby:laybys flyby:flybys poly:polys
        corpus:corpora genus:genera subgenus:subgenera viscus:viscera
        iris:irises testis:testes pubis:pubes polis:poleis
        ephemeris:ephemerides epididymis:epididymides
        phalanx:phalanges larynx:larynges pharynx:pharynges meninx:meninges coccyx:coccyges calyx:calyces
        vas:vasa os:ossa glans:glandes foramen:foramina numen:numina
        stigma:stigmata stoma:stomata stemma:stemmata
        cherub:cherubs seraph:seraphim kibbutz:kibbutzim moshav:moshavim
        hasid:hasidim mujahid:mujahideen fellah:fellahin
        djinni:djinn jinni:jinn inuk:inuit
        lied:lieder kunstlied:kunstlieder stele:stelae
        kouros:kouroi kore:korai topos:topoi mythos:mythoi logos:logoi
        cyclops:cyclopes ephor:ephors
        cognoscente:cognoscenti bijou:bijoux
        monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
        chateau:chateaux bureau:bureaus plateau:plateaus
        portmanteau:portmanteaus
        conch:conches taxi:taxis
    """),
    # Greek and Latin
    **_swap("us", "i", """
        alumnus cactus focus fungus nucleus radius terminus syllabus locus
        bacillus magus incubus succubus colossus sarcophagus esophagus
        oesophagus narcissus papyrus nimbus stratus cirrus gladiolus
        hippocampus thrombus embolus thalamus hypothalamus humerus tarsus
        metatarsus carpus metacarpus bronchus villus meniscus nevus naevus
        torus denarius aureus solidus obolus emeritus acinus alveolus sulcus
        gyrus nucleolus literatus tophus rhonchus centaurus lituus radiolus
        malleus uterus hamus
    """),
    **_swap("um", "a", """
        datum bacterium stratum substratum erratum corrigendum addendum
        memorandum curriculum ovum symposium millennium spectrum quantum
        desideratum candelabrum medium labium labrum cilium flagellum
        sporangium gametangium archegonium antheridium conidium basidium
        mycelium epithelium endothelium mesothelium plasmodium
        paramecium phylum subphylum
        scholium effluvium compendium bronchium ischium ilium atrium
        cerebellum haustellum scutum scutellum operculum reticulum
        diverticulum infundibulum septum acetabulum
        capitulum tentaculum vinculum sacrum dorsum sputum
        ostium hilum pudendum agendum minimum maximum optimum
        momentum continuum equilibrium simulacrum aerarium
        frenulum tympanum pericardium endometrium oogonium
        perineum peritoneum integumentum primordium exordium
    """),
    **_swap("on", "a", """
        criterion phenomenon epiphenomenon automaton ganglion prolegomenon
        noumenon mitochondrion taxon perihelion aphelion parhelion organon
        etymon asyndeton hyperbaton anacoluthon legomenon
        paralipomenon
    """),
    **_swap("a", "ae", """
        alga larva alumna antenna vertebra nebula supernova nova pupa
        minutia lacuna tibia fibula scapula ulna patella maxilla mamilla
        papilla axilla fovea trachea bursa areola hypha seta lamina lamella
        facula macula stria ala chela stela exuvia zoea nympha fimbria
        trabecula cypsela emerita
        costa chorda coxa ruga vena bulla
    """),
    **_swap("ex", "ices", """
        index subindex vertex vortex codex cortex neocortex apex murex caudex
        pontifex
    """),
    **_swap("ix", "ices", "matrix submatrix appendix helix cervix radix"),
    # Italian
    **_swap("o", "i", """
        graffito paparazzo castrato mafioso biscotto panino timpano putto
        pentimento sgraffito illuminato palazzo raviolo cappelletto
    """),
    **_swap("o", "oes", """
        echo hero antihero superhero potato tomato torpedo veto embargo
        mosquito mango volcano supervolcano tornado buffalo domino cargo go
        no negro mulatto dingo jingo lingo motto desperado bastinado
        peccadillo portico fresco grotto calico farrago hobo innuendo
        forego undergo outgo
    """),
}

# Hard "ch" (= k) takes a bare -s.
_HARD_CH = re.compile(
    r"(?:[nigrxyp]arch|ptych|stomach|eunuch|epoch|polemarch)$")
_HARD_CH_WORDS = _words("""
    loch tech biotech fintech edtech czech mach bach moloch pibroch cromlech
    pentateuch mailloch broch sassenach almanach lech
""")

# --- Closed compounds: ending -> replacement -------------------------------

_COMPOUND_ENDINGS = (
    ("woman", "women"), ("child", "children"), ("person", "people"),
    ("mouse", "mice"), ("goose", "geese"), ("tooth", "teeth"),
    ("foot", "feet"),
    ("self", "selves"), ("shelf", "shelves"), ("wolf", "wolves"),
    ("calf", "calves"), ("half", "halves"), ("leaf", "leaves"),
    ("loaf", "loaves"), ("sheaf", "sheaves"), ("thief", "thieves"),
    ("knife", "knives"), ("life", "lives"), ("wife", "wives"),
)

# Words in -man that do not contain the noun "man".
_NOT_MAN = re.compile(
    r"(?:\w*human|\w*shaman|\w*talisman|german|roman|ottoman|caiman|cayman"
    r"|hetman|norman|ataman|brahman|mussulman|turkoman|turcoman|desman|dolman"
    r"|toman|saman|soman|leman|dragoman|ceriman|hanuman|daman|burman|pullman"
    r"|oman)")

# --- Phrases ---------------------------------------------------------------

_PHRASES = {
    "femme fatale": "femmes fatales",
    "enfant terrible": "enfants terribles",
    "agent provocateur": "agents provocateurs",
    "fait accompli": "faits accomplis",
    "cause celebre": "causes celebres",
    "bete noire": "betes noires",
    "idee fixe": "idees fixes",
    "bon mot": "bons mots",
    "bon vivant": "bons vivants",
    "nouveau riche": "nouveaux riches",
    "grand prix": "grands prix",
    "billet doux": "billets doux",
    "objet d'art": "objets d'art",
    "coup d'etat": "coups d'etat",
    "coup d'état": "coups d'état",
    "chef d'oeuvre": "chefs d'oeuvre",
    "hors d'oeuvre": "hors d'oeuvres",
    "faux pas": "faux pas",
    "roman a clef": "romans a clef",
    "cul de sac": "cul de sacs",
    "fer de lance": "fer de lances",
    "curriculum vitae": "curricula vitae",
    "modus operandi": "modi operandi",
    "modus vivendi": "modi vivendi",
    "persona non grata": "personae non gratae",
    "homo sapiens": "homo sapiens",
    "still life": "still lifes",
    "higher up": "higher ups",
    "jack in the box": "jack in the boxes",
    "jack in the pulpit": "jack in the pulpits",
    "stick in the mud": "stick in the muds",
    "will o' the wisp": "will o' the wisps",
    "good for nothing": "good for nothings",
    "love in idleness": "love in idleness",
    "man about town": "men about town",
    "woman about town": "women about town",
    "court martial": "courts martial",
    "notary public": "notaries public",
    "poet laureate": "poets laureate",
    "sergeant major": "sergeants major",
    "heir apparent": "heirs apparent",
    "heir presumptive": "heirs presumptive",
    "body politic": "bodies politic",
    "knight errant": "knights errant",
    "knight templar": "knights templar",
    "president elect": "presidents elect",
    "battle royal": "battles royal",
    "time immemorial": "times immemorial",
    "man servant": "men servants",
    "woman doctor": "women doctors",
}

# A small word after the head noun: "mother in law", "man of war".
_LINKERS = _words("of in at de du des to on for from with under without")
_OFFICES = _words("attorney secretary governor surgeon solicitor postmaster "
                  "advocate director inspector auditor consul adjutant "
                  "quartermaster receiver paymaster")
_PARTICLES = _words("up on by in off out down through")


def _pluralize_phrase(word):
    """Plural of a spaced or hyphenated compound."""
    parts = re.split(r"([ -])", word)          # words at even positions
    names = parts[::2]
    if "" in names:                            # stray separator
        return word[:-len(names[-1]) or None] + _pluralize_simple(names[-1]) \
            if names[-1] else word

    known = _PHRASES.get(" ".join(names))
    if known is not None:
        pieces = known.split(" ")
        parts[::2] = pieces
        return "".join(parts)

    head_first = (
        (len(names) > 2 and names[1] in _LINKERS and _is_head(names[0]))
        or (len(names) == 2 and names[1] in _PARTICLES
            and re.search(r"(?:[^aeiou]|e)er$", names[0]))
        or (names[-1] == "general" and names[-2] in _OFFICES)
        or names[-1] in ("elect", "designate", "emeritus")
    )
    if head_first:
        position = len(names) - 2 if names[-1] == "general" else 0
    else:
        position = len(names) - 1
    parts[2 * position] = _pluralize_simple(names[position])
    return "".join(parts)


def _is_head(name):
    """False for verbs, adjectives etc. that open a frozen phrase."""
    return name not in _words("good up out down back forget touch stay made "
                              "free ready one two three all "
                              "johnny jack")


# --- Single words ----------------------------------------------------------

def _ends_unchanged(word):
    return word.endswith(_UNCHANGED_ENDINGS) and word not in _NOT_UNCHANGED


def _pluralize_compound(word):
    """Plural of a closed compound with an irregular last part, or None."""
    for ending, plural in _COMPOUND_ENDINGS:
        if word.endswith(ending):
            return word[: -len(ending)] + plural
    if word.endswith("man") and not _NOT_MAN.fullmatch(word):
        return word[:-3] + "men"
    # Prefixed learned words: "submillennium", "metadatum", "microbacterium".
    for cut in range(2, len(word) - 4):
        tail = word[cut:]
        if tail in _IRREGULAR and (len(tail) >= 6 or tail == "datum"):
            return word[:cut] + _IRREGULAR[tail]
    return None


# First matching pattern wins; the match is replaced by the second item.
_SPELLING = tuple((re.compile(pattern), repl) for pattern, repl in (
    # learned endings
    (r"(ul|cill|cocc)us$", r"\1i"),
    (r"(?<=.)hedron$", "hedra"),
    (r"zoon$", "zoa"),
    (r"itis$", "itides"),
    (r"(?<=.)sis$", "ses"),
    (r"(?<=.)xis$", "xes"),
    (r"trix$", "trices"),
    (r"eau$", "eaux"),
    # ordinary spelling
    (r"(s|x|z|ch|sh)$", r"\1es"),
    (r"quy$", "quies"),
    (r"([^aeiou])y$", r"\1ies"),
    (r"$", "s"),
))

_REGULAR_US = _words("ranunculus convolvulus")


def _pluralize_simple(word):
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _UNCHANGED or _ends_unchanged(word):
        return word
    if len(word) == 1:
        return word + "'s"
    compound = _pluralize_compound(word)
    if compound is not None:
        return compound
    if word in _REGULAR_US:
        return word + "es"
    if _HARD_CH.search(word) or word in _HARD_CH_WORDS:
        return word + "s"
    for pattern, replacement in _SPELLING:
        if pattern.search(word):
            return pattern.sub(replacement, word, count=1)
    return word + "s"


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word:
        return word
    if word in _IRREGULAR or word in _UNCHANGED:
        return _pluralize_simple(word)
    if " " in word or "-" in word:
        return _pluralize_phrase(word)
    return _pluralize_simple(word)
