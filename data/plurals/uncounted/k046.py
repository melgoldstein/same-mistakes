"""English noun pluralisation (singular, lower case -> plural).

Lookup order: compound phrases, whole-word tables, compound endings,
then spelling rules.  Where English allows two plurals, the one that is
usual in general modern writing is returned.
"""

__all__ = ["pluralize"]


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Plural identical to the singular, or no separate plural in normal use.
_SAME = _words("""
    sheep deer moose bison elk caribou reindeer antelope fish salmon trout
    cod halibut mackerel pike carp tuna haddock bass perch squid shrimp swine
    grouse quail plaice turbot sturgeon pollock mullet whitebait krill
    aircraft spacecraft hovercraft watercraft craft series species
    means headquarters barracks crossroads gallows innings shambles corps
    chassis debris rendezvous bourgeois patois faux-pas pas chamois mews
    scissors trousers pants jeans shorts pliers tweezers pyjamas pajamas
    binoculars spectacles clothes goggles tongs shears news measles mumps
    rabies diabetes herpes rickets shingles billiards
    information equipment money rice advice furniture luggage baggage
    software hardware firmware feedback knowledge homework housework
    machinery scenery jewellery jewelry traffic evidence offspring
    sushi samurai ninja manga anime yen yuan won baht rand
    chinese japanese portuguese vietnamese lebanese maltese sudanese
    burmese swiss iroquois sioux navajo inuit
""")

# Irregular words that are matched only as a whole word.
_WHOLE = _pairs("""
    man:men person:people ox:oxen louse:lice woodlouse:woodlice
    hoof:hooves wharf:wharves mythos:mythoi mouse:mice goose:geese
    foot:feet tooth:teeth die:dice penny:pennies brother:brothers
    quiz:quizzes whiz:whizzes fez:fezzes wiz:wizzes gas:gases yes:yeses
    bus:buses pus:puses plus:pluses

    criterion:criteria phenomenon:phenomena automaton:automata
    polyhedron:polyhedra

    bacterium:bacteria datum:data erratum:errata ovum:ova addendum:addenda
    corrigendum:corrigenda desideratum:desiderata stratum:strata
    memorandum:memoranda curriculum:curricula millennium:millennia
    spectrum:spectra quantum:quanta medium:media symposium:symposia
    septum:septa atrium:atria labium:labia cilium:cilia flagellum:flagella
    epithelium:epithelia bacillus:bacilli

    alumnus:alumni alumna:alumnae stimulus:stimuli nucleus:nuclei
    radius:radii fungus:fungi cactus:cacti syllabus:syllabi focus:focuses
    locus:loci modulus:moduli calculus:calculi bronchus:bronchi
    thrombus:thrombi embolus:emboli meniscus:menisci sarcophagus:sarcophagi
    oesophagus:oesophagi esophagus:esophagi thesaurus:thesauri
    tumulus:tumuli magus:magi terminus:termini gladiolus:gladioli
    narcissus:narcissi coccus:cocci streptococcus:streptococci
    staphylococcus:staphylococci corpus:corpora genus:genera opus:opuses
    viscus:viscera

    larva:larvae vertebra:vertebrae antenna:antennae nebula:nebulae
    pupa:pupae supernova:supernovae nova:novae formula:formulas
    alga:algae lacuna:lacunae patella:patellae scapula:scapulae
    tibia:tibiae fibula:fibulae vulva:vulvae aorta:aortas

    index:indices appendix:appendices matrix:matrices vertex:vertices
    vortex:vortices cortex:cortices apex:apexes codex:codices helix:helices
    cervix:cervices radix:radices latex:latexes thorax:thoraxes
    larynx:larynges pharynx:pharynges phalanx:phalanges sphinx:sphinxes

    axis:axes testis:testes pelvis:pelvises iris:irises
    penis:penises mantis:mantises trellis:trellises clitoris:clitorises

    schema:schemata stigma:stigmata lemma:lemmas
    tableau:tableaux beau:beaux bureau:bureaus plateau:plateaus
    chateau:chateaux gateau:gateaux
    madame:mesdames monsieur:messieurs mademoiselle:mesdemoiselles
    mr:messrs
    cherub:cherubs seraph:seraphim kibbutz:kibbutzim
    libretto:librettos virtuoso:virtuosos paparazzo:paparazzi
    graffito:graffiti
""")

# Irregulars that also apply at the end of a longer word (grandchild, dormouse).
_ENDINGS = _pairs("""
    child:children woman:women tooth:teeth foot:feet goose:geese
    mouse:mice person:people
    knife:knives midwife:midwives housewife:housewives wife:wives
    life:lives leaf:leaves loaf:loaves thief:thieves shelf:shelves
    scarf:scarves wolf:wolves calf:calves half:halves elf:elves self:selves
""")

# Words that merely look like they end in one of the above.
_ENDING_BLOCK = _pairs("""
    mongoose:mongooses bigfoot:bigfoots tenderfoot:tenderfoots
    talisman:talismans pelf:pelfs
    handicraft:handicrafts wildlife:wildlife lowlife:lowlifes
""")

# Words ending in -man that are not compounds of "man".
_MAN_PLAIN = _words("""
    human superhuman subhuman nonhuman german roman ottoman talisman shaman
    caiman cayman dolman atman firman hetman leman
    brahman walkman desman ataman toman liman norman doberman pullman
""")

# -o words that take -es; all others take -s.
_O_ES = _words("""
    potato tomato hero echo veto torpedo embargo mosquito volcano tornado
    buffalo cargo domino mango go no superhero antihero dingo
""")

# -ch pronounced "k", so only -s is added.
_HARD_CH = _words("""
    stomach monarch patriarch matriarch oligarch anarch epoch eunuch loch
    conch tech hierarch heptarch tetrarch autarch exarch pibroch sassenach
""")

# -is words that are not Greek "-is -> -es" words.
_IS_PLAIN = _words("""
    tennis chablis cannabis aegis clitoris ibis glottis
    epiglottis metropolis acropolis necropolis megalopolis
    dermis epidermis caddis portcullis mantis trellis iris pelvis penis
""")

_IS_TO_ES = _words("""
    crisis thesis basis oasis diagnosis prognosis analysis
    paralysis catalysis dialysis electrolysis hydrolysis synopsis ellipsis
    emphasis nemesis genesis exegesis hypothesis parenthesis synthesis
    antithesis prosthesis neurosis psychosis cirrhosis fibrosis sclerosis
    necrosis thrombosis metamorphosis apotheosis symbiosis osmosis
    mitosis meiosis kyphosis scoliosis stenosis cyanosis
    amanuensis
""")

# Compounds whose first element carries the plural.
_HEADED = {
    "passerby": "passersby",
    "passer-by": "passers-by",
    "hanger-on": "hangers-on",
    "looker-on": "lookers-on",
    "onlooker": "onlookers",
    "runner-up": "runners-up",
    "court-martial": "courts-martial",
    "court martial": "courts martial",
    "attorney general": "attorneys general",
    "attorney-general": "attorneys-general",
    "solicitor general": "solicitors general",
    "surgeon general": "surgeons general",
    "postmaster general": "postmasters general",
    "secretary general": "secretaries general",
    "secretary-general": "secretaries-general",
    "notary public": "notaries public",
    "poet laureate": "poets laureate",
    "heir apparent": "heirs apparent",
    "heir presumptive": "heirs presumptive",
    "knight errant": "knights errant",
    "knight-errant": "knights-errant",
    "still life": "still lifes",
    "still-life": "still-lifes",
}

_LINKS = ("-in-", "-of-", "-on-", "-at-", "-de-", "-à-",
          " in ", " of ", " on ", " at ", " de ")


def _split_compound(word):
    """Handle phrases and hyphenated words. Return None if not one."""
    if word in _HEADED:
        return _HEADED[word]
    for link in _LINKS:
        head, found, tail = word.partition(link)
        if found and head and tail:
            # "jack-in-the-box" and "stick-in-the-mud" pluralise at the end.
            if head in ("jack", "stick"):
                return None
            return pluralize(head) + found + tail
    for separator in (" ", "-"):
        head, found, last = word.rpartition(separator)
        if found and head and last:
            return head + found + pluralize(last)
    return None


def _irregular(word):
    """Table lookups, including irregular endings of longer words."""
    if word in _SAME:
        return word
    if word in _WHOLE:
        return _WHOLE[word]
    if word in _ENDING_BLOCK:
        return _ENDING_BLOCK[word]
    if word.endswith(("fish", "sheep", "deer", "craft", "works")):
        return word
    if word.endswith("man"):
        return word + "s" if word in _MAN_PLAIN else word[:-3] + "men"
    for ending, plural in _ENDINGS.items():
        if word.endswith(ending):
            return word[: -len(ending)] + plural
    return None


def _by_spelling(word):
    """Regular rules, chosen by the last letters of the word."""
    if word.endswith("sis"):
        # Also catches compounds such as "psychoanalysis".
        if word in _IS_TO_ES or word.endswith(
            ("lysis", "thesis", "osis", "iasis", "genesis", "stasis")
        ):
            return word[:-2] + "es"
        return word + "es"
    if word.endswith("xis") and word not in _IS_PLAIN:
        return word[:-2] + "es"                      # praxis, taxis
    if word.endswith("itis"):
        return word + "es"                           # bronchitis
    if word.endswith(("ch", "sh", "ss", "x", "s", "z")):
        if word in _HARD_CH:
            return word + "s"
        return word + "es"
    if word.endswith("y"):
        consonant_before = len(word) > 1 and word[-2] not in "aeiou"
        if consonant_before or word.endswith("quy"):
            return word[:-1] + "ies"
        return word + "s"
    if word.endswith("o"):
        return word + ("es" if word in _O_ES else "s")
    return word + "s"


def pluralize(word):
    """Return the plural of an English noun given in lower-case singular."""
    if not word:
        return word
    for attempt in (_split_compound, _irregular):
        result = attempt(word)
        if result is not None:
            return result
    return _by_spelling(word)
