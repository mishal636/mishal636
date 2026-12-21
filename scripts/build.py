"""Draws the static pirate-themed profile art in assets/:
the treasure map, the island (project) cards, the crew manifest (languages),
the arsenal (tools) and the flag at the bottom.

Edit the data below and run:  python3 scripts/build.py
The wanted poster and the ship's log are drawn by scripts/log.py, which a GitHub Action runs daily.
"""
import math
import random

from common import (GOLD, INK, INK_SOFT, LANG, MONO, RED, SERIF, e, jolly_roger, label, paper, save, seal, svg)

# Share of code across all repos, in bytes, from GitHub's languages API (NOOP left out).
CREW = [("HTML", 28.8, "Shipwright"), ("Python", 22.7, "Navigator"), ("JavaScript", 21.2, "Sniper"),
        ("TypeScript", 20.0, "Helmsman"), ("CSS", 7.2, "Musician")]

# Islands: repo, title, two description lines, main language, files, private
ISLANDS = [
    ("trust-verifeye", "Trust VerifEye", ["The Chrome extension: on-device scam and", "phishing checks, with Gemini for a second look."],
     "JavaScript", 218, True),
    ("setoolkit-phishing-mfa-sim", "Phishing and MFA bypass lab", ["A cloned login page, then a brute-forced one-time", "code on a server with no rate limit. Fixes included."],
     "Markdown", 2, False),
    ("bioshield-network-architecture", "BioShield network", ["A segmented healthcare network: six VLANs, a", "zone-based firewall, a DMZ and an IPsec VPN."],
     "Packet Tracer", 4, False),
    ("internship-portal", "Expolink", ["An internship portal built on Node's own HTTP", "server and MySQL, for students and employers."],
     "HTML", 20, False),
    ("password-hashing-demo", "Password hashing demo", ["Shows what bcrypt does to a password before", "it is stored, with register and login pages."],
     "HTML", 12, False),
    ("password-entropy-checker", "Password entropy checker", ["Estimates how hard a password is to guess by", "working out its entropy in bits."],
     "Python", 3, False),
    ("Library-Management-System-Python-OOP-", "Library management system", ["A console library system in Python OOP: user", "roles, borrowing limits and ISBN checks."],
     "Python", 6, False),
    ("trust-verifeye-site", "Trust VerifEye website", ["The product site and a web link checker. Plain", "HTML, CSS and JS, no cookies or trackers."],
     "CSS", 46, True),
    ("rpd-portal", "RPD command terminal", ["A police department dashboard for a FiveM server:", "roster, armory serials and an audit log."],
     "Python", 65, True),
    ("rameirah-approvals", "Rameirah approvals", ["A review site for custom vehicles and gang houses,", "with Discord sign-in, PIN tracking and staff tools."],
     "TypeScript", 76, True),
    ("mishal-portfolio-cybersec", "Portfolio site", ["The source of mishal.work, my portfolio.", "React, TypeScript and Tailwind."],
     "TypeScript", 103, True),
]

BLADES = [
    ("SECURITY", "#5b2a9e", ["Kali Linux", "Burp Suite", "Nmap", "Metasploit", "Wireshark", "Nessus"]),
    ("NETWORKS", "#2a2a2a", ["Packet Tracer", "VLANs", "ACLs", "Firewalls", "IPsec VPN"]),
    ("CODE", "#a3231b", ["Python", "JavaScript", "Node.js", "Java", "C", "C++", "SQL"]),
]


def short_name(t, n=17):
    return t if len(t) <= n else t[:n - 1] + "…"


def ship(scale=1):
    """An original little ship, bow pointing right, centred on 0,0."""
    return (f'<g transform="scale({scale})">'
            f'<path d="M-22,4 L22,4 L15,14 L-16,14Z" fill="#5a3a1c" stroke="#2a1a0a" stroke-width="1"/>'
            f'<line x1="0" y1="4" x2="0" y2="-26" stroke="#2a1a0a" stroke-width="2"/>'
            f'<path d="M-14,-22 Q0,-16 14,-22 L14,0 Q0,4 -14,0Z" fill="#f6e7c1" stroke="#8a6a40" stroke-width="1"/>'
            f'{jolly_roger(0, -11, 0.22, "#2a1a0a")}'
            f'<path d="M0,-26 l10,3 l-10,3z" fill="{RED}"/></g>')


# A hook for each project, written beside its X on the treasure map.
NOTES = {
    "trust-verifeye": "spots scams before you type", "setoolkit-phishing-mfa-sim": "phish, then beat the MFA",
    "bioshield-network-architecture": "six VLANs and a firewall", "internship-portal": "students meet employers",
    "password-hashing-demo": "what bcrypt really does", "password-entropy-checker": "how guessable is it?",
    "Library-Management-System-Python-OOP-": "Python OOP, done right", "trust-verifeye-site": "no cookies, no trackers",
    "rpd-portal": "roster, armory, audit log", "rameirah-approvals": "review queue and PINs",
    "mishal-portfolio-cybersec": "mishal.work",
}
SPOTS = [(round(95 + i * 81), 232 if i % 2 == 0 else 345) for i in range(11)]


def noisy_blob(cx, cy, rx, ry, seed, n=48, rough=0.12):
    rnd = random.Random(seed)
    pts = []
    for k in range(n):
        a = k / n * 2 * math.pi
        f = 1 + rnd.uniform(-rough, rough)
        pts.append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a)))
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"


def x_mark(x, y, s=9):
    return (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -1.5;0 0" dur="2.5s" repeatCount="indefinite"/>'
            f'<path d="M{x-s},{y-s} L{x+s},{y+s} M{x+s},{y-s} L{x-s},{y+s}" stroke="{RED}" stroke-width="4" stroke-linecap="round"/></g>')


def treasure_map():
    W, H = 1000, 500
    rnd = random.Random(5)
    body = [paper(0, 0, W, H, "t", seed=8, rx=10, border=False)]
    # land: one big continent plus a few isles, inked and shaded along the coast
    land = noisy_blob(505, 292, 485, 172, "main", 40, 0.05)
    isles = [noisy_blob(cx, cy, rx, ry, f"isle{k}", 24, 0.22) for k, (cx, cy, rx, ry) in enumerate([(48, 482, 30, 12), (968, 480, 22, 10)])]
    for d in [land, *isles]:
        body.append(f'<path d="{d}" fill="none" stroke="{INK_SOFT}" stroke-opacity="0.3" stroke-width="8"/>'
                    f'<path d="{d}" fill="#d9bc82" fill-opacity="0.55" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>')
    # sea marks, mountains and trees in ink
    for _ in range(24):
        x = rnd.uniform(30, W - 30)
        y = rnd.uniform(92, 108) if rnd.random() < 0.5 else rnd.uniform(478, 492)
        body.append(f'<path d="M{x:.0f},{y:.0f} q5,-4 10,0 q5,4 10,0" fill="none" stroke="{INK_SOFT}" stroke-opacity="0.5" stroke-width="1.2"/>')
    for _ in range(40):
        x, y = rnd.uniform(90, 920), rnd.uniform(272, 318)
        if min(abs(x - sx) for sx, sy in SPOTS) < 26:
            continue
        if rnd.random() < 0.5:
            body.append(f'<path d="M{x-9:.0f},{y:.0f} L{x:.0f},{y-13:.0f} L{x+9:.0f},{y:.0f}" fill="none" stroke="{INK}" stroke-opacity="0.6" stroke-width="1.3"/>'
                        f'<path d="M{x-1:.0f},{y-11:.0f} L{x+3:.0f},{y-5:.0f}" stroke="{INK}" stroke-opacity="0.5"/>')
        else:
            body.append(f'<circle cx="{x:.0f}" cy="{y-8:.0f}" r="5" fill="none" stroke="#3f6b2a" stroke-opacity="0.7" stroke-width="1.3"/>'
                        f'<line x1="{x:.0f}" y1="{y-3:.0f}" x2="{x:.0f}" y2="{y+2:.0f}" stroke="{INK}" stroke-opacity="0.6"/>')
    # the trail: a dotted red line from the landing to the last X, uncovered once as the map loads
    pts = [(40, 300)] + SPOTS
    segs = [f"M{pts[0][0]},{pts[0][1]}"]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        segs.append(f"Q{(x0 + x1)/2 + (y1 - y0) * 0.15:.0f},{(y0 + y1)/2 - (x1 - x0) * 0.15:.0f} {x1},{y1}")
    trail = " ".join(segs)
    body.append(f'<path d="{trail}" fill="none" stroke="{RED}" stroke-opacity="0.75" stroke-width="2.2" stroke-dasharray="2 6" stroke-linecap="round"/>')
    # an X and a hand-written note for each project
    for i, ((x, y), isl) in enumerate(zip(SPOTS, ISLANDS)):
        repo, title, _, lang, files, private = isl
        body.append(x_mark(x, y))
        ny = y - 52 if i % 2 == 0 else y + 30
        meta = f"{files} file{'s' if files != 1 else ''}" + (" · private" if private else "")
        body.append(f'<text x="{x}" y="{ny}" text-anchor="middle" font-family="{SERIF}" font-size="13" font-style="italic" font-weight="700" fill="{INK}">'
                    f'<tspan fill="{RED}">{i+1:02d}</tspan> {e(title if len(title) <= 20 else title[:19] + "…")}</text>'
                    f'<text x="{x}" y="{ny + 15}" text-anchor="middle" font-family="{SERIF}" font-size="11" font-style="italic" fill="{INK_SOFT}">{e(NOTES[repo])}</text>'
                    f'<text x="{x}" y="{ny + 28}" text-anchor="middle" font-family="{SERIF}" font-size="10" fill="{INK_SOFT}" fill-opacity="0.85">{e(meta)}</text>')
    # compass rose in ink
    cx, cy = W - 72, 78
    rose = [f'<circle cx="{cx}" cy="{cy}" r="38" fill="none" stroke="{INK}" stroke-opacity="0.6"/>'
            f'<circle cx="{cx}" cy="{cy}" r="31" fill="none" stroke="{INK}" stroke-opacity="0.35" stroke-dasharray="2 3"/>']
    for k in range(8):
        a = k * math.pi / 4
        ln = 34 if k % 2 == 0 else 20
        x2, y2 = cx + ln * math.sin(a), cy - ln * math.cos(a)
        xl, yl = cx + 5 * math.sin(a + math.pi / 2), cy - 5 * math.cos(a + math.pi / 2)
        xr, yr = cx + 5 * math.sin(a - math.pi / 2), cy - 5 * math.cos(a - math.pi / 2)
        rose.append(f'<path d="M{xl:.1f},{yl:.1f} L{x2:.1f},{y2:.1f} L{xr:.1f},{yr:.1f}Z" fill="{RED if k == 0 else INK}" fill-opacity="{0.9 if k == 0 else 0.55}"/>')
    rose.append(f'<text x="{cx}" y="{cy-42}" text-anchor="middle" font-family="{SERIF}" font-size="12" font-weight="700" fill="{INK}">N</text>')
    body.append("".join(rose))
    # title cartouche, a little ship and a flag mark
    body.append(f'<rect x="28" y="24" width="430" height="58" rx="4" fill="#f6e7c1" fill-opacity="0.6" stroke="{INK}" stroke-width="1.4"/>'
                f'<rect x="33" y="29" width="420" height="48" rx="3" fill="none" stroke="{INK}" stroke-opacity="0.45"/>'
                f'<text x="243" y="54" text-anchor="middle" font-family="{SERIF}" font-size="20" font-weight="800" letter-spacing="3" fill="{INK}">TREASURE MAP</text>'
                f'<text x="243" y="71" text-anchor="middle" font-family="{SERIF}" font-size="12" font-style="italic" fill="{INK_SOFT}">eleven projects buried along the trail · X marks the spot</text>')
    body.append(f'<g><animateTransform attributeName="transform" type="translate" values="560 100;580 97;560 100" dur="6s" repeatCount="indefinite"/>{ship(0.75)}</g>')
    save("treasure.svg", svg(W, H, "Treasure map: a red X for each of my 11 projects, joined by a dotted trail", "".join(body)))


def island_card(i, isl):
    repo, title, desc, lang, files, private = isl
    W, H = 480, 236
    body = [paper(0, 0, W, H, "c", seed=20 + i),
            label(34, 46, f"ISLAND {i+1:02d}"),
            seal(W - 58, 56, 22, lang),
            f'<text x="34" y="86" font-family="{SERIF}" font-size="22" font-weight="800" fill="{INK}">{e(title)}</text>',
            f'<text x="34" y="107" font-family="{MONO}" font-size="12" fill="{INK_SOFT}">{e(repo if len(repo) <= 34 else repo[:31] + "...")}</text>',
            f'<text x="34" y="138" font-family="{SERIF}" font-size="14.5" fill="{INK}">{e(desc[0])}</text>',
            f'<text x="34" y="158" font-family="{SERIF}" font-size="14.5" fill="{INK}">{e(desc[1])}</text>',
            f'<line x1="34" y1="176" x2="{W-34}" y2="176" stroke="{INK_SOFT}" stroke-opacity="0.35" stroke-dasharray="3 4"/>',
            f'<text x="34" y="200" font-family="{SERIF}" font-size="13.5" fill="{INK_SOFT}">'
            f'<tspan font-weight="700" fill="{INK}">{e(lang)}</tspan>   ·   {files} file{"s" if files != 1 else ""}</text>']
    if private:
        body.append(f'<g transform="translate({W-110} 196) rotate(-12)" opacity="0.8">'
                    f'<rect x="-50" y="-17" width="100" height="30" rx="4" fill="none" stroke="{RED}" stroke-width="2.5"/>'
                    f'<text x="0" y="5" text-anchor="middle" font-family="{SERIF}" font-size="16" font-weight="900" letter-spacing="3" fill="{RED}">PRIVATE</text></g>')
    save(f"island-{i+1:02d}.svg", svg(W, H, f"Island {i+1:02d}: {title}" + (" (private)" if private else ""), "".join(body)))


def crew():
    W = 1000
    H = 96 + len(CREW) * 44 + 24
    top = max(p for _, p, _ in CREW)
    body = [paper(0, 0, W, H, "m", seed=31), label(40, 52, "CREW MANIFEST"),
            f'<text x="{W-40}" y="52" text-anchor="end" font-family="{SERIF}" font-size="13" font-style="italic" fill="{INK_SOFT}">my languages, by share of code</text>']
    for k, (lang, pct, role) in enumerate(CREW):
        y = 86 + k * 44
        col = LANG[lang][1]
        w = 520 * pct / top
        body.append(seal(58, y + 12, 14, lang)
                    + f'<text x="84" y="{y+11}" font-family="{SERIF}" font-size="17" font-weight="800" fill="{INK}">{e(lang)}</text>'
                    + f'<text x="84" y="{y+28}" font-family="{SERIF}" font-size="12" font-style="italic" fill="{INK_SOFT}">{e(role)}</text>'
                    + f'<rect x="300" y="{y+5}" width="540" height="14" rx="7" fill="#5a3510" fill-opacity="0.15"/>'
                    + f'<rect x="300" y="{y+5}" width="{w:.0f}" height="14" rx="7" fill="{col}"/>'
                    + f'<text x="{W-44}" y="{y+17}" text-anchor="end" font-family="{SERIF}" font-size="16" font-weight="700" fill="{INK}">{pct:.0f}%</text>')
    save("crew.svg", svg(W, H, "Crew manifest: " + ", ".join(f"{l} {p:.0f}%" for l, p, _ in CREW), "".join(body)))


# Three katana, coloured like the reference set: (hilt wrap, wrap diamonds, blade spine, blade edge, wave pattern)
SWORDS = {
    "SECURITY": ("#5b2a9e", None, "#141018", "#8e44d8", "flame"),
    "NETWORKS": ("#f4f1ea", "#1a1a1a", "#141414", "#f7f7f7", None),
    "CODE": ("#a3231b", "#1a1a1a", "#1b1b1b", "#e8e8f0", ("#5a3fd0", "#8e7cf0")),
}


def blade(x, y, name):
    """A katana lying edge-down, hilt on the left. The whole sword follows one gentle curve (sori),
    the blade keeps an even width and ends in an angled tip (kissaki) with its ridge line."""
    wrap, diamond, spine, edge, wave = SWORDS[name]
    gold, dark = "#c9a227", "#2a1a0a"
    L, curv = 236, 11                    # overall length and how far the tip rises
    hl, gl = 70, 10                      # hilt length, guard + collar length
    bx0 = x + hl + gl                    # where the blade starts
    tip = x + L

    def c(px):                           # the curve every part follows
        t = (px - x) / L
        return y - curv * t * t

    def poly(top, bottom):
        return "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in top + bottom[::-1]) + "Z"

    out = []
    # hilt: a long wrapped grip with a pommel cap
    xs = [x + k * hl / 12 for k in range(13)]
    out.append(f'<path d="{poly([(px, c(px) - 6.5) for px in xs], [(px, c(px) + 6.5) for px in xs])}" fill="{wrap}" stroke="{dark}" stroke-width="0.8"/>')
    if diamond:
        for k in range(7):
            px = x + 7 + k * 9
            out.append(f'<path d="M{px},{c(px+4):.1f} l4,-3.6 l4,3.6 l-4,3.6z" fill="{diamond}"/>')
    else:
        for px in (x + 14, x + hl - 16):
            out.append(f'<path d="{poly([(px, c(px) - 6.5), (px + 5, c(px + 5) - 6.5)], [(px, c(px) + 6.5), (px + 5, c(px + 5) + 6.5)])}" fill="{gold}"/>')
        out.append(f'<circle cx="{x + hl/2}" cy="{c(x + hl/2):.1f}" r="2.3" fill="#f2d14b"/>')
    out.append(f'<rect x="{x - 6}" y="{c(x) - 7:.1f}" width="7" height="14" rx="2.5" fill="{gold}" stroke="{dark}" stroke-width="0.6"/>')
    # guard (tsuba) and collar (habaki)
    gx = x + hl
    out.append(f'<ellipse cx="{gx + 3}" cy="{c(gx + 3):.1f}" rx="4" ry="14" fill="{gold}" stroke="{dark}" stroke-width="0.9"/>'
               f'<rect x="{gx + 7}" y="{c(gx + 7) - 5.5:.1f}" width="{gl - 3}" height="11" fill="{gold}" stroke="{dark}" stroke-width="0.6"/>')
    # blade
    kis = tip - 20                       # where the tip section starts
    xs = [bx0 + k * (kis - bx0) / 30 for k in range(31)]
    half = lambda px: 5.2 - 0.9 * (px - bx0) / (kis - bx0)
    spine_pts = [(px, c(px) - half(px)) for px in xs] + [(tip, c(tip) - half(kis) - 1.5)]
    edge_pts = [(px, c(px) + half(px)) for px in xs]
    # the edge sweeps up to the point in a convex curve
    for k in range(1, 9):
        t = k / 8
        px = kis + (tip - kis) * t
        py = c(kis) + half(kis) - (half(kis) * 2 + 1.5) * (t ** 1.4) - (c(kis) - c(px))
        edge_pts.append((px, py))
    out.append(f'<path d="{poly(spine_pts, edge_pts[:-1])}" fill="{edge}" stroke="#59616b" stroke-width="0.7" stroke-linejoin="round"/>')
    # the dark back of the blade above the ridge line (shinogi)
    ridge = [(px, c(px) - half(px) * 0.15) for px in xs]
    out.append(f'<path d="{poly(spine_pts[:-1], ridge)}" fill="{spine}"/>')
    # the dark back carries on into the tip as a narrowing wedge
    out.append(f'<path d="M{kis:.1f},{c(kis) - half(kis):.1f} L{tip:.1f},{c(tip) - half(kis) - 1.5:.1f} L{kis:.1f},{c(kis) - half(kis) * 0.15:.1f}Z" fill="{spine}"/>')
    out.append(f'<line x1="{kis:.1f}" y1="{c(kis) - half(kis):.1f}" x2="{kis + 2:.1f}" y2="{c(kis) + half(kis):.1f}" stroke="#59616b" stroke-width="0.8"/>')
    if wave == "flame":  # a teal flame band between the black back and the purple edge
        top = [(px, c(px) - half(px) * 0.15) for px in xs[:-2]]
        bot = []
        for k, px in enumerate(xs[:-2]):
            lick = 0.75 if k % 3 == 0 else (0.35 if k % 3 == 1 else 0.55)
            bot.append((px, c(px) + half(px) * lick))
        out.append(f'<path d="{poly(top, bot)}" fill="#26a7b8"/>')
        inner = [(px, c(px) + half(px) * (0.05 if k % 3 == 1 else 0.3)) for k, px in enumerate(xs[:-2])]
        out.append(f'<path d="{poly(top, inner)}" fill="#3ccad6" opacity="0.7"/>')
        out.append(f'<path d="{poly(spine_pts[:-1], ridge)}" fill="{spine}"/>')
    elif wave:  # the temper pattern (hamon) running along the edge side
        c1, c2 = wave
        pts = [f"{px:.1f},{c(px) + half(px) * 0.45 + (1.3 if k % 2 else -1.1):.1f}" for k, px in enumerate(xs[1:-1])]
        out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{c1}" stroke-width="3" stroke-linejoin="round"/>'
                   f'<polyline points="{" ".join(pts)}" fill="none" stroke="{c2}" stroke-width="1.1" stroke-linejoin="round"/>')
    return "".join(out)


def arsenal():
    W = 1000
    rows = []
    y = 104
    for name, col, items in BLADES:
        rows.append(blade(46, y - 6, name))
        rows.append(f'<text x="44" y="{y+22}" font-family="{SERIF}" font-size="13" font-weight="800" letter-spacing="3" fill="{col}">{name}</text>')
        x = 310
        for it in items:
            w = len(it) * 8.0 + 26
            rows.append(f'<rect x="{x:.0f}" y="{y-20}" width="{w:.0f}" height="28" rx="4" fill="#fff8e6" fill-opacity="0.55" stroke="{col}" stroke-opacity="0.7"/>'
                        f'<text x="{x + w/2:.0f}" y="{y-1}" text-anchor="middle" font-family="{SERIF}" font-size="14" fill="{INK}">{e(it)}</text>')
            x += w + 9
        y += 64
    H = y - 10
    body = [paper(0, 0, W, H, "a", seed=41), label(40, 52, "ARSENAL · THREE-BLADE STYLE"),
            f'<text x="{W-40}" y="52" text-anchor="end" font-family="{SERIF}" font-size="13" font-style="italic" fill="{INK_SOFT}">the tools I fight with</text>', *rows]
    save("arsenal.svg", svg(W, H, "Arsenal. " + " ".join(f"{n.title()}: {', '.join(i)}." for n, _, i in BLADES), "".join(body)))


def flag():
    W, H = 1000, 150
    body = ['<defs><linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0f4c73"/>'
            '<stop offset="1" stop-color="#082f4a"/></linearGradient></defs>',
            f'<rect width="{W}" height="{H}" rx="14" fill="url(#sea)"/>',
            f'<line x1="90" y1="18" x2="90" y2="{H-14}" stroke="#2a1a0a" stroke-width="4"/>',
            f'<path fill="#14100c" d="M92,22 Q130,14 168,22 T244,22 L244,96 Q206,88 168,96 T92,96Z"><animate attributeName="d" dur="2.6s" repeatCount="indefinite" '
            f'values="M92,22 Q130,14 168,22 T244,22 L244,96 Q206,88 168,96 T92,96Z;M92,22 Q130,30 168,22 T244,22 L244,96 Q206,104 168,96 T92,96Z;M92,22 Q130,14 168,22 T244,22 L244,96 Q206,88 168,96 T92,96Z"/></path>',
            jolly_roger(168, 59, 0.85),
            f'<text x="300" y="66" font-family="{SERIF}" font-size="28" font-weight="800" fill="#f6e7c1">Looking for a crew to sail with.</text>',
            f'<text x="300" y="98" font-family="{SERIF}" font-size="16" font-style="italic" fill="#f6e7c1" fill-opacity="0.85">'
            f'Open to SOC analyst and penetration testing internships. Graduating 2027.</text>']
    save("flag.svg", svg(W, H, "Looking for a crew: open to SOC analyst and penetration testing internships", "".join(body)))


if __name__ == "__main__":
    treasure_map()
    for i, isl in enumerate(ISLANDS):
        island_card(i, isl)
    crew()
    arsenal()
    flag()
    print("drew", len(ISLANDS), "islands")
