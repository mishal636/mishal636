"""Draws assets/orbit.svg, the contribution log, from the last year of
GitHub contributions.

In the GitHub Action it reads the calendar from the GraphQL API with GITHUB_TOKEN.
Locally:  python3 scripts/orbit.py --from days.json   (a list of [date, count])
"""
import datetime as dt
import json
import os
import sys
import urllib.request

from common import GOLD, INK, MONO, MUTED, e, panel, svg

USER = "mishal636"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEEKS = 26
LEVELS = ["#161d33", "#2b3a7a", "#3f55b8", "#6178e8", "#9aa8ff"]


def fetch():
    query = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
      weeks{contributionDays{date contributionCount}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        data = json.load(r)
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]]


def streaks(days):
    counts = [c for _, c in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    i = len(counts) - 1
    if counts and counts[i] == 0:  # today may not have started yet
        i -= 1
    while i >= 0 and counts[i]:
        current += 1
        i -= 1
    return current, longest


def level(c, top):
    if c == 0:
        return 0
    return min(4, 1 + int(3 * c / max(top, 1)))


def draw(days):
    days = sorted(days)
    total = sum(c for _, c in days)
    current, longest = streaks(days)
    last = dt.date.fromisoformat(days[-1][0])
    # columns are weeks starting Sunday, ending with the week that holds the last day
    end = last + dt.timedelta(days=(5 - last.weekday()) % 7)  # Saturday of that week
    start = end - dt.timedelta(days=WEEKS * 7 - 1)
    by_date = dict(days)
    shown = [by_date.get((start + dt.timedelta(days=k)).isoformat(), 0) for k in range(WEEKS * 7)]
    top = max(shown) or 1

    W, H = 1000, 290
    cell, gap = 16, 4
    x0, y0 = 36, 76
    cells = []
    for k in range(WEEKS * 7):
        day = start + dt.timedelta(days=k)
        if day > last:
            continue
        col, row = divmod(k, 7)
        c = shown[k]
        fill = GOLD if day == last and c else LEVELS[level(c, top)]
        cells.append(f'<rect x="{x0 + col*(cell+gap)}" y="{y0 + row*(cell+gap)}" width="{cell}" height="{cell}" rx="3" fill="{fill}">'
                     f'<title>{day.isoformat()}: {c} contribution{"s" if c != 1 else ""}</title></rect>')
    sx = x0 + WEEKS * (cell + gap) + 50

    def stat(y, label, value):
        return (f'<text x="{sx}" y="{y}" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{MUTED}">{e(label)}</text>'
                f'<text x="{sx}" y="{y+30}" font-family="{MONO}" font-size="26" font-weight="800" fill="{INK}">{e(value)}</text>')

    def days_txt(n):
        return f"{n} day" + ("s" if n != 1 else "")

    body = [panel(W, H, 5, 60, f"ORBIT LOG · {WEEKS} WEEKS"), *cells,
            stat(90, "DAYS IN ORBIT", days_txt(current)),
            stat(156, "LONGEST ORBIT", days_txt(longest)),
            stat(222, "REVOLUTIONS THIS YEAR", f"{total:,}"),
            f'<text x="{x0}" y="{H-22}" font-family="{MONO}" font-size="11" fill="{MUTED}">updated {last.isoformat()}</text>']
    label = f"Orbit log: {total} contributions in the last year, current streak {current} days, longest {longest} days"
    with open(os.path.join(ROOT, "assets", "orbit.svg"), "w") as f:
        f.write(svg(W, H, label, "".join(body)))
    print(label)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--from":
        with open(sys.argv[2]) as f:
            draw([tuple(d) for d in json.load(f)])
    else:
        draw(fetch())
