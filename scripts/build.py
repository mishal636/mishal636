"""Draws the static pirate-themed profile art in assets/:
the Grand Line map, the island (project) cards, the crew manifest (languages),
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
    ("SECURITY", "#a3231b", ["Kali Linux", "Burp Suite", "Nmap", "Metasploit", "Wireshark", "Nessus"]),
    ("NETWORKS", "#2f5d8a", ["Packet Tracer", "VLANs", "ACLs", "Firewalls", "IPsec VPN"]),
    ("CODE", "#3f6b2a", ["Python", "JavaScript", "Node.js", "Java", "C", "C++", "SQL"]),
]


def short_name(t, n=17):
    return t if len(t) <= n else t[:n - 1] + "…"


def island_shape(cx, cy, r, seed):
    rnd = random.Random(seed)
    pts = []
    for k in range(14):
        a = k / 14 * 2 * math.pi
        rr = r * rnd.uniform(0.8, 1.15)
        pts.append((cx + rr * math.cos(a) * 1.35, cy + rr * math.sin(a) * 0.8))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"
    sand = f'<path d="{d}" fill="#e9d29a" stroke="#c8a96a" stroke-width="1.5" stroke-linejoin="round"/>'
    green = f'<path d="{d}" fill="#4f7a3a" transform="translate({cx} {cy}) scale(0.62) translate({-cx} {-cy})"/>'
    shallow = f'<path d="{d}" fill="none" stroke="#7fd0e0" stroke-opacity="0.35" stroke-width="5" transform="translate({cx} {cy}) scale(1.25) translate({-cx} {-cy})"/>'
    return shallow + sand + green


def ship(scale=1):
    """An original little ship, bow pointing right, centred on 0,0."""
    return (f'<g transform="scale({scale})">'
            f'<path d="M-22,4 L22,4 L15,14 L-16,14Z" fill="#5a3a1c" stroke="#2a1a0a" stroke-width="1"/>'
            f'<line x1="0" y1="4" x2="0" y2="-26" stroke="#2a1a0a" stroke-width="2"/>'
            f'<path d="M-14,-22 Q0,-16 14,-22 L14,0 Q0,4 -14,0Z" fill="#f6e7c1" stroke="#8a6a40" stroke-width="1"/>'
            f'{jolly_roger(0, -11, 0.22, "#2a1a0a")}'
            f'<path d="M0,-26 l10,3 l-10,3z" fill="{RED}"/></g>')


def grand_line():
    W, H = 1000, 470
    body = ['<defs><linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0f4c73"/>'
            '<stop offset="1" stop-color="#082f4a"/></linearGradient></defs>',
            f'<rect width="{W}" height="{H}" rx="14" fill="url(#sea)"/>']
    # wave marks drifting slowly
    rnd = random.Random(7)
    waves = []
    for _ in range(60):
        x, y = rnd.uniform(0, W), rnd.uniform(60, H - 10)
        waves.append(f'<path d="M{x:.0f},{y:.0f} q5,-4 10,0 q5,4 10,0" fill="none" stroke="#bfe6f2" stroke-opacity="{rnd.uniform(0.12, 0.3):.2f}" stroke-width="1.4"/>')
    body.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;14 0;0 0" dur="9s" repeatCount="indefinite"/>{"".join(waves)}</g>')
    # the route: islands along a wave across the map
    n = len(ISLANDS)
    spots = []
    for i in range(n):
        x = 80 + i * (W - 160) / (n - 1)
        y = 185 if i % 2 == 0 else 330
        spots.append((x, y))
    pts = [(20, 250)] + spots + [(W - 10, 260)]
    route = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    body.append(f'<path d="{route}" fill="none" stroke="#f6e7c1" stroke-opacity="0.55" stroke-width="2" stroke-dasharray="7 7" stroke-linejoin="round"/>')
    for i, ((x, y), isl) in enumerate(zip(spots, ISLANDS)):
        repo, title, _, lang, files, private = isl
        r = 7 + 1.6 * math.sqrt(files)
        body.append(island_shape(x, y, r, repo))
        if private:
            body.append(f'<line x1="{x+r*0.5:.0f}" y1="{y-r*0.2:.0f}" x2="{x+r*0.5:.0f}" y2="{y-r*0.2-20:.0f}" stroke="#2a1a0a" stroke-width="1.6"/>'
                        f'<path d="M{x+r*0.5:.0f},{y-r*0.2-20:.0f} l13,4 l-13,4z" fill="{RED}"/>')
        ty = y + r * 0.8 + 24
        tw = len(short_name(title)) * 6.6 + 34
        body.append(f'<rect x="{x - tw/2:.0f}" y="{ty-13:.0f}" width="{tw:.0f}" height="19" rx="3" fill="#f6e7c1" stroke="#8a6a40"/>'
                    f'<text x="{x:.0f}" y="{ty+1:.0f}" text-anchor="middle" font-family="{SERIF}" font-size="11.5" font-weight="700" fill="{INK}">'
                    f'<tspan fill="{RED}">{i+1:02d}</tspan> {e(short_name(title))}</text>')
    # the ship sails the route
    body.append(f'<g><animateMotion path="{route}" dur="60s" repeatCount="indefinite"/>'
                f'<g><animateTransform attributeName="transform" type="rotate" values="-4;4;-4" dur="3s" repeatCount="indefinite"/>{ship(0.9)}</g></g>')
    # compass rose
    cx, cy = W - 70, 74
    rose = [f'<circle cx="{cx}" cy="{cy}" r="40" fill="#f6e7c1" fill-opacity="0.08" stroke="#f6e7c1" stroke-opacity="0.5"/>']
    for k in range(8):
        a = k * math.pi / 4
        ln = 36 if k % 2 == 0 else 22
        x2, y2 = cx + ln * math.sin(a), cy - ln * math.cos(a)
        xl, yl = cx + 6 * math.sin(a + math.pi / 2), cy - 6 * math.cos(a + math.pi / 2)
        xr, yr = cx + 6 * math.sin(a - math.pi / 2), cy - 6 * math.cos(a - math.pi / 2)
        rose.append(f'<path d="M{xl:.1f},{yl:.1f} L{x2:.1f},{y2:.1f} L{xr:.1f},{yr:.1f}Z" fill="{RED if k == 0 else "#f6e7c1"}" fill-opacity="{1 if k == 0 else 0.75}"/>')
    rose.append(f'<text x="{cx}" y="{cy-44}" text-anchor="middle" font-family="{SERIF}" font-size="12" font-weight="700" fill="#f6e7c1">N</text>')
    body.append(f'<g>{"".join(rose)}</g>')
    # title ribbon
    body.append(f'<path d="M24,26 h500 l-14,20 l14,20 h-500z" fill="#f6e7c1" stroke="#8a6a40"/>'
                f'<text x="44" y="52" font-family="{SERIF}" font-size="17" font-weight="800" letter-spacing="2" fill="{INK}">THE GRAND LINE <tspan fill="{RED}">·</tspan> 11 ISLANDS CHARTED</text>')
    body.append(f'<text x="28" y="{H-18}" font-family="{SERIF}" font-size="12" font-style="italic" fill="#f6e7c1" fill-opacity="0.85">'
                f'Each island is a project, sized by its file count. A red flag marks a private one.</text>')
    save("grandline.svg", svg(W, H, "The Grand Line: a sea chart with an island for each of my 11 projects", "".join(body)))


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


def blade(x, y, length, color):
    """A simple sword lying flat: blade to the right of the guard."""
    return (f'<rect x="{x}" y="{y-3}" width="34" height="6" rx="2" fill="#2a1a0a"/>'
            f'<g fill="none" stroke="#f6e7c1" stroke-opacity="0.6">' + "".join(f'<line x1="{x+5+k*7}" y1="{y-3}" x2="{x+9+k*7}" y2="{y+3}"/>' for k in range(4)) + '</g>'
            f'<ellipse cx="{x+38}" cy="{y}" rx="4" ry="10" fill="{GOLD}" stroke="#2a1a0a"/>'
            f'<path d="M{x+43},{y-3} L{x+length-14},{y-3} Q{x+length},{y-2} {x+length+4},{y+3} L{x+43},{y+3}Z" fill="#d9dde2" stroke="#59616b" stroke-width="0.8"/>'
            f'<line x1="{x+46}" y1="{y+1}" x2="{x+length-8}" y2="{y+1}" stroke="{color}" stroke-opacity="0.8" stroke-width="1.2"/>')


def arsenal():
    W = 1000
    rows = []
    y = 104
    for name, col, items in BLADES:
        rows.append(blade(40, y - 12, 190, col))
        rows.append(f'<text x="44" y="{y+14}" font-family="{SERIF}" font-size="13" font-weight="800" letter-spacing="3" fill="{col}">{name}</text>')
        x = 290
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
    grand_line()
    for i, isl in enumerate(ISLANDS):
        island_card(i, isl)
    crew()
    arsenal()
    flag()
    print("drew", len(ISLANDS), "islands")
