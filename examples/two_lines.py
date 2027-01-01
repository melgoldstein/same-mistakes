"""Try it:  uv run python -m same_mistakes --add examples/two_lines.py:pluralize"""


def pluralize(word):
    """Knows nothing. But one habit, "a word that ends in -s stays as it is", gives it 126 odd mistakes of `inflection`."""
    return word if word.endswith("s") else word + "s"
