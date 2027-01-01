"""English noun pluralization: pluralize("wolf") -> "wolves"."""


def _w(text):
    return frozenset(text.split())


def _pairs(text):
    return dict(item.split(":") for item in text.split())


# Whole words with an unpredictable plural.
_IRREGULAR = _pairs("""
ox:oxen child:children person:people die:dice penny:pennies brother:brothers
foot:feet tooth:teeth goose:geese mouse:mice louse:lice man:men woman:women
quiz:quizzes whiz:whizzes wiz:wizzes fez:fezzes biz:bizzes
showbiz:showbizzes topaz:topazes gas:gases yes:yeses bus:buses plus:pluses
minibus:minibuses trolleybus:trolleybuses omnibus:omnibuses genus:genera
subgenus:subgenera opus:opuses corpus:corpora viscus:viscera testis:testes
penis:penises pelvis:pelvises axis:axes iris:irises clitoris:clitorises
ephemeris:ephemerides epididymis:epididymides chrysalis:chrysalises
proboscis:proboscises cantharis:cantharides glottis:glottises
epiglottis:epiglottises stigma:stigmata stoma:stomata schema:schemas
miasma:miasmas dogma:dogmas trauma:traumas enigma:enigmas lemma:lemmas
magma:magmas teratoma:teratomas zeugma:zeugmata seraph:seraphim
cherub:cherubim kibbutz:kibbutzim goy:goyim moshav:moshavim mitzvah:mitzvahs
matzo:matzos paparazzo:paparazzi graffito:graffiti libretto:librettos
virtuoso:virtuosos tempo:tempos soprano:sopranos castrato:castrati
literato:literati illuminato:illuminati cognoscente:cognoscenti
dilettante:dilettantes mafioso:mafiosi carabiniere:carabinieri
concerto:concertos biscotto:biscotti panino:panini zucchetto:zucchettos
lira:lire signora:signore signor:signori lied:lieder oculus:oculi
larynx:larynges pharynx:pharynges syrinx:syringes phalanx:phalanges
meninx:meninges sphinx:sphinxes lynx:lynxes minx:minxes jinx:jinxes
coccyx:coccyges calyx:calyces calx:calces iambus:iambi atlas:atlases
vas:vasa os:ossa femur:femurs foramen:foramina lumen:lumens stamen:stamens
numen:numina nomen:nomina cognomen:cognomens abdomen:abdomens
specimen:specimens omen:omens rhinoceros:rhinoceroses octopus:octopuses
platypus:platypuses hippopotamus:hippopotamuses walrus:walruses
passerby:passersby passer-by:passers-by hanger-on:hangers-on
runner-up:runners-up looker-on:lookers-on listener-in:listeners-in
summing-up:summings-up aide-de-camp:aides-de-camp cul-de-sac:cul-de-sacs
coup:coups corps:corps beau:beaus bureau:bureaus plateau:plateaus
chateau:chateaux tableau:tableaux trousseau:trousseaux gateau:gateaux
bandeau:bandeaux rondeau:rondeaux flambeau:flambeaux
portmanteau:portmanteaus rouleau:rouleaux morceau:morceaux batteau:batteaux
bateau:bateaux nouveau:nouveaux jeu:jeux adieu:adieus milieu:milieus
lieu:lieus purlieu:purlieus bijou:bijoux monsieur:messieurs madame:mesdames
mademoiselle:mesdemoiselles gentilhomme:gentilshommes talisman:talismans
mongoose:mongooses staff:staffs quarterstaff:quarterstaves
tipstaff:tipstaffs flagstaff:flagstaffs stave:staves tenderfoot:tenderfoots
bigfoot:bigfoots lowlife:lowlifes still-life:still-lifes oaf:oafs roof:roofs
proof:proofs eye:eyes dye:dyes axe:axes ax:axes pickaxe:pickaxes adze:adzes
index:indices appendix:appendices matrix:matrices kris:krises crisis:crises
oasis:oases trellis:trellises mantis:mantises marquis:marquises
cyclops:cyclopes triceps:triceps biceps:biceps quadriceps:quadriceps
forceps:forceps magus:magi cicerone:ciceroni condottiere:condottieri
bildungsroman:bildungsromane gestalt:gestalten auto-da-fe:autos-da-fe
krone:kroner ore:ores krona:kronor eyrir:aurar sorus:sori naris:nares
glans:glandes lens:lenses cannabis:cannabis dais:daises
soliloquy:soliloquies colloquy:colloquies obloquy:obloquies
obsequy:obsequies tuareg:tuareg pince-nez:pince-nez ignoramus:ignoramuses
loch:lochs cow:cows kine:kine money:moneys jack-in-the-box:jack-in-the-boxes
jack-o'-lantern:jack-o'-lanterns will-o'-the-wisp:will-o'-the-wisps
forget-me-not:forget-me-nots johnny-come-lately:johnny-come-latelies
merry-go-round:merry-go-rounds good-for-nothing:good-for-nothings
ne'er-do-well:ne'er-do-wells stick-in-the-mud:stick-in-the-muds
hand-me-down:hand-me-downs putto:putti manservant:menservants
maidservant:maidservants chairperson:chairpersons
notary-public:notaries-public sergeant-major:sergeants-major
sabretooth:sabretooths zloty:zlotys bluetooth:bluetooths groszy:groszy
grosz:groszy pfennig:pfennigs markka:markkaa stotinka:stotinki lev:leva
centesimo:centesimi hryvnia:hryvnias radius:radii talus:tali
vis-a-vis:vis-a-vis flyleaf:flyleaves mothers-to-be:mothers-to-be
bon-vivant:bons-vivants femme-fatale:femmes-fatales
agent-provocateur:agents-provocateurs enfant-terrible:enfants-terribles
nouveau-riche:nouveaux-riches objet-d'art:objets-d'art
cri-de-coeur:cris-de-coeur coup-d'etat:coups-d'etat tete-a-tete:tete-a-tetes
faux-pas:faux-pas persona-non-grata:personae-non-gratae
magnum-opus:magnum-opuses insigne:insignia
""")

_INVARIANT = _w("""
acoustics advice aerobics aircraft alms amends annals athletics aurochs
bacteria baggage baht barracks belongings billiards binoculars bison bonsai
bourgeois bream breeches caribou carp cattle chamois chassis checkers
clippers clothes cod cognoscenti crossroads darts data debris deer diabetes
dice doldrums dominoes draughts dungarees dynamics earnings economics
electronics elk equipment ethics faux-pas firmware fish furniture gallows
genetics gigahertz glasses goggles goods grouse gymnastics haddock halibut
hardware headquarters herpes hertz homework housework hovercraft information
innings iroquois jackanapes jeans kilohertz kine knickers krill kudos kwacha
leggings linguistics livestock logistics luggage mackerel malware
mathematics means measles mechanics media megahertz mews moose mumps music
nepalese news offspring optics outskirts overalls pajamas pants patois
people phonetics physics pike pincers plaice plankton pliers police politics
poultry precis premises proceeds pyjamas rabies rand reindeer remains
rendezvous renminbi rice riches rickets ringgit robotics rotorcraft salmon
samurai sangfroid sashimi savings scabies scissors series shambles shears
sheep shiitake shingles shorts shrimp siemens sioux smithereens software
spacecraft species spectacles spyware squid statistics subspecies sudoku
surroundings sushi sweepstakes swine tactics thanks tights tongs traffic
trousers trout tuna tweezers undies vermin vis-a-vis watercraft whereabouts
wildebeest won woods yen yuan
""")

# Endings that never change (compound animals, craft, nationalities).
_INVARIANT_ENDINGS = ("fish", "sheep", "deer", "craft", "ese", "ics")
_VARIANT_ANYWAY = _w("""
archdiocese cheese craft diocese handicraft headcheese obese reese
statecraft witchcraft
""")

# Second elements that keep their irregular plural in compounds.
_COMPOUND = (
    ("woman", "women"), ("man", "men"), ("child", "children"),
    ("person", "people"), ("foot", "feet"), ("tooth", "teeth"),
    ("goose", "geese"), ("mouse", "mice"), ("louse", "lice"),
    ("wife", "wives"), ("knife", "knives"), ("life", "lives"),
    ("leaf", "leaves"), ("loaf", "loaves"), ("thief", "thieves"),
    ("shelf", "shelves"), ("self", "selves"), ("half", "halves"),
    ("calf", "calves"), ("wolf", "wolves"), ("sheaf", "sheaves"),
    ("penny", "pennies"),
)
_NOT_COMPOUND = _w("""
ataman blouse brahman brahmin burman caiman cayman ceriman daman desman
dolman dragoman german hanuman hetman human leman lowlife mongoose mussulman
nonhuman norman ottoman overblouse papoose prehuman protohuman pullman roman
shaman soman subhuman superhuman talisman toman turcoman turkoman vamoose
yataghan
""")

_F_TO_VES = _pairs("""
elf:elves wharf:wharves scarf:scarves hoof:hooves dwarf:dwarves
behalf:behalves headscarf:headscarves
""")

_O_TO_OES = _w("""
antihero bastinado bubo buffalo calico cargo desperado dingo domino echo
embargo farrago fresco go grotto hero innuendo jingo lingo mango mosquito
motto negro no peccadillo portico potato supercargo superhero tomato tornado
torpedo veto volcano
""")

# -ch pronounced /k/.
_HARD_CH = _w("""
almanach anarch biotech broch clarsach conch coronach cromlech czech diptych
eparch epoch ethnarch eunuch exarch fintech heresiarch hi-tech hierarch loch
matriarch monarch nomarch oligarch patriarch pentarch pentateuch pibroch
polyptych sassenach squirearch stomach tech tetrarch triptych
""")

_US_TO_I = _w("""
acinus altocumulus altostratus alumnus alveolus annulus astragalus aureus
bacillus bronchus cactus calcaneus calculus canaliculus canthus carpus
cippus cirrocumulus cirrostratus cirrus coccus colossus cumulonimbus cumulus
cuniculus denarius diplococcus discobolus dracunculus embolus emeritus
enterococcus esophagus famulus favus focus fundus fungus gladiolus gladius
glomerulus gonococcus gyrus hilus hippocampus homunculus humerus humulus
hypothalamus incubus lactobacillus limbus limulus loculus locus malleus
meningococcus metacarpus metatarsus microvillus modulus naevus narcissus
nevus nidus nimbostratus nimbus nucleolus nucleus obolus oesophagus papyrus
pilus pneumococcus radius ramus rhonchus sacculus sarcophagus scyphus
sestertius solidus staphylococcus stimulus stratocumulus stratus
streptococcus strobilus stylus sulcus syllabus tarsus terminus thalamus
thesaurus thrombus tophus torulus torus tribulus trochilus trochus tumulus
umbilicus uterus utriculus villus
""")

_A_TO_AE = _w("""
actinula ala alga alumna antenna areola axilla blastula bulla chela costa
cypsela exuvia fimbria fossa fovea gastrula glabella hypha lacuna lamella
lamina larva macula mandibula maxilla minutia morula nebula nympha papilla
patera planula plica pupa rachilla radula ruga scoria seta spicula stria
supernova synechia tessera trabecula valvula vertebra zoaea
""")

_UM_TO_A = _w("""
acetabulum addendum agendum antependium antheridium archaebacterium
archegonium atrium bacterium basidium candelabrum capitulum cilium
clostridium compendium conidium consortium continuum corrigendum cranium
curriculum cyanobacterium datum desideratum dictum diverticulum duodenum
effluvium endometrium endothelium epithelium equilibrium erratum eubacterium
exemplum extremum factum flagellum frenulum gametangium haustorium
hibernaculum hilum honorarium ilium individuum infundibulum interstitium
involucrum ischium labium labrum maximum medium memorandum menstruum
millennium minimum mycelium mycobacterium neurilemmum novum ommatidium
operculum optimum ostium ovum paramecium perineum perithecium phylum
plasmodium puparium pygidium quadrivium quantum residuum reticulum
retinaculum rhytidium rostrum sacrum scholium sclerotium scutum septum
simulacrum spectrum sporangium sputum stratum subphylum substratum
superphylum symposium tergum triclinium trivium velum vestibulum vinculum
""")

_ON_TO_A = _w("""
anacoluthon aphelion automaton criterion dodecahedron ectozoon encheiridion
entozoon ephemeron epiphenomenon epizoon ganglion hapteron hematozoon
hyperbaton icosahedron metazoon mitochondrion noumenon octahedron parhelion
perihelion phenomenon phytozoon polyhedron prolegomenon propylon protozoon
spermatozoon sporozoon stasimon synaxarion taxon tetrahedron zoon
""")

# -ex / -ix -> -ices
_ICES = _w("""
bisectrix calix caudex cicatrix cimex codex cortex culex directrix executrix
generatrix hallex haruspex helix murex neocortex pollex pontifex radix
separatrix spadix varix vertex vortex
""")

# Greek/Latin -is nouns not ending in -sis/-xis which still take -es.
_IS_REGULAR = _w("""
iris ibis tennis trellis mantis pelvis metropolis megalopolis necropolis
acropolis cosmopolis penis clitoris epidermis dermis chablis brewis
cannabis cassis marquis clematis coreopsis portcullis
""")
_IS_TO_ES = _w("""
amanuensis cutis fascis testis
""")
_SIS_REGULAR = _w("cassis sis missis")

# Compounds headed by their first element.
_LINKS = _w("""
of in at by to de du des la on up with under over for the and from
""")
_POSTPOSED = _w("""
general martial laureate errant elect royal apparent presumptive
emeritus designate regnant plenipotentiary immemorial politic fraiche
""")
_GENERAL_HEADS = _w("""
attorney solicitor secretary postmaster governor surgeon consul
inspector adjutant auditor paymaster quartermaster director
""")

_VOWELS = "aeiou"


def _multiword(word, sep):
    """Plural of a phrase or a hyphenated compound."""
    parts = word.split(sep)
    head, last = parts[0], parts[-1]
    if not head or not last:
        return None
    if len(parts) == 2:
        if last == "general":
            if head in _GENERAL_HEADS:
                return pluralize(head) + sep + last
        elif last in _POSTPOSED:
            return pluralize(head) + sep + last
        if head in ("man", "woman") and last in (
                "servant", "doctor"):
            return pluralize(head) + sep + pluralize(last)
        # grown-up, break-in, stand-by: the whole thing is the noun.
        if last in ("by", "in", "on", "up", "off", "out", "down", "over"):
            if last in ("by", "on") and head.endswith("er"):
                return pluralize(head) + sep + last
            return word + "s"
    elif len(parts) > 2:
        for i in range(1, len(parts) - 1):
            if parts[i] in _LINKS:
                if parts[i] in ("and", "the"):
                    break
                return (sep.join(parts[:i - 1] + [pluralize(parts[i - 1])])
                        + sep + sep.join(parts[i:]))
    return sep.join(parts[:-1] + [pluralize(last)])


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _INVARIANT:
        return word
    if " " in word:
        hyphenated = word.replace(" ", "-")
        if hyphenated in _IRREGULAR:
            return _IRREGULAR[hyphenated].replace("-", " ")
        if hyphenated in _INVARIANT:
            return word
    for sep in (" ", "-"):
        if sep in word:
            result = _multiword(word, sep)
            if result is not None:
                return result

    if (word.endswith(_INVARIANT_ENDINGS) and word not in _VARIANT_ANYWAY):
        return word
    if word not in _NOT_COMPOUND:
        for ending, plural in _COMPOUND:
            if word.endswith(ending):
                return word[:-len(ending)] + plural
    if word in _F_TO_VES:
        return _F_TO_VES[word]

    # Classical plurals.
    if word in _US_TO_I:
        return word[:-2] + "i"
    if word in _A_TO_AE:
        return word + "e"
    if word in _UM_TO_A or word in _ON_TO_A:
        return word[:-2] + "a"
    if word.endswith(("bacterium", "zoon", "thecium", "angium")):
        return word[:-2] + "a"
    if word.endswith("coccus") or word.endswith("bacillus"):
        return word[:-2] + "i"
    if word in _ICES or word.endswith("matrix"):
        return word[:-2] + "ices"
    if word.endswith("itis") and len(word) > 6:
        return word[:-2] + "ides"
    if word in _IS_TO_ES:
        return word[:-2] + "es"
    if (word.endswith(("sis", "xis")) and word not in _SIS_REGULAR
            and word not in _IS_REGULAR):
        return word[:-2] + "es"
    if word.endswith("eau"):
        return word + "x"

    # Regular spelling rules.
    if word.endswith("y"):
        if len(word) > 1 and word[-2] not in _VOWELS:
            return word[:-1] + "ies"
        if word.endswith("quy"):
            return word[:-1] + "ies"
        return word + "s"
    if word.endswith("ch"):
        return word + ("s" if word in _HARD_CH else "es")
    if word.endswith("z"):
        # quiz -> quizzes, but waltz -> waltzes, blitz -> blitzes
        if (len(word) > 2 and word[-2] in "ai" and word[-3] not in _VOWELS
                and len(word) <= 4):
            return word + "zes"
        return word + "es"
    if word.endswith(("s", "x", "sh")):
        return word + "es"
    if word in _O_TO_OES:
        return word + "es"
    return word + "s"
