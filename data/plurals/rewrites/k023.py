"""English noun pluralisation.

pluralize(word) takes a singular noun in lower case and returns its plural.
Lookup goes from the most specific knowledge to the most general:
phrases, whole words, compound heads, classical endings, spelling rules.
Where English allows two plurals, the more common one in general use wins.
"""


def _words(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Nouns whose plural is the same as the singular.
_UNCHANGED = _words("""
    sheep deer moose bison elk caribou reindeer swine cattle fish
    salmon trout cod halibut mackerel pike carp bass perch haddock
    pollock flounder sturgeon tuna mahimahi shrimp squid
    grouse quail pheasant wildebeest
    aircraft spacecraft hovercraft watercraft craft
    series species means headquarters barracks crossroads gallows
    scissors trousers pants jeans shorts pajamas pyjamas tweezers pliers
    binoculars spectacles goggles clothes thanks
    news mathematics physics economics politics athletics gymnastics
    measles mumps rabies scabies diabetes herpes shingles
    corps chassis debris rendezvous faux-pas precis bourgeois patois
    chamois
    information equipment furniture luggage baggage rice advice knowledge
    homework software hardware firmware middleware malware feedback
    music traffic evidence research
    sushi sashimi offspring
    samurai ninja sioux swiss
    chinese japanese portuguese vietnamese lebanese sudanese maltese
    congolese burmese siamese iroquois
""")

# Endings that mark an unchanged plural in compounds (swordfish, starcraft).
_UNCHANGED_TAILS = (
    "fish", "sheep", "deer", "craft", "works", "series", "species",
    "ware",
)
# "ware" and "works" words that do take -s are rare; these end alike by chance.
_NOT_UNCHANGED = _words("aware beware")

# Whole-word irregulars.
_IRREGULAR = _pairs("""
    man:men woman:women human:humans child:children person:people
    foot:feet tooth:teeth goose:geese mouse:mice louse:lice
    dormouse:dormice ox:oxen brother:brothers die:dice penny:pennies
    pence:pence staff:staffs
    still-life:still-lifes lowlife:lowlifes tenderfoot:tenderfoots
    bigfoot:bigfoots sabertooth:sabertooths sabretooth:sabretooths

    leaf:leaves loaf:loaves thief:thieves wolf:wolves half:halves
    calf:calves elf:elves self:selves shelf:shelves knife:knives
    life:lives wife:wives midwife:midwives sheaf:sheaves scarf:scarves
    hoof:hooves

    analysis:analyses axis:axes basis:bases crisis:crises
    diagnosis:diagnoses thesis:theses hypothesis:hypotheses
    parenthesis:parentheses synopsis:synopses synthesis:syntheses
    antithesis:antitheses prosthesis:prostheses oasis:oases
    ellipsis:ellipses emphasis:emphases neurosis:neuroses
    psychosis:psychoses prognosis:prognoses metamorphosis:metamorphoses
    nemesis:nemeses testis:testes amanuensis:amanuenses
    catharsis:catharses periphrasis:periphrases

    criterion:criteria phenomenon:phenomena automaton:automata
    polyhedron:polyhedra noumenon:noumena

    datum:data bacterium:bacteria curriculum:curricula
    memorandum:memoranda erratum:errata addendum:addenda
    corrigendum:corrigenda ovum:ova stratum:strata substratum:substrata
    quantum:quanta spectrum:spectra millennium:millennia
    symposium:symposia desideratum:desiderata atrium:atria
    septum:septa bacillus:bacilli labium:labia cilium:cilia
    flagellum:flagella haustorium:haustoria mycelium:mycelia
    diverticulum:diverticula acetabulum:acetabula infundibulum:infundibula
    endocardium:endocardia pericardium:pericardia epithelium:epithelia
    endothelium:endothelia medium:media

    alumnus:alumni stimulus:stimuli nucleus:nuclei fungus:fungi
    cactus:cacti radius:radii syllabus:syllabi focus:focuses
    locus:loci bronchus:bronchi thrombus:thrombi embolus:emboli
    tarsus:tarsi carpus:carpi meniscus:menisci calculus:calculi
    sarcophagus:sarcophagi esophagus:esophagi oesophagus:oesophagi
    magus:magi terminus:termini uterus:uteri
    villus:villi coccus:cocci streptococcus:streptococci
    staphylococcus:staphylococci gladiolus:gladioli
    homunculus:homunculi tumulus:tumuli cumulus:cumuli stratus:strati
    nimbus:nimbi annulus:annuli modulus:moduli
    genus:genera corpus:corpora opus:opuses viscus:viscera

    alumna:alumnae larva:larvae vertebra:vertebrae antenna:antennae
    nebula:nebulae pupa:pupae alga:algae persona:personas
    formula:formulas supernova:supernovae nova:novae
    scapula:scapulae tibia:tibiae fibula:fibulae patella:patellae
    lamina:laminae papilla:papillae fossa:fossae hypha:hyphae
    exuvia:exuviae

    index:indexes appendix:appendices matrix:matrices vertex:vertices
    cortex:cortices vortex:vortices apex:apexes codex:codices
    helix:helices calix:calices calyx:calyces radix:radices
    cervix:cervices varix:varices pontifex:pontifices simplex:simplices
    thorax:thoraces phalanx:phalanges larynx:larynges pharynx:pharynges
    sphinx:sphinxes

    stoma:stomata schema:schemas stigma:stigmas lemma:lemmas
    carcinoma:carcinomas

    cherub:cherubim seraph:seraphim kibbutz:kibbutzim
    goy:goyim matzo:matzos
    tableau:tableaux beau:beaux chateau:chateaux bureau:bureaus
    trousseau:trousseaux gateau:gateaux
    monsieur:messieurs madame:mesdames mademoiselle:mesdemoiselles
    graffito:graffiti paparazzo:paparazzi virtuoso:virtuosos
    libretto:libretti mafioso:mafiosi

    quiz:quizzes whiz:whizzes fez:fezzes gas:gases
    yes:yeses bus:buses plus:pluses
""")

# Irregular heads that carry over to compounds (grandchild, bookshelf).
# Each entry lists endings; the longest match is tried first.
_COMPOUND = _pairs("""
    woman:women child:children tooth:teeth foot:feet goose:geese
    mouse:mice louse:lice person:people shelf:shelves knife:knives
    wife:wives life:lives leaf:leaves loaf:loaves wolf:wolves
    half:halves thief:thieves self:selves calf:calves
""")
# Words that merely end like one of the heads above.
_FALSE_COMPOUND = _words("mongoose talisman behalf")

# Words ending in "man" that are not built on "man".
_MAN_PLURAL_S = _words("""
    human shaman talisman ottoman caiman cayman german roman norman
    pitman walkman dragoman leman firman hetman dolman atman brahman
    superhuman subhuman nonhuman inhuman prehuman
    mussulman ataman liman saman desman
""")

# "-ch" pronounced /k/ takes a bare -s.
_HARD_CH = _words("""
    stomach epoch monarch patriarch matriarch oligarch anarch heptarch
    tetrarch eunuch loch conch psych tech hierarch autarch exarch
    pibroch broch sassenach triptych diptych mach
""")

# Nouns ending in consonant + "o" that take -es; the rest take -s.
_O_ES = _words("""
    potato tomato hero echo torpedo veto embargo mosquito volcano
    buffalo domino mango cargo tornado go no do
    dingo innuendo desperado mulatto bingo superhero antihero
""")

# Final "-y" kept after a consonant (proper-like or borrowed words).
_Y_KEEP = _words("standby lay-by passby flyby")

# Phrases and hyphenated words whose head is not the last element.
_PHRASE = _pairs("""
    passerby:passersby hanger-on:hangers-on looker-on:lookers-on
    runner-up:runners-up passer-by:passers-by still-life:still-lifes
""")
_PARTICLES = _words("""
    in of at on to de du by up off out over law-in a la an au en
""")
_HEAD_FIRST = _words("""
    attorney:general surgeon:general solicitor:general
    postmaster:general consul:general secretary:general
    court:martial notary:public heir:apparent poet:laureate
""")


def _match_tail(word, table):
    """Return the longest key of table that ends word, or None."""
    for start in range(len(word)):
        if word[start:] in table:
            return word[start:]
    return None


def _phrase(word):
    """Pluralise a noun written with spaces or hyphens."""
    sep = " " if " " in word else "-"
    parts = word.split(sep)
    head = len(parts) - 1
    if len(parts) == 2 and ":".join(parts) in _HEAD_FIRST:
        head = 0
    else:
        # mother-in-law, man-of-war, chief of staff, editor-in-chief
        for i in range(1, len(parts)):
            if parts[i] in _PARTICLES:
                # "check-in", "break-up": nothing follows the particle
                if i < len(parts) - 1:
                    head = i - 1
                break
    parts[head] = pluralize(parts[head])
    return sep.join(parts)


def pluralize(word):
    """Return the plural of an English singular noun given in lower case."""
    if not word:
        return word
    if word in _PHRASE:
        return _PHRASE[word]
    if word == "still life":
        return "still lifes"
    if " " in word.strip() or "-" in word.strip("-"):
        if word in _UNCHANGED:
            return word
        return _phrase(word)

    if word in _UNCHANGED:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if len(word) == 1 or word[-1].isdigit():
        return word + "'s" if len(word) == 1 and word.isalpha() else word + "s"

    if word.endswith(_UNCHANGED_TAILS) and word not in _NOT_UNCHANGED:
        return word

    if word not in _FALSE_COMPOUND:
        tail = _match_tail(word, _COMPOUND)
        if tail:
            return word[: -len(tail)] + _COMPOUND[tail]

    if word.endswith("man"):
        return word + "s" if word in _MAN_PLURAL_S else word[:-2] + "en"

    # -ful measures: spoonful -> spoonfuls
    if word.endswith("ful"):
        return word + "s"

    # Greek and Latin endings that are regular enough to apply by rule.
    if word.endswith(("sis", "xis")) and len(word) > 4:
        return word[:-2] + "es"
    if word.endswith("itis"):
        return word[:-1] + "des"            # arthritis -> arthritides
    if word.endswith("trix"):
        return word[:-1] + "ces"            # executrix -> executrices
    if word.endswith(("ococcus", "bacillus")):
        return word[:-2] + "i"
    if word.endswith("chondrion"):
        return word[:-2] + "a"
    if word.endswith("hedron"):
        return word + "s"

    if word.endswith("quy"):
        return word[:-1] + "ies"            # soliloquy -> soliloquies
    if word.endswith("y"):
        if len(word) > 1 and word[-2] not in "aeiou" and word not in _Y_KEEP:
            return word[:-1] + "ies"
        return word + "s"

    if word.endswith("o"):
        return word + ("es" if word in _O_ES else "s")

    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")

    if word.endswith("z"):
        # waltz -> waltzes, topaz -> topazes, blitz -> blitzes
        return word + "es"

    if word.endswith(("s", "x", "sh")):
        return word + "es"

    return word + "s"
