"""Regenerate the static graphics in assets/.  Run: python scripts/build_assets.py

Icon paths come from assets/icons.json (Simple Icons, CC0), so nothing is fetched at runtime.
"""
import json
import math
from pathlib import Path

from theme import *

OUT = Path(__file__).resolve().parent.parent / "assets"
ICONS = json.loads((OUT / "icons.json").read_text(encoding="utf-8"))


def save(name, svg):
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")


def path(points, color, width=1.2, opacity=1, dash=""):
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-opacity="{opacity}" stroke-linejoin="round"{extra}/>')


# Motifs: one drawing per kind of signal. Each fills the box (x, y, w, h).
def forecast(x, y, w, h):
    f = lambda t: y + h * (.66 - .34 * t - .13 * math.sin(t * 17) - .06 * math.sin(t * 41))
    past = [(x + w * i / 100, f(i / 100)) for i in range(63)]
    future = [(x + w * i / 100, f(i / 100)) for i in range(62, 101)]
    upper = [(px, py - 3 - (px - future[0][0]) * .2) for px, py in future]
    lower = [(px, py + 3 + (px - future[0][0]) * .2) for px, py in future]
    band = " ".join(f"{px:.1f},{py:.1f}" for px, py in upper + lower[::-1])
    grid = "".join(path([(x, y + h * k / 4), (x + w, y + h * k / 4)], LINE, 1, .8) for k in range(5))
    return (grid + f'<polygon points="{band}" fill="{MAUVE}" fill-opacity=".14"/>'
            + path(past, SOFT, 1.3) + path(future, MAUVE, 1.3, 1, "4 3")
            + path([(future[0][0], y), (future[0][0], y + h)], MUTED, 1, .5, "2 4"))


def river(x, y, w, h):
    out = ""
    for k in range(8):
        pts = [(x + w * i / 80,
                y + h * (.08 + k * .12) + h * .11 * math.sin(i / 12 + k * .34)
                + h * .05 * math.sin(i / 5 - k * .2)) for i in range(81)]
        hot = k == 4
        out += path(pts, STEEL if not hot else TEXT, 1.6 if hot else 1, .8 if hot else .22 + k * .035)
    return out


def voice(x, y, w, h):
    out, n = "", 46
    for i in range(n):
        env = math.sin(math.pi * (i + .5) / n)
        amp = max(2, h * .9 * env * abs(math.sin(i * .9) * .65 + math.sin(i * .37) * .35))
        out += (f'<rect x="{x + i * w / n:.1f}" y="{y + (h - amp) / 2:.1f}" width="2" '
                f'height="{amp:.1f}" rx="1" fill="{SAND}" fill-opacity="{.3 + .55 * env:.2f}"/>')
    return out


def wordmark(x, y, size):
    return text(x, y, "Mohammad Abdul Baseer", size, TEXT, SERIF, 'letter-spacing="-.3"')


def header(w, h, wide):
    # Strata: layered traces that echo the signals in the projects below.
    art = ""
    left, top, span = (430, 18, 430) if wide else (20, 132, 380)
    height = 164 if wide else 76
    for k in range(17):
        pts = []
        for i in range(121):
            t = i / 120
            bell = math.exp(-((t - .62 - .05 * math.sin(k / 3)) ** 2) / .035)
            pts.append((left + span * t,
                        top + height * (.18 + k * .049) - bell * height * (.34 - abs(k - 8) * .025)
                        * (.65 + .35 * math.sin(i / 3.1 + k))
                        + 1.6 * math.sin(i / 6 + k * .7)))
        art += path(pts, (MAUVE, STEEL, SAND)[k % 3], .9, .18 + .5 * (1 - abs(k - 8) / 9))
    if wide:
        body = (art + wordmark(30, 82, 36)
                + text(32, 116, "Software, AI and systems", 15, SOFT)
                + text(32, 139, "Computer Science undergraduate in Hyderabad, India", 12.5, MUTED)
                + path([(32, 162), (384, 162)], LINE, 1))
    else:
        body = (art + wordmark(20, 52, 31)
                + text(21, 84, "Software, AI and systems", 15, SOFT)
                + text(21, 108, "Computer Science undergraduate in Hyderabad, India", 12.5, MUTED))
    return document(w, h, "Mohammad Abdul Baseer. Software, AI and systems.", body)


def heading(name, title, w):
    size = 19 if w > 500 else 18
    body = (text(2, 27, title, size, "#8F849F", SERIF)
            + path([(len(title) * size * .52 + 18, 21), (w, 21)], "#8F849F", 1, .35))
    # Transparent background: the mid-tone ink stays legible on light and dark GitHub themes.
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="38" '
            f'viewBox="0 0 {w} 38" role="img" aria-label="{title}">{body}</svg>\n')


WINS = [
    ("ledgerline", "Ledgerline", "1st place, HackRevolution-25", "Team BYTE Masters",
     ["Forecasts demand per product and location, then turns it into",
      "reorder points, stockout dates and purchase orders."],
     ["Forecasts demand per product and location,",
      "then turns it into reorder points, stockout",
      "dates and purchase orders."],
     "Next.js, FastAPI, XGBoost, LightGBM, CatBoost", forecast, MAUVE),
    ("paar", "PAAR", "Finalist, CipherCop 2026", "Team BYTE Masters",
     ["District flood and heatwave response for Bhadradri Kothagudem:",
      "a command centre plus citizen and field-worker apps."],
     ["Flood and heatwave response for Bhadradri",
      "Kothagudem: a command centre plus citizen",
      "and field-worker apps."],
     "Next.js, FastAPI, Expo, scikit-learn, XGBoost", river, STEEL),
    ("adeno", "ADENO-SCAN", "Runner-up, DataNYx 2026", "",
     ["Voice-first screening support in English, Hindi and Telugu,",
      "with clinical rules, cited evidence and a clinician summary."],
     ["Voice-first screening support in English,",
      "Hindi and Telugu, with clinical rules, cited",
      "evidence and a clinician summary."],
     "Next.js, FastAPI, local speech models, Gemini", voice, SAND),
]


def win(slug, name, result, team, desc, short, stack, motif, tint, wide):
    if wide:
        body = (path([(1, 22), (1, 150)], tint, 2)
                + text(30, 38, result, 13, tint, extra='font-weight="600"')
                + text(30, 72, name, 29, TEXT, SERIF)
                + lines(30, 101, desc, 13.5, 20)
                + text(30, 153, stack, 11.5, MUTED)
                + motif(570, 36, 280, 100)
                + (text(850, 160, team, 11.5, MUTED, extra='text-anchor="end"') if team else ""))
        return document(880, 174, f"{name}: {result}. Open repository.", body, tint)
    body = (motif(20, 18, 380, 62)
            + text(20, 112, result, 13, tint, extra='font-weight="600"')
            + text(20, 144, name, 27, TEXT, SERIF)
            + lines(20, 171, short, 13.5, 20)
            + text(20, 240, stack, 11.5, MUTED)
            + (text(400, 112, team, 11, MUTED, extra='text-anchor="end"') if team else ""))
    return document(420, 258, f"{name}: {result}. Open repository.", body, tint)


def glyph(kind, x, y):
    """Small 44px drawing that identifies each selected project."""
    if kind == "net":
        pts = [(x, y + 30), (x + 11, y + 14), (x + 22, y + 26), (x + 33, y + 8), (x + 44, y + 20)]
        return path(pts, STEEL) + "".join(f'<circle cx="{a}" cy="{b}" r="2.5" fill="{TEXT}"/>' for a, b in pts)
    if kind == "quote":
        return (f'<rect x="{x + 7}" y="{y}" width="30" height="40" rx="2" fill="none" stroke="{MAUVE}"/>'
                + "".join(path([(x + 13, y + 9 + i * 7), (x + 31 - (i % 2) * 6, y + 9 + i * 7)], SOFT) for i in range(4)))
    if kind == "qr":
        cells = "1110111101000111101100010001101111011101"
        out = "".join(f'<rect x="{x + 4 + (i % 7) * 5.5:.1f}" y="{y + 2 + (i // 7) * 6}" width="4.5" height="4.5" '
                      f'fill="{SAND}" fill-opacity=".8"/>' for i, c in enumerate(cells) if c == "1")
        return out
    if kind == "steps":
        return "".join(f'<rect x="{x + i * 10}" y="{y + 30 - i * 7}" width="7" height="{9 + i * 7}" '
                       f'fill="{MAUVE}" fill-opacity="{.35 + i * .15}"/>' for i in range(5))
    return (path([(x + 2, y + 18), (x + 22, y + 3), (x + 42, y + 18), (x + 42, y + 38),
                  (x + 2, y + 38), (x + 2, y + 18), (x + 42, y + 18)], STEEL)
            + path([(x + 22, y + 18), (x + 22, y + 38)], STEEL))


WORK = [
    ("network", "net", "Network attack forecasting",
     "An LSTM world model that flags traffic drifting from its predicted state.",
     ["An LSTM world model that flags traffic", "drifting from its predicted state."],
     "Python, TensorFlow, Streamlit"),
    ("quotepilot", "quote", "QuotePilot",
     "Quotations built from a business’s own products, prices and discounts.",
     ["Quotations built from a business’s own", "products, prices and discounts."],
     "Next.js, TypeScript"),
    ("qrdine", "qr", "QR Dine",
     "Table-side QR ordering with a matching restaurant admin, as a prototype.",
     ["Table-side QR ordering with a matching", "restaurant admin, as a prototype."],
     "Next.js, Tailwind CSS"),
    ("skillpromoters", "steps", "Skill Promoters",
     "A motion-led redesign concept for a Hyderabad company’s website.",
     ["A motion-led redesign concept for a", "Hyderabad company’s website."],
     "Next.js, GSAP, Lenis"),
    ("texo", "house", "Texo Prefab World",
     "Website for a prefab and modular building company in Hyderabad.",
     ["Website for a prefab and modular building", "company in Hyderabad."],
     "Next.js, Framer Motion, GSAP"),
]


def row(slug, kind, name, desc, short, stack, wide):
    label = f"{name}. {desc}"
    if wide:
        return document(880, 74, label, glyph(kind, 22, 17)
                        + text(88, 31, name, 17, TEXT, SERIF) + text(88, 53, desc, 12.5, SOFT)
                        + text(856, 31, stack, 11.5, MUTED, extra='text-anchor="end"'))
    return document(420, 112, label, glyph(kind, 18, 18)
                    + text(76, 31, name, 17, TEXT, SERIF) + lines(76, 54, short, 12.5, 18)
                    + text(76, 98, stack, 11, MUTED))


INTERESTS = [
    ("Forecasting over time", ["Demand, weather extremes and network", "state, each with a way to check the model."], MAUVE),
    ("Voice and language", ["Speech in and out, run locally where", "possible, across more than one language."], SAND),
    ("Rules around models", ["Deterministic safety logic first, with", "generated text kept inside its limits."], STEEL),
    ("Interfaces that operate", ["Dashboards, admin consoles and mobile", "views that move real workflows along."], SOFT),
]
RULES = [
    ("Choose on validation", "Pick the production model before looking at test scores."),
    ("Say what is simulated", "Demo records and unvalidated models get labelled as such."),
    ("Keep a human deciding", "Screening tools support a clinician; they never diagnose."),
]


def interests(wide):
    w, cw, ch, cols = (880, 440, 92, 2) if wide else (420, 420, 82, 1)
    h = ch * (len(INTERESTS) // cols)
    body = ""
    for i, (title, desc, color) in enumerate(INTERESTS):
        x, y = (i % cols) * cw, (i // cols) * ch
        if x:
            body += path([(x, y + 16), (x, y + ch - 16)], LINE, 1)
        if y:
            body += path([(x + 20, y), (x + cw - 20, y)], LINE, 1)
        body += (path([(x + 22, y + 22), (x + 22, y + ch - 22)], color, 2)
                 + text(x + 38, y + 32, title, 15, TEXT, SERIF) + lines(x + 38, y + 53, desc, 12, 17))
    return document(w, h, "Technical interests: forecasting, voice and language, rules around models, operational interfaces.", body)


def rules(wide):
    label = "Working rules. " + " ".join(f"{a}: {b}" for a, b in RULES)
    if wide:
        body = "".join(text(24, 34 + i * 34, a, 14, TEXT, SERIF) + text(250, 34 + i * 34, b, 12.5, SOFT)
                       + (path([(24, 45 + i * 34), (856, 45 + i * 34)], LINE, 1) if i < 2 else "")
                       for i, (a, b) in enumerate(RULES))
        return document(880, 122, label, body, STEEL)
    body = "".join(text(20, 34 + i * 54, a, 15, TEXT, SERIF) + text(20, 55 + i * 54, b, 12, SOFT)
                   for i, (a, b) in enumerate(RULES))
    return document(420, 182, label, body, STEEL)


STACK = [
    ("Languages", ["python:Python", "typescript:TypeScript", "javascript:JavaScript"]),
    ("Interface", ["nextdotjs:Next.js", "react:React", "expo:Expo", "tailwindcss:Tailwind", "greensock:GSAP", "framer:Framer Motion"]),
    ("Services", ["fastapi:FastAPI", "express:Express", "postgresql:PostgreSQL", "mongodb:MongoDB", "sqlite:SQLite", "supabase:Supabase"]),
    ("Models", ["scikitlearn:scikit-learn", "tensorflow:TensorFlow", "pandas:pandas", "streamlit:Streamlit", ":XGBoost", ":LightGBM"]),
    ("Shipping", ["git:Git", "docker:Docker"]),
]


def stack(wide):
    w = 880 if wide else 420
    start, step, per = (130, 122, 6) if wide else (20, 130, 3)
    y, body = 30, ""
    for group, items in STACK:
        if wide:
            body += text(24, y + 1, group, 13, MUTED, SERIF)
        else:
            body += text(20, y, group, 13, MUTED, SERIF)
            y += 25
        for i, item in enumerate(items):
            slug, name = item.split(":")
            x, iy = start + (i % per) * step, y + (i // per) * 25
            if slug:
                body += (f'<path transform="translate({x} {iy - 10}) scale(.5)" fill="{SOFT}" '
                         f'd="{ICONS[slug]}"/>')
            else:
                body += f'<rect x="{x + 3}" y="{iy - 7}" width="6" height="6" fill="{SOFT}"/>'
            body += text(x + 19, iy + 2, name, 12, TEXT)
        y += ((len(items) - 1) // per) * 25 + 34
    label = "Tech stack: " + ", ".join(i.split(":")[1] for _, items in STACK for i in items)
    return document(w, y - 12, label, body)


def footer(w):
    art = ""
    for k in range(7):
        pts = [(w * i / 160, 14 + k * 5 + 7 * math.sin(i / 14 + k * .55) * math.sin(math.pi * i / 160))
               for i in range(161)]
        art += path(pts, (MAUVE, STEEL, SAND)[k % 3], .8, .42)
    return document(w, 58, "Decorative contour lines", art)


for wide, suffix, w in ((True, "", 880), (False, "-narrow", 420)):
    save("header" + suffix, header(w, 200 if wide else 220, wide))
    for name, title in (("recognition", "Recognition"), ("work", "Selected work"),
                        ("interests", "Technical interests"), ("stack", "Tech stack"),
                        ("calendar", "Contribution calendar")):
        save(f"title-{name}{suffix}", heading(name, title, w))
    for item in WINS:
        slug, name, result, team, desc, short, tech, motif, tint = item
        save(slug + suffix, win(slug, name, result, team, desc, short, tech, motif, tint, wide))
    for item in WORK:
        save(item[0] + suffix, row(*item, wide=wide))
    save("interests" + suffix, interests(wide))
    save("rules" + suffix, rules(wide))
    save("stack" + suffix, stack(wide))
    save("footer" + suffix, footer(w))
