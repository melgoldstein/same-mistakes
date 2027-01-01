"""English noun pluralization using only the standard library.

Public API: pluralize(word) -> str

Strategy, in order:
1. Phrase and whole-word tables (uninflected nouns, irregular plurals).
2. Compound handling for hyphenated or multi-word nouns (mother-in-law,
   attorney general, passer-by, man-of-war, computer mouse).
3. Classical (Latin/Greek) endings with known plurals (-um -> -a, -us -> -i,
   -on -> -a, -a -> -ae/-ata, -ix/-ex -> -ices, -is -> -es).
4. Regular English spelling rules (-f/-fe, -y, -o, sibilants, -ch, -man, ...).
5. Default: add "s".
"""

import re

# Nouns whose plural equals the singular.
_UNCHANGED = {
    "sheep", "deer", "fish", "species", "series", "aircraft", "spacecraft",
    "hovercraft", "watercraft", "bison", "moose", "salmon", "trout", "swine",
    "offspring", "grouse", "reindeer", "cod", "police", "headquarters",
    "means", "news", "mathematics", "physics", "economics", "politics",
    "ethics", "athletics", "gallows", "barracks", "chassis", "tennis",
    "cannabis", "corps", "vermin", "chamois", "hertz",
    "chinese", "japanese", "portuguese", "vietnamese", "maltese", "burmese",
    "taiwanese", "sudanese", "lebanese", "javanese", "congolese", "siamese",
    "milanese",
}

# Whole-word irregular plurals.
_IRREGULAR = {
    "man": "men",
    "woman": "women",
    "child": "children",
    "person": "people",
    "foot": "feet",
    "tooth": "teeth",
    "goose": "geese",
    "mouse": "mice",
    "louse": "lice",
    "ox": "oxen",
    "die": "dice",
    "genus": "genera",
    "corpus": "corpora",
    "opus": "opera",
    "millennium": "millennia",
    "ovum": "ova",
    "seraph": "seraphim",
    "tableau": "tableaux",
    "chateau": "chateaux",
    "bureau": "bureaux",
    "quiz": "quizzes",
    "fez": "fezzes",
    "whiz": "whizzes",
    "index": "indexes",
    "penny": "pennies",
    "formula": "formulas",
}

# Multi-word phrases with a fixed plural.
_PHRASES = {
    "court martial": "courts martial",
    "court-martial": "courts-martial",
    "cul-de-sac": "culs-de-sac",
}

# -man words that are not "-men" plurals.
_MAN_EXCEPTIONS = (
    "human", "german", "roman", "ottoman", "talisman", "shaman", "caiman",
    "cayman", "dolman",
)

# -f words whose plural is -ves.
_F_TO_VES = {
    "calf", "elf", "half", "hoof", "knife", "leaf", "life", "loaf", "self",
    "sheaf", "shelf", "thief", "wife", "wolf", "dwarf", "scarf", "wharf",
    "yourself",
}

# -o words whose plural is -oes (most other -o words take -os).
_O_TO_OES = {
    "hero", "potato", "tomato", "echo", "veto", "torpedo", "embargo",
    "volcano", "mosquito", "buffalo", "domino", "cargo", "mango", "motto",
    "grotto", "tornado", "halo", "zero", "dingo", "ghetto", "manifesto",
    "flamingo", "mulatto", "innuendo", "tuxedo", "banjo", "bravo", "lasso",
    "desperado",
}

# -um words with Latin plural -a.
_UM_TO_A = {
    "datum", "medium", "bacterium", "curriculum", "memorandum", "addendum",
    "erratum", "stratum", "spectrum", "quantum", "maximum", "minimum",
    "symposium", "consortium", "honorarium", "compendium", "emporium",
    "crematorium", "sanatorium", "aquarium", "podium", "gymnasium",
    "mausoleum",
}

# -on words with Greek plural -a.
_ON_TO_A = {
    "criterion", "phenomenon", "automaton", "ganglion", "polyhedron",
}

# -us words with Latin plural -i.
_US_TO_I = {
    "alumnus", "cactus", "fungus", "stimulus", "nucleus", "radius", "focus",
    "locus", "syllabus", "terminus", "bacillus", "hippopotamus", "thesaurus",
    "stylus", "nimbus", "cumulus",
}

# -a words with Latin/Greek plural -ae.
_A_TO_AE = {
    "alumna", "alga", "larva", "vertebra", "nebula", "antenna", "amoeba",
    "lacuna", "pupa", "hernia", "vita", "fovea",
}

# -ma words with Greek plural -mata.
_MA_TO_MATA = {"stigma", "lemma", "schema", "stoma"}

# -ix / -ex words with -ices plurals.
_IX_TO_ICES = {
    "vertex", "matrix", "appendix", "apex", "codex", "vortex", "helix",
    "cortex",
}

# Words ending in -ch with a hard "k" sound, which take a plain -s.
_CH_K_SOUND = {
    "stomach", "monarch", "epoch", "patriarch", "matriarch", "oligarch",
    "eunuch", "tetrarch", "hierarch", "anarch",
}

_VOWELS = "aeiou"


def _match_case(original, result):
    if original.isupper() and len(original) > 1:
        return result.upper()
    if original[:1].isupper():
        return result[:1].upper() + result[1:]
    return result


def _plural_single(w):
    """Pluralize one lower-case word with no spaces or hyphens."""
    if not w:
        return w
    if w in _UNCHANGED:
        return w
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w in _PHRASES:
        return _PHRASES[w]

    # Compound endings with an irregular plural.
    if w.endswith("person"):
        return w + "s"
    if w.endswith("child") and w != "child":
        return w[:-5] + "children"
    if w.endswith(("fish", "sheep", "deer")):
        return w

    # -man -> -men (but not human, German, Roman, ...).
    if w.endswith("man") and not w.endswith(_MAN_EXCEPTIONS):
        return w[:-3] + "men"

    # -eau -> -eaux (plateau, bureau excluded).
    if w.endswith("eau") and w not in ("plateau",):
        return w + "x"

    # Latin and Greek endings.
    if w in _UM_TO_A:
        return w[:-2] + "a"
    if w in _ON_TO_A:
        return w[:-2] + "a"
    if w in _US_TO_I:
        return w[:-2] + "i"
    if w in _A_TO_AE:
        return w[:-1] + "ae"
    if w in _MA_TO_MATA:
        return w[:-2] + "mata"
    if w in _IX_TO_ICES:
        return w[:-2] + "ices"

    # -is -> -es (analysis, basis, crisis, axis, ...).
    if w.endswith("is"):
        return w[:-2] + "es"

    # -f / -fe.
    if w.endswith("fe"):
        if w in _F_TO_VES:
            return w[:-2] + "ves"
        return w + "s"
    if w.endswith("f"):
        if w in _F_TO_VES:
            return w[:-1] + "ves"
        return w + "s"

    # -y: consonant + y -> -ies; vowel + y -> -ys.
    if w.endswith("y") and len(w) > 1:
        if w[-2] in _VOWELS and not w.endswith("quy"):
            return w + "s"
        return w[:-1] + "ies"

    # -o: a short list takes -es, the rest take -s.
    if w.endswith("o"):
        if w in _O_TO_OES:
            return w + "es"
        return w + "s"

    # -ch: hard "k" sound takes -s, otherwise -es.
    if w.endswith("ch"):
        if w in _CH_K_SOUND:
            return w + "s"
        return w + "es"

    # Sibilant endings take -es.
    if w.endswith(("s", "x", "z", "sh")):
        return w + "es"

    return w + "s"


_SEPARATOR = re.compile(r"([\s-]+)")
_FIRST_TOKEN_MARKERS = {"of", "at", "in", "on", "to", "for"}


def _plural_compound(p):
    """Pluralize a hyphenated or multi-word noun."""
    m = re.fullmatch(r"(.+)-in-law", p)
    if m:
        return pluralize(m.group(1)) + "-in-law"

    m = re.fullmatch(r"(.+)\s+general", p)
    if m:
        return pluralize(m.group(1)) + " general"

    m = re.fullmatch(r"(.*er)-by", p)
    if m:
        return _plural_single(m.group(1)) + "-by"

    tokens = _SEPARATOR.split(p)
    words = tokens[0::2]
    seps = tokens[1::2]
    if len(words) >= 2 and any(x in _FIRST_TOKEN_MARKERS for x in words[1:]):
        # "man-of-war", "hanger-on", "attorney-at-law": pluralize the head.
        words[0] = _plural_single(words[0])
    else:
        # "computer mouse", "woman doctor", "blue whale": pluralize the last word.
        words[-1] = _plural_single(words[-1])

    out = []
    for i, word in enumerate(words):
        out.append(word)
        if i < len(seps):
            out.append(seps[i])
    return "".join(out)


def pluralize(word):
    """Return the plural of an English noun given in the singular.

    The input is expected to be a singular noun in lower case. Case of the
    first letter (or an all-caps word) is preserved in the output.
    """
    if not isinstance(word, str):
        raise TypeError("pluralize expects a string")
    text = word.strip()
    if not text:
        return text

    lowered = text.lower()
    if lowered in _PHRASES:
        return _match_case(text, _PHRASES[lowered])

    if " " in lowered or "-" in lowered:
        result = _plural_compound(lowered)
    else:
        result = _plural_single(lowered)
    return _match_case(text, result)


if __name__ == "__main__":
    import sys

    for arg in sys.argv[1:]:
        print(pluralize(arg))
