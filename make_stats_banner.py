# Generise animirani stats panel za GitHub profil (Amertos) -> stats.svg
# Podaci: scripts/stats_data.json (osvezi sa: py -3 scripts/fetch_stats.py)
# Stil: isti kao hero.svg i stack.svg (papir, sljiva, zlatna, terakota, teal)
import json
import math
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
FONT_SANS = ROOT / "scripts" / "fonts" / "Montserrat.ttf"
DATA = ROOT / "scripts" / "stats_data.json"
DARK = "--dark" in sys.argv
OUT = ROOT / ("stats_dark.svg" if DARK else "stats.svg")

AMBER = "#E0A157" if DARK else "#DFA058"
RUST = "#D08A5C" if DARK else "#C97F4F"
TEAL = "#8FBAB2" if DARK else "#7FA9A1"
CREAM = "#E9DFD0"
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

stats = json.loads(DATA.read_text(encoding="utf-8"))

W, H = 1200, 518
TITLE = "BY THE NUMBERS"
CAPTION = "STILL COUNTING"
TITLE_Y, CAP_Y = 98, 474
CONTENT_TOP = 150
TILE_W, TILE_H = 250, 128
GAP = 22
CARD_X, CARD_W = 595, 554
CARD_H = 2 * TILE_H + GAP

LANG_COLORS = {
    "TypeScript": "#4C97E8", "JavaScript": "#F7DF1E", "Python": "#4B9BD8",
    "HTML": "#E8734A", "CSS": "#6AA9E0", "Java": "#F89820", "C#": "#68B36B",
    "C++": "#7A9BE8", "C": "#9AA7B8", "PHP": "#8E8FD8", "Dart": "#54C5F8",
    "SQL": "#63B3D8", "Vue": "#6FC7A0", "Kotlin": "#C792EA", "Shell": "#9CCB86",
    "Jupyter Notebook": "#F0A35E", "Svelte": "#F2734A", "Swift": "#F07A5A",
}
FALLBACK = ["#B58AA5", "#9CCB86", "#D8C3A0", "#7FA9A1", "#DFA058"]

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


def glyph_adv(ch, size, wght):
    font = _load_font(FONT_SANS, wght)
    upem = font["head"].unitsPerEm
    cmap = font.getBestCmap()
    gname = cmap[ord(ch)]
    return font["hmtx"][gname][0] * size / upem


_uid = 0


def next_id(prefix):
    global _uid
    _uid += 1
    return f"{prefix}{_uid}"


# ------------------------------------------------------------------ odometer brojevi
def odometer(number, size, fill, begin, tracking=1.0, wght=700):
    """Vraca (svg, sirina). Broj se 'otkotrlja' kao mehanicki brojac."""
    text = f"{number:,}"
    lh = 0.82 * size
    win_top = -0.78 * size
    win_h = 0.80 * size
    out = []
    x = 0.0
    col = 0
    for ch in text:
        if ch.isdigit():
            d = int(ch)
            adv = glyph_adv("0", size, wght)
            cid = next_id("dg")
            clip = (f'<clipPath id="{cid}"><rect x="{x - 5:.1f}" y="{win_top:.1f}" width="{adv + 10:.1f}" height="{win_h:.1f}"/></clipPath>')
            strip = []
            for k in range(10):
                kd, _ = text_outline(FONT_SANS, str(k), size, 0.0, wght)
                strip.append(f'<path d="{kd}" transform="translate({x:.1f} {k * lh:.1f})"/>')
            anim = ""
            if d > 0:
                anim = (f'<animateTransform attributeName="transform" type="translate" from="0 0" to="0 {-d * lh:.1f}" '
                        f'begin="{begin + col * 0.075:.2f}s" dur="1.25s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.15 0.7 0.2 1"/>')
            out.append(f'{clip}<g clip-path="url(#{cid})"><g fill="{fill}"><animateTransform attributeName="transform" type="translate" from="0 0" to="0 0" dur="1s" begin="indefinite"/>{"".join(strip)}</g>{anim}</g>' if False else
                       f'{clip}<g clip-path="url(#{cid})"><g fill="{fill}">{"".join(strip)}{anim}</g></g>')
            x += adv + tracking
            col += 1
        else:
            cd, cadv = text_outline(FONT_SANS, ch, size, 0.0, wght)
            out.append(f'<path d="{cd}" transform="translate({x:.1f} 0)" fill="{fill}"/>')
            x += cadv + tracking
            col += 1
    return "".join(out), x - tracking


# ------------------------------------------------------------------ ikonice na plocicama
def icon_star():
    pts = []
    for k in range(10):
        r = 11.5 if k % 2 == 0 else 4.9
        a = math.radians(-90 + k * 36)
        pts.append(f"{r * math.cos(a):.2f} {r * math.sin(a):.2f}")
    return f'<path d="M {" L ".join(pts)} Z" fill="{AMBER}"/>'


def icon_commit():
    return (f'<g stroke="{TEAL}" stroke-width="2.6" fill="none" stroke-linecap="round">'
            f'<line x1="-13" y1="0" x2="-5.5" y2="0"/><line x1="5.5" y1="0" x2="13" y2="0"/>'
            f'<circle cx="0" cy="0" r="5"/></g>')


def icon_repo():
    return (f'<g stroke="{RUST}" stroke-width="2.4" fill="none">'
            f'<rect x="-11" y="-10" width="22" height="8" rx="3"/>'
            f'<rect x="-11" y="2" width="22" height="8" rx="3"/></g>')


def icon_people():
    return (f'<g fill="{CREAM}">'
            f'<g opacity="0.55"><circle cx="6" cy="-5" r="3.4"/><path d="M 0.5 10 Q 1.5 2 6 2 Q 11 2 12 10 Z"/></g>'
            f'<circle cx="-4.5" cy="-4" r="4.2"/><path d="M -13 10 Q -13 1 -4.5 1 Q 4 1 4 10 Z"/></g>')


# ------------------------------------------------------------------ plocice sa brojevima
metrics = [
    ("GITHUB STARS", stats["stars"], AMBER, icon_star(), 0.0),
    ("COMMITS", stats["commits"], TEAL, icon_commit(), 0.09),
    ("REPOSITORIES", stats["repos"], RUST, icon_repo(), 0.18),
    ("FOLLOWERS", stats["followers"], CREAM, icon_people(), 0.27),
]

tiles = []
NUM_SIZE = 50
for i, (label, value, accent, icon, lay) in enumerate(metrics):
    col = i % 2
    row = i // 2
    cx = 51 + TILE_W / 2 + col * (TILE_W + GAP)
    cy = CONTENT_TOP + TILE_H / 2 + row * (TILE_H + GAP)
    intro = 0.25 + i * 0.08
    lab_d, _ = text_outline(FONT_SANS, label, 10.5, tracking=2.2, wght=600)
    num_svg, num_w = odometer(value, NUM_SIZE, accent, 0.70 + lay, tracking=1.0, wght=700)
    if num_w > 200:
        num_svg, num_w = odometer(value, 42, accent, 0.70 + lay, tracking=1.0, wght=700)
    tiles.append(
        f'''<g transform="translate({cx:.0f} {cy:.0f})">
        <g opacity="0">
          <animate attributeName="opacity" from="0" to="1" begin="{intro:.2f}s" dur="0.45s" fill="freeze"/>
          <animateTransform attributeName="transform" type="translate" from="0 16" to="0 0" begin="{intro:.2f}s" dur="0.55s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.7 0.25 1"/>
          <rect x="{-TILE_W / 2}" y="{-TILE_H / 2 + 7}" width="{TILE_W}" height="{TILE_H}" rx="18" fill="{SHADOW}" opacity="{TILE_SH_OP}" filter="url(#tileBlur)"/>
          <rect x="{-TILE_W / 2}" y="{-TILE_H / 2}" width="{TILE_W}" height="{TILE_H}" rx="18" fill="url(#tileGrad)" stroke="{TILE_S}" stroke-width="1.2"/>
          <rect x="{-TILE_W / 2 + 1.5}" y="{-TILE_H / 2 + 1.5}" width="{TILE_W - 3}" height="{TILE_H - 3}" rx="17" fill="none" stroke="#FFFFFF" stroke-opacity="{GLOSS_OP}" stroke-width="1"/>
          <path d="{lab_d}" transform="translate({-TILE_W / 2 + 25:.0f} {-TILE_H / 2 + 33:.0f})" fill="#B9AD9C"/>
          <g transform="translate({-TILE_W / 2 + 25:.0f} {-TILE_H / 2 + 97:.0f})">{num_svg}</g>
          <g transform="translate({TILE_W / 2 - 43:.0f} {-TILE_H / 2 + 31:.0f})">{icon}</g>
        </g>
      </g>'''
    )

# ------------------------------------------------------------------ kartica: top jezici
card_cx = CARD_X + CARD_W / 2
card_cy = CONTENT_TOP + CARD_H / 2
lx = -CARD_W / 2 + 34
rx = CARD_W / 2 - 34
bar_x = lx
bar_max = rx - lx

langs = stats["languages"][:5]
rows_svg = []
HDR_Y = -103
DIV_Y = -86
ROW0 = -58
PITCH = 40
for i, lang in enumerate(langs):
    base = ROW0 + i * PITCH
    name = lang["name"]
    color = LANG_COLORS.get(name, FALLBACK[i % len(FALLBACK)])
    pct_txt = f"{lang['pct']:.1f}%"
    name_d, _ = text_outline(FONT_SANS, name, 12.5, tracking=0.9, wght=600)
    pct_d, pct_w = text_outline(FONT_SANS, pct_txt, 12, tracking=0.6, wght=600)
    w_px = max(bar_max * lang["pct"] / 100.0, 6)
    rows_svg.append(
        f'<g opacity="0">'
        f'<animate attributeName="opacity" from="0" to="1" begin="{0.75 + i * 0.10:.2f}s" dur="0.4s" fill="freeze"/>'
        f'<path d="{name_d}" transform="translate({lx:.0f} {base:.0f})" fill="#EFE5D6"/>'
        f'<path d="{pct_d}" transform="translate({rx - pct_w:.1f} {base:.0f})" fill="{AMBER}"/>'
        f'<rect x="{bar_x:.0f}" y="{base + 11:.0f}" width="{bar_max:.0f}" height="8" rx="4" fill="#FFFFFF" opacity="0.08"/>'
        f'<rect x="{bar_x:.0f}" y="{base + 11:.0f}" width="0" height="8" rx="4" fill="{color}">'
        f'<animate attributeName="width" from="0" to="{w_px:.1f}" begin="{0.95 + i * 0.12:.2f}s" dur="1.05s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.7 0.25 1"/>'
        f'</rect></g>'
    )

hdr_d, _ = text_outline(FONT_SANS, "TOP LANGUAGES", 11.5, tracking=2.6, wght=650)
card = f'''<g transform="translate({card_cx:.0f} {card_cy:.0f})">
    <g opacity="0">
      <animate attributeName="opacity" from="0" to="1" begin="0.50s" dur="0.5s" fill="freeze"/>
      <animateTransform attributeName="transform" type="translate" from="0 18" to="0 0" begin="0.50s" dur="0.6s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.7 0.25 1"/>
      <rect x="{-CARD_W / 2}" y="{-CARD_H / 2 + 7}" width="{CARD_W}" height="{CARD_H}" rx="18" fill="{SHADOW}" opacity="{TILE_SH_OP}" filter="url(#tileBlur)"/>
      <rect x="{-CARD_W / 2}" y="{-CARD_H / 2}" width="{CARD_W}" height="{CARD_H}" rx="18" fill="url(#tileGrad)" stroke="{TILE_S}" stroke-width="1.2"/>
      <rect x="{-CARD_W / 2 + 1.5}" y="{-CARD_H / 2 + 1.5}" width="{CARD_W - 3}" height="{CARD_H - 3}" rx="17" fill="none" stroke="#FFFFFF" stroke-opacity="{GLOSS_OP}" stroke-width="1"/>
      <rect x="{lx - 14:.0f}" y="{HDR_Y - 7:.0f}" width="7" height="7" fill="{AMBER}" transform="rotate(45 {lx - 10.5:.0f} {HDR_Y - 3.5:.0f})"/>
      <path d="{hdr_d}" transform="translate({lx + 2:.0f} {HDR_Y:.0f})" fill="#EFE5D6"/>
      <line x1="{lx:.0f}" y1="{DIV_Y:.0f}" x2="{rx:.0f}" y2="{DIV_Y:.0f}" stroke="#FFFFFF" stroke-opacity="0.12" stroke-width="1"/>
      {"".join(rows_svg)}
    </g>
  </g>'''

# ------------------------------------------------------------------ naslov + dekoracija
title_d, title_adv = text_outline(FONT_SANS, TITLE, 31, tracking=9.5, wght=650)
cap_d, cap_adv = text_outline(FONT_SANS, CAPTION, 11.5, tracking=4.4, wght=550)
TL0 = title_adv / 2 + 36
TL1 = TL0 + 78
CL0 = cap_adv / 2 + 26
CL1 = CL0 + 76

SPARK = "M0 -10 C1.5 -3 3 -1.5 10 0 C3 1.5 1.5 3 0 10 C-1.5 3 -3 1.5 -10 0 C-3 -1.5 -1.5 -3 0 -10Z"
stars_cfg = [
    (135, 122, 0.78, TEAL, 3.0, "-0.4s", 30),
    (1065, 120, 0.72, AMBER, 2.5, "-1.5s", 26),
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
            dots.append(f'<circle cx="{x0 + c * 11}" cy="{44 + r * 11}" r="1.5" fill="{AMBER}" opacity="{0.42 - r * 0.06:.2f}"/>')

# ------------------------------------------------------------------ sastavi SVG
BREATHE = '<animate attributeName="opacity" values="1;0.62;1" dur="7.5s" repeatCount="indefinite"/>' if DARK else ""
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="GitHub stats for Amer Biberovic: {stats['stars']} stars, {stats['commits']} commits, {stats['repos']} repositories, {stats['followers']} followers. Top languages: {', '.join(l['name'] + ' ' + str(l['pct']) + '%' for l in langs)}.">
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
      <line x1="{TL0:.0f}" y1="-11" x2="{TL1:.0f}" y2="-11" stroke="{AMBER}" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="78" stroke-dashoffset="78">
        <animate attributeName="stroke-dashoffset" from="78" to="0" begin="0.45s" dur="0.65s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.3 0.2 0.2 1"/>
      </line>
      <line x1="{-TL0:.0f}" y1="-11" x2="{-TL1:.0f}" y2="-11" stroke="{AMBER}" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="78" stroke-dashoffset="78">
        <animate attributeName="stroke-dashoffset" from="78" to="0" begin="0.45s" dur="0.65s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.3 0.2 0.2 1"/>
      </line>
      <g fill="{AMBER}" opacity="0">
        <animate attributeName="opacity" to="1" begin="0.95s" dur="0.35s" fill="freeze"/>
        <rect x="{TL1 + 8:.0f}" y="-15" width="8" height="8" transform="rotate(45 {TL1 + 12:.0f} -11)"/>
        <rect x="{-TL1 - 16:.0f}" y="-15" width="8" height="8" transform="rotate(45 {-TL1 - 12:.0f} -11)"/>
      </g>
    </g>
  </g>

  <!-- brojke -->
  <g>
    {''.join(tiles)}
  </g>

  <!-- top jezici -->
  {card}

  {"".join(stars)}
  {"".join(squares)}

  <!-- potpis ispod -->
  <g transform="translate(600 {CAP_Y})">
    <g opacity="0">
      <animate attributeName="opacity" from="0" to="1" begin="1.30s" dur="0.7s" fill="freeze"/>
      <path d="{cap_d}" transform="translate({-cap_adv / 2:.1f} 0)" fill="{MUTED}"/>
      <line x1="{-CL1:.0f}" y1="-4" x2="{-CL0:.0f}" y2="-4" stroke="{AMBER}" stroke-width="1.5" opacity="0.7"/>
      <line x1="{CL0:.0f}" y1="-4" x2="{CL1:.0f}" y2="-4" stroke="{AMBER}" stroke-width="1.5" opacity="0.7"/>
      <rect x="{-CL1 - 9:.0f}" y="-7.5" width="7" height="7" fill="{AMBER}" transform="rotate(45 {-CL1 - 5.5:.0f} -4)"/>
      <rect x="{CL1 + 2:.0f}" y="-7.5" width="7" height="7" fill="{AMBER}" transform="rotate(45 {CL1 + 5.5:.0f} -4)"/>
    </g>
  </g>
</svg>
'''

OUT.write_text(svg, encoding="utf-8")
print("wrote", OUT.name, f"{OUT.stat().st_size / 1024:.0f} KB")
print("stars", stats["stars"], "commits", stats["commits"], "repos", stats["repos"], "followers", stats["followers"])
print("langs", [(l["name"], l["pct"]) for l in langs])
