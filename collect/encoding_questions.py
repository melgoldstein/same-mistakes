"""Make the encoding questions by a fixed rule. No text is chosen by hand.

usage: encoding_questions.py OUT.json          (needs the package babel, which carries the Unicode CLDR data)

The text of a language is its list of country names, in random order, joined with commas. From it come random pieces of
6, 12, 24 or 48 letters, written down in the old encodings of that language. A piece counts only if the encoding can
write it and if at least one byte is above 127, because plain ASCII looks the same in all encodings. 24 pieces per
language and encoding.
"""
import json
import random
import sys
from pathlib import Path

from babel import Locale

ENCODINGS = {
    "west": ["cp1252", "iso8859-15", "mac-roman", "cp850"], "central": ["cp1250", "iso8859-2", "cp852"],
    "cyrillic": ["cp1251", "koi8-r", "iso8859-5", "cp866", "mac-cyrillic"], "greek": ["cp1253", "iso8859-7"],
    "turkish": ["cp1254"], "hebrew": ["cp1255"], "arabic": ["cp1256", "iso8859-6"], "baltic": ["cp1257", "iso8859-13"],
    "thai": ["tis-620"], "japanese": ["shift_jis", "euc-jp"], "korean": ["euc-kr"], "simplified": ["gb2312"],
    "traditional": ["big5"],
}
LANGUAGES = {
    "west": "fr de es pt it sv da nb fi nl is", "central": "pl cs hu ro hr sl sk", "cyrillic": "ru bg uk sr mk",
    "greek": "el", "turkish": "tr", "hebrew": "he", "arabic": "ar", "baltic": "lt lv et", "thai": "th",
    "japanese": "ja", "korean": "ko", "simplified": "zh_Hans", "traditional": "zh_Hant",
}
PIECES, LENGTHS, TRIES = 24, [6, 12, 24, 48], 20000


def questions(rnd):
    for group, languages in LANGUAGES.items():
        for language in languages.split():
            names = sorted(name for code, name in Locale.parse(language).territories.items()
                           if code.isalpha() and code not in ("XA", "XB"))          # not the two test locales
            rnd.shuffle(names)
            text = ", ".join(names)
            for encoding in ENCODINGS[group]:
                found = 0
                for _ in range(TRIES):
                    length = rnd.choice(LENGTHS)
                    start = rnd.randrange(len(text) - length)
                    piece = text[start:start + length]
                    try:
                        raw = piece.encode(encoding)
                    except UnicodeEncodeError:
                        continue
                    if max(raw) > 127:
                        yield {"kind": f"{language} {encoding}", "text": piece, "bytes": raw.hex()}
                        found += 1
                        if found == PIECES:
                            break


def main(out):
    lines = [json.dumps(q, ensure_ascii=False) for q in questions(random.Random(20261230))]
    Path(out).write_text("[\n" + ",\n".join(lines) + "\n]\n", "utf8", newline="\n")
    print(len(lines), "questions")


if __name__ == "__main__":
    main(*sys.argv[1:])
