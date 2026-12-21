"""Shared drawing helpers for the profile README art."""
import random
from xml.sax.saxutils import escape

MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
GOLD = "#f5c542"
INK = "#f0f6fc"
MUTED = "#8b949e"
BG_TOP = "#0a1024"
BG_BOTTOM = "#05070f"


def e(text):
    return escape(str(text), {'"': "&quot;"})


def stars(w, h, n, seed, twinkle=0.25):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        r = rnd.choice([0.5, 0.7, 0.9, 1.1, 1.3])
        o = rnd.uniform(0.2, 0.85)
        if rnd.random() < twinkle:
            d = rnd.uniform(2, 6)
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" opacity="{o:.2f}">'
                       f'<animate attributeName="opacity" values="{o:.2f};0.05;{o:.2f}" dur="{d:.1f}s" repeatCount="indefinite"/></circle>')
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" opacity="{o:.2f}"/>')
    return "".join(out)


def panel(w, h, seed, n_stars=60, label=None):
    """Dark rounded panel with a star field and an optional gold section label."""
    lab = (f'<text x="36" y="44" font-family="{MONO}" font-size="12" font-weight="700" letter-spacing="3" fill="{GOLD}">{e(label)}</text>'
           if label else "")
    return (f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG_TOP}"/>'
            f'<stop offset="1" stop-color="{BG_BOTTOM}"/></linearGradient></defs>'
            f'<rect width="{w}" height="{h}" rx="16" fill="url(#bg)"/>{stars(w, h, n_stars, seed)}'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="none" stroke="#1f2a44"/>{lab}')


def svg(w, h, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}">{body}</svg>')


# Languages: name, short mark, colour, text colour on the mark
LANG = {
    "HTML": ("HTML", "5", "#e34c26", "#fff"),
    "Python": ("Python", "PY", "#3572a5", "#ffd43b"),
    "JavaScript": ("JavaScript", "JS", "#f1e05a", "#1b1f24"),
    "TypeScript": ("TypeScript", "TS", "#3178c6", "#fff"),
    "CSS": ("CSS", "3", "#663399", "#fff"),
    "Packet Tracer": ("Packet Tracer", "PT", "#1ba0d7", "#fff"),
    "Markdown": ("Markdown", "MD", "#6e7681", "#fff"),
}


def lang_mark(x, y, size, lang, rx=None):
    """A small rounded square with the language's short mark, top-left at x, y."""
    _, mark, col, fg = LANG[lang]
    rx = size * 0.22 if rx is None else rx
    fs = size * (0.5 if len(mark) <= 2 else 0.36)
    return (f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{rx:.1f}" fill="{col}"/>'
            f'<text x="{x + size/2:.1f}" y="{y + size/2 + fs*0.36:.1f}" text-anchor="middle" font-family="{SANS}" '
            f'font-size="{fs:.1f}" font-weight="800" fill="{fg}">{e(mark)}</text>')
