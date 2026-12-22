"""Shared palette and SVG helpers for every profile graphic."""
from xml.sax.saxutils import escape

BG, PANEL, LINE = "#08070A", "#0D0C11", "#24212A"
TEXT, SOFT, MUTED = "#DAD6DF", "#A8A2B1", "#827C8C"
MAUVE, STEEL, SAND = "#9C8CAA", "#7E94A2", "#A2957F"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
SERIF = "'Iowan Old Style','Palatino Linotype',Palatino,'Book Antiqua',Georgia,serif"


def text(x, y, value, size=13, fill=SOFT, family=SANS, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
            f'fill="{fill}" {extra}>{escape(value)}</text>')


def lines(x, y, rows, size=13, gap=19, fill=SOFT):
    return "".join(text(x, y + i * gap, row, size, fill) for i, row in enumerate(rows))


def document(w, h, label, body, tint=MAUVE):
    """Obsidian panel with a barely-there gradient and a hairline frame."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label, {chr(34): "&quot;"})}">'
        f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{BG}"/><stop offset=".55" stop-color="{PANEL}"/>'
        f'<stop offset="1" stop-color="{tint}" stop-opacity=".13"/></linearGradient></defs>'
        f'<rect width="{w}" height="{h}" rx="6" fill="{BG}"/>'
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="6" fill="url(#g)" stroke="{LINE}"/>'
        f'{body}</svg>\n'
    )
