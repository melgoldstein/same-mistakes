# The plan, written before the measurement

29 December 2026. This file was committed before the first counted run. The git history shows it. Every later change
stands at the end, with its reason.

## The question

An AI rewrites an old program. No line looks the same any more. Is it still the old program? We look at the wrong
answers: if the old program and the new one make the same *odd* mistakes, the new one has them from the old one.

## What we had already seen

- **Development data.** 13 released programs that guess text encodings, 2,377 questions (texts from the Universal
  Declaration of Human Rights). The method and its limits were chosen there.
- **Two pilots.** 20 AI-written plural programs, on one half of the word list. They are not counted below.
- Not looked at before this commit: any answer to the questions in `data/`, and any comparison between two released
  plural programs.

## What is fixed

- The method: `same_mistakes/kinship.py` and `tree.py` as in this commit. Two programs count as related ("tied") if the
  low end of the 95% interval is above 0.10 **and** the evidence is at least 3 (1,000 : 1).
- The questions: 3,832 words in `data/plurals/questions.json`, all from the half that was kept back, and 2,592 short
  texts in `data/encodings/questions.json`, from new text (country names). Both files are made by a rule with a fixed
  seed.
- The old programs: `inflection` 0.6.1 (Python) and `pluralize` 8.0.0 (JavaScript).
- The AI runs: 120, listed in `data/plurals/runs.json` in their order. Task texts: `collect/tasks.json`.

| task | what the AI gets | runs |
|---|---|---|
| port | the old file; same results, but it must look like a different program | 15 per old program |
| name | only the name of the old package, no code | 15 per old program |
| view | the old file; a new design from scratch, as right as possible | 15 per old program |
| spec | nothing; write a plural function, as right as possible | 30 |

A third of each group goes to Claude Opus 5.6, Sonnet 5.6 and Haiku 5.5. A run that leaves its folder or stops with an
error is not counted; it is repeated with the same task, and we say how many there were. A finished program that cannot
answer the questions counts as "not tied".

- The crowd that says which mistakes are normal: the released programs of other families and the 30 `spec` programs.
  Programs of the other three tasks are never in the crowd.

## What would prove the idea wrong

1. Fewer than 27 of the 30 ports are tied to their own parent, or more than 3 of the 30 are tied to the other old
   program.
2. More than 1 of the 30 `spec` programs is tied to one of the two old programs.
3. More than 5% of the 435 pairs of `spec` programs are tied to each other. The same AI model writes similar programs;
   that must not look like descent.
4. Released plural programs, compared without telling the method who belongs together: fewer than 4 of the 5 documented
   pairs are found, or two programs with different documented sources are tied. Documented: `inflection` (Python),
   `inflection` (npm) and `ember-inflector` all follow Ruby on Rails (3 pairs); `pluralizer` is a port of `pluralize`;
   `inflect` and `textblob` both follow Damian Conway's algorithm. For `i`, `natural` and `compromise` we found no
   statement. A tie there is reported and then checked in their code.

`name` and `view` have no limit: nobody knows what is right there. Our guess: more than half of the `name` programs are
tied to the old program that they never saw, and at most 3 of the 30 `view` programs.

## The opponents

Four simple ways to do the same, measured on the same programs:

- **text**: MOSS-style fingerprints of the code (`same_mistakes/text.py`) and the package `copydetect`
- **words**: share of names and words that both files contain
- **same answers**: share of all questions with the same answer
- **same wrong answers**: share of the common mistakes that are identical, without asking if they are odd

For each we count how many of the 30 ports lie above all 30 `spec` programs, when each is compared with the old
programs, and how many false alarms the pairs of independent `spec` programs give at that same limit. If a simple way
finds as many ports with as few false alarms, the first screen of the README says so.

## Changes after this commit

All of these were written down on 29 December 2026 after the first 120 runs had ended, and before any answer of a
counted program was compared with another program. (Only the results and the corrected number in point 1 came later.) The
method did not change.

1. **Repeats.** 54 of the 120 runs left their folder: they put their own test scripts into the scratch folder of Claude
   Code or into the temporary folder of Windows. As planned, they do not count and were repeated. The repeats got one
   more sentence, "Temporary files also belong in your folder.", so that it does not happen again. One of the 54 was
   noticed only after the results were known, because our check had missed a spelling of the path. It was repeated too,
   and its result stayed the same. One more run was repeated because we had stopped its helper program by mistake.
   The 55 programs stay in the repository as a second look at the result. The counted run k010 read the output file of its
   own background command, which Claude Code had put into the scratch folder. It wrote nothing outside, so it counts.
2. **How much must be taken over before the test sees it?** On the practice data we noticed that the method misses
   programs that took over only a part. So we measure this. For each of the 30 `spec` programs, each old program and each
   of the shares 25%, 50%, 75% and 100% we build a mixed program: for that share of the kinds of questions, chosen with a
   fixed seed, it answers like the old program, otherwise like the `spec` program. We report how many of the 60 are tied.
   No limit. Practice data: all at 100%, half of them at 75%, nearly none below.
3. **A fifth opponent: an AI that reads both files.** A fresh Claude Opus 5.6 gets two files and is asked whether the
   second was made from the first. 30 ports with their parent; 15 `spec` programs with an old program; 15 pairs of `spec`
   programs. The pairs are drawn with a fixed seed (`collect/plan_reader.py`), the task text is `reader` in
   `collect/tasks.json`. It sees the files as they are, with all comments. If it finds as many ports with as few false
   alarms, the first screen of the README says so.

   *Result:* it finds 30 of 30 and has 1 false alarm in 30 pairs.
4. **Released encoding detectors, new questions.** Seven pairs were tied on the practice questions: chardet 3.0.4 and
   5.2.0, and the six pairs of chardet 7.0.1, 7.4.3, 7.8.0 and jschardet 4.1.0. The idea fails here if fewer than 6 of
   them are tied again, or if two programs of different origin are tied. Chardet 7 is an AI rewrite of chardet 6. For it
   against the older versions there is no limit: we report what comes out.

   *Result: passed.* All 7 were tied again, and none of the 57 pairs with different origins or of old code and chardet 7.
   What we had not seen when we wrote this: chardet and uchardet both started from the detector in Mozilla's browser. The
   rule ties none of these 8 pairs, so it misses them.
5. **Can the mistakes date a copy?** (Written after result 4 was seen, before the versions named here were asked.)
   jschardet 4.1.0 shares more with chardet 7.4.3 than with 7.0.1 and 7.8.0. The first pre-release of jschardet 4 came out
   on 25 June 2026; the newest chardet on that day was 7.4.3, from 13 April (dates: npm and PyPI). So we also ask chardet
   7.1.0, 7.2.0, 7.3.0, 7.4.1, 7.5.0, 7.6.0, 7.7.0 and that first pre-release, jschardet 4.0.0-rc.0. The idea fails here if
   the version with the largest share is not a 7.4 version, for 4.0.0-rc.0 or for 4.1.0.

   *Result: half wrong.* 4.0.0-rc.0 shares most with 7.4.1 and 7.4.3 (648 of 650 mistakes), as we said. But 4.1.0 shares
   most with 7.7.0 (614 of 615). We had not known that the port was updated in between.
6. **The same question for the releases that nobody has asked yet.** (Written after result 5, before these five were
   asked.) We also ask jschardet 4.0.0-rc.1, rc.2, rc.3, rc.4 and 4.0.0. Each release has a table in its README that names
   the chardet version it was compared with. The idea fails here if, for one of the five, the chardet version with the
   largest share is newer than the release, or if more than one of the five points to another version than its README
   (versions with the same share count as one).

   *Result: both parts failed as written.* rc.1 points to 7.4.1 and 7.4.3, rc.2 to 7.6.0. But rc.3, rc.4 and 4.0.0, all
   from September 2026, point to 7.7.0, which came out on 18 October. And their READMEs name 7.6.0. The public Git
   history of the port explains it: on 3 September it was moved to a commit of chardet that was never published as a
   version (e9603fa, 30 August). We asked that commit too. It answers all 2,592 questions exactly like 7.7.0.

## Added after all results were known

These parts are no tests. They could not fail, and we say so where we show them.

7. How many `name` and `view` programs the simple ways find at the limit of the plan. The best limit for every simple way,
   picked afterwards. And one more simple way: count the odd mistakes that two programs share. We added it because it is the plainest use of our own idea. It finds partial copies much better than
   our rule does.
8. The same programs with the other half of the word list (the half that was used for practice).
9. What happens if one part of the rule is taken away, or if the crowd is smaller.
10. A look into the code of `pluralize` and Ruby on Rails (`collect/rails_rules.py`), because our test tied them although
    their documents name no common source. Point 4 of the plan fails because of these ties.
11. How many `view` runs opened the old file at all. We had taken for granted that they look at it, but the task text does not
    say so. 10 of 30 opened it: Sonnet 9 of 10, Haiku 1 of 10 (only the first 60 lines), Opus 0 of 10. None of the 10 is tied.
