"""Draws the two pieces that change with GitHub activity:
assets/wanted.svg (the wanted poster; the bounty is 1,000,000 per contribution this year)
and assets/log.svg (the ship's log: the last 26 weeks of contributions and streaks).

In the GitHub Action it reads the calendar from the GraphQL API with GITHUB_TOKEN.
Locally:  python3 scripts/log.py --from days.json   (a list of [date, count])
"""
import datetime as dt
import json
import os
import random
import sys
import urllib.request

from common import GOLD, INK, INK_SOFT, RED, SERIF, avatar_uri, e, label, paper, save, svg

USER = "mishal636"
WEEKS = 26
LEVELS = ["#e2c78f", "#c9a15f", "#a5702f", "#7a4a1c", "#4a2a0e"]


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


def plural(n, word):
    return f"{n} {word}" + ("s" if n != 1 else "")


def wanted(total):
    W, H = 1000, 560
    bounty = f"{total * 1_000_000:,}"
    uri = avatar_uri()
    rnd = random.Random(9)
    stars = "".join(f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, 300):.0f}" r="{rnd.choice([0.6, 0.9, 1.2])}" fill="#fff" opacity="{rnd.uniform(0.2, 0.7):.2f}"/>'
                    for _ in range(70))
    waves = "".join(
        f'<path fill="{c}" d="M0,{y} q62,-{a} 125,0 t125,0 t125,0 t125,0 t125,0 t125,0 t125,0 t125,0 t125,0 V{H} H0Z">'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;-125 0" dur="{d}s" repeatCount="indefinite"/></path>'
        for y, a, c, d in [(470, 14, "#0d3a5a", 7), (495, 12, "#0a2f4a", 5), (520, 10, "#072338", 4)])
    px, py, pw, ph = 80, 28, 330, 500
    poster = [f'<g transform="rotate(-2 {px + pw/2} {py + ph/2})">',
              f'<rect x="{px+6}" y="{py+8}" width="{pw}" height="{ph}" fill="#000" opacity="0.35"/>',
              wanted_poster(px, py, pw, ph, uri, bounty),
              '</g>',
              f'<circle cx="{px + pw/2 + 6}" cy="{py + 12}" r="7" fill="{RED}"/><circle cx="{px + pw/2 + 4}" cy="{py + 10}" r="2.5" fill="#fff" opacity="0.6"/>']
    tx = 470
    lines = [
        label(tx, 92, "CAPTAIN'S LOG", GOLD, 13),
        f'<text x="{tx}" y="146" font-family="{SERIF}" font-size="42" font-weight="800" fill="#f6e7c1">Mishal Mohammed</text>',
        f'<text x="{tx}" y="180" font-family="{SERIF}" font-size="18" font-style="italic" fill="#f6e7c1" fill-opacity="0.85">Cybersecurity student, University of Wollongong in Dubai</text>',
        label(tx, 232, "WANTED FOR", GOLD, 12),
    ]
    crimes = ["Finding the holes in websites and networks", "Building the thing that closes them",
              "Trust VerifEye, a browser extension that spots scams"]
    for k, c in enumerate(crimes):
        y = 264 + k * 30
        lines.append(f'<path d="M{tx+2},{y-5} l6,-6 l6,6 l-6,6z" fill="{GOLD}"/>'
                     f'<text x="{tx + 24}" y="{y}" font-family="{SERIF}" font-size="17" fill="#f6e7c1">{e(c)}</text>')
    lines.append(f'<text x="{tx}" y="384" font-family="{SERIF}" font-size="15" fill="#f6e7c1" fill-opacity="0.75">'
                 f'Last seen in Dubai · graduating 2027 · {plural(total, "contribution")} this year</text>')
    lines.append(f'<text x="{tx}" y="414" font-family="{SERIF}" font-size="14" font-style="italic" fill="{GOLD}">The bounty rises with every contribution.</text>')
    moon = (f'<circle cx="{W-90}" cy="80" r="30" fill="#f6e7c1" opacity="0.9"/><circle cx="{W-78}" cy="72" r="28" fill="#0b2238"/>')
    body = ['<defs><linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1a2e"/>'
            '<stop offset="1" stop-color="#0f3352"/></linearGradient></defs>',
            f'<rect width="{W}" height="{H}" rx="14" fill="url(#night)"/>', stars, moon,
            f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath><g clip-path="url(#frame)">{waves}</g>',
            *poster, *lines]
    save("wanted.svg", svg(W, H, f"Wanted poster: Mishal, bounty {bounty}. Cybersecurity student at the University of Wollongong in Dubai.", "".join(body)))


def wanted_poster(px, py, pw, ph, uri, bounty):
    """A wanted poster laid out the way the anime lays them out: a huge WANTED, a wide photo,
    DEAD OR ALIVE, the name, then the bounty with the berry sign and a trailing dash."""
    m = 24                      # side margin
    iw = pw - 2 * m             # inner width
    cx = px + pw / 2
    cond = 'font-family="Georgia,\'Times New Roman\',Times,serif" font-weight="900" fill="#3a2a1a" lengthAdjust="spacingAndGlyphs"'
    rnd = random.Random(11)
    stains = "".join(
        f'<ellipse cx="{px + rnd.uniform(0, pw):.0f}" cy="{py + rnd.uniform(0, ph):.0f}" rx="{rnd.uniform(20, 60):.0f}" ry="{rnd.uniform(14, 40):.0f}" '
        f'fill="#8a5a2b" opacity="{rnd.uniform(0.04, 0.09):.2f}"/>' for _ in range(9))
    photo_y, photo_h = py + 92, 210
    fine = ["This pirate breaks into websites and networks to find the holes before",
            "anyone else does, then builds the fixes that close them. Approach with",
            "an internship offer. Reports of scam sites should be sent to Trust VerifEye."]
    # berry sign: a B with two strokes through it
    by = py + 434
    berry = (f'<text x="{px + m}" y="{by}" font-size="40" {cond}>B</text>'
             f'<rect x="{px + m + 8}" y="{by - 36}" width="3" height="42" fill="#3a2a1a"/>'
             f'<rect x="{px + m + 16}" y="{by - 36}" width="3" height="42" fill="#3a2a1a"/>')
    return "".join([
        paper(px, py, pw, ph, "w", seed=5, rx=2, border=False),
        f'<g clip-path="url(#pclip)">{stains}</g><clipPath id="pclip"><rect x="{px}" y="{py}" width="{pw}" height="{ph}"/></clipPath>',
        f'<text x="{px + m - 2}" y="{py + 80}" textLength="{iw + 4}" font-size="78" {cond}>WANTED</text>',
        f'<rect x="{px + m}" y="{photo_y}" width="{iw}" height="{photo_h}" fill="#2a1d10"/>',
        f'<clipPath id="ph"><rect x="{px + m + 3}" y="{photo_y + 3}" width="{iw - 6}" height="{photo_h - 6}"/></clipPath>',
        f'<image href="{uri}" xlink:href="{uri}" x="{px + m + 3}" y="{photo_y + 3}" width="{iw - 6}" height="{photo_h - 6}" '
        f'preserveAspectRatio="xMidYMid slice" clip-path="url(#ph)"/>',
        f'<rect x="{px + m + 3}" y="{photo_y + 3}" width="{iw - 6}" height="{photo_h - 6}" fill="#b98a4a" opacity="0.14"/>',
        f'<text x="{px + m + 18}" y="{photo_y + photo_h + 34}" textLength="{iw - 36}" font-size="28" {cond}>DEAD OR ALIVE</text>',
        f'<text x="{px + m}" y="{photo_y + photo_h + 82}" textLength="{iw}" font-size="48" {cond}>MISHAL</text>',
        berry,
        f'<text x="{px + m + 34}" y="{by}" textLength="{iw - 34}" font-size="36" {cond}>{bounty}-</text>',
        *[f'<text x="{px + m}" y="{py + ph - 36 + k*8}" font-family="Georgia,serif" font-size="6" fill="#5a4630">{e(t)}</text>' for k, t in enumerate(fine)],
        f'<text x="{px + pw - m}" y="{py + ph - 14}" text-anchor="end" font-family="Georgia,serif" font-size="14" font-weight="900" '
        f'letter-spacing="1" fill="#3a2a1a">BLUE TEAM</text>',
    ])


def ship_log(days):
    total = sum(c for _, c in days)
    current, longest = streaks(days)
    last = dt.date.fromisoformat(days[-1][0])
    end = last + dt.timedelta(days=(5 - last.weekday()) % 7)  # the Saturday ending that week
    start = end - dt.timedelta(days=WEEKS * 7 - 1)
    by_date = dict(days)
    shown = [by_date.get((start + dt.timedelta(days=k)).isoformat(), 0) for k in range(WEEKS * 7)]
    top = max(shown) or 1

    W, H = 1000, 300
    cell, gap = 16, 4
    x0, y0 = 40, 80
    cells = []
    for k in range(WEEKS * 7):
        day = start + dt.timedelta(days=k)
        if day > last:
            continue
        col, row = divmod(k, 7)
        c = shown[k]
        lvl = 0 if c == 0 else min(4, 1 + int(3 * c / top))
        fill = RED if day == last and c else LEVELS[lvl]
        stroke = ' stroke="#a5702f" stroke-opacity="0.35"' if lvl == 0 else ""
        cells.append(f'<rect x="{x0 + col*(cell+gap)}" y="{y0 + row*(cell+gap)}" width="{cell}" height="{cell}" rx="3" fill="{fill}"{stroke}/>')
    sx = x0 + WEEKS * (cell + gap) + 48

    def stat(y, name, value):
        return (label(sx, y, name, INK_SOFT, 11)
                + f'<text x="{sx}" y="{y+30}" font-family="{SERIF}" font-size="26" font-weight="900" fill="{INK}">{e(value)}</text>')

    body = [paper(0, 0, W, H, "l", seed=12), label(40, 52, f"SHIP'S LOG · {WEEKS} WEEKS"),
            f'<text x="{W-40}" y="52" text-anchor="end" font-family="{SERIF}" font-size="13" font-style="italic" fill="{INK_SOFT}">updated {last.isoformat()}</text>',
            *cells,
            stat(100, "DAYS AT SEA", plural(current, "day")),
            stat(164, "LONGEST VOYAGE", plural(longest, "day")),
            stat(228, "CONTRIBUTIONS THIS YEAR", f"{total:,}")]
    save("log.svg", svg(W, H, f"Ship's log: {total} contributions in the last year, a {current}-day streak now, longest {longest} days",
                        "".join(body)))
    return total


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--from":
        with open(sys.argv[2]) as f:
            days = [tuple(d) for d in json.load(f)]
    else:
        days = fetch()
    days.sort()
    total = ship_log(days)
    wanted(total)
    print("bounty", total * 1_000_000)
