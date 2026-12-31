# Generise animirani SVG za tech stack sekciju GitHub profila (Amertos).
# Ulaz: scripts/icons/*.svg (Simple Icons) + scripts/fonts/Montserrat.ttf
# Izlaz: stack.svg (jedan samostalan fajl, sve je embedovano)
import re
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "scripts" / "icons"
FONT_SANS = ROOT / "scripts" / "fonts" / "Montserrat.ttf"
DARK = "--dark" in sys.argv
OUT = ROOT / ("stack_dark.svg" if DARK else "stack.svg")

# paleta (ista kao hero banner); --dark daje nocnu varijantu
AMBER = "#E0A157" if DARK else "#DFA058"
RUST = "#D08A5C" if DARK else "#C97F4F"
TEAL = "#8FBAB2" if DARK else "#7FA9A1"
if DARK:
    INK = "#EFE5D6"
    MUTED = "#A99B86"
    PAPER0, PAPER1 = "#1D1729", "#120E1C"
    TILE_T, TILE_B, TILE_S = "#30264A", "#241C38", "#4E3F6B"
    GLOW_C, GLOW_OP = "#7C68B8", "0.30"
    WARM_OP, WARM_MID = "0.34", "0.13"
    GRAIN_OP = "0.08"
    SHADOW, TILE_SH_OP = "#000000", "0.40"
    GLOSS_OP = "0.09"
else:
    INK = "#221A2E"
    MUTED = "#8C7862"
    PAPER0, PAPER1 = "#F8F3EA", "#EFE6D6"
    TILE_T, TILE_B, TILE_S = "#2B2139", "#1D1628", "#3D3049"
    GLOW_C, GLOW_OP = "#FFFFFF", "0.75"
    WARM_OP, WARM_MID = "0.5", "0.18"
    GRAIN_OP = "0.10"
    SHADOW, TILE_SH_OP = "#2A1B12", "0.26"
    GLOSS_OP = "0.07"

# (labela, slug ikone, boja logotipa)
TECH = [
    ("TYPESCRIPT", "typescript", "#4C97E8"),
    ("JAVASCRIPT", "javascript", "#F7DF1E"),
    ("PYTHON", "python", "#4B9BD8"),
    ("JAVA", "openjdk", "#F89820"),
    ("REACT", "react", "#61DAFB"),
    ("NEXT.JS", "nextdotjs", "#FFFFFF"),
    ("NODE.JS", "nodedotjs", "#6CC24A"),
    ("FLUTTER", "flutter", "#54C5F8"),
    ("POSTGRESQL", "postgresql", "#6C93F2"),
    ("MONGODB", "mongodb", "#4DB35A"),
    ("SQLITE", "sqlite", "#63B3D8"),
    ("THREE.JS", "threedotjs", "#FFFFFF"),
    ("GIT", "git", "#F05032"),
    ("FIGMA", "figma", "#F24E1E"),
    ("ARDUINO", "arduino", "#16B3AB"),
    ("VERCEL", "vercel", "#FFFFFF"),
]

W, H = 1200, 518
TILE_W, TILE_H = 118, 128
GAP_X, GAP_Y = 22, 22
COLS = 8
GRID_X0 = (W - (COLS * TILE_W + (COLS - 1) * GAP_X)) / 2
ROW1_Y, ROW2_Y = 150, 150 + TILE_H + GAP_Y
TITLE_Y = 98
CAPTION = "ALWAYS LEARNING  ·  ALWAYS SHIPPING"
CAP_Y = ROW2_Y + TILE_H + 46
CYCLE = 7.6  # trajanje talasa (svih 16 plocica)
WAVE_BEGIN = 1.7
STEP = 0.42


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
    bb = None
    space = cmap[ord(" ")]
    for ch in text:
        gname = cmap.get(ord(ch), space)
        glyph = gs[gname]
        spen = SVGPathPen(gs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
        glyph.draw(TransformPen(spen, (sc, 0, 0, -sc, x, 0)))
        d = spen.getCommands()
        if d:
            parts.append((ch, d))
        bp = BoundsPen(gs)
        glyph.draw(TransformPen(bp, (sc, 0, 0, -sc, x, 0)))
        if bp.bounds:
            b = bp.bounds
            bb = list(b) if bb is None else [min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3])]
        x += hmtx[gname][0] * sc + tracking
    return " ".join(d for _, d in parts), bb, x - tracking


def fmt_x(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


def icon_path(slug):
    raw = (ICONS / f"{slug}.svg").read_text(encoding="utf-8")
    m = re.search(r'd="([^"]+)"', raw)
    assert m, slug
    return m.group(1)


# ---------------------------------------------------------------- tekstovi
title_d, title_bb, title_adv = text_outline(FONT_SANS, "TECH STACK", 31, tracking=9.5, wght=650)
cap_d, cap_bb, cap_adv = text_outline(FONT_SANS, CAPTION, 11.5, tracking=4.4, wght=550)
TITLE_LX0 = title_adv / 2 + 36
TITLE_LX1 = TITLE_LX0 + 78
CAP_LX0 = cap_adv / 2 + 26
CAP_LX1 = CAP_LX0 + 76

# ---------------------------------------------------------------- plocice
tiles = []
for idx, (label, slug, color) in enumerate(TECH):
    col = idx % COLS
    row = idx // COLS
    cx = GRID_X0 + TILE_W / 2 + col * (TILE_W + GAP_X)
    cy = (ROW1_Y if row == 0 else ROW2_Y) + TILE_H / 2
    ip = icon_path(slug)
    lab_d, lab_bb, lab_adv = text_outline(FONT_SANS, label, 11, tracking=1.5, wght=600)

    intro = 0.30 + idx * 0.055
    t0 = 0.08 + idx * STEP
    keys = [0.0, t0, t0 + 0.14, t0 + 0.42, t0 + 0.55, CYCLE]
    kt = ";".join(fmt_x(k / CYCLE) for k in keys)

    tiles.append(
        f'''<g transform="translate({cx:.0f} {cy:.0f})">
        <g opacity="0">
          <animate attributeName="opacity" from="0" to="1" begin="{intro:.2f}s" dur="0.45s" fill="freeze"/>
          <animateTransform attributeName="transform" type="translate" from="0 16" to="0 0" begin="{intro:.2f}s" dur="0.55s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.7 0.25 1"/>
          <g>
            <animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -6;0 -5;0 0;0 0" keyTimes="{kt}" dur="{CYCLE}s" begin="{WAVE_BEGIN}s" repeatCount="indefinite"/>
            <rect x="{-TILE_W / 2}" y="{-TILE_H / 2 + 7}" width="{TILE_W}" height="{TILE_H}" rx="18" fill="{SHADOW}" opacity="{TILE_SH_OP}" filter="url(#tileBlur)"/>
            <rect x="{-TILE_W / 2}" y="{-TILE_H / 2}" width="{TILE_W}" height="{TILE_H}" rx="18" fill="url(#tileGrad)" stroke="{TILE_S}" stroke-width="1.2"/>
            <rect x="{-TILE_W / 2 + 1.5}" y="{-TILE_H / 2 + 1.5}" width="{TILE_W - 3}" height="{TILE_H - 3}" rx="17" fill="none" stroke="#FFFFFF" stroke-opacity="{GLOSS_OP}" stroke-width="1"/>
            <path d="{ip}" transform="translate(-17 -33) scale(1.4167)" fill="{color}"/>
            <path d="{lab_d}" transform="translate({-lab_adv / 2:.1f} 40)" fill="#EFE5D6"/>
            <rect x="{-TILE_W / 2 - 4}" y="{-TILE_H / 2 - 4}" width="{TILE_W + 8}" height="{TILE_H + 8}" rx="22" fill="none" stroke="{AMBER}" stroke-width="2.5" opacity="0">
              <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt}" dur="{CYCLE}s" begin="{WAVE_BEGIN}s" repeatCount="indefinite"/>
            </rect>
          </g>
        </g>
      </g>'''
    )

# ---------------------------------------------------------------- dekoracija
SPARK = "M0 -10 C1.5 -3 3 -1.5 10 0 C3 1.5 1.5 3 0 10 C-1.5 3 -3 1.5 -10 0 C-3 -1.5 -1.5 -3 0 -10Z"
stars_cfg = [
    (150, 122, 0.78, TEAL, 3.0, "-0.4s", 30),
    (1050, 120, 0.72, AMBER, 2.5, "-1.5s", 26),
    (72, 476, 0.70, AMBER, 2.8, "-1.0s", 32),
    (1128, 478, 0.65, TEAL, 3.2, "-2.0s", 28),
]
stars = []
for sx, sy, sc, col, dur, begin, rot in stars_cfg:
    stars.append(
        f'<g transform="translate({sx:.0f} {sy:.0f}) scale({sc})" opacity="0.15">'
        f'<animate attributeName="opacity" values="0.15;1;0.25;0.9;0.15" keyTimes="0;0.25;0.5;0.75;1" dur="{dur}s" begin="{begin}" repeatCount="indefinite"/>'
        f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{rot}s" repeatCount="indefinite"/>'
        f'<path d="{SPARK}" fill="{col}"/></g></g>'
    )

squares_cfg = [
    (176, 66, 6, AMBER, 22, 7.5, 0.0),
    (1020, 72, 5, TEAL, 20, 8.4, -2.2),
    (140, 470, 6, RUST, 20, 8.0, -1.4),
    (1052, 474, 5, AMBER, 22, 7.2, -3.1),
]
squares = []
for sx, sy, s, col, rise, dur, begin in squares_cfg:
    squares.append(
        f'<g transform="translate({sx} {sy})">'
        f'<animateTransform attributeName="transform" type="translate" values="{sx} {sy};{sx} {sy - rise}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
        f'<rect x="{-s / 2}" y="{-s / 2}" width="{s}" height="{s}" fill="{col}" opacity="0">'
        f'<animate attributeName="opacity" values="0;0.8;0.8;0" keyTimes="0;0.15;0.7;1" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/></rect></g>'
    )

dots = []
for side in (0, 1):
    x0 = 46 if side == 0 else 1104
    for r in range(5):
        for c in range(4):
            dx = x0 + c * 11
            dy = 44 + r * 11
            op = 0.42 - r * 0.06
            dots.append(f'<circle cx="{dx}" cy="{dy}" r="1.5" fill="{AMBER}" opacity="{op:.2f}"/>')

# ---------------------------------------------------------------- sastavi SVG
BREATHE = '<animate attributeName="opacity" values="1;0.62;1" dur="7.5s" repeatCount="indefinite"/>' if DARK else ""
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Tech stack: TypeScript, JavaScript, Python, Java, React, Next.js, Node.js, Flutter, PostgreSQL, MongoDB, SQLite, Three.js, Git, Figma, Arduino, Vercel.">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{PAPER0}"/><stop offset="1" stop-color="{PAPER1}"/>
    </linearGradient>
    <linearGradient id="tileGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{TILE_T}"/><stop offset="1" stop-color="{TILE_B}"/>
    </linearGradient>
    <radialGradient id="glowTop" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{GLOW_C}" stop-opacity="{GLOW_OP}"/><stop offset="1" stop-color="{GLOW_C}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowWarm" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#F5C47E" stop-opacity="{WARM_OP}"/><stop offset="0.55" stop-color="#F5C47E" stop-opacity="{WARM_MID}"/><stop offset="1" stop-color="#F5C47E" stop-opacity="0"/>
    </radialGradient>
    <filter id="blurShadow" x="-25%" y="-25%" width="150%" height="160%"><feGaussianBlur stdDeviation="24"/></filter>
    <filter id="tileBlur" x="-40%" y="-40%" width="180%" height="190%"><feGaussianBlur stdDeviation="6"/></filter>
    <filter id="grain" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" stitchTiles="stitch" result="n"/>
      <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.36  0 0 0 0 0.28  0 0 0 0 0.19  0.8 0.8 0.8 0 -0.72"/>
    </filter>
  </defs>

  <!-- pozadina -->
  <rect width="{W}" height="{H}" fill="url(#bgGrad)"/>
  <ellipse cx="160" cy="20" rx="480" ry="300" fill="url(#glowTop)"/>
  <ellipse cx="1110" cy="{H - 60}" rx="480" ry="320" fill="url(#glowWarm)">{BREATHE}</ellipse>
  <rect width="{W}" height="{H}" filter="url(#grain)" opacity="{GRAIN_OP}"/>
  <rect x="26" y="26" width="{W - 52}" height="{H - 52}" rx="24" fill="none" stroke="{INK}" stroke-opacity="0.16" stroke-width="1.5"/>
  {"".join(dots)}

  <!-- naslov -->
  <g transform="translate(600 {TITLE_Y})">
    <g opacity="0">
      <animate attributeName="opacity" from="0" to="1" begin="0.15s" dur="0.6s" fill="freeze"/>
      <path d="{title_d}" transform="translate({-title_adv / 2:.1f} 0)" fill="{INK}"/>
      <line x1="{TITLE_LX0:.0f}" y1="-11" x2="{TITLE_LX1:.0f}" y2="-11" stroke="{AMBER}" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="78" stroke-dashoffset="78">
        <animate attributeName="stroke-dashoffset" from="78" to="0" begin="0.45s" dur="0.65s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.3 0.2 0.2 1"/>
      </line>
      <line x1="{-TITLE_LX0:.0f}" y1="-11" x2="{-TITLE_LX1:.0f}" y2="-11" stroke="{AMBER}" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="78" stroke-dashoffset="78">
        <animate attributeName="stroke-dashoffset" from="78" to="0" begin="0.45s" dur="0.65s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.3 0.2 0.2 1"/>
      </line>
      <g fill="{AMBER}" opacity="0">
        <animate attributeName="opacity" to="1" begin="0.95s" dur="0.35s" fill="freeze"/>
        <rect x="{TITLE_LX1 + 8:.0f}" y="-15" width="8" height="8" transform="rotate(45 {TITLE_LX1 + 12:.0f} -11)"/>
        <rect x="{-TITLE_LX1 - 16:.0f}" y="-15" width="8" height="8" transform="rotate(45 {-TITLE_LX1 - 12:.0f} -11)"/>
      </g>
    </g>
  </g>

  <!-- plocice sa tehnologijama -->
  <g>
    {''.join(tiles)}
  </g>

  <!-- zvezdice i pikseli -->
  {"".join(stars)}
  {"".join(squares)}

  <!-- potpis ispod -->
  <g transform="translate(600 {CAP_Y})">
    <g opacity="0">
      <animate attributeName="opacity" from="0" to="1" begin="1.25s" dur="0.7s" fill="freeze"/>
      <path d="{cap_d}" transform="translate({-cap_adv / 2:.1f} 0)" fill="{MUTED}"/>
      <line x1="{-CAP_LX1:.0f}" y1="-4" x2="{-CAP_LX0:.0f}" y2="-4" stroke="{AMBER}" stroke-width="1.5" opacity="0.7"/>
      <line x1="{CAP_LX0:.0f}" y1="-4" x2="{CAP_LX1:.0f}" y2="-4" stroke="{AMBER}" stroke-width="1.5" opacity="0.7"/>
      <rect x="{-CAP_LX1 - 9:.0f}" y="-7.5" width="7" height="7" fill="{AMBER}" transform="rotate(45 {-CAP_LX1 - 5.5:.0f} -4)"/>
      <rect x="{CAP_LX1 + 2:.0f}" y="-7.5" width="7" height="7" fill="{AMBER}" transform="rotate(45 {CAP_LX1 + 5.5:.0f} -4)"/>
    </g>
  </g>
</svg>
'''

OUT.write_text(svg, encoding="utf-8")
print("wrote", OUT.name, f"{OUT.stat().st_size / 1024:.0f} KB", "| canvas", W, H)
print("grid x0", GRID_X0, "| title adv", round(title_adv), "| cap adv", round(cap_adv), "| cap_y", CAP_Y)
