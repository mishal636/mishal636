"""Draws the static profile art in assets/: the solar system, the sun card,
the moon (project) cards, the planets (languages) and the asteroid belt (tools).

Edit the data below and run:  python3 scripts/build.py
The orbit log is drawn by scripts/orbit.py, which a GitHub Action runs daily.
"""
import base64
import math
import os
import random

from common import GOLD, INK, LANG, MONO, MUTED, SANS, e, lang_mark, panel, svg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

# Share of code across all repos, in bytes, from GitHub's languages API (NOOP left out).
LANGS = [("HTML", 28.8), ("Python", 22.7), ("JavaScript", 21.2), ("TypeScript", 20.0), ("CSS", 7.2)]

# Moons: repo, title, two description lines, main language, files, private, link
MOONS = [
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

COMETS = ["trust-verifeye-site", "trust-verifeye", "Trust-VerifEye-Showcase"]

TOOLS = [
    ("SECURITY", "#ff7b72", ["Kali Linux", "Burp Suite", "Nmap", "Metasploit", "Wireshark", "Nessus"]),
    ("NETWORKS", "#79c0ff", ["Packet Tracer", "VLANs", "ACLs", "Firewalls", "IPsec VPN"]),
    ("CODE", "#7ee787", ["Python", "JavaScript", "Node.js", "Java", "C", "C++", "SQL"]),
]


def avatar_uri():
    with open(os.path.join(ASSETS, "avatar.jpg"), "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()


def sun(cx, cy, r, uri, glow=True):
    g = (f'<circle cx="{cx}" cy="{cy}" r="{r*2.6}" fill="url(#sunglow)">'
         f'<animate attributeName="r" values="{r*2.4};{r*2.9};{r*2.4}" dur="6s" repeatCount="indefinite"/></circle>') if glow else ""
    return (f'{g}<circle cx="{cx}" cy="{cy}" r="{r+4}" fill="{GOLD}"/>'
            f'<clipPath id="av"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
            f'<image href="{uri}" xlink:href="{uri}" x="{cx-r}" y="{cy-r}" width="{2*r}" height="{2*r}" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>')


SUNGLOW = ('<radialGradient id="sunglow"><stop offset="0" stop-color="#f5c542" stop-opacity="0.55"/>'
           '<stop offset="0.45" stop-color="#f59e0b" stop-opacity="0.18"/><stop offset="1" stop-color="#f59e0b" stop-opacity="0"/></radialGradient>')


def save(name, content):
    with open(os.path.join(ASSETS, name), "w") as f:
        f.write(content)


def solar(uri):
    W, H = 1000, 470
    cx, cy = 500, 245
    body = [panel(W, H, 1, 170, "SOLAR SYSTEM · @MISHAL636"), f"<defs>{SUNGLOW}</defs>"]
    orbits = [(118, "CSS", 0.10), (178, "JavaScript", 0.55), (240, "Python", 0.30), (300, "HTML", 0.80), (362, "TypeScript", 0.05)]
    share = dict(LANGS)
    moons_by_lang = {}
    for m in MOONS:
        moons_by_lang.setdefault(m[3], []).append(m)
    planets = []
    for i, (rx, lang, phase) in enumerate(orbits):
        ry = rx * 0.36
        body.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry:.1f}" fill="none" stroke="#c9d1d9" stroke-opacity="0.16" stroke-dasharray="3 6"/>')
        path = f"M{cx - rx},{cy} a{rx},{ry:.1f} 0 1,0 {2*rx},0 a{rx},{ry:.1f} 0 1,0 {-2*rx},0"
        dur = 50 + i * 22
        pr = 9 + share[lang] * 0.32
        _, mark, col, fg = LANG[lang]
        fs = pr * (0.95 if len(mark) <= 2 else 0.7)
        moons = []
        for k, m in enumerate(moons_by_lang.get(lang, [])):
            d = pr + 7 + k * 5
            md = 6 + k * 3
            moons.append(f'<g><animateTransform attributeName="transform" type="rotate" from="{k*120} 0 0" to="{k*120+360} 0 0" dur="{md}s" repeatCount="indefinite"/>'
                         f'<circle cx="{d}" cy="0" r="2.2" fill="#e6edf3"/></g>')
        planets.append(
            f'<g><animateMotion path="{path}" dur="{dur}s" begin="{-phase*dur:.1f}s" repeatCount="indefinite"/>'
            f'<circle r="{pr*1.9:.1f}" fill="{col}" opacity="0.14"/>'
            f'<circle r="{pr:.1f}" fill="{col}"/><circle r="{pr:.1f}" fill="url(#shade)"/>'
            f'<text y="{fs*0.36:.1f}" text-anchor="middle" font-family="{SANS}" font-size="{fs:.1f}" font-weight="800" fill="{fg}">{e(mark)}</text>'
            f'{"".join(moons)}'
            f'<text y="{pr + 17:.1f}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="#c9d1d9">{e(lang)} {share[lang]:.0f}%</text></g>')
    body.append('<defs><radialGradient id="shade" cx="0.35" cy="0.3" r="0.8"><stop offset="0" stop-color="#fff" stop-opacity="0.35"/>'
                '<stop offset="0.6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.35"/></radialGradient>'
                '<linearGradient id="tail" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="0.8"/></linearGradient></defs>')
    body.append(sun(cx, cy, 34, uri))
    body.extend(planets)
    # comets: the most recently pushed repos
    spots = [(770, 70, 36), (110, 120, 24), (745, 372, -22)]
    for (x, y, ang), name in zip(spots, COMETS):
        body.append(f'<g transform="translate({x} {y}) rotate({ang})"><rect x="-70" y="-0.8" width="70" height="1.6" fill="url(#tail)"/>'
                    f'<circle r="2.6" fill="#fff"><animate attributeName="opacity" values="1;0.4;1" dur="3s" repeatCount="indefinite"/></circle></g>'
                    f'<text x="{x+8}" y="{y-6}" font-family="{MONO}" font-size="11" fill="#c9d1d9">{e(name)}</text>')
    body.append(f'<text x="36" y="{H-24}" font-family="{MONO}" font-size="11" fill="{MUTED}">github.com/mishal636</text>'
                f'<text x="{W-36}" y="{H-24}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{MUTED}">planets = languages · moons = repos · comets = latest pushes</text>')
    save("solar.svg", svg(W, H, "Solar system: Mishal is the sun, languages orbit as planets, repos are their moons", "".join(body)))


def sun_card(uri):
    W, H = 1000, 230
    body = [panel(W, H, 2, 70, "THE SUN"), f"<defs>{SUNGLOW}</defs>",
            f'<text x="36" y="96" font-family="{SANS}" font-size="34" font-weight="800" fill="{INK}">Mishal Mohammed</text>',
            f'<text x="36" y="132" font-family="{SANS}" font-size="17" fill="#c9d1d9">Cybersecurity student at the University of Wollongong in Dubai.</text>',
            f'<text x="36" y="156" font-family="{SANS}" font-size="17" fill="#c9d1d9">I like both sides of the work: finding the hole, and building the thing that closes it.</text>',
            f'<text x="36" y="194" font-family="{MONO}" font-size="13" fill="{MUTED}">Dubai · graduating 2027 · 12 repositories · <tspan fill="{GOLD}">open to SOC and pentest internships</tspan></text>',
            sun(890, 112, 58, uri)]
    save("sun.svg", svg(W, H, "Mishal Mohammed, cybersecurity student at the University of Wollongong in Dubai, open to SOC and pentest internships", "".join(body)))


def moon_card(i, m):
    repo, title, desc, lang, files, private = m
    W, H = 480, 236
    _, mark, col, fg = LANG[lang]
    px, py, pr = W - 62, 52, 19
    badge = (f'<ellipse cx="{px}" cy="{py}" rx="{pr+19}" ry="7" fill="none" stroke="{col}" stroke-opacity="0.7" stroke-width="2"/>'
             f'<circle cx="{px}" cy="{py}" r="{pr}" fill="{col}"/>'
             f'<path d="M{px-pr-19},{py} a{pr+19},7 0 0,0 {2*(pr+19)},0" fill="none" stroke="{col}" stroke-width="2"/>'
             f'<text x="{px}" y="{py + 5.5}" text-anchor="middle" font-family="{SANS}" font-size="{15 if len(mark) <= 2 else 11}" font-weight="800" fill="{fg}">{e(mark)}</text>')
    meta_x = 36
    meta = [lang_mark(meta_x, H - 46, 16, lang),
            f'<text x="{meta_x + 24}" y="{H - 33}" font-family="{MONO}" font-size="13" fill="#c9d1d9">{e(lang)}</text>']
    mx = meta_x + 24 + len(lang) * 8 + 22
    meta.append(f'<text x="{mx}" y="{H - 33}" font-family="{MONO}" font-size="13" fill="{MUTED}">{files} file{"s" if files != 1 else ""}</text>')
    if private:
        lx = mx + len(f"{files} files") * 8 + 22
        meta.append(f'<rect x="{lx}" y="{H-44}" width="9" height="7" rx="1.5" fill="{MUTED}"/>'
                    f'<path d="M{lx+1.5} {H-44}v-2.5a3 3 0 0 1 6 0V{H-44}" fill="none" stroke="{MUTED}" stroke-width="1.6"/>'
                    f'<text x="{lx + 15}" y="{H - 33}" font-family="{MONO}" font-size="13" fill="{MUTED}">private</text>')
    short = repo if len(repo) <= 30 else repo[:27] + "..."
    body = [panel(W, H, 10 + i, 24, f"MOON {i+1:02d}"), badge,
            f'<text x="36" y="90" font-family="{SANS}" font-size="21" font-weight="800" fill="{INK}">{e(title)}</text>',
            f'<text x="36" y="111" font-family="{MONO}" font-size="12" fill="{MUTED}">{e(short)}</text>',
            f'<text x="36" y="140" font-family="{SANS}" font-size="14.5" fill="#c9d1d9">{e(desc[0])}</text>',
            f'<text x="36" y="160" font-family="{SANS}" font-size="14.5" fill="#c9d1d9">{e(desc[1])}</text>',
            *meta]
    save(f"moon-{i+1:02d}.svg", svg(W, H, f"Moon {i+1:02d}: {title}" + (" (private)" if private else ""), "".join(body)))


def planets():
    W = 1000
    H = 80 + len(LANGS) * 40 + 20
    body = [panel(W, H, 3, 60, "PLANETS")]
    top = max(p for _, p in LANGS)
    for k, (lang, pct) in enumerate(LANGS):
        y = 78 + k * 40
        col = LANG[lang][2]
        w = 560 * pct / top
        body.append(lang_mark(36, y, 22, lang)
                    + f'<text x="70" y="{y+16}" font-family="{SANS}" font-size="16" font-weight="700" fill="{INK}">{e(lang)}</text>'
                    + f'<rect x="250" y="{y+4}" width="600" height="14" rx="7" fill="#1f2638"/>'
                    + f'<rect x="250" y="{y+4}" width="{w:.0f}" height="14" rx="7" fill="{col}"/>'
                    + f'<text x="{W-36}" y="{y+16}" text-anchor="end" font-family="{MONO}" font-size="14" fill="#c9d1d9">{pct:.0f}%</text>')
    save("planets.svg", svg(W, H, "Planets: " + ", ".join(f"{l} {p:.0f}%" for l, p in LANGS), "".join(body)))


def belt():
    W = 1000
    rows = []
    y = 74
    for label, col, items in TOOLS:
        rows.append(f'<text x="36" y="{y+17}" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{col}">{label}</text>')
        x = 170
        rnd = random.Random(label)
        for it in items:
            w = len(it) * 8.2 + 28
            rows.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 {rnd.choice([-2, 2])};0 0" dur="{rnd.uniform(3, 5):.1f}s" repeatCount="indefinite"/>'
                        f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="28" rx="14" fill="#141b2e" stroke="{col}" stroke-opacity="0.5"/>'
                        f'<text x="{x + w/2:.0f}" y="{y+19}" text-anchor="middle" font-family="{MONO}" font-size="13" fill="#e6edf3">{e(it)}</text></g>')
            x += w + 10
        y += 48
    H = y + 12
    body = [panel(W, H, 4, 70, "ASTEROID BELT")] + rows
    save("belt.svg", svg(W, H, "Tools: " + "; ".join(f"{l.title()}: {', '.join(i)}" for l, _, i in TOOLS), "".join(body)))


if __name__ == "__main__":
    uri = avatar_uri()
    solar(uri)
    sun_card(uri)
    for i, m in enumerate(MOONS):
        moon_card(i, m)
    planets()
    belt()
    print("drew", len(MOONS), "moons")
