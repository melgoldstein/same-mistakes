"""Draws the three pictures as SVG text. The page shows all of them, docs/ has two of them for the README."""
from html import escape

COLOURS = {                         # role: light, dark
    "ground": ("#ffffff", "#191919"), "ink": ("#191919", "#efefef"), "soft": ("#666666", "#9c9c9c"),
    "lane": ("#f0f1f3", "#242629"), "line": ("#d5d8dc", "#3b3f44"), "common": ("#aab1b9", "#646b73"),
    "odd": ("#257de0", "#338ced"), "mark": ("#f47230", "#e76624"),
}
RAMP = {"light": ["#eef5fe", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#1b64be"],
        "dark": ["#20262d", "#0e3d7e", "#0f4a96", "#1757ac", "#2370cd", "#84b9f3"]}
FONT = "system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"


def css(theme):
    """The colours as style rules. The page has both sets, a file for the README has one."""
    k = ["light", "dark"].index(theme)
    rules = [f".{role}{{fill:{both[k]}}}" for role, both in COLOURS.items()]
    rules += [f".r{i}{{fill:{c}}}" for i, c in enumerate(RAMP[theme])]
    rules += [f".rule{{stroke:{COLOURS['line'][k]};fill:none}}", f".branch{{stroke:{COLOURS['odd'][k]};fill:none}}",
              f".ring{{stroke:{COLOURS['mark'][k]};fill:none}}",
              ".on{fill:#fff}" if theme == "light" else ".on{fill:#0b0b0b}"]
    return "".join(rules)


def svg(width, height, body, title, theme=None):
    """With a theme: a complete file with its own colours and background. Without: a part of the page."""
    inside = f'<style>{css(theme)}</style><rect class="ground" width="{width}" height="{height}"/>' if theme else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
            f'aria-label="{escape(title, True)}" font-family="{escape(FONT, True)}">{inside}{"".join(body)}</svg>')


def text(x, y, words, role="ink", size=13, anchor="start", weight=400):
    return (f'<text x="{x:g}" y="{y:g}" class="{role}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}">{escape(str(words))}</text>')


def bands(x, width, top, band, lit):
    """One path for all lit bands of a lane. Neighbours are joined, so the file stays small."""
    path, start = "", None
    for i, on in enumerate([*lit, False]):
        if on and start is None:
            start = i
        elif not on and start is not None:
            path += f"M{x:g} {top + start * band:.1f}h{width:g}v{(i - start) * band:.1f}h-{width:g}z"
            start = None
    return path


class Gel:
    """The main picture. A column is a program, a line is a mistake of the old program: lit if the program makes it too.

    groups: [(heading, second line, result, [names of the lanes])], the old program is the first group
    same[name][i]: does this program give the same wrong answer to mistake i?
    odd: so many lines at the top are odd ones.   strangers: so many unrelated programs were asked to find that out
    """
    LEFT, TOP, LANE, STEP, GAP, HEIGHT = 128, 50, 9.6, 11.2, 17, 452

    def __init__(self, groups, same, odd, strangers):
        self.groups, self.same, self.odd, self.strangers = groups, same, odd, strangers
        self.lines = len(next(iter(same.values())))
        self.band = self.HEIGHT / self.lines
        self.x, x = {}, self.LEFT
        for group in groups:
            for name in group[3]:
                self.x[name] = round(x, 1)
                x += self.STEP
            x += max(self.GAP, 7.4 * len(group[0]) + 6 - self.STEP * len(group[3]))         # a long heading needs its place
        self.width = round(x - self.GAP - self.STEP + self.LANE) + 6

    def draw(self, title, theme=None):
        middle, bottom = self.TOP + self.odd * self.band, self.TOP + self.HEIGHT
        body = [text(0, self.TOP + 14, f"{self.odd} odd mistakes", weight=650),
                text(0, self.TOP + 31, "at most 2 of", "soft", 12), text(0, self.TOP + 46, f"{self.strangers} unrelated", "soft", 12),
                text(0, self.TOP + 61, "programs make", "soft", 12), text(0, self.TOP + 76, "them", "soft", 12),
                text(0, middle + 17, f"{self.lines - self.odd} common traps", weight=650),
                text(0, middle + 34, "3 or more of", "soft", 12), text(0, middle + 49, "them make these", "soft", 12),
                f'<path class="rule" d="M0 {middle:.1f}H{self.width}"/>']
        for heading, second, result, lanes in self.groups:
            left, right = self.x[lanes[0]], self.x[lanes[-1]] + self.LANE
            body += [text(left, 17, heading, weight=650), text(left, 35, second, "soft", 12),
                     text((left + right) / 2, bottom + 23, result, anchor="middle", weight=650)]
            for name in lanes:
                lit, x = self.same[name], self.x[name]
                body.append(f'<rect class="lane" x="{x:g}" y="{self.TOP}" width="{self.LANE}" height="{self.HEIGHT}"/>'
                            f'<path class="odd" d="{bands(x, self.LANE, self.TOP, self.band, lit[:self.odd])}"/>'
                            f'<path class="common" d="{bands(x, self.LANE, middle, self.band, lit[self.odd:])}"/>')
        return svg(self.width, bottom + 32, body, title, theme)


def dating(result, dates, title, theme=None):
    """Rows: releases of the copy. Columns: versions of the original. Darker: more of the mistakes are the same."""
    left, top, wide, high = 150, 58, 74, 36
    versions = list(next(iter(result.values()))["counts"])
    steps = [0.66, 0.80, 0.90, 0.985, 0.995]
    body = [text(0, 18, "copy", weight=650), text(left, 18, "chardet, the original", weight=650)]
    for c, v in enumerate(versions):
        body += [text(left + c * wide + wide / 2, 38, v.replace("main e9603fa", "not published"), size=12, anchor="middle"),
                 text(left + c * wide + wide / 2, 52, dates.get(v, ""), "soft", 11, "middle")]
    for r, (release, row) in enumerate(result.items()):
        y = top + r * high
        body += [text(0, y + 17, f"jschardet {release}", size=12), text(0, y + 31, dates[f"copy {release}"], "soft", 11)]
        for c, v in enumerate(versions):
            same, both = row["counts"][v]
            level, x = sum(same / both >= s for s in steps), left + c * wide
            body.append(f'<rect class="r{level}" x="{x + 1}" y="{y + 1}" width="{wide - 2}" height="{high - 2}" rx="3"/>'
                        + text(x + wide / 2, y + 22, f"{100 * same / both:.1f}%", "on" if level > 3 else "ink", 12, "middle"))
            if v == row["pinned"]:
                body.append(f'<rect class="ring" x="{x + 2}" y="{y + 2}" width="{wide - 4}" height="{high - 4}" rx="3" '
                            f'stroke-width="3"/>')
    bottom = top + len(result) * high
    body += [f'<rect class="ring" x="{left + 2}" y="{bottom + 12}" width="22" height="14" rx="3" stroke-width="3"/>',
             text(left + 32, bottom + 24, "the version that was really inside, by the public Git history. "
                  "The test did not know it.", "soft", 12)]
    return svg(left + len(versions) * wide + 2, bottom + 36, body, title, theme)


def tree(trees, family, title, theme=None):
    """Family trees with a scale: the further left two branches meet, the fewer mistakes were handed down."""
    left, width, row, body, y = 20, 560, 24, [], 40
    for tick in (0, 0.25, 0.5, 0.75, 1):
        x = left + tick * width
        body += [f'<path class="rule" d="M{x:g} 26V{{bottom}}"/>', text(x, 18, f"{tick:.0%}", "soft", 11, "middle")]

    def branch(node):
        nonlocal y
        if isinstance(node, str):
            y += row
            return y - row, left + width, node
        share, *children = node
        ends = [branch(child) for child in children]
        x = left + share * width
        for at, reach, name in ends:
            body.append(f'<path class="branch" stroke-width="2" d="M{x:.1f} {at:.1f}H{reach:.1f}"/>')
            if name:
                body.append(text(left + width + 10, at + 4, name) + text(left + width + 140, at + 4, family[name], "soft", 12))
        top, low = ends[0][0], ends[-1][0]
        body.append(f'<path class="branch" stroke-width="2" d="M{x:.1f} {top:.1f}V{low:.1f}"/>')
        return (top + low) / 2, x, None

    for node in trees:
        if isinstance(node, str):
            body += [f'<circle class="common" cx="{left + width:g}" cy="{y}" r="4"/>', text(left + width + 10, y + 4, node),
                     text(left + width + 140, y + 4, family[node], "soft", 12)]
            y += row
        else:
            branch(node)
            y += 10
    return svg(left + width + 420, y, [b.replace("{bottom}", str(y - 14)) for b in body], title, theme)
