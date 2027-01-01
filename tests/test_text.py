"""The opponent must be good, or beating it means nothing: renaming everything must not help against it."""
from same_mistakes.text import Texts, shape, tokens, words

OLD = '''
def pluralize(word):
    """Return the plural form."""
    for rule, replacement in RULES:
        if rule.search(word):                       # first match wins
            return rule.sub(replacement, word)
    if word.endswith("s") and len(word) > 3:
        return word + "es"
    return word + "s"
'''
RENAMED = '''
def f(x):
    """Another text."""
    for a, b in LIST:
        if a.search(x):
            return a.sub(b, x)
    if x.endswith("z") and len(x) > 7:
        return x + "ab"
    return x + "c"
'''
OTHER = '''
class Counter:
    total = 0
    def add(self, n=1):
        self.total += n
        while self.total > 10:
            self.total -= 10
            print("over", self.total, [k * 2 for k in range(self.total)])
        return {"total": self.total, "left": 10 - self.total}
'''


def write(folder, **files):
    paths = {}
    for name, source in files.items():
        paths[name] = folder / f"{name}.py"
        paths[name].write_text(source, "utf8")
    return Texts(paths)


def test_new_names_do_not_hide_a_copy(tmp_path):
    texts = write(tmp_path, old=OLD, renamed=RENAMED, other=OTHER)
    assert texts.similarity("old", "renamed") == 1.0
    assert texts.similarity("old", "other") < 0.1
    assert texts.vocabulary("old", "renamed") < 0.5


def test_tokens_of_both_languages():
    assert shape("x = f(3)  # why") == shape("total = area(9)") == ["name", "=", "name", "(", "value", ")"]
    assert shape("const a = /x\\/[/]y/gi; // why", ".js") == ["const", "name", "=", "text", ";"]
    assert [t for _, t in tokens("a / b / c", ".js")] == ["a", "/", "b", "/", "c"]
    assert words('irregular = {"ox": "oxen"}; for_each(x)') == {"irregular", "oxen", "each"}


def test_a_copied_part_is_found_in_a_longer_program(tmp_path):
    assert write(tmp_path, old=OLD, longer=OLD + OTHER * 3).similarity("old", "longer") > 0.9
