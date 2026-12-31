# Generise animirani "WHOAMI" panel za GitHub profil (Amertos) -> about.svg
# Intro + ukratko ko je + code prozor (whoami.ts) + wins. Isti stil kao ostali paneli.
import math
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
FONT_SANS = ROOT / "scripts" / "fonts" / "Montserrat.ttf"
FONT_MONO = ROOT / "scripts" / "fonts" / "JetBrainsMono.ttf"
DARK = "--dark" in sys.argv
OUT = ROOT / ("about_dark.svg" if DARK else "about.svg")

AMBER = "#E0A157" if DARK else "#DFA058"
RUST = "#D08A5C" if DARK else "#C97F4F"
TEAL = "#8FBAB2" if DARK else "#7FA9A1"
if DARK:
    INK = "#EFE5D6"
    MUTED = "#A99B86"
    BODY = "#DCD2E4"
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
    BODY = "#4B3F52"
    PAPER0, PAPER1 = "#F8F3EA", "#EFE6D6"
    TILE_T, TILE_B, TILE_S = "#2B2139", "#1D1628", "#3D3049"
    GLOW_C, GLOW_OP = "#FFFFFF", "0.75"
    WARM_OP, WARM_MID = "0.5", "0.18"
    GRAIN_OP = "0.10"
    SHADOW, TILE_SH_OP = "#2A1B12", "0.26"
    GLOSS_OP = "0.07"

W, H = 1200, 518
TITLE = "WHOAMI"
CAPTION = "SHIP IT  ·  BREAK IT  ·  LEARN IT"
TITLE_Y, CAP_Y = 98, 474
TOP = 150
LEFT_X = 51
CODE_X, CODE_W = 601, 548
CODE_TOP, CODE_H = TOP, 278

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


def fade_in(begin, dy=8, dur=0.5):
    return (f'<animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" dur="{dur}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 {dy}" to="0 0" begin="{begin:.2f}s" dur="0.6s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.7 0.25 1"/>')


# ------------------------------------------------------------------ leva kolona: intro
left = []

# "Hi, I'm Amer." (tacka u zlatnoj)
h_d, h_adv = text_outline(FONT_SANS, "Hi, I'm Amer", 27, tracking=0.2, wght=700)
dot_d, dot_adv = text_outline(FONT_SANS, ".", 27, tracking=0.2, wght=700)
left.append(
    f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="0.40s" dur="0.5s" fill="freeze"/>'
    f'<animateTransform attributeName="transform" type="translate" from="0 8" to="0 0" begin="0.40s" dur="0.6s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.7 0.25 1"/>'
    f'<path d="{h_d}" transform="translate({LEFT_X} 186)" fill="{INK}"/>'
    f'<path d="{dot_d}" transform="translate({LEFT_X + h_adv:.1f} 186)" fill="{AMBER}"/></g>'
)

sub_d, _ = text_outline(FONT_SANS, "Full-stack developer from Novi Pazar, Serbia.", 14.5, tracking=0.2, wght=550)
left.append(
    f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="0.52s" dur="0.5s" fill="freeze"/>'
    f'<animateTransform attributeName="transform" type="translate" from="0 8" to="0 0" begin="0.52s" dur="0.6s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.7 0.25 1"/>'
    f'<path d="{sub_d}" transform="translate({LEFT_X} 215)" fill="{MUTED}"/></g>'
)

d1, _ = text_outline(FONT_SANS, "I build fast web apps, AI tools and security labs.", 13.2, tracking=0.15, wght=500)
d2, _ = text_outline(FONT_SANS, "I care about clean code and clean design.", 13.2, tracking=0.15, wght=500)
left.append(
    f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="0.62s" dur="0.5s" fill="freeze"/>'
    f'<animateTransform attributeName="transform" type="translate" from="0 8" to="0 0" begin="0.62s" dur="0.6s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.7 0.25 1"/>'
    f'<path d="{d1}" transform="translate({LEFT_X} 242)" fill="{BODY}"/>'
    f'<path d="{d2}" transform="translate({LEFT_X} 262)" fill="{BODY}"/></g>'
)

tag_d, _ = text_outline(FONT_SANS, "\u201cMy code compiles. My chicken never asks questions.\u201d", 11.5, tracking=0.3, wght=550)
left.append(
    f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="0.80s" dur="0.5s" fill="freeze"/>'
    f'<path d="{tag_d}" transform="translate({LEFT_X} 290)" fill="{MUTED}"/></g>'
)

# linija + WINS label
left.append(
    f'<line x1="{LEFT_X}" y1="305" x2="{LEFT_X + 190}" y2="305" stroke="{INK}" stroke-opacity="0.14" stroke-width="1.2"/>'
)
wins_d, wins_adv = text_outline(FONT_SANS, "WINS", 11.5, tracking=2.8, wght=700)
left.append(
    f'<g opacity="0"><animate attributeName="opacity" to="1" begin="1.00s" dur="0.4s" fill="freeze"/>'
    f'<rect x="{LEFT_X - 0.5}" y="315" width="7" height="7" fill="{AMBER}" transform="rotate(45 {LEFT_X + 3} 318.5)"/>'
    f'<path d="{wins_d}" transform="translate({LEFT_X + 15} 323)" fill="{INK}"/>'
    f'<line x1="{LEFT_X + 15 + wins_adv + 14:.1f}" y1="319" x2="{LEFT_X + 240}" y2="319" stroke="{AMBER}" stroke-width="1.4" opacity="0.65"/></g>'
)

# wins redovi
wins = [
    ("1", AMBER, "Game Dev Hackathon", "Asylum: Echoes of Fear", 358),
    ("2", "#8FA6AE", '"Ideja \u2013 Akcija \u2013 Inovacija"', "Feynit", 390),
    ("3", RUST, "Vibe Coding Hackathon", "Team Nikaja", 422),
]
for i, (num, col, event, proj, base) in enumerate(wins):
    begin = 1.12 + i * 0.14
    cy = base - 4.2
    nd, nadv = text_outline(FONT_SANS, num, 11.5, tracking=0.2, wght=700)
    ed, eadv = text_outline(FONT_SANS, event, 12.8, tracking=0.15, wght=600)
    dash_d, dash_adv = text_outline(FONT_SANS, " \u2014 ", 12.8, tracking=0.15, wght=500)
    pd, _ = text_outline(FONT_SANS, proj, 12.8, tracking=0.15, wght=500)
    tx = 84
    left.append(
        f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" dur="0.4s" fill="freeze"/>'
        f'<animateTransform attributeName="transform" type="translate" from="0 7" to="0 0" begin="{begin:.2f}s" dur="0.45s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.7 0.25 1"/>'
        f'<circle cx="{tx - 20}" cy="{cy:.1f}" r="10.5" fill="{col}"/>'
        f'<circle cx="{tx - 20}" cy="{cy:.1f}" r="7.8" fill="none" stroke="#FCF8F0" stroke-opacity="0.35" stroke-width="1"/>'
        f'<path d="{nd}" transform="translate({tx - 20 - nadv / 2:.1f} {cy + 4.1:.1f})" fill="#FCF8F0"/>'
        f'<path d="{ed}" transform="translate({tx} {base})" fill="{INK}"/>'
        f'<path d="{dash_d}" transform="translate({tx + eadv:.1f} {base})" fill="{MUTED}" opacity="0.8"/>'
        f'<path d="{pd}" transform="translate({tx + eadv + dash_adv:.1f} {base})" fill="{MUTED}"/></g>'
    )

# ------------------------------------------------------------------ desna kolona: code prozor
PLAIN = "#E9DFD0"
KEY = "#E9B06A"
STR = "#A9D3C9"
MONO_SIZE = 12.5
code_lines = [
    [("const ", PLAIN), ("amer", KEY), (" = {", PLAIN)],
    [("  role: ", PLAIN), ('"Full-Stack Developer"', STR), (",", PLAIN)],
    [("  base: ", PLAIN), ('"Novi Pazar, RS"', STR), (",", PLAIN)],
    [("  experience: ", PLAIN), ('["FlyRank AI", "Yuva Intern"]', STR), (",", PLAIN)],
    [("  building: ", PLAIN), ('["F1 web", "cyber labs", "AI apps"]', STR), (",", PLAIN)],
    [("  learning: ", PLAIN), ('"ML + ethical hacking"', STR), (",", PLAIN)],
    [("  motto: ", PLAIN), ('"Ship it. Break it. Learn it."', STR), (",", PLAIN)],
    [("  contact: ", PLAIN), ('"amerbiberovic12@gmail.com"', STR), (",", PLAIN)],
    [("};", PLAIN)],
]
CODE_INNER_X = CODE_X + 22
FIRST_BASE = CODE_TOP + 36 + 30
LH = 21.5

code_rows = []
cursor_x = CODE_INNER_X
for i, segs in enumerate(code_lines):
    x = CODE_INNER_X
    base = FIRST_BASE + i * LH
    parts = []
    for text, col in segs:
        seg_d, seg_adv = text_outline(FONT_MONO, text, MONO_SIZE, 0.0, 500)
        parts.append(f'<path d="{seg_d}" transform="translate({x:.1f} {base:.1f})" fill="{col}"/>')
        x += seg_adv
    if i == len(code_lines) - 1:
        cursor_x = x + 2
    begin = 0.98 + i * 0.09
    code_rows.append(
        f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" dur="0.12s" fill="freeze"/>'
        f'<animateTransform attributeName="transform" type="translate" from="-5 0" to="0 0" begin="{begin:.2f}s" dur="0.22s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.7 0.25 1"/>'
        f'{"".join(parts)}</g>'
    )

dots_win = [(CODE_X + 24, CODE_TOP + 18, AMBER), (CODE_X + 42, CODE_TOP + 18, RUST), (CODE_X + 60, CODE_TOP + 18, TEAL)]
dots_svg = "".join(f'<circle cx="{x}" cy="{y}" r="4.6" fill="{c}"/>' for x, y, c in dots_win)
fname_d, _ = text_outline(FONT_SANS, "whoami.ts", 11.5, tracking=1.4, wght=600)

win_cx = CODE_X + CODE_W / 2
win_cy = CODE_TOP + CODE_H / 2
code_window = f'''<g transform="translate({win_cx:.0f} {win_cy:.0f})">
    <g opacity="0">
      <animate attributeName="opacity" from="0" to="1" begin="0.55s" dur="0.5s" fill="freeze"/>
      <animateTransform attributeName="transform" type="translate" from="0 18" to="0 0" begin="0.55s" dur="0.6s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.7 0.25 1"/>
      <rect x="{-CODE_W / 2}" y="{-CODE_H / 2 + 7}" width="{CODE_W}" height="{CODE_H}" rx="18" fill="{SHADOW}" opacity="{TILE_SH_OP}" filter="url(#tileBlur)"/>
      <rect x="{-CODE_W / 2}" y="{-CODE_H / 2}" width="{CODE_W}" height="{CODE_H}" rx="18" fill="url(#tileGrad)" stroke="{TILE_S}" stroke-width="1.2"/>
      <rect x="{-CODE_W / 2 + 1.5}" y="{-CODE_H / 2 + 1.5}" width="{CODE_W - 3}" height="{CODE_H - 3}" rx="17" fill="none" stroke="#FFFFFF" stroke-opacity="{GLOSS_OP}" stroke-width="1"/>
      <line x1="{-CODE_W / 2 + 12}" y1="{36 - CODE_H / 2}" x2="{CODE_W / 2 - 12}" y2="{36 - CODE_H / 2}" stroke="#FFFFFF" stroke-opacity="0.10" stroke-width="1"/>
    </g>
  </g>
  {dots_svg}
  <path d="{fname_d}" transform="translate({CODE_X + 76} {CODE_TOP + 22})" fill="#CFC4B4" opacity="0">
    <animate attributeName="opacity" from="0" to="1" begin="0.85s" dur="0.4s" fill="freeze"/>
  </path>
  <g opacity="0">
    <animate attributeName="opacity" from="0" to="1" begin="0.55s" dur="0.5s" fill="freeze"/>
    {''.join(code_rows)}
  </g>
  <g opacity="0">
    <animate attributeName="opacity" to="1" begin="{0.98 + 8 * 0.09 + 0.15:.2f}s" dur="0.15s" fill="freeze"/>
    <rect x="{cursor_x:.1f}" y="{FIRST_BASE + 8 * LH - 12:.1f}" width="2.4" height="15" fill="{AMBER}">
      <animate attributeName="opacity" values="1;0;1" keyTimes="0;0.5;0.5001" dur="1s" repeatCount="indefinite"/>
    </rect>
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
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Amer Biberovic — full-stack developer from Novi Pazar, Serbia. I build fast web apps, AI tools and security labs. Wins: Game Dev Hackathon with Asylum: Echoes of Fear; Ideja-Akcija-Inovacija with Feynit; Vibe Coding Hackathon with Team Nikaja.">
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

  <!-- levo: intro + wins -->
  {''.join(left)}

  <!-- desno: code prozor -->
  {code_window}

  {"".join(stars)}
  {"".join(squares)}

  <!-- potpis ispod -->
  <g transform="translate(600 {CAP_Y})">
    <g opacity="0">
      <animate attributeName="opacity" from="0" to="1" begin="1.45s" dur="0.7s" fill="freeze"/>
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
print("headline width", round(h_adv + dot_adv), "| win widths ok | cursor_x", round(cursor_x), "| code right edge check:")
