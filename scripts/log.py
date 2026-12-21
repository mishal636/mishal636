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
    px, py, pw, ph = 76, 30, 360, 480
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
    """A wanted poster laid out like the ones in the anime: a heavy frame, a huge WANTED, a wide photo,
    DEAD OR ALIVE between scroll flourishes, the name, the bounty with the berry sign, fine print and
    the issuer at the foot."""
    ink = "#4b3b2f"
    font = 'font-family="Georgia,\'Times New Roman\',Times,serif" fill="#4b3b2f" lengthAdjust="spacingAndGlyphs"'
    f = 12                                    # frame thickness
    x0, y0, x1, y1 = px + f, py + f, px + pw - f, py + ph - f
    iw = x1 - x0
    m = iw * 0.08
    at = lambda t: py + ph * t
    rnd = random.Random(11)
    mottle = "".join(
        f'<ellipse cx="{px + rnd.uniform(0, pw):.0f}" cy="{py + rnd.uniform(0, ph):.0f}" rx="{rnd.uniform(25, 70):.0f}" ry="{rnd.uniform(18, 50):.0f}" '
        f'fill="#7a6a55" opacity="{rnd.uniform(0.04, 0.08):.2f}"/>' for _ in range(14))
    defs = ('<defs><filter id="pgrain" x="0" y="0" width="100%" height="100%">'
            '<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="4" result="n"/>'
            '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0.3  0 0 0 0 0.25  0 0 0 0 0.18  0 0 0 0.5 -0.15"/>'
            '<feComposite in2="SourceGraphic" operator="in"/></filter>'
            f'<clipPath id="pin"><rect x="{x0}" y="{y0}" width="{iw}" height="{y1 - y0}"/></clipPath></defs>')
    photo_x, photo_w = x0 + m * 0.6, iw - m * 1.2
    photo_y, photo_h = at(0.205), ph * 0.385

    def scroll(x, top, bottom, side):
        """A tall curly bracket flourish; side is -1 for the left one, 1 for the right."""
        mid = (top + bottom) / 2
        d = side * 7
        return (f'<path d="M{x + d},{top} q{-d},0 {-d},10 V{mid - 10} q0,8 {-d},10 q{d},2 {d},10 V{bottom - 10} q0,10 {d},10" '
                f'fill="none" stroke="{ink}" stroke-width="2"/>'
                f'<circle cx="{x + d}" cy="{top}" r="2.4" fill="{ink}"/><circle cx="{x + d}" cy="{bottom}" r="2.4" fill="{ink}"/>')

    by = at(0.835)
    bx = x0 + m * 1.1
    berry = (f'<text x="{bx}" y="{by}" font-size="24" {font} font-weight="700">B</text>'
             f'<rect x="{bx + 5.2}" y="{by - 22}" width="1.8" height="26" fill="{ink}"/>'
             f'<rect x="{bx + 9.6}" y="{by - 22}" width="1.8" height="26" fill="{ink}"/>')
    fine = ["THIS PIRATE BREAKS INTO WEBSITES AND NETWORKS TO FIND THE HOLES",
            "BEFORE ANYONE ELSE DOES, THEN BUILDS THE FIXES THAT CLOSE THEM.",
            "APPROACH WITH AN INTERNSHIP OFFER. REPORT SCAM SITES TO",
            "TRUST VERIFEYE. LAST SEEN IN DUBAI."]
    return "".join([
        defs,
        f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="#4e3d30"/>',
        f'<rect x="{x0}" y="{y0}" width="{iw}" height="{y1 - y0}" fill="#e6dccb"/>',
        f'<g clip-path="url(#pin)">{mottle}<rect x="{x0}" y="{y0}" width="{iw}" height="{y1 - y0}" fill="#000" filter="url(#pgrain)"/></g>',
        f'<rect x="{x0 + 3}" y="{y0 + 3}" width="{iw - 6}" height="{y1 - y0 - 6}" fill="none" stroke="{ink}" stroke-width="1.2"/>',
        f'<text x="{x0 + m * 0.5}" y="{at(0.18)}" textLength="{iw - m}" font-size="74" font-weight="700" {font}>WANTED</text>',
        f'<rect x="{photo_x - 2}" y="{photo_y - 2}" width="{photo_w + 4}" height="{photo_h + 4}" fill="{ink}"/>',
        f'<clipPath id="ph"><rect x="{photo_x}" y="{photo_y}" width="{photo_w}" height="{photo_h}"/></clipPath>',
        f'<image href="{uri}" xlink:href="{uri}" x="{photo_x}" y="{photo_y}" width="{photo_w}" height="{photo_h}" '
        f'preserveAspectRatio="xMidYMid slice" clip-path="url(#ph)"/>',
        scroll(x0 + m * 0.35, at(0.645), at(0.85), -1),
        scroll(x1 - m * 0.35, at(0.645), at(0.85), 1),
        f'<text x="{x0 + m * 1.1}" y="{at(0.685)}" textLength="{iw - m * 2.2}" font-size="25" letter-spacing="4" {font}>DEAD OR ALIVE</text>',
        f'<text x="{x0 + m * 1.1}" y="{at(0.775)}" textLength="{iw - m * 2.2}" font-size="38" font-weight="700" {font}>MISHAL·MOHAMMED</text>',
        berry,
        f'<text x="{bx + 22}" y="{by}" textLength="{iw - m * 2.2 - 22}" font-size="23" letter-spacing="2" {font}>{bounty}—</text>',
        *[f'<text x="{x0 + m * 0.6}" y="{at(0.872) + k * 7:.1f}" textLength="{iw * 0.52:.0f}" font-size="5.4" {font}>{e(t)}</text>'
          for k, t in enumerate(fine)],
        f'<text x="{x1 - m * 0.6}" y="{at(0.935)}" text-anchor="end" font-size="25" font-weight="700" {font}>MARINE</text>',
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
