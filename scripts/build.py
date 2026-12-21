"""Draws the static pirate-themed profile art in assets/:
the treasure map, the island (project) cards, the crew manifest (languages),
the arsenal (tools) and the flag at the bottom.

Edit the data below and run:  python3 scripts/build.py
The wanted poster and the ship's log are drawn by scripts/log.py, which a GitHub Action runs daily.
"""
import math
import random

from common import (GOLD, INK, INK_SOFT, LANG, MONO, RED, SERIF, e, jolly_roger, label, paper, paper_defs, save, seal, svg)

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
# Hand-placed X marks, scattered across the archipelago in trail order, and the chest's own isle.
SPOTS = [(120, 230), (200, 385), (370, 185), (390, 415), (505, 375), (615, 195),
         (690, 330), (815, 245), (745, 445), (865, 425), (935, 300)]
CHEST = (945, 474)
# The islands: centre, radii, outline seed, points, roughness and tilt in degrees.
ISLES = [(160, 300, 118, 145, "west", 30, 0.16, 8), (400, 192, 112, 58, "north", 22, 0.2, -12),
         (440, 400, 125, 66, "south", 24, 0.18, 9), (652, 262, 86, 112, "mid", 24, 0.2, 18),
         (822, 268, 66, 78, "ne", 20, 0.22, -25), (800, 434, 108, 50, "se", 22, 0.2, -6),
         (935, 300, 26, 22, "isle", 14, 0.2, 0), (945, 482, 32, 14, "chest", 16, 0.18, 0),
         (752, 86, 28, 13, "skull", 16, 0.2, 0), (66, 470, 22, 10, "w", 14, 0.2, 0)]


def noisy_blob(cx, cy, rx, ry, seed, n=48, rough=0.12, rot=0):
    rnd = random.Random(seed)
    c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    pts = []
    for k in range(n):
        a = k / n * 2 * math.pi
        f = 1 + rnd.uniform(-rough, rough)
        dx, dy = rx * f * math.cos(a), ry * f * math.sin(a)
        pts.append((cx + dx * c - dy * sn, cy + dx * sn + dy * c))
    # smooth the outline: curve through the midpoints, using each point as the control
    mids = [((pts[k][0] + pts[(k + 1) % n][0]) / 2, (pts[k][1] + pts[(k + 1) % n][1]) / 2) for k in range(n)]
    d = f"M{mids[-1][0]:.1f},{mids[-1][1]:.1f}"
    for k in range(n):
        d += f" Q{pts[k][0]:.1f},{pts[k][1]:.1f} {mids[k][0]:.1f},{mids[k][1]:.1f}"
    return d + "Z"


def torn_rect(x, y, w, h, seed, amp=2.2, n=60):
    """A rectangle with ragged, torn edges."""
    rnd = random.Random(seed)
    pts = []
    for (x0, y0, x1, y1) in [(x, y, x + w, y), (x + w, y, x + w, y + h), (x + w, y + h, x, y + h), (x, y + h, x, y)]:
        for k in range(n):
            t = k / n
            px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            j = rnd.uniform(-amp, amp) + (rnd.uniform(-amp * 2.5, 0) if rnd.random() < 0.05 else 0)
            pts.append((px + (j if x0 == x1 else 0) * (1 if x0 == x else -1), py + (j if y0 == y1 else 0) * (1 if y0 == y else -1)))
    return "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts) + "Z"


def x_mark(x, y, s=9):
    return (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -1.5;0 0" dur="2.5s" repeatCount="indefinite"/>'
            f'<path d="M{x-s+1},{y-s+2} L{x+s+1},{y+s+2} M{x+s+1},{y-s+2} L{x-s+1},{y+s+2}" stroke="#4a0d08" stroke-opacity="0.35" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M{x-s},{y-s} L{x+s},{y+s} M{x+s},{y-s} L{x-s},{y+s}" stroke="{RED}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<path d="M{x-s+2},{y-s+1} L{x+s-1},{y+s-2}" stroke="#d4473a" stroke-width="1.2" stroke-linecap="round"/></g>')


def mountain(x, y, s):
    return (f'<path d="M{x-s},{y} L{x},{y-s*1.3} L{x+s},{y}Z" fill="#cdb27a"/>'
            f'<path d="M{x},{y-s*1.3} L{x+s},{y} L{x+s*0.15},{y}Z" fill="{INK_SOFT}" fill-opacity="0.35"/>'
            f'<path d="M{x-s},{y} L{x},{y-s*1.3} L{x+s},{y}" fill="none" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>'
            f'<path d="M{x-s*0.25},{y-s*0.95} L{x},{y-s*1.3} L{x+s*0.22},{y-s*0.98}" fill="#f6e7c1" fill-opacity="0.8"/>')


def tree(x, y, s=5):
    return (f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y+s*0.9}" stroke="{INK}" stroke-width="1"/>'
            f'<path d="M{x-s},{y+1} L{x},{y-s*1.8} L{x+s},{y+1}Z" fill="#5d7f3e" stroke="{INK}" stroke-width="0.8"/>')


def chest(x, y):
    """A small treasure chest with a glint."""
    return (f'<rect x="{x-13}" y="{y-8}" width="26" height="15" rx="1.5" fill="#7a4a1c" stroke="{INK}"/>'
            f'<path d="M{x-13},{y-8} q13,-12 26,0z" fill="#8d5a26" stroke="{INK}"/>'
            f'<rect x="{x-13}" y="{y-9}" width="26" height="3" fill="{GOLD}"/>'
            f'<rect x="{x-3}" y="{y-7}" width="6" height="7" fill="{GOLD}" stroke="{INK}" stroke-width="0.6"/>'
            f'<line x1="{x-8}" y1="{y-8}" x2="{x-8}" y2="{y+7}" stroke="{GOLD}" stroke-width="1.5"/><line x1="{x+8}" y1="{y-8}" x2="{x+8}" y2="{y+7}" stroke="{GOLD}" stroke-width="1.5"/>'
            f'<path d="M{x+9},{y-22} l2,5 l5,2 l-5,2 l-2,5 l-2,-5 l-5,-2 l5,-2z" fill="#fff3b0">'
            f'<animate attributeName="opacity" values="0;1;0" dur="1.8s" repeatCount="indefinite"/></path>')


def serpent(x, y):
    """A sea serpent's humps rising and sinking."""
    humps = "".join(f'<path d="M{x + k*22},{y} q11,-16 22,0" fill="#3f6b5a" stroke="{INK}" stroke-width="1.2"/>' for k in range(3))
    head = (f'<path d="M{x + 66},{y} q6,-26 20,-24 q10,2 8,9 l-9,-1 q-6,0 -8,16z" fill="#3f6b5a" stroke="{INK}" stroke-width="1.2"/>'
            f'<circle cx="{x + 89}" cy="{y - 21}" r="1.4" fill="{INK}"/>'
            f'<path d="M{x - 8},{y} q4,-8 8,0" fill="#3f6b5a" stroke="{INK}" stroke-width="1.2"/>')
    ripples = "".join(f'<path d="M{x - 12 + k*24},{y + 3} q6,3 12,0" fill="none" stroke="{INK_SOFT}" stroke-opacity="0.6"/>' for k in range(5))
    return (f'<g><animateTransform attributeName="transform" type="translate" values="0 2;0 -2;0 2" dur="4s" repeatCount="indefinite"/>'
            f'{humps}{head}</g>{ripples}')


def rose(cx, cy, r):
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#f6e7c1" fill-opacity="0.35" stroke="{INK}" stroke-width="1.2"/>',
           f'<circle cx="{cx}" cy="{cy}" r="{r - 6}" fill="none" stroke="{INK}" stroke-opacity="0.5"/>']
    for k in range(32):
        a = k * math.pi / 16
        r1 = r - (4 if k % 4 else 6)
        out.append(f'<line x1="{cx + r1*math.sin(a):.1f}" y1="{cy - r1*math.cos(a):.1f}" x2="{cx + r*math.sin(a):.1f}" y2="{cy - r*math.cos(a):.1f}" '
                   f'stroke="{INK}" stroke-opacity="0.6" stroke-width="0.8"/>')
    for k in range(16):
        a = k * math.pi / 8
        ln = (r - 8) if k % 4 == 0 else ((r - 16) if k % 2 == 0 else (r - 24))
        w = 7 if k % 4 == 0 else (5 if k % 2 == 0 else 3)
        x2, y2 = cx + ln * math.sin(a), cy - ln * math.cos(a)
        xl, yl = cx + w * math.sin(a + math.pi / 2), cy - w * math.cos(a + math.pi / 2)
        xr, yr = cx + w * math.sin(a - math.pi / 2), cy - w * math.cos(a - math.pi / 2)
        fill = RED if k == 0 else (INK if k % 4 == 0 else INK_SOFT)
        out.append(f'<path d="M{xl:.1f},{yl:.1f} L{x2:.1f},{y2:.1f} L{cx:.1f},{cy:.1f}Z" fill="{fill}" fill-opacity="0.85"/>'
                   f'<path d="M{xr:.1f},{yr:.1f} L{x2:.1f},{y2:.1f} L{cx:.1f},{cy:.1f}Z" fill="#f6e7c1" fill-opacity="0.9" stroke="{INK}" stroke-width="0.5"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="3" fill="{GOLD}" stroke="{INK}"/>')
    for k, letter in enumerate("NESW"):
        a = k * math.pi / 2
        out.append(f'<text x="{cx + (r + 9)*math.sin(a):.1f}" y="{cy - (r + 9)*math.cos(a) + 4:.1f}" text-anchor="middle" font-family="{SERIF}" '
                   f'font-size="{13 if k == 0 else 10}" font-weight="800" fill="{RED if k == 0 else INK}">{letter}</text>')
    return "".join(out)


def treasure_map():
    W, H = 1000, 540
    rnd = random.Random(5)
    sheet = torn_rect(10, 10, W - 20, H - 20, "sheet", 2.4)
    fx0, fy0, fx1, fy1 = 34, 34, W - 34, H - 34          # the inked frame
    body = [paper_defs("t", 8),
            '<defs><radialGradient id="burnt" cx="0.5" cy="0.5" r="0.7"><stop offset="0.7" stop-color="#3a2108" stop-opacity="0"/>'
            '<stop offset="0.93" stop-color="#3a2108" stop-opacity="0.45"/><stop offset="1" stop-color="#1c0e02" stop-opacity="0.85"/></radialGradient>'
            '<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">'
            f'<line x1="0" y1="0" x2="0" y2="6" stroke="{INK}" stroke-width="0.7"/></pattern>'
            '<linearGradient id="landg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d8c088"/><stop offset="1" stop-color="#c6a96c"/></linearGradient></defs>',
            f'<path d="{sheet}" transform="translate(5 7)" fill="#000" opacity="0.4"/>',
            f'<clipPath id="sheetclip"><path d="{sheet}"/></clipPath><g clip-path="url(#sheetclip)">',
            f'<rect width="{W}" height="{H}" fill="url(#pgt)"/><rect width="{W}" height="{H}" fill="#000" filter="url(#grt)"/>',
            # a pale sea wash inside the frame
            f'<rect x="{fx0}" y="{fy0}" width="{fx1 - fx0}" height="{fy1 - fy0}" fill="#7fa6a8" opacity="0.16"/>']
    # latitude and longitude lines, and rhumb lines fanning out from the compass
    for gx in range(fx0 + 93, fx1, 93):
        body.append(f'<line x1="{gx}" y1="{fy0}" x2="{gx}" y2="{fy1}" stroke="{INK}" stroke-opacity="0.12" stroke-dasharray="1 4"/>')
    for gy in range(fy0 + 94, fy1, 94):
        body.append(f'<line x1="{fx0}" y1="{gy}" x2="{fx1}" y2="{gy}" stroke="{INK}" stroke-opacity="0.12" stroke-dasharray="1 4"/>')
    rcx, rcy = W - 100, 102
    for k in range(16):
        a = k * math.pi / 8
        body.append(f'<line x1="{rcx}" y1="{rcy}" x2="{rcx + 1400*math.sin(a):.0f}" y2="{rcy - 1400*math.cos(a):.0f}" stroke="{RED if k % 4 == 0 else INK}" stroke-opacity="0.1" stroke-width="0.8"/>')
    # the archipelago: islands of different shapes and sizes, each with water lines round its coast
    lands = [noisy_blob(cx, cy, rx, ry, seed, n, rough, rot) for cx, cy, rx, ry, seed, n, rough, rot in ISLES]
    for d in lands:
        for wdt, op in [(22, 0.07), (14, 0.1), (7, 0.16)]:
            body.append(f'<path d="{d}" fill="none" stroke="#2f5d6a" stroke-opacity="{op}" stroke-width="{wdt}" stroke-linejoin="round"/>')
    for k, d in enumerate(lands):
        body.append(f'<path d="{d}" fill="url(#landg)" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
                    f'<clipPath id="lc{k}"><path d="{d}"/></clipPath><g clip-path="url(#lc{k})"><path d="{d}" fill="url(#hatch)" opacity="0.08"/></g>')
    # place each note's tag where it fits: above, below, left or right of its X
    taken = [(40, 46, 460, 104), (844, 44, 960, 162), (CHEST[0] - 160, CHEST[1] - 16, CHEST[0] + 22, CHEST[1] + 12)] + [(x - 14, y - 14, x + 14, y + 14) for x, y in SPOTS]
    tags = []

    def free(r):
        if r[0] < 42 or r[2] > 958 or r[1] < 42 or r[3] > 498:
            return False
        return all(r[2] < t[0] or r[0] > t[2] or r[3] < t[1] or r[1] > t[3] for t in taken)

    for i, (x, y) in enumerate(SPOTS):
        tw = 144
        # the 9th tag goes to the left so the 10th has room above its X
        for dx, dy in ([(-92, 0)] if i == 8 else []) + [(0, -50), (0, 50), (-92, 0), (92, 0), (-70, -46), (70, -46), (-70, 46), (70, 46)]:
            r = (x + dx - tw / 2, y + dy - 22, x + dx + tw / 2, y + dy + 22)
            if free(r):
                break
        taken.append(r)
        tags.append(r)
    # mountains and forests where nothing else sits
    for k, (cx, cy, rx, ry, *_rest) in enumerate(ISLES):
        for _ in range(int(rx * ry / 1400)):
            for _try in range(12):
                x, y = cx + rnd.uniform(-0.75, 0.75) * rx, cy + rnd.uniform(-0.6, 0.6) * ry
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 0.45 and free((x - 14, y - 20, x + 14, y + 6)):
                    body.append(mountain(x, y, rnd.uniform(8, 12)) if rnd.random() < 0.5 else (tree(x - 5, y) + tree(x + 4, y + 3)))
                    taken.append((x - 14, y - 20, x + 14, y + 6))
                    break
    # a river on the big western island
    body.append(f'<path d="M178,268 q-18,26 4,48 q20,22 -8,44 q-14,14 -4,40" fill="none" stroke="#4f8a9a" stroke-width="2.2" stroke-opacity="0.75"/>')
    # the trail winds from the landing to each X in turn, then on to the chest
    pts = [(46, 320)] + SPOTS + [CHEST]
    segs = [f"M{pts[0][0]},{pts[0][1]}"]
    for k, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        bend = 0.28 if k % 2 else -0.22
        segs.append(f"Q{(x0 + x1)/2 + (y1 - y0) * bend:.0f},{(y0 + y1)/2 - (x1 - x0) * bend:.0f} {x1},{y1}")
    trail = " ".join(segs)
    body.append(f'<path d="{trail}" fill="none" stroke="{RED}" stroke-opacity="0.8" stroke-width="2.4" stroke-dasharray="3 7" stroke-linecap="round">'
                f'<animate attributeName="stroke-dashoffset" values="0;-40" dur="3s" repeatCount="indefinite"/></path>')
    # marks and notes
    for i, ((x, y), isl, r) in enumerate(zip(SPOTS, ISLANDS, tags)):
        repo, title, _, lang, files, private = isl
        body.append(x_mark(x, y))
        tx, ty = (r[0] + r[2]) / 2, r[1]
        name = title if len(title) <= 18 else title[:17] + "…"
        meta = f"{files} file{'s' if files != 1 else ''}" + (" · private" if private else "")
        body.append(f'<rect x="{r[0]:.0f}" y="{r[1]:.0f}" width="{r[2] - r[0]:.0f}" height="44" rx="3" fill="#f6e7c1" fill-opacity="0.85" stroke="{INK_SOFT}" stroke-opacity="0.6"/>'
                    f'<text x="{tx:.0f}" y="{ty + 15:.0f}" text-anchor="middle" font-family="{SERIF}" font-size="12.5" font-style="italic" font-weight="700" fill="{INK}">'
                    f'<tspan fill="{RED}">{i+1:02d}</tspan> {e(name)}</text>'
                    f'<text x="{tx:.0f}" y="{ty + 28:.0f}" text-anchor="middle" font-family="{SERIF}" font-size="10.5" font-style="italic" fill="{INK_SOFT}">{e(NOTES[repo])}</text>'
                    f'<text x="{tx:.0f}" y="{ty + 39:.0f}" text-anchor="middle" font-family="{SERIF}" font-size="9.5" fill="{INK_SOFT}" fill-opacity="0.9">{e(meta)}</text>')
    # the treasure, a skull rock, a serpent and a ship
    body.append(chest(*CHEST))
    body.append(f'<text x="{CHEST[0] - 22}" y="{CHEST[1] + 4}" text-anchor="end" font-family="{SERIF}" font-size="12" font-style="italic" font-weight="700" fill="{INK}">next stop: your team?</text>')
    body.append(jolly_roger(752, 80, 0.32, INK))
    body.append(f'<text x="752" y="66" text-anchor="middle" font-family="{SERIF}" font-size="9" font-style="italic" fill="{INK_SOFT}">skull rock</text>')
    body.append(serpent(470, 492))
    body.append(f'<g><animateMotion path="M560,84 q60,-12 110,0" dur="14s" repeatCount="indefinite" keyPoints="0;1;0" keyTimes="0;0.5;1" calcMode="linear"/>{ship(0.7)}</g>')
    body.append(rose(rcx, rcy, 46))
    # title cartouche with rolled ends
    body.append(f'<path d="M58,50 h370 q14,0 14,14 v20 q0,14 -14,14 h-370 q-14,0 -14,-14 v-20 q0,-14 14,-14z" fill="#f6e7c1" fill-opacity="0.85" stroke="{INK}" stroke-width="1.4"/>'
                f'<path d="M44,62 q-10,0 -10,10 q0,10 10,10" fill="#e3c98f" stroke="{INK}"/><path d="M442,62 q10,0 10,10 q0,10 -10,10" fill="#e3c98f" stroke="{INK}"/>'
                f'<text x="243" y="76" text-anchor="middle" font-family="{SERIF}" font-size="21" font-weight="800" letter-spacing="4" fill="{INK}">TREASURE MAP</text>'
                f'<text x="243" y="92" text-anchor="middle" font-family="{SERIF}" font-size="11.5" font-style="italic" fill="{INK_SOFT}">eleven projects buried along the trail · X marks the spot</text>')
    # the inked frame with a chart's scale bar along the top and bottom
    body.append(f'<rect x="{fx0}" y="{fy0}" width="{fx1 - fx0}" height="{fy1 - fy0}" fill="none" stroke="{INK}" stroke-width="2"/>'
                f'<rect x="{fx0 - 8}" y="{fy0 - 8}" width="{fx1 - fx0 + 16}" height="{fy1 - fy0 + 16}" fill="none" stroke="{INK}" stroke-width="1"/>')
    for k, sx in enumerate(range(fx0, fx1, 20)):
        if k % 2 == 0:
            for sy in (fy0 - 8, fy1):
                body.append(f'<rect x="{sx}" y="{sy}" width="{min(20, fx1 - sx)}" height="8" fill="{INK}" fill-opacity="0.75"/>')
    for k, sy in enumerate(range(fy0, fy1, 20)):
        if k % 2 == 0:
            for sx in (fx0 - 8, fx1):
                body.append(f'<rect x="{sx}" y="{sy}" width="8" height="{min(20, fy1 - sy)}" fill="{INK}" fill-opacity="0.75"/>')
    # stains, a fold and burnt edges
    for cx, cy, r in [(820, 400, 40), (300, 120, 30)]:
        body.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#7a5a30" opacity="0.07"/>'
                    f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#6a4a22" stroke-opacity="0.2" stroke-width="1.5" stroke-dasharray="30 6"/>')
    body.append(f'<line x1="{W/2}" y1="0" x2="{W/2 + 4}" y2="{H}" stroke="#2a1808" stroke-opacity="0.15" stroke-width="1.4"/>'
                f'<line x1="{W/2 + 1.6}" y1="0" x2="{W/2 + 5.6}" y2="{H}" stroke="#fff8e8" stroke-opacity="0.3"/>')
    body.append(f'<rect width="{W}" height="{H}" fill="url(#burnt)"/></g>')
    save("treasure.svg", svg(W, H, "Treasure map: a red X for each of my 11 projects along a dotted trail that ends at a treasure chest", "".join(body)))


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
