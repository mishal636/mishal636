"""Draws the two pieces that change with GitHub activity:
assets/wanted.svg (the wanted poster; the bounty is 1,000,000 per contribution this year)
and assets/log.svg (the ship's log: the last 26 weeks of contributions and streaks).

In the GitHub Action it reads the calendar from the GraphQL API with GITHUB_TOKEN.
Locally:  python3 scripts/log.py --from days.json   (a list of [date, count])
"""
import datetime as dt
import json
import math
import os
import random
import re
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


def jag(x0, y0, x1, y1, rnd, levels=5, rough=0.22):
    """Lightning path by midpoint displacement: big bends first, then ever finer zigzags."""
    pts = [(x0, y0), (x1, y1)]
    amp = math.hypot(x1 - x0, y1 - y0) * rough
    for _ in range(levels):
        new = [pts[0]]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            dx, dy = bx - ax, by - ay
            ln = math.hypot(dx, dy) or 1
            off = rnd.uniform(-amp, amp)
            new += [((ax + bx) / 2 - dy / ln * off, (ay + by) / 2 + dx / ln * off), (bx, by)]
        pts = new
        amp *= 0.55
    return pts


def ribbon(pts, w0, w1):
    """A filled outline round the path whose width tapers from w0 to w1, so a bolt is thick at
    its root and dies away to a needle point."""
    n = len(pts)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        px, py = pts[max(i - 1, 0)]
        qx, qy = pts[min(i + 1, n - 1)]
        dx, dy = qx - px, qy - py
        ln = math.hypot(dx, dy) or 1
        w = (w0 + (w1 - w0) * (i / (n - 1)) ** 0.8) / 2
        left.append((x - dy / ln * w, y + dx / ln * w))
        right.append((x + dy / ln * w, y - dx / ln * w))
    ring = left + right[::-1]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in ring) + "Z"


def bolt(x0, y0, a, ln, w0, rnd, depth=0):
    """One bolt and its forks, as a list of tapered outlines."""
    x1, y1 = x0 + ln * math.cos(a), y0 + ln * math.sin(a)
    pts = jag(x0, y0, x1, y1, rnd)
    shapes = [ribbon(pts, w0, 0.6)]
    if depth < 2:
        for _ in range(rnd.randint(1, 3 - depth)):
            i = rnd.randint(len(pts) // 5, len(pts) * 3 // 4)
            t = i / (len(pts) - 1)
            fa = a + rnd.choice([-1, 1]) * rnd.uniform(0.35, 0.9)
            shapes += bolt(*pts[i], fa, ln * (1 - t) * rnd.uniform(0.35, 0.7), max(1.2, w0 * (1 - t) * 0.65), rnd, depth + 1)
    return shapes


def haki(cx, cy, rx, ry, seed=3):
    """Conqueror's haki as the anime draws it: a dark red pressure glow behind the poster and black
    lightning with a red rim tearing outwards from it, thick at the root, jagged, forking and
    tapering to a point. They crackle in bursts. Returns (glow and the bolts that stay faintly lit,
    the flashing bolts) so the caller can layer the log panel between them."""
    rnd = random.Random(seed)
    out = ['<defs><radialGradient id="aura" cx="0.5" cy="0.5" r="0.5">'
           '<stop offset="0" stop-color="#000" stop-opacity="1"/><stop offset="0.4" stop-color="#2a0309" stop-opacity="0.95"/>'
           '<stop offset="0.62" stop-color="#8a1022" stop-opacity="0.6"/><stop offset="0.82" stop-color="#b3142c" stop-opacity="0.22"/><stop offset="1" stop-color="#b3142c" stop-opacity="0"/></radialGradient>'
           '<filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="4"/></filter></defs>',
           f'<ellipse cx="{cx}" cy="{cy}" rx="{rx * 1.75:.0f}" ry="{ry * 1.3:.0f}" fill="url(#aura)">'
           f'<animate attributeName="opacity" values="0.85;1;0.8;1;0.85" dur="3.2s" repeatCount="indefinite"/></ellipse>']

    def draw(shapes):
        d = " ".join(shapes)
        return (f'<path d="{d}" fill="#ff1f3d" stroke="#ff1f3d" stroke-width="6" stroke-linejoin="round" filter="url(#glow)" opacity="0.85"/>'
                f'<path d="{d}" fill="#ff3a4c" stroke="#ff3a4c" stroke-width="2.2" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="#070103"/>')

    bolts, still = [], []
    n = 18
    for k in range(n):
        a = k / n * 2 * math.pi + rnd.uniform(-0.15, 0.15)
        # roots sit just inside the poster's edge, so each bolt tears out from behind it
        x0, y0 = cx + rx * 0.85 * math.cos(a), cy + ry * 0.85 * math.sin(a)
        ln = rnd.uniform(140, 240) if math.cos(a) < -0.3 else rnd.uniform(260, 620) if math.cos(a) > 0.3 else rnd.uniform(150, 300)
        w0 = rnd.choices([4, 7, 11, 15], weights=[3, 4, 3, 2])[0]
        art = draw(bolt(x0, y0, a, ln, w0, rnd))
        # three bursts a cycle; each bolt joins one, flashes twice and fades
        burst = [0.05, 0.38, 0.7][k % 3] + rnd.uniform(0, 0.05)
        flicker = (f'<animate attributeName="opacity" values="0;1;0.2;1;0.6;0;0" '
                   f'keyTimes="0;{burst:.3f};{burst + 0.02:.3f};{burst + 0.04:.3f};{burst + 0.1:.3f};{burst + 0.17:.3f};1" dur="3.6s" repeatCount="indefinite"/>')
        bolts.append(f'<g opacity="0">{flicker}{art}</g>')
        if k % 2 == 0:
            still.append(art)
    # half stay faintly lit so a still screenshot still reads as haki
    out.append(f'<g opacity="0.45">{"".join(still)}</g>')
    return "".join(out), "".join(bolts)


def haki_front(cx, cy, seed=11):
    """A few bolts drawn over the poster, bursting out of the photo as if from the person in it."""
    rnd = random.Random(seed)
    out = []
    for k, (deg, ln, w0) in enumerate([(-140, 230, 9), (-35, 330, 11), (8, 300, 7), (175, 200, 8), (150, 170, 5)]):
        a = math.radians(deg + rnd.uniform(-8, 8))
        x0, y0 = cx + 40 * math.cos(a), cy + 30 * math.sin(a)
        d = " ".join(bolt(x0, y0, a, ln, w0, rnd, depth=1))
        art = (f'<path d="{d}" fill="#ff1f3d" stroke="#ff1f3d" stroke-width="6" stroke-linejoin="round" filter="url(#glow)" opacity="0.9"/>'
               f'<path d="{d}" fill="#ff3a4c" stroke="#ff3a4c" stroke-width="2.2" stroke-linejoin="round"/>'
               f'<path d="{d}" fill="#070103"/>')
        burst = [0.05, 0.38, 0.7][k % 3] + 0.01
        out.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1;0.2;1;0.6;0;0" '
                   f'keyTimes="0;{burst:.3f};{burst + 0.02:.3f};{burst + 0.04:.3f};{burst + 0.1:.3f};{burst + 0.17:.3f};1" dur="3.6s" repeatCount="indefinite"/>{art}</g>')
    # a red flare over the photo when they strike
    out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="120" ry="80" fill="#ff1f3d" opacity="0" filter="url(#glow)">'
               f'<animate attributeName="opacity" values="0;0.25;0;0;0.25;0;0;0.25;0;0" keyTimes="0;0.06;0.14;0.39;0.4;0.48;0.71;0.72;0.8;1" dur="3.6s" repeatCount="indefinite"/></ellipse>')
    return "".join(out)


SEA = "#1d4a78"
SEA_LIGHT = "#5f93c0"
FOAM = "#fbf6ea"


def wave(tx, ty, sx, sy, seed, uid):
    """A great curling wave in the woodblock style, drawn curling right in its own frame
    (base-left at 0,0, up is negative) and placed with translate and scale."""
    rnd = random.Random(seed)
    body = ("M0,0 C20,-120 60,-240 150,-270 C220,-292 290,-262 312,-214 C322,-190 302,-168 282,-178 "
            "C300,-202 268,-234 230,-226 C182,-216 170,-150 210,-90 C250,-30 360,-10 520,0 Z")
    out = [f'<g transform="translate({tx} {ty}) scale({sx} {sy})"><g>'
           f'<animateTransform attributeName="transform" type="rotate" values="0 0 0;3.5 0 0;-1 0 0;0 0 0" keyTimes="0;0.45;0.8;1" '
           f'dur="{5 + seed % 3}s" calcMode="spline" keySplines="0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1" repeatCount="indefinite"/>',
           f'<clipPath id="wc{uid}"><path d="{body}"/></clipPath>',
           f'<path d="{body}" fill="url(#seag)" stroke="#0f2c4a" stroke-width="2.2" stroke-linejoin="round"/>',
           f'<g clip-path="url(#wc{uid})">']
    # pale streaks that follow the water up into the crest
    for k in range(7):
        x0 = 30 + k * 34
        out.append(f'<path d="M{x0},4 C{x0 + 6},-80 {x0 + 30 - k * 2},-160 {120 + k * 22},-{250 - k * 12}" fill="none" '
                   f'stroke="{FOAM}" stroke-opacity="{0.55 - k * 0.05:.2f}" stroke-width="1.6"/>')
    out.append('</g>')

    def bez(p0, p1, p2, p3, t):
        u = 1 - t
        return tuple(u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d for a, b, c, d in zip(p0, p1, p2, p3))

    # foam along the crest: white lumps with an ink outline, then claws dropping off the lip
    crest = [bez((60, -240), (90, -262), (120, -268), (150, -270), t / 6) for t in range(7)]
    crest += [bez((150, -270), (220, -292), (290, -262), (312, -214), t / 10) for t in range(1, 11)]
    for x, y in crest:
        r = rnd.uniform(6, 11)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{FOAM}" stroke="#0f2c4a" stroke-width="1.3"/>')
    for k in range(9):
        x, y = bez((200, -282), (260, -284), (300, -250), (312, -212), k / 8)
        out.append(f'<path d="M{x:.1f},{y:.1f} q{rnd.uniform(6, 12):.1f},{rnd.uniform(4, 10):.1f} {rnd.uniform(4, 9):.1f},{rnd.uniform(14, 22):.1f} '
                   f'q-4,-6 -8,-4" fill="{FOAM}" stroke="#0f2c4a" stroke-width="1.1" stroke-linejoin="round"/>')
    # spray flung off the tip, blinking softly
    for k in range(16):
        x, y = 300 + rnd.uniform(-20, 60), -240 + rnd.uniform(-60, 50)
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(1.6, 3.6):.1f}" fill="{FOAM}" stroke="#0f2c4a" stroke-width="0.8">'
                   f'<animate attributeName="opacity" values="1;0.25;1" dur="{rnd.uniform(2, 4):.1f}s" begin="{rnd.uniform(0, 2):.1f}s" repeatCount="indefinite"/></circle>')
    out.append('</g></g>')
    return f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" dur="5s" repeatCount="indefinite"/>{"".join(out)}</g>'


def ukiyoe(W, H):
    """An original woodblock-print scene: a red dawn band over a cream sky, birds, a snow-capped
    mountain far off, a pine bough hanging into the corner and great waves in the sea."""
    rnd = random.Random(21)
    out = ['<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
           '<stop offset="0" stop-color="#c2412f"/><stop offset="0.09" stop-color="#d9735a"/><stop offset="0.2" stop-color="#ecc9a4"/>'
           '<stop offset="0.45" stop-color="#f1e4c7"/><stop offset="1" stop-color="#e9dcc0"/></linearGradient>'
           f'<linearGradient id="seag" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SEA_LIGHT}"/><stop offset="0.5" stop-color="{SEA}"/><stop offset="1" stop-color="#143656"/></linearGradient>'
           '<linearGradient id="mtn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7d8fa0"/><stop offset="1" stop-color="#a9b6bf"/></linearGradient>'
           '<filter id="woodgrain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9 0.04" numOctaves="2" seed="4"/>'
           '<feColorMatrix values="0 0 0 0 0.35  0 0 0 0 0.22  0 0 0 0 0.1  0 0 0 0.28 -0.1"/></filter></defs>',
           f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
    # a flock of birds drifting across the sky
    birds = "".join(f'<path d="M{x:.0f},{y:.0f} q4,-4 8,0 q4,-4 8,0" fill="none" stroke="#2b2420" stroke-width="1.6" stroke-linecap="round"/>'
                    for x, y in [(640 + rnd.uniform(0, 220), 26 + rnd.uniform(0, 50)) for _ in range(11)])
    out.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;-30 6;0 0" dur="18s" repeatCount="indefinite"/>{birds}</g>')
    # the mountain, far off, with a jagged snow cap
    out.append('<path d="M490,470 L598,442 Q650,404 678,376 L690,370 L702,376 Q730,404 782,442 L890,470 Z" fill="url(#mtn)" stroke="#4d5f70" stroke-width="1.2"/>'
               '<path d="M650,404 Q670,384 678,376 L690,370 L702,376 Q710,384 730,404 L720,410 L712,400 L702,414 L692,402 L682,416 L672,402 L662,412 Z" fill="#fbf6ea" stroke="#4d5f70" stroke-width="1"/>')
    # a low headland on the horizon
    out.append('<path d="M420,470 Q450,450 490,454 Q520,444 556,460 L566,470 Z" fill="#4c6b5a" stroke="#2c4034" stroke-width="1"/>')
    # the sea, with fine ripple lines
    out.append(f'<rect x="0" y="466" width="{W}" height="{H - 466}" fill="url(#seag)"/>')
    ripples = []
    for k in range(14):
        y = 476 + k * 6.5
        x = rnd.uniform(420, 900)
        ripples.append(f'<path d="M{x:.0f},{y:.0f} q10,-3 20,0 t20,0 t20,0" fill="none" stroke="{FOAM}" stroke-opacity="0.55" stroke-width="1"/>')
    out.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;-26 0;0 0" dur="7s" repeatCount="indefinite"/>{"".join(ripples)}</g>')
    # a pine bough hanging into the top right corner
    pine = ['<path d="M1004,-4 Q960,40 930,70 Q900,96 868,104" fill="none" stroke="#4a3221" stroke-width="7" stroke-linecap="round"/>',
            '<path d="M960,40 Q940,30 912,34" fill="none" stroke="#4a3221" stroke-width="4" stroke-linecap="round"/>']
    for x, y, r in [(870, 98, 26), (906, 70, 30), (940, 46, 24), (912, 30, 20), (972, 22, 26), (850, 112, 16)]:
        pine.append(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * 0.42:.0f}" fill="#2f5a3c" stroke="#1c3524" stroke-width="1.2"/>')
        for k in range(6):
            pine.append(f'<path d="M{x - r * 0.8 + k * r * 0.32:.0f},{y + 2} l{rnd.uniform(-3, 3):.0f},-7" stroke="#6f9a6a" stroke-width="1"/>')
    out.append(f'<g>{"".join(pine)}</g>')
    out.append(wave(-70, H + 6, 1.15, 1.25, 7, "l"))
    # a rolling swell along the front: one period is 125 wide, so sliding it by 125 loops seamlessly
    crest = "".join(f" q31,-16 62,-4 q20,8 63,4" for _ in range(11))
    lip = "".join(f'<circle cx="{40 + k * 125}" cy="{H - 34}" r="4" fill="{FOAM}" stroke="#0f2c4a" stroke-width="0.8"/>'
                  f'<circle cx="{50 + k * 125}" cy="{H - 36}" r="3" fill="{FOAM}" stroke="#0f2c4a" stroke-width="0.8"/>' for k in range(11))
    out.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;-125 0" dur="6s" repeatCount="indefinite"/>'
               f'<path d="M0,{H - 30}{crest} V{H + 10} H0Z" fill="{SEA}" stroke="#0f2c4a" stroke-width="1.5"/>'
               f'<path d="M0,{H - 30}{crest}" fill="none" stroke="{FOAM}" stroke-opacity="0.8" stroke-width="2" transform="translate(0 3)"/>{lip}</g>')
    out.append(wave(W + 40, H + 6, -0.95, 0.62, 8, "r"))
    out.append(f'<rect width="{W}" height="{H}" filter="url(#woodgrain)"/>')
    return "".join(out)


def wanted(total):
    W, H = 1000, 560
    bounty = f"{total * 1_000_000:,}"
    uri = avatar_uri()
    px, py, pw, ph = 76, 30, 360, 480
    poster = [f'<g transform="rotate(-2 {px + pw/2} {py + ph/2})">',
              wanted_poster(px, py, pw, ph, uri, bounty),
              '</g>',
              f'<circle cx="{px + pw/2 + 6}" cy="{py + 12}" r="7" fill="{RED}"/><circle cx="{px + pw/2 + 4}" cy="{py + 10}" r="2.5" fill="#fff" opacity="0.6"/>']
    tx = 488
    # the log sits on a paper title block, like the cartouche on a woodblock print
    panel = (f'<rect x="458" y="58" width="486" height="314" rx="4" fill="#1a1410" opacity="0.3" transform="translate(3 4)" filter="url(#soft)"/>'
             f'<rect x="458" y="58" width="486" height="314" rx="4" fill="#f4ead2" stroke="#1a1410" stroke-width="2"/>'
             f'<rect x="466" y="66" width="470" height="298" rx="2" fill="none" stroke="#1a1410" stroke-opacity="0.55" stroke-width="1"/>'
             f'<rect x="458" y="58" width="486" height="314" rx="4" filter="url(#woodgrain)"/>'
             f'<rect x="914" y="74" width="18" height="96" fill="{RED}"/>'
             f'<rect x="917" y="77" width="12" height="90" fill="none" stroke="#f4ead2" stroke-opacity="0.7" stroke-width="0.8"/>')
    lines = [
        panel,
        label(tx, 100, "CAPTAIN'S LOG", RED, 13),
        f'<text x="{tx}" y="146" font-family="{SERIF}" font-size="40" font-weight="800" fill="#1f1610">Mishal Mohammed</text>',
        f'<text x="{tx}" y="174" font-family="{SERIF}" font-size="16.5" font-style="italic" fill="{INK}">Cybersecurity student, University of Wollongong in Dubai</text>',
        f'<line x1="{tx}" y1="194" x2="900" y2="194" stroke="#1a1410" stroke-opacity="0.3" stroke-dasharray="3 4"/>',
        label(tx, 220, "WANTED FOR", RED, 12),
    ]
    crimes = ["Finding the holes in websites and networks", "Building the thing that closes them",
              "Trust VerifEye, a browser extension that spots scams"]
    for k, c in enumerate(crimes):
        y = 248 + k * 26
        lines.append(f'<path d="M{tx+2},{y-5} l5,-5 l5,5 l-5,5z" fill="{RED}"/>'
                     f'<text x="{tx + 20}" y="{y}" font-family="{SERIF}" font-size="16" fill="#1f1610">{e(c)}</text>')
    lines.append(f'<text x="{tx}" y="332" font-family="{SERIF}" font-size="14" fill="{INK}">'
                 f'Last seen in Dubai · graduating 2027 · {plural(total, "contribution")} this year</text>')
    lines.append(f'<text x="{tx}" y="354" font-family="{SERIF}" font-size="13.5" font-style="italic" fill="{RED}">The bounty rises with every contribution.</text>')
    # depth: the log panel stands far back (smaller, soft close shadow, a little haze), the haki crackles
    # in front of it, and the poster is nearest, casting a long blurred shadow
    far = (f'<g transform="translate(701 215) scale(0.84) translate(-701 -215)">{"".join(lines)}'
           f'<rect x="458" y="58" width="486" height="314" rx="4" fill="#e9d8c0" opacity="0.18"/></g>')
    shadow = (f'<defs><filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter></defs>'
              f'<rect x="{px + 18}" y="{py + 22}" width="{pw}" height="{ph}" fill="#120a06" opacity="0.55" filter="url(#soft)" transform="rotate(-2 {px + pw/2} {py + ph/2})"/>')
    glow, bolts = haki(px + pw / 2, py + ph / 2, pw / 2, ph / 2)
    body = [f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath><g clip-path="url(#frame)">{ukiyoe(W, H)}{glow}{far}{bolts}{shadow}</g>',
            f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="none" stroke="#1a1410" stroke-width="3"/>',
            *poster, haki_front(255, 222)]
    save("wanted.svg", svg(W, H, f"Wanted poster: Mishal, bounty {bounty}. Cybersecurity student at the University of Wollongong in Dubai.", "".join(body)))


def wanted_poster(px, py, pw, ph, uri, bounty):
    """A wanted poster laid out like the ones in the anime: a heavy frame, a huge WANTED, a wide photo,
    DEAD OR ALIVE between scroll flourishes, the name, the bounty with the berry sign, fine print and
    the issuer at the foot."""
    ink = INK
    font = f'font-family="Georgia,\'Times New Roman\',Times,serif" fill="{INK}" lengthAdjust="spacingAndGlyphs"'
    f = 12                                    # frame thickness
    x0, y0, x1, y1 = px + f, py + f, px + pw - f, py + ph - f
    iw = x1 - x0
    m = iw * 0.08
    at = lambda t: py + ph * t
    rnd = random.Random(11)
    mottle = "".join(
        f'<ellipse cx="{px + rnd.uniform(0, pw):.0f}" cy="{py + rnd.uniform(0, ph):.0f}" rx="{rnd.uniform(25, 70):.0f}" ry="{rnd.uniform(18, 50):.0f}" '
        f'fill="#8a5a2b" opacity="{rnd.uniform(0.04, 0.09):.2f}"/>' for _ in range(14))
    defs = ('<defs><filter id="pgrain" x="0" y="0" width="100%" height="100%">'
            '<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="4" result="n"/>'
            '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0.35  0 0 0 0 0.22  0 0 0 0 0.08  0 0 0 0.55 -0.12"/>'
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
    torn = torn_outline(px, py, pw, ph)
    return "".join([
        f'<path d="{torn}" transform="translate(6 8)" fill="#000" opacity="0.4"/>',
        f'<clipPath id="torn"><path d="{torn}"/></clipPath><g clip-path="url(#torn)">',
        defs,
        f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="#5a3a1c"/>',
        '<linearGradient id="wpg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6e7c1"/><stop offset="0.55" stop-color="#ecd5a0"/><stop offset="1" stop-color="#dcbd80"/></linearGradient>',
        f'<rect x="{x0}" y="{y0}" width="{iw}" height="{y1 - y0}" fill="url(#wpg)"/>',
        f'<g clip-path="url(#pin)">{mottle}<rect x="{x0}" y="{y0}" width="{iw}" height="{y1 - y0}" fill="#000" filter="url(#pgrain)"/></g>',
        f'<rect x="{x0 + 3}" y="{y0 + 3}" width="{iw - 6}" height="{y1 - y0 - 6}" fill="none" stroke="{ink}" stroke-width="1.2"/>',
        f'<text x="{x0 + m * 0.5}" y="{at(0.18)}" textLength="{iw - m}" font-size="74" font-weight="700" {font}>WANTED</text>',
        f'<rect x="{photo_x - 2}" y="{photo_y - 2}" width="{photo_w + 4}" height="{photo_h + 4}" fill="{ink}"/>',
        f'<clipPath id="ph"><rect x="{photo_x}" y="{photo_y}" width="{photo_w}" height="{photo_h}"/></clipPath>',
        f'<image href="{uri}" xlink:href="{uri}" x="{photo_x}" y="{photo_y}" width="{photo_w}" height="{photo_h}" '
        f'preserveAspectRatio="xMidYMid slice" clip-path="url(#ph)"/>',
        f'<rect x="{photo_x}" y="{photo_y}" width="{photo_w}" height="{photo_h}" fill="#c9a15f" opacity="0.16"/>',
        scroll(x0 + m * 0.35, at(0.645), at(0.85), -1),
        scroll(x1 - m * 0.35, at(0.645), at(0.85), 1),
        f'<text x="{x0 + m * 1.1}" y="{at(0.685)}" textLength="{iw - m * 2.2}" font-size="25" letter-spacing="4" {font}>DEAD OR ALIVE</text>',
        f'<text x="{x0 + m * 1.1}" y="{at(0.775)}" textLength="{iw - m * 2.2}" font-size="38" font-weight="700" {font}>MISHAL·MOHAMMED</text>',
        berry,
        f'<text x="{bx + 22}" y="{by}" textLength="{iw - m * 2.2 - 22}" font-size="23" letter-spacing="2" {font}>{bounty}—</text>',
        *[f'<text x="{x0 + m * 0.6}" y="{at(0.872) + k * 7:.1f}" textLength="{iw * 0.52:.0f}" font-size="5.4" {font}>{e(t)}</text>'
          for k, t in enumerate(fine)],
        f'<text x="{x1 - m * 0.6}" y="{at(0.935)}" text-anchor="end" font-size="25" font-weight="700" {font}>MARINE</text>',
        wear(px, py, pw, ph),
        '</g>',
    ])


def torn_outline(px, py, pw, ph):
    """The poster's edge: ragged all round, a bite torn from the lower right, a nick at the top left."""
    rnd = random.Random(21)
    pts = []

    def edge(x0, y0, x1, y1, n, amp):
        for k in range(n):
            t = k / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            j = rnd.uniform(-amp, amp)
            pts.append((x + (j if x0 == x1 else 0), y + (j if y0 == y1 else 0)))

    edge(px, py, px + pw, py, 40, 1.6)
    edge(px + pw, py, px + pw, py + ph * 0.8, 40, 1.6)
    # torn chunk at the lower right
    pts += [(px + pw - 3, py + ph * 0.83), (px + pw - 14, py + ph * 0.86), (px + pw - 9, py + ph * 0.9),
            (px + pw - 26, py + ph * 0.94), (px + pw - 22, py + ph * 0.97), (px + pw - 40, py + ph)]
    edge(px + pw - 40, py + ph, px, py + ph, 40, 1.6)
    edge(px, py + ph, px, py + 30, 40, 1.6)
    pts += [(px + 6, py + 22), (px + 2, py + 14), (px + 12, py + 6), (px + 18, py + 1)]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"


def wear(px, py, pw, ph):
    """Age on top of everything: fading, water stains, creases, scuffs and a darkened edge."""
    rnd = random.Random(33)
    out = ['<defs><filter id="fade" x="0" y="0" width="100%" height="100%">'
           '<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="4" seed="7" result="n"/>'
           '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0.96  0 0 0 0 0.9  0 0 0 0 0.74  0 0 0 2.6 -1.35"/>'
           '<feComposite in2="SourceGraphic" operator="in"/></filter>'
           '<filter id="scuff" x="0" y="0" width="100%" height="100%">'
           '<feTurbulence type="fractalNoise" baseFrequency="0.6" numOctaves="2" seed="13" result="n"/>'
           '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0.97  0 0 0 0 0.92  0 0 0 0 0.78  0 0 0 3 -2.2"/>'
           '<feComposite in2="SourceGraphic" operator="in"/></filter>'
           '<radialGradient id="burn" cx="0.5" cy="0.5" r="0.72"><stop offset="0.55" stop-color="#3a2410" stop-opacity="0"/>'
           '<stop offset="0.9" stop-color="#3a2410" stop-opacity="0.35"/><stop offset="1" stop-color="#2a1808" stop-opacity="0.7"/></radialGradient></defs>',
           # faded patches and scuffs lift the ink and the photo in places
           f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="#000" filter="url(#fade)" opacity="0.55"/>',
           f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="#000" filter="url(#scuff)" opacity="0.8"/>',
           f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="#8a6a3a" opacity="0.12"/>']
    # water stains: a soft blot with a darker tide line
    for cx, cy, r in [(px + pw * 0.78, py + ph * 0.3, 34), (px + pw * 0.22, py + ph * 0.72, 26), (px + pw * 0.6, py + ph * 0.9, 20)]:
        out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" fill="#7a5a30" opacity="0.08"/>'
                   f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" fill="none" stroke="#6a4a22" stroke-width="1.6" opacity="0.22" '
                   f'stroke-dasharray="{rnd.randint(20, 40)} {rnd.randint(3, 9)}"/>')
    # fold creases: one down the middle, one across, each a light edge beside a dark one
    mx, my = px + pw * 0.5 + 3, py + ph * 0.47
    out.append(f'<path d="M{mx},{py} Q{mx - 2},{my} {mx + 1},{py + ph}" stroke="#2a1808" stroke-opacity="0.22" stroke-width="1.4" fill="none"/>'
               f'<path d="M{mx + 1.6},{py} Q{mx - 0.4},{my} {mx + 2.6},{py + ph}" stroke="#fff8e8" stroke-opacity="0.35" stroke-width="1.2" fill="none"/>'
               f'<path d="M{px},{my} Q{px + pw / 2},{my + 3} {px + pw},{my - 1}" stroke="#2a1808" stroke-opacity="0.2" stroke-width="1.4" fill="none"/>'
               f'<path d="M{px},{my + 1.6} Q{px + pw / 2},{my + 4.6} {px + pw},{my + 0.6}" stroke="#fff8e8" stroke-opacity="0.3" stroke-width="1.2" fill="none"/>')
    # a few scratches and old pin holes
    for _ in range(6):
        x, y = rnd.uniform(px + 20, px + pw - 20), rnd.uniform(py + 20, py + ph - 20)
        out.append(f'<path d="M{x:.0f},{y:.0f} l{rnd.uniform(-30, 30):.0f},{rnd.uniform(-6, 6):.0f}" stroke="#fff8e8" stroke-opacity="0.35" stroke-width="0.8"/>')
    for x, y in [(px + 18, py + ph - 20), (px + pw - 20, py + 22)]:
        out.append(f'<circle cx="{x}" cy="{y}" r="2" fill="#1a1008" opacity="0.7"/><circle cx="{x}" cy="{y}" r="4.5" fill="#6a4a22" opacity="0.15"/>')
    out.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="url(#burn)"/>')
    return "".join(out)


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


def refresh_avatar():
    """Fetch the current GitHub avatar, so a new profile picture reaches the poster on the next run."""
    try:
        req = urllib.request.Request(f"https://avatars.githubusercontent.com/{USER}?s=320", headers={"User-Agent": "profile-readme"})
        with urllib.request.urlopen(req, timeout=20) as r:
            data = r.read()
        if data[:3] == b"\xff\xd8\xff":          # only keep it if it really is a JPEG
            with open(os.path.join(os.path.dirname(__file__), "..", "assets", "avatar.jpg"), "wb") as f:
                f.write(data)
    except OSError as err:
        print("avatar not refreshed:", err)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--from":
        with open(sys.argv[2]) as f:
            days = [tuple(d) for d in json.load(f)]
    else:
        refresh_avatar()
        days = fetch()
    days.sort()
    total = ship_log(days)
    wanted(total)
    print("bounty", total * 1_000_000)
