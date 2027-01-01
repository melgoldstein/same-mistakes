"""Builds the page: one HTML file with the pictures, the numbers and the limits. It works offline.

The words stand in template.html. A place such as [[ties.name.own]] there gets that number from the results.
"""
import json
import re
from html import escape
from itertools import combinations
from pathlib import Path
from types import SimpleNamespace

from . import draw
from .experiment import ODD, PARENTS, README_NAMES, TASKS, Experiment, programs, read
from .tree import dendrogram

MODELS = {"opus": "Claude Opus 5.6", "sonnet": "Claude Sonnet 5.6", "haiku": "Claude Haiku 5.5"}
OLD = {"inflection.py": "inflection 0.6.1 (Python)", "pluralize.js": "pluralize 8.0.0 (JavaScript)"}
GOT = {"port": ("the old file", "same results, but look like a different program"),
       "name": ("only the package name, no code", "write a replacement that answers like the original"),
       "view": ("the old file (10 of 30 opened it)", "an own new design, as right as possible"),
       "spec": ("only the task", "write a plural function, as right as possible")}
HEADINGS = {"port": ("rewritten from the file", "told to look different"), "name": ("written from the name", "no file, no code"),
            "view": ("own new design", "old file in the folder"), "spec": ("written from the task alone", "independent programs")}


def gel(e, old, yours=None):
    """Everything that the main picture needs: which program makes which mistake of the old one."""
    say, wrong = e.answers, e.field.wrong[old]
    others = {i: sum(say[p][i] == say[old][i] for p in e.unrelated) for i in wrong}
    lines = sorted(wrong, key=lambda i: (others[i], e.questions[i]["kind"], i))
    groups = [("old", "", "", [old])]
    if yours:
        groups.append(("yours", "", "tied" if e.paternity(yours)[old].related else "not tied", [yours]))
    for task in TASKS:
        lanes = [r for r, a in e.runs.items() if a["task"] == task and a["parent"] in (old, None)]
        lanes.sort(key=lambda r: -sum(say[r][i] == say[old][i] for i in lines))
        tied = sum(e.paternity(r)[old].related for r in lanes)
        groups.append((*HEADINGS[task], f"{tied} of {len(lanes)} tied", lanes))
    same = {name: [say[name][i] == say[old][i] for i in lines] for *_, lanes in groups for name in lanes}
    picture = draw.Gel(groups, same, sum(others[i] <= ODD for i in lines), len(e.unrelated))
    note = {"countable", "uncountable"}                               # one word source writes these among the plurals
    mistakes = [{"word": e.questions[i]["word"], "right": [w for w in e.questions[i]["right"] if w not in note], "old": say[old][i], "others": others[i],
                 "made": [sum(same[n][k] for n in lanes) for *_, lanes in groups[1:]]} for k, i in enumerate(lines)]
    return picture, {
        "mistakes": mistakes, "strangers": len(e.unrelated), "heads": [f"{g[0]}, {len(g[3])}" for g in groups[1:]],
        "top": picture.TOP, "band": picture.band, "lane": picture.LANE, "x": picture.x,
        "about": {n: f"{n}, {MODELS[e.runs[n]['model']]}" if n in e.runs else n for n in same},
        "say": {n: {k: say[n][i] for k, i in enumerate(lines) if not same[n][k]} for n in same}}


def table(head, rows, numbers=()):
    """`numbers`: columns that are set to the right."""
    def cells(tag, row):
        return "".join(f'<{tag}{" class=n" if k in numbers else ""}>{c}</{tag}>' for k, c in enumerate(row))
    body = "".join(f"<tr>{cells('td', row)}</tr>" for row in rows)
    return f"<div class=wide><table><thead><tr>{cells('th', head)}</tr></thead><tbody>{body}</tbody></table></div>"


def ties(r):
    rows = [(*GOT[t], row["programs"], f"<b>{row['other' if t == 'spec' else 'own']}</b>") for t, row in r["ties"].items()]
    return table(["What the AI got", "What it had to do", "Programs", "Tied to the old program"], rows, (2, 3))


def simple_ways(r):
    names = {"text, own MOSS": "same pieces of code, names ignored (the method of MOSS)",
             "text, copydetect": "same pieces of code (the package copydetect)", "words": "same words in names and strings",
             "same answers": "same answers", "same wrong answers": "same wrong answers",
             f"odd mistakes, number (at most {ODD})": "odd mistakes, simply counted"}
    detector, rows = r["detectors"]["simple_ways_in_hindsight"], []
    for way, name in names.items():
        plural = r["opponents"][way]["planned"]
        rows.append((name, plural["port"], plural["name"], plural["view"], f"{plural['false_alarms']} of {r['strangers']['pairs']}",
                     detector[way]["related_found"] if way in detector else "not tested"))
    reader = r["reader"]
    rows.append(("an AI reads both files (Claude Opus 5.6)", reader["port"]["said_made_from"], "not tested", "not tested",
                 "{said_made_from} of {pairs}".format(**reader["two spec programs"]), "not tested"))
    rows.append(tuple(f"<b>{x}</b>" for x in ("odd mistakes with our rule", *(r["ties"][t]["own"] for t in ("port", "name", "view")),
                 f"{r['strangers']['tied']} of {r['strangers']['pairs']}", r["detectors"]["related"]["tied"])))
    return table(["What is compared", "Rewritten from the file, of 30", "Written from the name, of 30", "Own new design, of 30",
                  "Two independent programs", f"Related detectors, of {r['detectors']['related']['pairs']}\u00a0*"], rows, (1, 2, 3, 4, 5))


def plan(r):
    """Every check of PLAN.md with its limit, its result, and whether it passed."""
    t, d, s, pairs, dates = r["ties"], r["detectors"], r["released"], r["strangers"], r["dating"]
    five = {f"4.0.0{v}": dates[f"4.0.0{v}"] for v in ("-rc.1", "-rc.2", "-rc.3", "-rc.4", "")}

    def least(limit, of):
        return f"at least {limit} of {of}", lambda x: x >= limit

    def most(limit, of):
        return f"at most {limit} of {of}" if limit else "none", lambda x: x <= limit
    checks = [
        ("Rewrites tied to their own old program", t["port"]["own"], least(27, 30)),
        ("Rewrites tied to the other old program", t["port"]["other"], most(3, 30)),
        ("Independent programs tied to an old one", t["spec"]["other"], most(1, 30)),
        ("Independent programs tied to each other (5%)", pairs["tied"], most(pairs["pairs"] // 20, f"{pairs['pairs']} pairs")),
        ("Released plural programs: documented pairs that are found", s["found"], least(4, len(s["documented"]))),
        ("Released plural programs: ties between different sources", len(s["tied_with_different_documented_sources"]), most(0, 0)),
        ("Encoding detectors: known pairs that are found again", d["known_pairs_found"], least(6, d["known_pairs"])),
        ("Encoding detectors: ties between different origins", d["different_origin"]["tied"] + d["old_code_and_rewrite"]["tied"], most(0, 0)),
        ("First and last copy: closest to version 7.4", sum(bool({"7.4.1", "7.4.3"} & set(dates[v]["closest"])) for v in ("4.0.0-rc.0", "4.1.0")),
         least(2, 2)),
        ("The other five copies: closest to a version that came out later", sum(row["came_out_later"] for row in five.values()), most(0, 5)),
        ("The other five copies: closest to another version than their README names",
         sum(README_NAMES[v] not in row["closest"] for v, row in five.items()), most(1, 5))]
    return table(["Check, fixed before the measurement", "Limit", "Result", ""],
                 [(what, limit, x, "passed" if good(x) else "<b>failed</b>") for what, x, (limit, good) in checks], (2,))


def family_tree(r, about):
    """The dendrogram of the 13 detectors, from the ties in the results."""
    says = {"chardet": "from Mozilla's code", "chardet 7": "the AI rewrite and its port", "uchardet": "from Mozilla's code (uchardet)"}
    origin = {p: says.get(a["family"], "no relative here") for p, a in about.items() if a["subject"] == "encodings"}
    pairs = {pair: SimpleNamespace(share=0, related=False) for pair in combinations(sorted(origin), 2)}
    pairs |= {(a, b): SimpleNamespace(share=k["share"], related=True) for a, b, k in r["detectors"]["ties"]}
    return draw.tree(dendrogram(origin, pairs), origin, "Family tree of 13 encoding detectors")


def dating_picture(r, about, theme=None):
    dates = {p.removeprefix("chardet ").replace("jschardet", "copy"): a["date"] for p, a in about.items()}
    return draw.dating(r["dating"], dates, "Which version of chardet is inside each release of jschardet 4?", theme)


def build(e, r, note, yours=None):
    """The whole page. e: Experiment, r: all results, note: what was computed now, yours: a program to show as well."""
    pictures, data, about = "", {}, programs("encodings", "versions")
    for old in PARENTS:
        picture, data[old] = gel(e, old, yours)
        pictures += f'<div class=gel data-old="{old}">{picture.draw(f"Who makes the mistakes of {OLD[old]}?")}</div>'
    mixes = [(f"{float(s):.0%}", *(f"{m[k]} of {m['programs']}" for k in ("tied", "counted")), f"{m['inherited']:.0%}", f"{m['estimate']:.0%}")
             for s, m in r["mixes"].items()]
    away = [(escape(part), *("{} of {}".format(*pairs) for pairs in row.values())) for part, row in r["taken_away"].items()]
    crowds = [(size, f"{c['tied']} of {c['pairs']}", f"{c['tied_to_old']} of {c['with_old']}") for size, c in r["crowd_size"].items()]
    crowds.append((r["ties"]["spec"]["programs"], f"{r['strangers']['tied']} of {r['strangers']['pairs']}", f"{r['ties']['spec']['other']} of 60"))
    parts = {
        "GEL": pictures, "TIES": ties(r), "WAYS": simple_ways(r), "PLAN": plan(r), "NOTE": escape(note),
        "TREE": family_tree(r, about),
        "DATING": dating_picture(r, about),
        "MIXES": table(["Part taken over", "Found by our rule", "Found by simple counting", "Inherited: truth", "Inherited: our estimate"],
                       mixes, (1, 2, 3, 4)),
        "INSIDE": "{} of {}".format(*(sum(m[k] for s, m in r["mixes"].items() if s != "1.0") for k in ("truth_in_interval", "programs"))),
        "AWAY": table(["Taken away", "Independent AI programs that look related", "Detectors of different origin that look related"], away, (1, 2)),
        "CROWD": table(["AI programs in the crowd", "Independent programs tied to each other", "Independent programs tied to an old one"], crowds, (1, 2)),
        "SWITCH": "".join(f'<button data-old="{o}">{OLD[o]}</button>' for o in PARENTS),
        "LIGHT": draw.css("light"), "DARK": draw.css("dark"), "DATA": json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}
    def fill(place):
        if place[1] in parts:
            return parts[place[1]]
        value = r
        for key in place[1].rstrip("%").split("."):
            value = value[key]
        return f"{value:.1%}" if place[1].endswith("%") else f"{value:,}"

    return re.sub(r"\[\[(.+?)]]", fill, Path(__file__).with_name("template.html").read_text("utf8"))


if __name__ == "__main__":                       # the pictures of the README
    folder, e = Path(__file__).resolve().parent.parent / "docs", Experiment()
    folder.mkdir(exist_ok=True)
    for theme in ("light", "dark"):
        for name, picture in (("mistakes", gel(e, "inflection.py")[0].draw("Who makes the mistakes of inflection 0.6.1?", theme)),
                              ("versions", dating_picture(read("results.json"), programs("encodings", "versions"), theme))):
            (folder / f"{name}-{theme}.svg").write_text(picture + "\n", "utf8", newline="\n")
