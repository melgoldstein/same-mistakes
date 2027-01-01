"""The usual way to compare two programs: how much of their text is the same? (the opponent)

`similarity` is the method of MOSS (Schleimer, Wilkerson, Aiken 2003): replace every name, number and string by its
type, cut the row of tokens into overlapping pieces of K tokens, keep a small hash of each piece, count common hashes.
`vocabulary` compares the words in names and strings. Both can read Python and JavaScript.
"""
import re
import zlib
from pathlib import Path

K = 12                  # tokens per piece
WINDOW = 8              # winnowing: at least one hash out of every WINDOW neighbours is kept

STRING = r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\''
REST = r"(?P<name>[A-Za-z_$][\w$]*)|(?P<value>\d[\w.]*)|(?P<sign>\S)"
TOKENS = {
    ".py": re.compile(r'(?P<comment>#[^\n]*)|(?P<text>[rbfu]{0,2}(?:"""(?:.|\n)*?"""|\'\'\'(?:.|\n)*?\'\'\'|' + STRING +
                      "))|" + REST, re.I),
    ".js": re.compile(r"(?P<comment>//[^\n]*|/\*(?:.|\n)*?\*/)|(?P<text>" + STRING + r"|`(?:\\.|[^`\\])*`"
                      r"|(?<=[\[(,=:])\s*/(?![/*])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n])+/[a-z]*)|" + REST),
}
KEYWORDS = set("""and as assert break case catch class const continue def del elif else except finally for from function
global if import in instanceof is lambda let new nonlocal not or pass raise return switch this throw try typeof var
while with yield true false null none undefined""".split())


def tokens(source, language=".py"):
    """All tokens except comments, as (type, text)."""
    return [(m.lastgroup, m.group().strip()) for m in TOKENS[language].finditer(source) if m.lastgroup != "comment"]


def shape(source, language=".py"):
    """The tokens without names and values: `x = f(3)` and `total = area(9)` have the same shape."""
    return [t if kind == "sign" or t.lower() in KEYWORDS else kind for kind, t in tokens(source, language)]


def fingerprint(row):
    pieces = [zlib.crc32(" ".join(row[i:i + K]).encode()) for i in range(len(row) - K + 1)]
    return {min(pieces[i:i + WINDOW]) for i in range(max(1, len(pieces) - WINDOW + 1))} if pieces else set()


def share(x, y):
    return len(x & y) / min(len(x), len(y)) if x and y else 0.0


def words(source, language=".py"):
    """All words with at least four letters in names and strings: rare ones can betray a copy that the shape hides."""
    inside = " ".join(t for kind, t in tokens(source, language) if kind in ("name", "text")).lower()
    return {w for w in re.findall(r"[a-z]{4,}", inside) if w not in KEYWORDS}


class Texts:
    """Source files with their fingerprints, each computed only once."""

    def __init__(self, paths):
        source = {name: (Path(p).read_text("utf8"), Path(p).suffix) for name, p in paths.items()}
        self.shapes = {name: fingerprint(shape(*s)) for name, s in source.items()}
        self.words = {name: words(*s) for name, s in source.items()}

    def similarity(self, a, b):
        """Share of the smaller program's fingerprint that is also in the other one, 0 to 1."""
        return share(self.shapes[a], self.shapes[b])

    def vocabulary(self, a, b):
        return share(self.words[a], self.words[b])
