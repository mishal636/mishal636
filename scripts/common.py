"""Shared drawing helpers for the pirate-themed profile art."""
import base64
import os
import random
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

SERIF = "Georgia,'Times New Roman',Times,serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
INK = "#3b2614"
INK_SOFT = "#6b4a2b"
RED = "#a3231b"
GOLD = "#e8b64c"


def e(text):
    return escape(str(text), {'"': "&quot;"})


def svg(w, h, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}">{body}</svg>')


def save(name, content):
    with open(os.path.join(ASSETS, name), "w") as f:
        f.write(content)


def avatar_uri():
    with open(os.path.join(ASSETS, "avatar.jpg"), "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()


def paper_defs(uid, seed):
    """Gradient, grain and vignette for an aged-paper sheet. uid keeps ids unique per file."""
    return (f'<defs>'
            f'<linearGradient id="pg{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6e7c1"/>'
            f'<stop offset="0.55" stop-color="#ecd5a0"/><stop offset="1" stop-color="#dcbd80"/></linearGradient>'
            f'<radialGradient id="vg{uid}" cx="0.5" cy="0.5" r="0.75"><stop offset="0.6" stop-color="#5a3510" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="#5a3510" stop-opacity="0.45"/></radialGradient>'
            f'<filter id="gr{uid}" x="0" y="0" width="100%" height="100%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="3" seed="{seed}" result="n"/>'
            f'<feColorMatrix in="n" type="matrix" values="0 0 0 0 0.35  0 0 0 0 0.22  0 0 0 0 0.08  0 0 0 0.55 -0.12"/>'
            f'<feComposite in2="SourceGraphic" operator="in"/></filter>'
            f'</defs>')


def paper(x, y, w, h, uid, seed=3, rx=6, border=True):
    out = [paper_defs(uid, seed),
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#pg{uid})"/>',
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="#000" filter="url(#gr{uid})"/>',
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#vg{uid})"/>']
    if border:
        out.append(f'<rect x="{x+10}" y="{y+10}" width="{w-20}" height="{h-20}" rx="3" fill="none" stroke="{INK_SOFT}" stroke-opacity="0.55" stroke-width="1.5"/>'
                   f'<rect x="{x+15}" y="{y+15}" width="{w-30}" height="{h-30}" rx="2" fill="none" stroke="{INK_SOFT}" stroke-opacity="0.35"/>')
    return "".join(out)


def label(x, y, text, color=RED, size=12, anchor="start"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{SERIF}" font-size="{size}" font-weight="700" '
            f'letter-spacing="3" fill="{color}">{e(text)}</text>')


# Languages: name, short mark, colour, text colour on the mark
LANG = {
    "HTML": ("5", "#c2410c", "#fff7e6"),
    "Python": ("PY", "#2f5d8a", "#ffd76a"),
    "JavaScript": ("JS", "#c9a227", "#2a1a08"),
    "TypeScript": ("TS", "#2b5fa8", "#fff7e6"),
    "CSS": ("3", "#6b3fa0", "#fff7e6"),
    "Packet Tracer": ("PT", "#1b7fa8", "#fff7e6"),
    "Markdown": ("MD", "#6b5a45", "#fff7e6"),
}


def seal(cx, cy, r, lang):
    """A wax seal stamped with the language's mark."""
    mark, col, fg = LANG[lang]
    rnd = random.Random(lang)
    pts = []
    import math
    for k in range(18):
        a = k / 18 * 2 * math.pi
        rr = r * (1.08 + rnd.uniform(-0.05, 0.07))
        pts.append(f"{cx + rr*math.cos(a):.1f},{cy + rr*math.sin(a):.1f}")
    fs = r * (0.78 if len(mark) <= 2 else 0.6)
    return (f'<polygon points="{" ".join(pts)}" fill="{col}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r*0.78:.1f}" fill="none" stroke="{fg}" stroke-opacity="0.45" stroke-width="1.2"/>'
            f'<text x="{cx}" y="{cy + fs*0.36:.1f}" text-anchor="middle" font-family="{SERIF}" font-size="{fs:.1f}" font-weight="900" fill="{fg}">{e(mark)}</text>')


def jolly_roger(cx, cy, s, color="#f6e7c1"):
    """An original skull over two crossed blades, scaled by s (about 1 = 60px wide)."""
    return (f'<g transform="translate({cx} {cy}) scale({s})" fill="{color}" stroke="{color}">'
            f'<g stroke-width="5" stroke-linecap="round"><line x1="-30" y1="-22" x2="30" y2="26"/><line x1="30" y1="-22" x2="-30" y2="26"/></g>'
            f'<g stroke-width="2" fill="none"><line x1="-24" y1="-30" x2="-36" y2="-14"/><line x1="24" y1="-30" x2="36" y2="-14"/></g>'
            f'<path stroke="none" d="M-17,-6 a17,17 0 1,1 34,0 v8 h-6 v6 h-22 v-6 h-6z"/>'
            f'<g fill="#1a1208" stroke="none"><circle cx="-7" cy="-4" r="4.5"/><circle cx="7" cy="-4" r="4.5"/>'
            f'<path d="M0,2 l-3,5 h6z"/><rect x="-8" y="9" width="2" height="5"/><rect x="-1" y="9" width="2" height="5"/><rect x="6" y="9" width="2" height="5"/></g></g>')
