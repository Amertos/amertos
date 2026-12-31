# Generise animirani SVG hero banner za GitHub profil README (Amertos).
# Ulaz: 5 frejmova kokoske (.cloud-attachments/*.webp) + fontovi u scripts/fonts.
# Izlaz: hero.svg (jedan samostalan fajl, sve je embedovano).
import base64, io, random, sys
from pathlib import Path

from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
ATT = ROOT / ".cloud-attachments"
DARK = "--dark" in sys.argv
OUT = ROOT / ("hero_dark.svg" if DARK else "hero.svg")
FONT_SCRIPT = ROOT / "scripts" / "fonts" / "GreatVibes-Regular.ttf"
FONT_SANS = ROOT / "scripts" / "fonts" / "Montserrat.ttf"

# frejmovi u redosledu price: kuca, kuca, greska, fix, kafa
FRAMES = [
    "84633c81be175d0b939121b5c615ffaf6b27a827f26d6c95684e62c3b3c93d09.webp",
    "0bb286d0128597064d3940617be171fb0a6172d42f20c5ac90158b99d1cf7b61.webp",
    "ab763687a9ea5d301c550bfbe459a58aa49cb43cfbc99a74e307530c2cd4f633.webp",
    "21a890d41cc4d6b90c23fd3e1ad1c99ac6e38ad17fc59ad8a6635cce002eab9d.webp",
    "35a17ade9b48c0dafae4b2b18a00939462255741b6735b4daaeb8beeb7b62b83.webp",
]

# paleta (toplo, cisto - bez neona); --dark daje nocnu varijantu
AMBER = "#E2A65C" if DARK else "#DFA058"
RUST = "#D08A5C" if DARK else "#C97F4F"
TEAL = "#8FBAB2" if DARK else "#7FA9A1"
if DARK:
    INK = "#EFE5D6"
    INK_SOFT = "#B7A9C4"
    MUTED = "#A99B86"
    PAPER0, PAPER1 = "#1D1729", "#120E1C"
    MATTE = "#2A2038"
    GLOW_C, GLOW_OP = "#7C68B8", "0.30"
    WARM_OP, WARM_MID = "0.34", "0.13"
    GLINT_C = "#FFFFFF"
    GRAIN_OP = "0.08"
    SHADOW, SHADOW_OP = "#000000", "0.42"
    MATTE_INNER_STROKE_OP = "0.30"
else:
    INK = "#221A2E"
    INK_SOFT = "#5B4F5F"
    MUTED = "#8C7862"
    PAPER0, PAPER1 = "#F8F3EA", "#EFE6D6"
    MATTE = "#FCF8F0"
    GLOW_C, GLOW_OP = "#FFFFFF", "0.75"
    WARM_OP, WARM_MID = "0.55", "0.2"
    GLINT_C = "#FFE3AC"
    GRAIN_OP = "0.10"
    SHADOW, SHADOW_OP = "#2A1B12", "0.32"
    MATTE_INNER_STROKE_OP = "0.22"

FRAME_X, FRAME_Y0 = 120, 0  # FRAME_Y se racuna posle zaglavlja
FRAME_W, FRAME_H = 960, 720
DUR = 4.8


def text_outline(font_path, text, size, tracking=0.0, wght=None):
    """Vrati (svg path d, bounds, advance) za tekst. y osa je okrenuta nadole."""
    font = TTFont(str(font_path))
    if wght is not None and "fvar" in font:
        font = instantiateVariableFont(font, {"wght": wght})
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
            parts.append(d)
        bp = BoundsPen(gs)
        glyph.draw(TransformPen(bp, (sc, 0, 0, -sc, x, 0)))
        if bp.bounds:
            b = bp.bounds
            bb = list(b) if bb is None else [min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3])]
        x += hmtx[gname][0] * sc + tracking
    return " ".join(parts), bb, x - tracking


def cubic_len(p0, p1, p2, p3, n=80):
    px, py = p0
    length = 0.0
    for i in range(1, n + 1):
        t = i / n
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        length += ((x - px) ** 2 + (y - py) ** 2) ** 0.5
        px, py = x, y
    return length


def fmt_x(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


# ---------------------------------------------------------------- zaglavlje / tekst
NAME = "Amer Biberović"
name_d, nb, _ = text_outline(FONT_SCRIPT, NAME, 142)
ink_w = nb[2] - nb[0]
NAME_CX = (nb[0] + nb[2]) / 2
NAME_CY = 110
NAME_TX = 600
NAME_TY = NAME_CY - (nb[1] + nb[3]) / 2
name_bottom = NAME_TY + nb[3]
name_right = NAME_TX + nb[2] - NAME_CX

swash_w = 0.37 * ink_w
sw_y = nb[3] + 8  # u lokalnim koordinatama imena (baseline = 0)
SW0 = (-swash_w, sw_y + 6)
SW1 = (-swash_w * 0.66, sw_y + 18)
SW2 = (-swash_w * 0.28, sw_y + 20)
SW3 = (-swash_w * 0.02, sw_y + 13)
SW4 = (swash_w * 0.28, sw_y + 7)
SW5 = (swash_w * 0.64, sw_y + 0)
SW6 = (swash_w + 26, sw_y - 10)
L1 = cubic_len(SW0, SW1, SW2, SW3)
L2 = cubic_len(SW3, SW4, SW5, SW6)
SWASH_LEN = L1 + L2
swash_d = (
    f"M {SW0[0]:.0f} {SW0[1]:.0f} C {SW1[0]:.0f} {SW1[1]:.0f}, {SW2[0]:.0f} {SW2[1]:.0f}, {SW3[0]:.0f} {SW3[1]:.0f} "
    f"C {SW4[0]:.0f} {SW4[1]:.0f}, {SW5[0]:.0f} {SW5[1]:.0f}, {SW6[0]:.0f} {SW6[1]:.0f}"
)
# echo linija ispod
EW = swash_w * 0.62
SWASH2_LEN = cubic_len((-EW, sw_y + 20), (-EW * 0.45, sw_y + 27), (EW * 0.25, sw_y + 28), (EW, sw_y + 19))
swash2_d = (
    f"M {-EW:.0f} {sw_y + 20:.0f} C {-EW * 0.45:.0f} {sw_y + 27:.0f}, {EW * 0.25:.0f} {sw_y + 28:.0f}, {EW:.0f} {sw_y + 19:.0f}"
)

ROLE = "FULL-STACK DEVELOPER  ·  AI × WEB × SECURITY"
role_d, role_bb, role_adv = text_outline(FONT_SANS, ROLE, 19, tracking=5.4, wght=550)
ROLE_Y = round(name_bottom + 72)
FRAME_Y = ROLE_Y + 42
CAPTION = "CURIOSITY  ·  CAFFEINE  ·  CLEAN CODE"
cap_d, cap_bb, cap_adv = text_outline(FONT_SANS, CAPTION, 14, tracking=5.0, wght=500)
CAP_Y = FRAME_Y + FRAME_H + 42
W = 1200
H = CAP_Y + 46
PAD = 12
IMG_X, IMG_Y = FRAME_X + PAD, FRAME_Y + PAD
IMG_W, IMG_H = FRAME_W - 2 * PAD, FRAME_H - 2 * PAD


def mp(sx, sy):
    """Koordinate iz originalnog frejma (1152x864) u koordinate slike na banneru."""
    return (IMG_X + sx * IMG_W / 1152, IMG_Y + sy * IMG_H / 864)


ROLE_LX0 = role_adv / 2 + 36
ROLE_LX1 = ROLE_LX0 + 92

# wipe mask za ispisivanje imena
WIPE_SOFT = 170
WIPE_FROM = -(ink_w / 2) - WIPE_SOFT - 8
WIPE_TO = (ink_w / 2) + 12

# ---------------------------------------------------------------- frejmovi (jpeg base64)
imgs = []
for fn in FRAMES:
    p = ATT / fn
    assert p.exists(), p
    im = Image.open(p).convert("RGB").resize((IMG_W, IMG_H), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=82, optimize=True, progressive=True)
    imgs.append(base64.b64encode(buf.getvalue()).decode("ascii"))
    print("frame", fn[:8], f"{len(buf.getvalue()) / 1024:.0f} KB")

# ---------------------------------------------------------------- tajmlajn frejmova
BEATS = [(0.00, 0.50), (0.50, 0.80), (0.80, 1.20), (1.20, 2.10), (2.10, 2.55), (2.55, 2.85), (2.85, 3.20), (3.20, DUR)]
ASSIGN = [0, 1, 0, 2, 3, 0, 3, 4]  # indeks frejma za svaki beat
edges = sorted({0.0, DUR} | {t for b in BEATS for t in b})
kt_frames = ";".join(fmt_x(t / DUR) for t in edges)


def frame_values(idx):
    vals = []
    for i in range(len(edges) - 1):
        t = edges[i]
        beat = next(j for j, (a, b) in enumerate(BEATS) if a <= t < b)
        vals.append("1" if ASSIGN[beat] == idx else "0")
    vals.append("0")
    return ";".join(vals)


def toggle(intervals, on="1"):
    times = sorted({0.0, DUR} | {t for iv in intervals for t in iv})
    kt = ";".join(fmt_x(t / DUR) for t in times)
    vals = []
    for t in times[:-1]:
        vals.append(on if any(a <= t < b for a, b in intervals) else "0")
    vals.append("0")
    return kt, ";".join(vals)


frame_tags = []
for i, b64 in enumerate(imgs):
    uri = "data:image/jpeg;base64," + b64
    op0 = "1" if frame_values(i).split(";")[0] == "1" else "0"
    frame_tags.append(
        f'<image x="{IMG_X}" y="{IMG_Y}" width="{IMG_W}" height="{IMG_H}" preserveAspectRatio="xMidYMid slice" '
        f'xlink:href="{uri}" opacity="{op0}">'
        f'<animate attributeName="opacity" values="{frame_values(i)}" keyTimes="{kt_frames}" dur="{DUR}s" '
        f'calcMode="discrete" repeatCount="indefinite"/></image>'
    )

# shake tokom error frejma (1.20s - 2.10s)
shake_times = [0, 1.20, 1.24, 1.30, 1.36, 1.42, 1.50, 1.58, 1.66, 1.80, 2.10, DUR]
shake_vals = ["0 0", "0 0", "-6 2", "5 -3", "-4 2", "3 -2", "-2 1", "1 -1", "0 0", "0 0", "0 0", "0 0"]
kt_shake = ";".join(fmt_x(t / DUR) for t in shake_times)

# lampa glow (prati beatove)
lamp_vals = ["0.26", "0.22", "0.28", "0.30", "0.44", "0.36", "0.46", "0.52", "0.26"]
kt_lamp = ";".join(fmt_x(t / DUR) for t in edges)

# dust motes (prasina u svetlu lampe)
rng = random.Random(11)
motes = []
for i in range(9):
    px, py = mp(rng.uniform(860, 1060), rng.uniform(300, 620))
    r = rng.uniform(1.3, 2.6)
    rise = rng.uniform(46, 90)
    dx = rng.uniform(-22, 10)
    dur = rng.uniform(7.5, 12.5)
    begin = -rng.uniform(0, dur)
    motes.append(
        f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{r:.1f}" fill="#FFE9C2" opacity="0">'
        f'<animate attributeName="opacity" values="0;0.55;0.35;0" keyTimes="0;0.25;0.7;1" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;{dx:.0f} {-rise:.0f}" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/></circle>'
    )

# iskrice na tastaturi (samo dok kuca)
SPARK = "M0 -10 C1.5 -3 3 -1.5 10 0 C3 1.5 1.5 3 0 10 C-1.5 3 -3 1.5 -10 0 C-3 -1.5 -1.5 -3 0 -10Z"
sparks_cfg = [
    (mp(629, 658), 0.55, "#FFF4DC", [(0.08, 0.30), (0.60, 0.78), (2.18, 2.40), (2.62, 2.82)]),
    (mp(700, 629), 0.70, "#F6C270", [(0.32, 0.55), (0.92, 1.12), (2.28, 2.50), (2.96, 3.14)]),
    (mp(771, 671), 0.50, "#FFFFFF", [(0.47, 0.72), (2.36, 2.60), (3.02, 3.18)]),
    (mp(720, 658), 0.62, "#F6C270", [(0.20, 0.42), (0.78, 0.98), (2.50, 2.72)]),
]
sparks = []
for (sx, sy), sc, col, ivs in sparks_cfg:
    kt, vals = toggle(ivs, on="0.9")
    sparks.append(
        f'<g transform="translate({sx} {sy}) scale({sc})" opacity="0"><path d="{SPARK}" fill="{col}"/>'
        f'<animate attributeName="opacity" values="{vals}" keyTimes="{kt}" dur="{DUR}s" calcMode="discrete" repeatCount="indefinite"/></g>'
    )

# ---------------------------------------------------------------- dekoracija oko frejma
stars_cfg = [
    (72, FRAME_Y + 72, 1.30, AMBER, 2.6, "0s", 28),
    (1130, FRAME_Y + 132, 0.90, INK, 3.1, "-1.2s", 34),
    (64, FRAME_Y + 432, 0.80, TEAL, 2.9, "-0.6s", 30),
    (1140, FRAME_Y + 468, 1.25, AMBER, 2.3, "-1.7s", 26),
    (88, FRAME_Y + 688, 1.00, AMBER, 3.3, "-2.1s", 32),
    (1114, FRAME_Y + 702, 0.85, TEAL, 2.8, "-0.9s", 36),
]
# zvezdice koje uokviruju ime (gore levo i gore desno)
stars_cfg.append((148, 118, 0.80, TEAL, 3.0, "-0.4s", 30))
stars_cfg.append((1054, 100, 0.65, AMBER, 2.5, "-1.5s", 26))
# zvezdica na kraju potpisa (globalne koordinate)
stars_cfg.append((NAME_TX + SW6[0] + 10, NAME_TY + SW6[1] - 4, 1.05, AMBER, 2.2, "1.85s", 24))
stars_cfg.append((NAME_TX + SW6[0] + 34, NAME_TY + SW6[1] - 20, 0.50, INK, 2.6, "2.0s", 30))
stars = []
for sx, sy, sc, col, dur, begin, rot in stars_cfg:
    stars.append(
        f'<g transform="translate({sx:.0f} {sy:.0f}) scale({sc})" opacity="0.15">'
        f'<animate attributeName="opacity" values="0.15;1;0.25;0.9;0.15" keyTimes="0;0.25;0.5;0.75;1" dur="{dur}s" begin="{begin}" repeatCount="indefinite"/>'
        f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{rot}s" repeatCount="indefinite"/>'
        f'<path d="{SPARK}" fill="{col}"/></g></g>'
    )

squares_cfg = [
    (58, FRAME_Y + 182, 9, AMBER, 34, 7.5, 0.0),
    (78, FRAME_Y + 334, 6, INK, 28, 9.0, -3.2),
    (46, FRAME_Y + 562, 7, TEAL, 30, 8.2, -5.4),
    (70, FRAME_Y + 762, 8, AMBER, 32, 7.8, -1.5),
    (1146, FRAME_Y + 242, 7, INK, 30, 8.6, -2.4),
    (1124, FRAME_Y + 392, 9, AMBER, 34, 7.2, -4.6),
    (1152, FRAME_Y + 612, 6, TEAL, 26, 9.4, -0.8),
    (1130, FRAME_Y + 792, 8, AMBER, 30, 8.0, -6.0),
    (262, H - 34, 6, INK, 22, 8.8, -1.1),
    (928, H - 40, 7, AMBER, 24, 7.6, -3.7),
]
# iskrice oko imena
name_sparks_cfg = [
    (NAME_TX - ink_w / 2 + 84, NAME_TY + nb[1] - 10, 0.62, AMBER),
    (NAME_TX + ink_w / 2 - 132, NAME_TY + nb[1] + 4, 0.48, TEAL),
    (NAME_TX + ink_w / 2 - 18, NAME_TY + nb[1] + 46, 0.42, AMBER),
]
name_sparks = []
for sx, sy, sc, col in name_sparks_cfg:
    name_sparks.append(
        f'<g transform="translate({sx:.0f} {sy:.0f}) scale({sc})" opacity="0">'
        f'<path d="{SPARK}" fill="{col}"/>'
        f'<animate attributeName="opacity" values="0;0;1;0.25;1;0;0" keyTimes="0;0.30;0.38;0.46;0.54;0.64;1" dur="5.6s" begin="1.5s" repeatCount="indefinite"/></g>'
    )

squares = []
for sx, sy, s, col, rise, dur, begin in squares_cfg:
    squares.append(
        f'<g transform="translate({sx} {sy})">'
        f'<animateTransform attributeName="transform" type="translate" values="{sx} {sy};{sx} {sy - rise}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite" additive="replace"/>'
        f'<rect x="{-s / 2}" y="{-s / 2}" width="{s}" height="{s}" fill="{col}" opacity="0">'
        f'<animate attributeName="opacity" values="0;0.8;0.8;0" keyTimes="0;0.15;0.7;1" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/></rect></g>'
    )

# corner brackets (viewfinder) + dijamanti u uglovima
bx0, by0 = 86, FRAME_Y - 34
bx1, by1 = 1114, FRAME_Y + FRAME_H + 34
LEG = 30
brackets = [
    (f"M {bx0} {by0 + LEG} V {by0} H {bx0 + LEG}", "0 0;4 4;0 0", "0s", bx0, by0),
    (f"M {bx1 - LEG} {by0} H {bx1} V {by0 + LEG}", "0 0;-4 4;0 0", "-1.3s", bx1, by0),
    (f"M {bx0} {by1 - LEG} V {by1} H {bx0 + LEG}", "0 0;4 -4;0 0", "-2.6s", bx0, by1),
    (f"M {bx1 - LEG} {by1} H {bx1} V {by1 - LEG}", "0 0;-4 -4;0 0", "-3.9s", bx1, by1),
]
bracket_tags = []
for d, vals, begin, cx, cy in brackets:
    bracket_tags.append(
        f'<g><animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="0;0.5;1" '
        f'calcMode="spline" keySplines="0.4 0 0.6 1;0.4 0 0.6 1" dur="5.6s" begin="{begin}" repeatCount="indefinite"/>'
        f'<path d="{d}" fill="none" stroke="{AMBER}" stroke-width="3" stroke-linecap="round" opacity="0.9"/>'
        f'<rect x="{cx - 4.5:.1f}" y="{cy - 4.5:.1f}" width="9" height="9" fill="{AMBER}" transform="rotate(45 {cx} {cy})"/></g>'
    )

# halftone tackice u gornjim uglovima
dots = []
for side in (0, 1):
    x0 = 46 if side == 0 else 1104
    for r in range(7):
        for c in range(4):
            dx = x0 + c * 11
            dy = 48 + r * 11
            op = 0.42 - r * 0.05
            dots.append(f'<circle cx="{dx}" cy="{dy}" r="1.5" fill="{AMBER}" opacity="{op:.2f}"/>')
dot_tags = "".join(dots)

# ---------------------------------------------------------------- sastavi SVG
BREATHE = '<animate attributeName="opacity" values="1;0.62;1" dur="8.5s" repeatCount="indefinite"/>' if DARK else ""
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Amer Biberović — full-stack developer. Pixel-art chicken with sunglasses codes, hits an error, fixes it and sips coffee.">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{PAPER0}"/><stop offset="1" stop-color="{PAPER1}"/>
    </linearGradient>
    <radialGradient id="glowTop" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{GLOW_C}" stop-opacity="{GLOW_OP}"/><stop offset="1" stop-color="{GLOW_C}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowWarm" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#F5C47E" stop-opacity="{WARM_OP}"/><stop offset="0.55" stop-color="#F5C47E" stop-opacity="{WARM_MID}"/><stop offset="1" stop-color="#F5C47E" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="lampGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#FFD79A" stop-opacity="0.55"/><stop offset="0.5" stop-color="#FFD79A" stop-opacity="0.18"/><stop offset="1" stop-color="#FFD79A" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="softEdge" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#000000"/>
    </linearGradient>
    <linearGradient id="glint" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#FFF7E6" stop-opacity="0"/>
      <stop offset="0.5" stop-color="{GLINT_C}" stop-opacity="0.95"/>
      <stop offset="1" stop-color="#FFF7E6" stop-opacity="0"/>
    </linearGradient>
    <filter id="blurShadow" x="-20%" y="-20%" width="140%" height="150%"><feGaussianBlur stdDeviation="24"/></filter>
    <filter id="grain" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" stitchTiles="stitch" result="n"/>
      <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.36  0 0 0 0 0.28  0 0 0 0 0.19  0.8 0.8 0.8 0 -0.72"/>
    </filter>
    <clipPath id="heroClip"><rect x="{IMG_X}" y="{IMG_Y}" width="{IMG_W}" height="{IMG_H}" rx="20"/></clipPath>
    <clipPath id="nameShape"><path d="{name_d}" transform="translate({-NAME_CX:.1f} 0)"/></clipPath>
    <mask id="nameMask" maskUnits="userSpaceOnUse" x="-680" y="-280" width="1360" height="460">
      <g transform="translate({WIPE_FROM:.0f} 0)">
        <animateTransform attributeName="transform" type="translate" from="{WIPE_FROM:.0f} 0" to="{WIPE_TO:.0f} 0" begin="0.25s" dur="1.15s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.4 0 0.2 1"/>
        <rect x="-1400" y="-280" width="1400" height="460" fill="#FFFFFF"/>
        <rect x="0" y="-280" width="{WIPE_SOFT}" height="460" fill="url(#softEdge)"/>
      </g>
    </mask>
  </defs>

  <!-- pozadina -->
  <rect width="{W}" height="{H}" fill="url(#bgGrad)"/>
  <ellipse cx="170" cy="40" rx="520" ry="380" fill="url(#glowTop)"/>
  <ellipse cx="1090" cy="{FRAME_Y + 240}" rx="560" ry="460" fill="url(#glowWarm)">{BREATHE}</ellipse>
  <rect width="{W}" height="{H}" filter="url(#grain)" opacity="{GRAIN_OP}"/>
  <rect x="26" y="26" width="{W - 52}" height="{H - 52}" rx="24" fill="none" stroke="{INK}" stroke-opacity="0.16" stroke-width="1.5"/>
  {dot_tags}

  <!-- ime (cursive: ispisuje se, lebdi i presijava) -->
  <g transform="translate({NAME_TX} {NAME_TY:.0f})">
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" keyTimes="0;0.5;1" dur="5.6s" begin="1.5s" repeatCount="indefinite" calcMode="spline" keySplines="0.4 0 0.6 1;0.4 0 0.6 1"/>
      <g mask="url(#nameMask)">
        <path d="{name_d}" transform="translate({-NAME_CX:.1f} 0)" fill="{INK}"/>
      </g>
      <!-- zlatni presijav preko slova (svakih ~5.6s) -->
      <g clip-path="url(#nameShape)" opacity="0.9">
        <g>
          <animateTransform attributeName="transform" type="translate" values="-430 0;-430 0;450 0;450 0" keyTimes="0;0.30;0.62;1" dur="5.6s" begin="1.5s" repeatCount="indefinite" calcMode="spline" keySplines="0 0 1 1;0.25 0.1 0.25 1;0 0 1 1"/>
          <rect x="-80" y="{nb[1] - 14:.0f}" width="140" height="{nb[3] - nb[1] + 28:.0f}" fill="url(#glint)" transform="skewX(-16)"/>
        </g>
      </g>
      <!-- potpis / swash -->
      <path d="{swash_d}" fill="none" stroke="{INK}" stroke-width="3.4" stroke-linecap="round"
        stroke-dasharray="{SWASH_LEN:.0f}" stroke-dashoffset="{SWASH_LEN:.0f}" opacity="0.92">
        <animate attributeName="stroke-dashoffset" from="{SWASH_LEN:.0f}" to="0" begin="1.05s" dur="0.75s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.3 0.2 0.2 1"/>
      </path>
      <path d="{swash2_d}" fill="none" stroke="{AMBER}" stroke-width="2.4" stroke-linecap="round"
        stroke-dasharray="{SWASH2_LEN:.0f}" stroke-dashoffset="{SWASH2_LEN:.0f}" opacity="0.85">
        <animate attributeName="stroke-dashoffset" from="{SWASH2_LEN:.0f}" to="0" begin="1.35s" dur="0.6s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.3 0.2 0.2 1"/>
      </path>
    </g>
  </g>

  <!-- iskrice oko imena (trepere u ritmu presijavanja) -->
  {"".join(name_sparks)}

  <!-- rola (sa linijama i dijamantima sa strane) -->
  <g transform="translate(600 {ROLE_Y})">
    <g opacity="0">
      <animate attributeName="opacity" from="0" to="1" begin="1.35s" dur="0.7s" fill="freeze"/>
      <animateTransform attributeName="transform" type="translate" from="0 12" to="0 0" begin="1.35s" dur="0.85s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.6 0.3 1"/>
      <path d="{role_d}" transform="translate({-role_adv / 2:.1f} 0)" fill="{MUTED}"/>
      <line x1="{ROLE_LX0:.0f}" y1="-6.5" x2="{ROLE_LX1:.0f}" y2="-6.5" stroke="{AMBER}" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="92" stroke-dashoffset="92">
        <animate attributeName="stroke-dashoffset" from="92" to="0" begin="1.55s" dur="0.7s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.3 0.2 0.2 1"/>
      </line>
      <line x1="{-ROLE_LX0:.0f}" y1="-6.5" x2="{-ROLE_LX1:.0f}" y2="-6.5" stroke="{AMBER}" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="92" stroke-dashoffset="92">
        <animate attributeName="stroke-dashoffset" from="92" to="0" begin="1.55s" dur="0.7s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.3 0.2 0.2 1"/>
      </line>
      <g fill="{AMBER}" opacity="0">
        <animate attributeName="opacity" to="1" begin="2.1s" dur="0.4s" fill="freeze"/>
        <rect x="{ROLE_LX1 + 8:.0f}" y="-10.5" width="8" height="8" transform="rotate(45 {ROLE_LX1 + 12:.0f} -6.5)"/>
        <rect x="{-ROLE_LX1 - 16:.0f}" y="-10.5" width="8" height="8" transform="rotate(45 {-ROLE_LX1 - 12:.0f} -6.5)"/>
      </g>
    </g>
  </g>

  <!-- senka ispod rama -->
  <rect x="{FRAME_X + 24}" y="{FRAME_Y + 30}" width="{FRAME_W - 48}" height="{FRAME_H - 48}" rx="46" fill="{SHADOW}" opacity="{SHADOW_OP}" filter="url(#blurShadow)"/>

  <!-- ram sa paspartuom (animiran) + blagi shake na gresci -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="{';'.join(shake_vals)}" keyTimes="{kt_shake}" dur="{DUR}s" repeatCount="indefinite"/>
    <rect x="{FRAME_X}" y="{FRAME_Y}" width="{FRAME_W}" height="{FRAME_H}" rx="30" fill="{MATTE}"/>
    <g clip-path="url(#heroClip)">
      <rect x="{IMG_X}" y="{IMG_Y}" width="{IMG_W}" height="{IMG_H}" fill="#15101A"/>
      {"".join(frame_tags)}
      <!-- toplo svetlo lampe (dise sa radnjom) -->
      <circle cx="{mp(1015, 300)[0]:.0f}" cy="{mp(1015, 300)[1]:.0f}" r="380" fill="url(#lampGlow)" opacity="0.26">
        <animate attributeName="opacity" values="{';'.join(lamp_vals)}" keyTimes="{kt_lamp}" dur="{DUR}s" repeatCount="indefinite"/>
      </circle>
      {"".join(motes)}
      {"".join(sparks)}
    </g>
    <rect x="{IMG_X}" y="{IMG_Y}" width="{IMG_W}" height="{IMG_H}" rx="20" fill="none" stroke="{INK}" stroke-opacity="{MATTE_INNER_STROKE_OP}" stroke-width="1.5"/>
    <rect x="{FRAME_X}" y="{FRAME_Y}" width="{FRAME_W}" height="{FRAME_H}" rx="30" fill="none" stroke="{INK}" stroke-width="4"/>
  </g>

  <!-- spoljni okvir + uglovi -->
  <rect x="{FRAME_X - 16}" y="{FRAME_Y - 16}" width="{FRAME_W + 32}" height="{FRAME_H + 32}" rx="44" fill="none" stroke="{INK}" stroke-opacity="0.22" stroke-width="1.5"/>
  {"".join(bracket_tags)}

  <!-- zvezdice i pikseli -->
  {"".join(stars)}
  {"".join(squares)}

  <!-- potpis ispod slike -->
  <g transform="translate(600 {CAP_Y})">
    <g opacity="0">
      <animate attributeName="opacity" from="0" to="1" begin="1.9s" dur="0.9s" fill="freeze"/>
      <path d="{cap_d}" transform="translate({-cap_adv / 2:.1f} 0)" fill="{MUTED}"/>
      <line x1="{-cap_adv / 2 - 92:.0f}" y1="-5" x2="{-cap_adv / 2 - 22:.0f}" y2="-5" stroke="{AMBER}" stroke-width="1.5" opacity="0.7"/>
      <line x1="{cap_adv / 2 + 22:.0f}" y1="-5" x2="{cap_adv / 2 + 92:.0f}" y2="-5" stroke="{AMBER}" stroke-width="1.5" opacity="0.7"/>
      <rect x="{-cap_adv / 2 - 101:.0f}" y="-8.5" width="7" height="7" fill="{AMBER}" transform="rotate(45 {-cap_adv / 2 - 97.5:.0f} -5)"/>
      <rect x="{cap_adv / 2 + 94:.0f}" y="-8.5" width="7" height="7" fill="{AMBER}" transform="rotate(45 {cap_adv / 2 + 97.5:.0f} -5)"/>
    </g>
  </g>
</svg>
'''

OUT.write_text(svg, encoding="utf-8")
print("wrote", OUT.name, f"{OUT.stat().st_size / 1024:.0f} KB")
print("canvas", W, H, "| name ink", round(nb[0], 1), round(nb[1], 1), round(nb[2], 1), round(nb[3], 1), "w=", round(ink_w))
print("name tx,ty", round(NAME_TX), round(NAME_TY), "| role_y", ROLE_Y, "| frame_y", FRAME_Y, "| cap_y", CAP_Y)
