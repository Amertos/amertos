# Generise male zlatne oznake-sekcije (tagove) u stilu panela.
# Izlaz: tag_gitinvaders.svg, tag_projects.svg
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
FONT_SANS = ROOT / "scripts" / "fonts" / "Montserrat.ttf"
INK = "#221A2E"

_FONT_CACHE = {}


def _load_font(font_path, wght):
    key = (str(font_path), wght)
    if key not in _FONT_CACHE:
        font = TTFont(str(font_path))
        if wght is not None and "fvar" in font:
            font = instantiateVariableFont(font, {"wght": wght})
        _FONT_CACHE[key] = font
    return _FONT_CACHE[key]


def text_outline(font_path, text, size, tracking=0.0, wght=None):
    font = _load_font(font_path, wght)
    upem = font["head"].unitsPerEm
    sc = size / upem
    cmap = font.getBestCmap()
    gs = font.getGlyphSet()
    hmtx = font["hmtx"]
    x = 0.0
    parts = []
    space = cmap[ord(" ")]
    for ch in text:
        gname = cmap.get(ord(ch), space)
        glyph = gs[gname]
        spen = SVGPathPen(gs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
        glyph.draw(TransformPen(spen, (sc, 0, 0, -sc, x, 0)))
        d = spen.getCommands()
        if d:
            parts.append(d)
        x += hmtx[gname][0] * sc + tracking
    return " ".join(parts), x - tracking


def make(label, filename):
    size, track, wght = 11.5, 2.2, 700
    d, adv = text_outline(FONT_SANS, label, size, tracking=track, wght=wght)
    text_x = 18 + 7 + 11
    W = int(round(text_x + adv + 20))
    H = 44
    baseline = 24 + size * 0.355
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label}">
  <defs>
    <linearGradient id="goldGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#E8B26C"/><stop offset="1" stop-color="#D08B41"/>
    </linearGradient>
    <filter id="bs" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="3.5"/></filter>
  </defs>
  <rect x="2" y="9" width="{W - 4}" height="32" rx="16" fill="#2A1B12" opacity="0.24" filter="url(#bs)"/>
  <rect x="2" y="5" width="{W - 4}" height="32" rx="16" fill="url(#goldGrad)" stroke="#B87A3C" stroke-width="1.2"/>
  <rect x="3.3" y="6.3" width="{W - 6.6}" height="29.4" rx="14.8" fill="none" stroke="#FFFFFF" stroke-opacity="0.18" stroke-width="1"/>
  <rect x="8" y="17.5" width="7" height="7" fill="{INK}" transform="rotate(45 11.5 21)"/>
  <path d="{d}" transform="translate({text_x:.1f} {baseline:.1f})" fill="{INK}"/>
</svg>
'''
    (ROOT / filename).write_text(svg, encoding="utf-8")
    print(f"{filename:22s} {W}x{H}  {label}")


make("GIT INVADERS", "tag_gitinvaders.svg")
make("FEATURED PROJECTS", "tag_projects.svg")
