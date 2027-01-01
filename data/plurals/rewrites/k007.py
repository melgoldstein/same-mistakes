"""Pluralize English nouns.

pluralize(word) takes a lower-case singular English noun and returns its
plural.  Resolution order:

  1. Words that do not change (uncountable mass nouns and fixed plurals
     such as "sheep", "series", "scissors").
  2. Explicit irregular plurals ("child" -> "children", "criterion" ->
     "criteria").
  3. Compounds: multi-word and hyphenated nouns are pluralized on their
     head word ("attorney general" -> "attorneys general",
     "mother-in-law" -> "mothers-in-law", "lord of the rings" ->
     "lords of the rings").
  4. Suffix rules for regular nouns ("box" -> "boxes", "city" -> "cities",
     "knife" -> "knives", "roof" -> "roofs").

Standard library only.
"""

import re

__all__ = ["pluralize"]

# Nouns whose plural form equals the singular.
_SAME_IN_PLURAL = frozenset({
    "sheep", "deer", "fish", "moose", "bison", "salmon", "trout", "cod",
    "carp", "bass", "tuna", "shrimp", "squid", "swine", "cattle", "aircraft",
    "spacecraft", "watercraft", "hovercraft", "series", "species", "news",
    "physics", "mathematics", "economics", "politics", "athletics",
    "gymnastics", "means", "offspring", "corps", "headquarters", "barracks",
    "crossroads", "scissors", "pliers", "tongs", "trousers", "pants",
    "jeans", "shorts", "glasses", "binoculars", "police", "chassis",
    "rendezvous", "contretemps", "hertz", "plankton", "grouse",
})

# Mass / uncountable nouns: no plural in ordinary use.
_UNCOUNTABLE = frozenset({
    "information", "furniture", "equipment", "luggage", "baggage", "advice",
    "evidence", "feedback", "software", "hardware", "research", "rice",
    "water", "milk", "butter", "bread", "wood", "coal", "gold", "silver",
    "iron", "steel", "oil", "sugar", "salt", "flour", "music", "art",
    "happiness", "love", "hope", "fear", "anger", "courage", "knowledge",
    "wisdom", "patience", "luck", "weather", "traffic", "homework",
    "housework", "progress", "sand", "dust", "mud", "snow", "rain", "air",
    "hair", "fur", "wool", "cotton", "silk", "paper", "clay", "plastic",
    "rubbish", "garbage", "trash", "scenery", "machinery", "jewelry",
    "clothing", "footwear", "poetry", "transport", "transportation",
    "electricity", "energy", "fun", "sleep", "peace", "safety", "stuff",
    "thunder", "lightning", "wildlife", "spaghetti", "pasta", "corn",
    "lettuce", "spinach", "broccoli", "tea", "coffee", "juice", "soup",
    "cereal", "bravery", "honesty", "beauty", "sadness", "joy", "pride",
    "stress", "boredom", "cruelty", "education", "chess", "nonsense",
    "rubble", "gravel", "soil", "ice", "steam", "smoke", "ash", "fog",
    "mist", "moisture", "humidity", "oxygen", "nitrogen", "hydrogen",
    "carbon", "copper", "zinc", "nickel", "chaos", "cash", "photography",
    "bowling", "golf", "tennis", "cricket", "engineering", "accounting",
})

# Irregular and foreign-origin plurals.
_IRREGULAR = {
    "man": "men", "woman": "women", "child": "children", "person": "people",
    "foot": "feet", "tooth": "teeth", "goose": "geese", "mouse": "mice",
    "louse": "lice", "ox": "oxen", "die": "dice", "brother": "brothers",
    "cow": "cows", "freshman": "freshmen", "fireman": "firemen",
    "policeman": "policemen", "gentleman": "gentlemen",
    "snowman": "snowmen", "superman": "supermen", "human": "humans",
    "talisman": "talismans", "penny": "pennies",
    "criterion": "criteria", "phenomenon": "phenomena", "datum": "data",
    "medium": "media", "bacterium": "bacteria", "curriculum": "curricula",
    "memorandum": "memoranda", "millennium": "millennia", "stratum": "strata",
    "ovum": "ova", "forum": "forums", "vertebra": "vertebrae",
    "antenna": "antennae", "alumna": "alumnae", "alumnus": "alumni",
    "nucleus": "nuclei", "radius": "radii", "fungus": "fungi",
    "cactus": "cacti", "stimulus": "stimuli", "syllabus": "syllabi",
    "focus": "foci", "locus": "loci", "index": "indices",
    "appendix": "appendices", "matrix": "matrices", "vertex": "vertices",
    "apex": "apices", "analysis": "analyses", "basis": "bases",
    "crisis": "crises", "thesis": "theses", "hypothesis": "hypotheses",
    "diagnosis": "diagnoses", "synopsis": "synopses",
    "parenthesis": "parentheses", "axis": "axes", "oasis": "oases",
    "emphasis": "emphases", "tableau": "tableaux", "bureau": "bureaux",
    "plateau": "plateaux", "chateau": "chateaux", "beau": "beaux",
    "corpus": "corpora", "genus": "genera", "opus": "opera",
    "libretto": "libretti", "virtuoso": "virtuosi", "maestro": "maestri",
    "cherub": "cherubim", "seraph": "seraphim", "kibbutz": "kibbutzim",
    "hippopotamus": "hippopotami", "lieutenant-general":
    "lieutenant-generals", "yo-yo": "yo-yos", "onomatopoeia":
    "onomatopoeias", "genie": "genies", "eye": "eyes", "quiz": "quizzes",
    "knife": "knives", "wife": "wives", "life": "lives", "wolf": "wolves",
    "leaf": "leaves", "loaf": "loaves", "thief": "thieves", "half": "halves",
    "self": "selves", "shelf": "shelves", "calf": "calves", "elf": "elves",
    "scarf": "scarves", "hoof": "hooves", "wharf": "wharves",
    "sheaf": "sheaves", "dwarf": "dwarves", "handkerchief":
    "handkerchiefs", "mongoose": "mongooses", "motto": "mottoes",
    "potato": "potatoes", "tomato": "tomatoes", "hero": "heroes",
    "echo": "echoes", "veto": "vetoes", "torpedo": "torpedoes",
    "embargo": "embargoes", "cargo": "cargoes", "volcano": "volcanoes",
    "mosquito": "mosquitoes", "buffalo": "buffaloes", "tornado": "tornadoes",
    "domino": "dominoes", "mango": "mangoes", "grotto": "grottoes",
    "zero": "zeros", "halo": "halos", "ego": "egos", "tempo": "tempos",
    "piano": "pianos", "photo": "photos", "solo": "solos", "memo": "memos",
    "logo": "logos", "radio": "radios", "video": "videos", "studio": "studios",
    "zoo": "zoos", "kangaroo": "kangaroos", "bamboo": "bamboos",
    "shampoo": "shampoos", "cameo": "cameos", "portfolio": "portfolios",
    "stereo": "stereos", "rodeo": "rodeos", "patio": "patios",
    "embryo": "embryos", "avocado": "avocados", "tuxedo": "tuxedos",
    "soprano": "sopranos", "alto": "altos", "lasso": "lassos",
    "flamingo": "flamingos", "stiletto": "stilettos", "ghetto": "ghettos",
    "commando": "commandos", "concerto": "concertos", "cello": "cellos",
    "hello": "hellos", "trio": "trios", "duo": "duos", "pro": "pros",
    "kilo": "kilos", "auto": "autos", "taboo": "taboos",
    "igloo": "igloos", "cuckoo": "cuckoos", "cuckold": "cuckolds",
    "lieutenant": "lieutenants", "bayou": "bayous",
    "money": "moneys", "turkey": "turkeys", "donkey": "donkeys",
    "monkey": "monkeys", "hockey": "hockeys", "jockey": "jockeys",
    "chimney": "chimneys", "alley": "alleys", "valley": "valleys",
    "journey": "journeys", "attorney": "attorneys", "ally": "allies",
    "army": "armies", "fly": "flies", "sky": "skies", "spy": "spies",
    "try": "tries", "cry": "cries", "pie": "pies", "tie": "ties",
    "lie": "lies", "tree": "trees", "knee": "knees", "free": "frees",
    "toy": "toys", "boy": "boys", "guy": "guys", "dog": "dogs", "bee": "bees",
    "roof": "roofs", "proof": "proofs", "chief": "chiefs", "belief": "beliefs",
    "relief": "reliefs", "cliff": "cliffs", "staff": "staffs", "turf": "turfs",
    "safe": "safes", "gulf": "gulfs", "reef": "reefs",
    "ratio": "ratios", "cuff": "cuffs", "giraffe": "giraffes",
    "bluff": "bluffs", "puff": "puffs", "scuff": "scuffs",
    "monarch": "monarchs", "stomach": "stomachs", "epoch": "epochs",
    "lung": "lungs", "rhythm": "rhythms", "atheism": "atheisms",
    "hour": "hours", "heir": "heirs",
    "prince": "princes", "quince": "quinces",
}

_VOWELS = frozenset("aeiou")

# Prepositions that start a postmodifier: "lord of the rings", "ship in a
# bottle".  The head noun precedes the preposition.
_PREP_RE = re.compile(
    r"^(?P<head>.+?)\s+(?P<prep>of|in|at|by|with|for|from|on|to|under|above"
    r"|behind|between|among|within|without|inside|outside)\s+(?P<rest>.+)$"
)


def _pluralize_word(word):
    """Pluralize a single lower-case word with no spaces."""
    if word in _SAME_IN_PLURAL or word in _UNCOUNTABLE:
        return word
    if word in _IRREGULAR:
        return _IRREGULAR[word]

    # Sibilants take -es.
    if word.endswith(("s", "sh", "ch", "x", "z")):
        return word + "es"

    # Consonant + y -> -ies; vowel + y -> -ys.
    if word.endswith("y"):
        if len(word) > 1 and word[-2] not in _VOWELS:
            return word[:-1] + "ies"
        return word + "s"

    # Consonant + o usually takes -oes (hero, potato); vowel + o takes -os.
    # Loanwords and clipped forms that take -os are listed in the table.
    if word.endswith("o"):
        if len(word) > 1 and word[-2] not in _VOWELS:
            return word + "es"
        return word + "s"

    # -f / -fe: the -ves words are listed in the table; regular nouns take -s.
    return word + "s"


def _pluralize_compound(phrase):
    """Pluralize the head of a multi-word or hyphenated noun."""
    m = _PREP_RE.match(phrase)
    if m:
        return _pluralize_compound(m.group("head")) + " " + m.group("prep") + " " + m.group("rest")

    if " " in phrase:
        # "attorney general" -> "attorneys general": pluralize the first word.
        first, rest = phrase.split(" ", 1)
        return _pluralize_word(first) + " " + rest

    if "-" in phrase:
        # "mother-in-law" -> "mothers-in-law".
        first, rest = phrase.split("-", 1)
        return _pluralize_word(first) + "-" + rest

    return _pluralize_word(phrase)


def pluralize(word):
    """Return the plural of a lower-case English singular noun.

    Examples: "box" -> "boxes", "city" -> "cities", "knife" -> "knives",
    "child" -> "children", "attorney general" -> "attorneys general".
    """
    if not isinstance(word, str):
        raise TypeError("pluralize() expects a str")
    w = word.strip()
    if not w:
        return w

    # Full phrase is listed as an irregular / invariant noun.
    if w in _IRREGULAR or w in _SAME_IN_PLURAL or w in _UNCOUNTABLE:
        return _pluralize_word(w)

    if " " in w or "-" in w:
        return _pluralize_compound(w)

    return _pluralize_word(w)
