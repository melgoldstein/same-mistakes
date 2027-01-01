# same-mistakes

**An AI rewrites an old program. Hardly a line looks the same. Is it still the old program? Its mistakes tell.**

The plural of *surf* is *surves*, says the old Python package `inflection`. None of 34 unrelated programs says that. But all
15 AI programs that were rewritten from its file say it. And so do all 15 that Claude wrote without seeing any code, only
from the *name* of the package.

We let Claude write 120 programs in Python and compared their mistakes with those of two old programs, `inflection` (Python) and
`pluralize` (JavaScript):

| What Claude got | What it had to do | Tied to the old program by its odd mistakes |
|---|---|---|
| the old file | same results, but look like a different program | **30 of 30** |
| only the package name, no code | write a replacement that answers like the original | **25 of 30** |
| the old file (10 of 30 opened it) | an own new design, as right as possible | **0 of 30** |
| only the task | write a plural function, as right as possible | **0 of 30** |

So hiding the old code from an AI does not make a program new: it can know the old one by heart. The bigger models do (Opus 5.6:
10 of 10, Sonnet 5.6: 10 of 10), the small one half of the time (Haiku 5.5: 5 of 10). With 30 programs per line the true rates may
lie at 88 to 100%, 65 to 94%, and 0 to 12% for the last two (exact 95% intervals). For the 10 own designs that really opened the old
file it is 0 of 10, so 0 to 31%.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/mistakes-dark.svg">
  <img src="docs/mistakes-light.svg" alt="Each column is one program, each line one mistake of the old program. Rewritten and name-only programs light up almost completely, also in the odd mistakes. The other two groups light up almost only at the bottom, where many programs make the mistake.">
</picture>

*Each column is one program, each line one mistake of `inflection`. It is lit if the new program makes the same mistake. The
mistakes at the bottom are traps that catch many programs. The blue ones are odd: at most 2 of 34 unrelated programs make them
(the 30 that Claude wrote from the task alone and 4 released ones).*

```
uv run python -m same_mistakes
```

This computes the table from the raw answers in about 10 seconds and opens a page where you can point at every mistake. It
needs [uv](https://docs.astral.sh/uv/), but no account, no key and no AI.

**The biggest limits.** It can show that a program is tied to the old one, but never that it is new: a copy with repaired
mistakes looks innocent. Our rule misses partial copies: if a quarter was taken over, it found 0 of 60, if three quarters, 31 of
60. And you may not need it: if you have the old program and one new program, simpler ways find as much or more. All 3,832 answers of
the 30 rewrites are equal to those of the old program, and an AI that reads both files finds all 30 too. The rule is for many programs
when nobody knows who is related ([all numbers](#do-simpler-ways-find-it-too)).

## Look at your own program

Your own plural function, in the same picture: one Python file that needs only Python itself. (Only run programs that you trust.)
Try it with this example of two lines:

```
uv run python -m same_mistakes --add examples/two_lines.py:pluralize
```

It prints two results, the count of odd mistakes and our rule. Here they disagree: the example leaves every word in *-s* as it is. It
shares 149 odd mistakes with `inflection`, 126 of them by this one habit, and our rule does not tie it. They also disagree if only a
part was taken over. Look at the words to see which it is.

Any other subject in which programs pick their answers from a list, such as labels, categories or encodings. You bring the
questions, the right answers and what each program said, and the tool prints who belongs together. The example holds a quarter of
our questions for 13 programs that guess the encoding of a text. It finds 8 of the 21 related pairs, our full test 10:

```
uv run python -m same_mistakes --compare examples/detectors.json
```

```json
{"questions":   [{"kind": "French text", "right": ["windows-1252", "iso-8859-1"]}, ...],
 "answers":     {"program A": ["windows-1252", ...], "program B": [null, ...]},
 "independent": ["program A", "program B"]}
```

- `kind` puts similar questions into one group, so that one wrong rule does not count as a hundred copied mistakes.
- `independent` names programs that surely have nothing to do with each other. They are the control: if the tool ties two of them,
  it says that you must not trust the other ties. In our test about 20 independent programs by the same AI were needed. With only
  10 of them, 2% of the independent pairs looked related.
- Write the same answer in the same way: `UTF-8` and `utf-8` count as two answers.
- If every question has its own answer, as with plurals, add the question itself: `"text": "knife"`. Then the tool looks at what
  a program cuts off at the end and what it adds. Do not use it for other subjects of this sort (parsers, converters): it
  ties programs that only round in the same way, and it does not always notice and warn you.

## How it works

Copied misprints are how scholars find out which old book was copied from which. We do the same with programs, and ask for each
mistake that two programs share: is there an innocent explanation?

1. **Everybody falls into this trap.** Then unrelated programs, the *crowd*, make the same mistake.
2. **This program always does it like that.** Two programs that always add *-es* after *-sis* (*paralysises*) share 20 wrong
   answers, but only one decision. We look at the other questions of the same kind that both got wrong.

What is left after the better of the two explanations speaks for a common origin. We get two numbers. The *share* says how many
mistakes were handed down. The *evidence* says how much better a common origin explains the agreement than no common origin. Two
programs are **tied** if the evidence is at least 1,000 : 1 and the share is clearly above 10% (low end of its 95% interval, from
a bootstrap: we draw the kinds of questions again 1,000 times). The tool prints the evidence as a power of ten, so 3.0 is the limit.
We fixed this rule before the first counted run. It is one file of 138 lines: [kinship.py](same_mistakes/kinship.py).

Take both numbers as scores, not as exact odds: 1,000 : 1 would be right if all questions were independent, and they are not. We
also built 180 programs of which only a part was taken over. Their true share was inside the interval 146 times, and the estimate
was too low.

The rule must not tie programs that have nothing to do with each other. The same AI writes very similar programs: 176 of the
435 pairs of independent programs made exactly the same mistakes wherever both were wrong. The rule tied **0 of 435** (the
closest pair reached 840 : 1). Without the crowd it ties 435, without the habit 85, without the limit for the evidence 176.
Without the limit for the share it ties 4 of 33 pairs of detectors with different origins.

## The mistakes even tell which version was copied

`chardet` guesses the encoding of a text, which means: which bytes stand for which letters. `jschardet` 4 is a JavaScript port of
`chardet` 7. We asked for each of its seven releases: with which version of chardet does it share its mistakes? (We compared
with ten of the 15 published versions and with one state that was never published.)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/versions-dark.svg">
  <img src="docs/versions-light.svg" alt="Shared mistakes of seven releases of jschardet 4 with eleven versions of chardet 7. The first two releases match 7.4, the third 7.6, the last four 7.7.">
</picture>

For three releases from September the mistakes pointed to chardet 7.7, which came out only in October. That looked wrong. Then we
read the public history: the port had been made from a state of chardet that was never published as a version, and this state
answers all 2,592 questions exactly like 7.7.

We also gave the rule 13 released programs that guess encodings ("detectors") and did not tell it who is related. (We had chosen
the rule with these 13 and other texts, so this is a repeat, not a test on new programs.) It tied 0 of 33 pairs with different origins,
but found only 10 of 21 related pairs. It misses everything with a longer way in between: chardet and uchardet, which both
started from the detector in Mozilla's browser
([chardet](https://chardet.readthedocs.io/en/5.2.0/faq.html), [uchardet](https://www.freedesktop.org/wiki/Software/uchardet/); 8 pairs), and chardet 6, whose tables were
[trained again](https://github.com/chardet/chardet/releases/tag/6.0.0) (3 pairs).

Chardet 7 is a rewrite made with Claude, the same AI as in this project, and its origin was
[debated in public](https://lwn.net/Articles/1061534/). The rule does not tie it to chardet 3, 5 or 6, or to uchardet (0 of 24
pairs). That says little, because it does not even see that chardet 6 comes from chardet 5.

## Do simpler ways find it too?

Yes. Each simpler way needs a limit. We take the one of our plan: higher than all 30 independent programs, each compared with the
old one. With it, the simple ways that look at the answers find as many as our rule or more. But the same limit goes wrong when two
new programs are compared with each other, least for the count:

| What is compared | Rewritten from the file | Written from the name | Own new design | Two independent programs | Related detectors ¹ |
|---|---|---|---|---|---|
| same pieces of code, names ignored (method of MOSS) ² | 4 of 30 | 5 of 30 | 0 of 30 | 423 of 435 | not tested |
| same pieces of code (`copydetect`) ² | 4 of 30 | 9 of 30 | 0 of 30 | 375 of 435 | not tested |
| same words in names and strings | 28 of 30 | 21 of 30 | 0 of 30 | 434 of 435 | not tested |
| same answers | 30 of 30 | 26 of 30 | 1 of 30 | 385 of 435 | 8 of 21 |
| same wrong answers | 30 of 30 | 26 of 30 | 1 of 30 | 319 of 435 | 6 of 21 |
| odd mistakes, simply counted | 30 of 30 | 27 of 30 | 2 of 30 | 7 of 435 | 2 of 21 |
| an AI reads both files (Claude Opus 5.6) ³ | 30 of 30 | not tested | not tested | 1 of 15 | not tested |
| **odd mistakes with our rule** | **30 of 30** | **25 of 30** | **0 of 30** | **0 of 435** | **10 of 21** |

¹ Here the limit was picked after we knew the results, so that no pair with different origins is reported.<br>
² [MOSS](https://theory.stanford.edu/~aiken/moss/) and [copydetect](https://github.com/blingenf/copydetect) look for copied code. In
each of the first three columns 15 of the 30 programs have an old program in JavaScript, and these two ways can hardly compare that
with Python.<br>
³ 20 of the 30 rewrites name the old program in a comment, and the AI could read that. It also found the other 10. It was
allowed to run the programs too. It was also asked about 15 pairs of an independent and an old program, with no false alarm.

What this means:

- **You have the old program and ask about one new program?** Take a simple way. Counting the odd mistakes even finds 59 of 60 mixes
  of which only a quarter was taken over, where our rule finds none. But look at the words: one habit can fool the count. That is
  why it reports two of the own designs. One of them only leaves words in *-itis* as they are.
- **You have many programs and do not know who is related?** Then the simple ways need a higher limit. With one that keeps all
  435 pairs apart, the count still finds 30 rewrites and 26 programs from the name (and reports one own design),
  equal answers 30 and 20, equal wrong answers none. It differs in each subject (equal answers: 99.6%
  for plurals, 70.1% for detectors), and you only find it if you know unrelated programs. Our rule needs unrelated programs too, for
  its crowd, but it kept the same limits in both subjects.

This care with habits is needed: two independent programs in our test share 20 odd mistakes, all of one kind (*paralysises*,
*meiosises* ...). We tried six variants of counting. The best one for detectors finds 9 of 21.

## What failed

We wrote down eleven checks with their limits, each before its own measurement ([PLAN.md](PLAN.md)). Seven passed, four failed:

- **"No ties between released programs with different documented sources."** The rule tied `pluralize` to the programs that follow
  Ruby on Rails, although `pluralize` does not name Rails. We looked: 11 of the 49 rules in the first version of `pluralize` are letter
  for letter those of Rails, in the same order (`python collect/rails_rules.py` counts them). Both are free software (MIT).
- **"The last release of jschardet points to chardet 7.4."** It pointed to 7.7. We had not known that the port was updated.
- **"No release of jschardet points to a chardet version that came out later."** Three do. The story is above.
- **"At most one release points to another version than its own README names."** The same three do. Their READMEs still name 7.6.0.

All four times the public history agreed with the mistakes and not with us. The rule has misses of its own: it found 4 of 5
documented pairs of plural programs.

## What it cannot do

- It does not know who copied from whom, or if both follow a third program. It says nothing about licences or about people.
- It needs programs that make mistakes, a list of right answers and other programs for the same job. Our word lists have
  mistakes of their own.
- One habit that runs through many kinds of questions can look like a tie, for example "unknown" whenever a program does not know.
  `--compare` marks a tie if one habit makes more than half of the shared odd mistakes. The mark is a hint to look, not a verdict: in the
  example, chardet 3 and 5 are truly related and get it too.
- Mistakes can also be copied on purpose, by watching a program and never seeing its code. That gives a tie too.
- One kind of old program was rewritten, by one family of models. We do not know if it is the same for others.
- "Written from the name" is memory, not disobedience: the task asked for a function that answers "like the original does". For
  `inflection` it can also be memory of Ruby on Rails, whose rules it follows. The mistakes cannot tell these two apart.

## How the programs were made

120 runs with Claude Opus 5.6, Sonnet 5.6 and Haiku 5.5, 40 each, on 29 December 2026 inside Claude Code. Claude Code gives every
run its own long instructions that we could not switch off or fix. The [task texts](collect/tasks.json), the
[programs](data/plurals/rewrites) and [what each run did](data/plurals/records) are in this repository. Folder paths and names of
the computer were replaced by words such as `<folder>`.

54 of the first 120 runs worked outside their folder, and we broke one more run by mistake. As planned, these 55 do not count
and were repeated. They say the same: 13 of 13, 13 of 13, 0 of 16 and 0 of 13 are tied. The other half of our word list gives the
same table as well.

AI (Claude) wrote the code and the texts of this project. Tested on Windows 11 with Python 3.12, and by GitHub on Windows and Linux with Python 3.10 and 3.13.

## Others before us

- Chess: [sim](https://github.com/FireFather/sim03) and [Dailey, Hair and Watkins](https://doi.org/10.1016/j.entcom.2013.10.002) gave the
  same positions to many chess programs to find clones. That was the first test of descent from the outside that we know.
- Language models: [Bradley](https://arxiv.org/abs/2411.01539) counts identical wrong answers and draws a family tree of models.
  [Model Provenance Testing](https://arxiv.org/abs/2502.00706) and [Stemma](https://arxiv.org/abs/2607.25880) test descent of models.
- AI rewrites: [Launder-Bench](https://arxiv.org/abs/2611.01966) and
  [A Low Similarity Score Does Not Show Independence](https://arxiv.org/abs/2611.07887) look for them in the code, and find it hard.
- AI programs fail in the same places, also from different models: [2607.02808](https://arxiv.org/abs/2607.02808),
  [2606.20158](https://arxiv.org/abs/2606.20158).
- Exams: Holland's K-index (ETS report RR-96-07, 1996) tests if two people have too many identical *wrong* answers.
- Copying seen in the text of programs: MOSS and copydetect (links above), [JPlag](https://github.com/jplag/JPlag).

New here, as far as we found: the idea of the exams used on programs, the habit as a second innocent explanation, and a test on
AI rewrites whose origin we know.

## Files

| | |
|---|---|
| `same_mistakes/` | the method (`kinship.py`, `tree.py`), the measurement (`experiment.py`), the page |
| `data/` | questions, answers, AI programs, records of the runs, `results.json` |
| `collect/` | how the questions were made and the programs asked, with every version and link |
| `tests/` | `uv run pytest`: also computes all numbers again and compares them with this text (two to four minutes) |

`uv run python -m same_mistakes --all` computes all numbers in `data/results.json` from the raw answers (two minutes).

Code: MIT. The word lists are under CC BY-SA 3.0, because one of their sources is ([NOTICE](NOTICE)).
