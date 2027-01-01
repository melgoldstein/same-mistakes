"""English noun pluralisation.

pluralize(word) takes a lower-case singular noun and returns its plural.

The lookup goes from specific to general:
  1. multi-word and hyphenated nouns: find the part that takes the plural
  2. nouns that do not change
  3. irregular nouns, also as the tail of a closed compound (cyanobacterium)
  4. productive irregular endings (-man, -sis, -hedron, ...)
  5. regular spelling rules

Where dictionaries accept several plurals, one common form is returned.
"""

import re


def _words(text):
    return frozenset(text.split())


def _swap(old, new, text):
    """Map every listed word to itself with the ending old replaced by new."""
    table = {}
    for word in text.split():
        if not word.endswith(old):
            raise ValueError(f"{word!r} does not end in {old!r}")
        table[word] = word[: len(word) - len(old)] + new
    return table


# --- Nouns that do not change ---------------------------------------------

_UNCHANGED = _words("""
    bison cod carp elk grouse haddock halibut mackerel moose pike plaice
    salmon shrimp squid sturgeon swine trout tuna turbot bass perch
    aircraft spacecraft hovercraft watercraft rotorcraft seacraft offspring
    baht hertz quid rand renminbi siemens won yen yuan lux
    bourgeois chamois chassis corps kudos patois precis rendezvous sioux
    barracks bellows binoculars clothes crossroads gallows headquarters
    innings insignia jeans means mews news oats pajamas pants pincers pliers
    pyjamas remains scissors shears shorts spectacles sunglasses thanks
    tights tongs trousers tweezers glasses goggles overalls riches series
    species shambles doldrums smithereens alms amends whereabouts
    measles mumps rabies diabetes billiards
    waterworks ironworks steelworks gasworks fireworks roadworks
    athletics economics electronics ethics genetics gymnastics linguistics
    mathematics mechanics obstetrics physics politics statistics
    acoustics aerobics dynamics
    advice baggage cutlery electricity equipment evidence furniture
    homework housework information jewellery jewelry knowledge luggage
    machinery luck music rice software hardware firmware traffic wildlife
    chinese japanese portuguese vietnamese burmese lebanese maltese
    nepalese senegalese sudanese taiwanese congolese swiss inuit
    cattle people police children vermin livestock poultry
""")

_UNCHANGED_TAILS = ("fish", "sheep", "deer", "species", "series", "hertz")

# --- Irregular nouns -------------------------------------------------------

_IRREGULAR = {
    "person": "people", "ox": "oxen", "muskox": "muskoxen", "die": "dice",
    "child": "children", "goose": "geese", "quiz": "quizzes",
    "genus": "genera", "corpus": "corpora", "viscus": "viscera",
    "foramen": "foramina", "numen": "numina",
    "larynx": "larynges", "pharynx": "pharynges", "coccyx": "coccyges",
    "ephemeris": "ephemerides", "testis": "testes", "pubis": "pubes",
    "seraph": "seraphim", "kibbutz": "kibbutzim", "goy": "goyim",
    "monsieur": "messieurs", "madame": "mesdames",
    "mademoiselle": "mesdemoiselles", "lied": "lieder",
    "krone": "kroner", "krona": "kronor", "lev": "leva",
    "insigne": "insignia", "topos": "topoi", "mythos": "mythoi",
    "kouros": "kouroi", "bijou": "bijoux",
    "stigma": "stigmata", "stoma": "stomata",
    "passerby": "passersby", "manservant": "menservants",
    "myself": "ourselves", "yourself": "yourselves",
    "himself": "themselves", "herself": "themselves", "itself": "themselves",
    "chairperson": "chairpersons",
    "lowlife": "lowlifes", "standby": "standbys", "layby": "laybys",
}

_IRREGULAR.update(_swap("us", "i", """
    alumnus cactus fungus nucleus radius locus focus bacillus terminus
    syllabus esophagus oesophagus sarcophagus papyrus thesaurus magus
    emeritus uterus humerus meniscus colossus nimbus torus villus
    gladiolus narcissus incubus succubus thrombus embolus bronchus tarsus
    metatarsus sulcus gyrus thalamus hippocampus denarius solidus
"""))
_IRREGULAR.update(_swap("um", "a", """
    bacterium datum medium addendum corrigendum erratum ovum stratum
    curriculum memorandum symposium millennium spectrum momentum maximum
    minimum optimum extremum quantum candelabrum septum desideratum cilium
    flagellum consortium equilibrium effluvium phylum labium atrium dictum
    speculum sacrum simulacrum acetabulum operculum reticulum residuum
    continuum arcanum epithelium endothelium sporangium cerebellum
    paramecium compendium honorarium
"""))
_IRREGULAR.update(_swap("on", "a", """
    criterion phenomenon automaton mitochondrion ganglion taxon noumenon
    prolegomenon spermatozoon protozoon
"""))
_IRREGULAR.update(_swap("a", "ae", """
    alga larva pupa antenna nebula vertebra alumna minutia lacuna nova
    hypha papilla maxilla tibia scapula ulna axilla lamina trachea bursa
    fibula
"""))
_IRREGULAR.update(_swap("ex", "ices", "index vertex vortex codex apex cortex"))
_IRREGULAR.update(_swap("ix", "ices", "appendix matrix helix cervix radix calix"))
_IRREGULAR.update(_swap("yx", "yces", "calyx"))
_IRREGULAR.update(_swap("o", "i", """
    graffito paparazzo mafioso castrato literato illuminato panino
"""))
_IRREGULAR.update(_swap("", "x", """
    tableau chateau gateau trousseau bandeau rondeau chapeau eau
"""))
_IRREGULAR.update(_swap("", "es", """
    potato tomato hero echo veto torpedo embargo mosquito volcano tornado
    mango buffalo domino cargo grotto fresco desperado portico calico
    dingo jingo lingo farrago peccadillo virago mulatto negro stucco
    go no dado
"""))

# Irregular nouns that also work as the last part of a longer closed word.
# Short ones are left out: they turn up inside unrelated words.
_COMPOUND_TAILS = tuple(
    sorted((w for w in _IRREGULAR if len(w) >= 6), key=len, reverse=True)
) + ("genus", "ovum", "datum", "taxon", "nova", "index", "hero", "child")

# Words that look like they follow an irregular ending, but are regular.
_REGULAR = _words("""
    human superhuman german roman ottoman shaman talisman caiman cayman
    norman brahman mussulman ataman hetman toman dolman dragoman desman
    leman turkoman turcoman
    tenderfoot hotfoot bigfoot
    mongoose blouse casanova pelf delf behoof
    acidophilus convolvulus
""")

# Endings that are irregular wherever they occur (first match wins).
_ENDINGS = (
    (r"man$", "men"),
    (r"foot$", "feet"),
    (r"tooth$", "teeth"),
    (r"goose$", "geese"),
    (r"(?<=.)person$", "people"),
    (r"(^|dor|tit|field|wood|book)(m|l)ouse$", r"\1\2ice"),
    (r"(ca|ha|e|wo)lf$", r"\1lves"),
    (r"(lea|loa|shea|thie|hoo|scar|whar|dwar)f$", r"\1ves"),
    (r"(kni|wi|li)fe$", r"\1ves"),
    (r"hedron$", "hedra"),
    (r"coccus$", "cocci"),
    (r"ulus$", "uli"),
    (r"trix$", "trices"),
    (r"itis$", "itides"),
    (r"(?<=.)([sx])is$", r"\1es"),
)
_ENDINGS = tuple((re.compile(pattern), repl) for pattern, repl in _ENDINGS)

# -ch pronounced /k/ takes a plain -s.
_HARD_CH = re.compile(
    r"(stoma|epo|eunu|lo|te|pty|mo?lo|pibro|cze|"
    r"(mon|tri|olig|hier|tetr|ex|ethn|an)ar)ch$"
)

# --- Multi-word nouns ------------------------------------------------------

# The first word is the head when one of these follows inside the phrase.
_LINKS = _words("in of at de du la to on for a en under")

# Nouns formed from an agent and a particle: runner-up, hanger-on.
_AGENTS = _words("""
    runner hanger looker passer listener picker stander washer goer
    comer layer caller
""")
_PARTICLES = _words("up on by in out off")

# Phrases without a head noun: just add an ending to the last word.
_HEADLESS = _words("""
    jack-in-the-box stick-in-the-mud good-for-nothing free-for-all
    merry-go-round out-of-towner one-on-one face-to-face shot-in-the-arm
    jack-in-the-pulpit go-to-meeting tete-a-tete well-to-do
""")

# Adjectives that follow their noun.
_POSTPOSED = {
    "general": _words("attorney secretary governor solicitor postmaster "
                      "surgeon consul inspector director adjutant auditor"),
    "major": _words("sergeant"),
    "martial": _words("court"),
    "public": _words("notary"),
    "laureate": _words("poet"),
    "politic": _words("body"),
    "apparent": _words("heir"),
    "presumptive": _words("heir"),
    "errant": _words("knight"),
    "regent": _words("prince queen"),
    "emeritus": _words("professor"),
    "royal": _words("princess battle"),
}

_PHRASES = {
    "still life": "still lifes",
    "bossa nova": "bossa novas",
    "hors d'oeuvre": "hors d'oeuvres",
    "film noir": "films noirs",
    "femme fatale": "femmes fatales",
    "bon mot": "bons mots",
    "bon vivant": "bons vivants",
    "bete noire": "betes noires",
    "cause celebre": "causes celebres",
    "nouveau riche": "nouveaux riches",
    "grand prix": "grands prix",
    "enfant terrible": "enfants terribles",
    "fait accompli": "faits accomplis",
    "agent provocateur": "agents provocateurs",
    "faux pas": "faux pas",
    "vis-a-vis": "vis-a-vis",
    "magnum opus": "magnum opuses",
    "modus operandi": "modi operandi",
    "curriculum vitae": "curricula vitae",
    "cat-o'-nine-tails": "cat-o'-nine-tails",
    "lay-by": "lay-bys",
    "stand-by": "stand-bys",
    "teddy boy": "teddy boys",
}


def _plural_phrase(word):
    spaced = word.replace("-", " ")
    for phrase, plural in _PHRASES.items():
        if phrase.replace("-", " ") == spaced:
            return plural.replace(" ", "-") if " " not in word else plural

    parts = re.split(r"([ -])", word)  # words at even positions
    words = parts[::2]
    head = len(words) - 1
    if word.replace(" ", "-") not in _HEADLESS:
        inner = words[1:-1]
        if inner and inner[0] in _LINKS:
            head = 0
        elif words[1].startswith("d'"):
            head = 0
        elif words[-1] == "elect":
            head = len(words) - 2
        elif len(words) == 2 and (
            words[0] in _POSTPOSED.get(words[1], ())
            or (words[0] in _AGENTS and words[1] in _PARTICLES)
        ):
            head = 0
    if head and words[head] in _PARTICLES | {"go", "no"}:
        if words[head] == "by":
            parts[2 * head] = "bys"       # not "bies"
        else:
            parts[2 * head] = _regular(words[head])
    elif words[head]:
        parts[2 * head] = pluralize(words[head])
    return "".join(parts)


def _regular(word):
    if re.search(r"([^aeiou]|qu)y$", word):
        return word[:-1] + "ies"
    if re.fullmatch(r"[^aeiou]*u?[aeiou]z", word):
        return word + "zes"               # fez, whiz
    if _HARD_CH.search(word):
        return word + "s"
    if re.search(r"(s|x|z|ch|sh)$", word):
        return word + "es"
    return word + "s"


def pluralize(word):
    """Return the plural of a lower-case singular English noun."""
    if not word:
        return word
    if re.search(r"\S[ -]\S", word):
        return _plural_phrase(word)
    if word in _UNCHANGED or word.endswith(_UNCHANGED_TAILS):
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word in _REGULAR:
        return _regular(word)
    for tail in _COMPOUND_TAILS:
        if word.endswith(tail):
            return word[: -len(tail)] + _IRREGULAR[tail]
    for pattern, replacement in _ENDINGS:
        if pattern.search(word):
            return pattern.sub(replacement, word)
    return _regular(word)
