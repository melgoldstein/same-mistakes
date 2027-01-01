"""Plural forms of English nouns (standard library only).

``pluralize(word)`` takes a singular noun in lower case. Lookup order:

1. multi-word and hyphenated nouns: find the head word and inflect it;
2. whole-word tables (invariant nouns, irregular and foreign plurals);
3. endings shared by whole families of compounds;
4. spelling rules.

Where dictionaries allow two plurals, the one more usual today is returned.
"""

import re

__all__ = ["pluralize"]


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Nouns whose plural equals the singular, including mass nouns and
# nouns that only have an "s" form.
_INVARIANT = _words("""
    sheep deer moose elk bison swine cattle fish cod carp pike trout salmon
    bass halibut mackerel haddock herring tuna squid shrimp plankton krill
    grouse quail pheasant snipe wildebeest
    aircraft spacecraft hovercraft watercraft rotorcraft
    series species means headquarters barracks crossroads gallows innings
    shambles corps chassis debris rendezvous faux-pas pince-nez chamois bourgeois
    patois iroquois
    offspring counsel kudos
    japanese chinese portuguese vietnamese lebanese sudanese burmese maltese
    swiss siamese congolese senegalese
    samurai sushi sashimi yen yuan won baht ringgit rand
    hertz siemens lux
    scissors pliers tweezers tongs shears pants trousers jeans shorts pajamas
    pyjamas tights binoculars goggles spectacles clothes thanks
    news measles mumps rabies rickets shingles diabetes herpes scabies
    mathematics physics economics politics ethics athletics gymnastics
    linguistics mechanics genetics electronics aerobics phonetics
    molasses tennis
    information equipment money rice pasta furniture luggage baggage advice
    knowledge homework housework software hardware firmware malware middleware
    freeware shareware traffic weather research evidence feedback machinery
    scenery jewelry jewellery poetry mud dust wheat corn flour milk butter
    bread sugar salt music health wealth wisdom courage patience
    progress happiness sadness honesty violence wildlife livestock garbage
    rubbish trash stationery clothing underwear footwear eyewear sportswear
    knitwear cutlery crockery pollution oxygen hydrogen nitrogen
""")

# Irregular plurals that apply to the whole word only.
_IRREGULAR = _pairs("""
    person:people ox:oxen die:dice penny:pennies staff:staffs brother:brothers
    louse:lice goose:geese foot:feet tooth:teeth mouse:mice

    cactus:cacti fungus:fungi nucleus:nuclei radius:radii stimulus:stimuli
    alumnus:alumni bacillus:bacilli locus:loci focus:focuses
    syllabus:syllabi terminus:termini thesaurus:thesauri bronchus:bronchi
    calculus:calculi embolus:emboli thrombus:thrombi tumulus:tumuli
    annulus:annuli modulus:moduli villus:villi coccus:cocci
    streptococcus:streptococci staphylococcus:staphylococci
    gladiolus:gladioli magus:magi uterus:uteri sarcophagus:sarcophagi
    esophagus:esophagi oesophagus:oesophagi meniscus:menisci
    homunculus:homunculi incubus:incubi succubus:succubi
    corpus:corpora genus:genera viscus:viscera

    criterion:criteria phenomenon:phenomena automaton:automata
    ganglion:ganglia mitochondrion:mitochondria protozoon:protozoa
    noumenon:noumena organon:organa

    datum:data bacterium:bacteria curriculum:curricula medium:media
    stratum:strata substratum:substrata erratum:errata addendum:addenda
    corrigendum:corrigenda ovum:ova spectrum:spectra quantum:quanta
    millennium:millennia symposium:symposia maximum:maxima minimum:minima
    optimum:optima septum:septa atrium:atria cilium:cilia
    flagellum:flagella labium:labia ileum:ilea ischium:ischia
    ilium:ilia sacrum:sacra cranium:craniums desideratum:desiderata
    effluvium:effluvia mycelium:mycelia
    diverticulum:diverticula endocardium:endocardia epithelium:epithelia
    pericardium:pericardia inoculum:inocula ostium:ostia

    larva:larvae alga:algae vertebra:vertebrae pupa:pupae nebula:nebulae
    alumna:alumnae supernova:supernovae nova:novae tibia:tibiae
    fibula:fibulae scapula:scapulae patella:patellae ulna:ulnae
    aorta:aortas lamina:laminae papilla:papillae trachea:tracheae
    bursa:bursae exuvia:exuviae minutia:minutiae persona:personas
    stigma:stigmas schema:schemas stoma:stomata lemma:lemmas

    matrix:matrices appendix:appendices vertex:vertices vortex:vortices
    cortex:cortices codex:codices helix:helices cervix:cervices
    radix:radices calyx:calyces calix:calices phalanx:phalanges
    larynx:larynges pharynx:pharynges meninx:meninges thorax:thoraxes

    axis:axes testis:testes oasis:oases ellipsis:ellipses
    praxis:praxes taxis:taxis amanuensis:amanuenses

    tableau:tableaux chateau:chateaux château:châteaux gateau:gateaux
    gâteau:gâteaux trousseau:trousseaux rondeau:rondeaux
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles

    paparazzo:paparazzi graffito:graffiti kibbutz:kibbutzim
    mitzvah:mitzvot matzo:matzos

    quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes swiz:swizzes
    gas:gases yes:yeses
""")

# Endings (the ending itself or any compound) that take -ves.
_F_TO_VES = _words("""
    calf half shelf leaf loaf thief wolf knife wife midlife sheaf scarf hoof
    wharf
""")
# Too short or ambiguous to match as endings.
_F_TO_VES_EXACT = _words("""
    elf self life himself herself itself myself yourself oneself
    ourself thyself afterlife
""")

# Nouns in -o taking -es; all others just take -s.
_O_ES = _words("""
    potato tomato hero echo veto torpedo embargo volcano tornado mosquito
    buffalo domino mango cargo go no superhero antihero dingo innuendo
    desperado mustachio outgo forgo
""")

# "ch" pronounced "k" takes a plain -s.
_HARD_CH = _words("""
    stomach monarch matriarch patriarch oligarch autarch anarch exarch
    heresiarch hierarch tetrarch heptarch epoch eunuch loch broch pibroch conch
    tech fintech psych mach czech sassenach triptych diptych polyptych
    pentateuch hexastich distich
""")

# Words ending in "man" that are not compounds of "man".
_MAN_S = _words("""
    human superhuman subhuman nonhuman german roman norman ottoman shaman
    talisman caiman cayman walkman dragoman dolman leman firman hetman ataman
    desman brahman pullman doberman liman turkoman
""")

# Compound families: the last part keeps its irregular plural.
_COMPOUND_ENDINGS = (
    ("child", "children"),
    ("tooth", "teeth"),
    ("foot", "feet"),
)
_FOOT_TOOTH_REGULAR = _words("bigfoot tenderfoot sabertooth sabretooth")

# Listed one by one, because "blouse" and the like must stay regular.
_MOUSE_LOUSE = _words("""
    dormouse titmouse shrewmouse flittermouse woodlouse booklouse
""")

# Compounds that do not follow the head-word patterns.
_PHRASES = _pairs("""
    still-life:still-lifes manservant:menservants
    passerby:passersby passer-by:passers-by
    court-martial:courts-martial attorney-general:attorneys-general
    secretary-general:secretaries-general
    surgeon-general:surgeons-general postmaster-general:postmasters-general
    governor-general:governors-general notary-public:notaries-public
    poet-laureate:poets-laureate heir-apparent:heirs-apparent
    heir-presumptive:heirs-presumptive knight-errant:knights-errant
    battle-royal:battles-royal
    forget-me-not:forget-me-nots jack-in-the-box:jack-in-the-boxes
    will-o'-the-wisp:will-o'-the-wisps merry-go-round:merry-go-rounds
    stick-in-the-mud:stick-in-the-muds good-for-nothing:good-for-nothings
    stay-at-home:stay-at-homes drive-in:drive-ins sit-in:sit-ins
    teach-in:teach-ins run-in:run-ins shut-in:shut-ins
""")

_PREPOSITIONS = _words("in of on at to by de à en au aux")
_PARTICLES = _words("by on up off in out")


def _phrase(word):
    """Pluralize a noun made of several words or hyphenated parts."""
    key = re.sub(r"\s+", "-", word)
    if key in _PHRASES:
        plural = _PHRASES[key]
        return plural.replace("-", " ") if "-" not in word else plural

    parts = re.split(r"([\s-]+)", word)  # words at even positions
    head = len(parts) - 1
    for i in range(2, len(parts) - 1, 2):
        if parts[i] in _PREPOSITIONS:      # mother-in-law, bill of rights
            head = i - 2
            break
    else:
        # runner-up, hanger-on, but not check-in or break-up
        if (len(parts) == 3 and parts[2] in _PARTICLES
                and parts[0].endswith("er")):
            head = 0
    parts[head] = pluralize(parts[head])
    return "".join(parts)


def _family(word):
    """Plural for compounds sharing an irregular ending, or None."""
    if word.endswith("man"):
        return word + "s" if word in _MAN_S else word[:-3] + "men"
    if word not in _FOOT_TOOTH_REGULAR:
        for singular, plural in _COMPOUND_ENDINGS:
            if word.endswith(singular):
                return word[:-len(singular)] + plural
    if word in _MOUSE_LOUSE:
        return word[:-4] + "ice"
    if word.endswith(("mouse", "goose")) and word.startswith(
            ("field", "house", "harvest", "snow", "wild")):
        return (word[:-5] + "mice" if word.endswith("mouse")
                else word[:-5] + "geese")
    if word.endswith(("fish", "sheep", "deer", "craft", "works")):
        # "selfish" is not a noun; a lone "craft" or "work" is regular.
        if word not in ("craft", "works", "handicraft", "witchcraft",
                        "statecraft", "woodcraft", "stagecraft"):
            return word
    return None


def _spelling(word):
    """Regular plural, chosen from the spelling of the ending."""
    if word.endswith("sis"):               # analysis, crisis, thesis
        return word[:-2] + "es"
    if word.endswith("itis"):              # disease names
        return word
    if word.endswith(("s", "x", "z", "sh")):
        return word + "es"
    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith("y"):
        # consonant + y, or -quy (soliloquy), changes to -ies
        if re.search(r"(?:[^aeiou]|qu)y$", word):
            return word[:-1] + "ies"
        return word + "s"
    if word in _O_ES or word.endswith(("potato", "tomato")):
        return word + "es"
    return word + "s"


def pluralize(word):
    """Return the plural of an English noun given in lower-case singular."""
    word = word.strip()
    if not word:
        return word
    if word in _INVARIANT:
        return word
    if word in _PHRASES:
        return _PHRASES[word]
    if re.search(r"[\s-]", word):
        return _phrase(word)
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _F_TO_VES_EXACT:
        return re.sub(r"fe?$", "ves", word)
    for ending in _F_TO_VES:
        if word.endswith(ending):
            return re.sub(r"fe?$", "ves", word)
    plural = _family(word)
    if plural is not None:
        return plural
    return _spelling(word)
