# Generise male SVG dugmice (linkove) u stilu panela: tamna sljiva + akcenat boje.
# Sadrzi: talasni glow prsten (SMIL), sjajni premaz (shine), i CSS hover (podizanje + glow outline).
# Izlaz: btn_portfolio.svg ... btn_sayhi.svg
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
FONT_SANS = ROOT / "scripts" / "fonts" / "Montserrat.ttf"

INK = "#221A2E"
AMBER = "#DFA058"
RUST = "#C97F4F"
TEAL = "#7FA9A1"
BLUE = "#4C97E8"
CREAM = "#EFE5D6"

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


# ------------------------------------------------------------------ ikonice (centar 0,0)
def ic_globe(c):
    return (f'<g stroke="{c}" stroke-width="1.9" fill="none" stroke-linecap="round">'
            f'<circle r="7.4"/><ellipse rx="3.2" ry="7.4"/>'
            f'<line x1="-7.4" y1="0" x2="7.4" y2="0"/></g>')


def ic_mail(c):
    return (f'<g stroke="{c}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'
            f'<rect x="-9" y="-6.6" width="18" height="13.2" rx="3"/>'
            f'<path d="M -8 -5 L 0 1.6 L 8 -5"/></g>')


def ic_linkedin():
    return (f'<rect x="-8.5" y="-8.5" width="17" height="17" rx="4.2" fill="{BLUE}"/>'
            f'<text x="0" y="0" text-anchor="middle" dominant-baseline="central" '
            f'font-family="Arial, Helvetica, sans-serif" font-weight="700" font-size="10" fill="#FCF8F0">in</text>')


def ic_insta(c):
    return (f'<g stroke="{c}" stroke-width="1.9" fill="none">'
            f'<rect x="-8.2" y="-8.2" width="16.4" height="16.4" rx="5"/>'
            f'<circle r="3.9"/></g>'
            f'<circle cx="4.6" cy="-4.6" r="1.5" fill="{c}"/>')


def ic_diamond(c):
    return f'<rect x="-4.6" y="-4.6" width="9.2" height="9.2" fill="{c}" transform="rotate(45)"/>'


CH = 60  # visina platna (telo y 7..55, mali podizaj -3)


def button(filename, label, icon_svg, gold=False, idx=0):
    size, track, wght = 12.5, 1.4, 650
    lab_d, lab_adv = text_outline(FONT_SANS, label, size, tracking=track, wght=wght)
    text_x = 18 + 18 + 11
    W = int(round(text_x + lab_adv + 20))

    body_fill = "url(#goldGrad)" if gold else "url(#plumGrad)"
    body_stroke = "#B87A3C" if gold else "#3D3049"
    lab_col = INK if gold else CREAM
    ring = "#FFF4E0" if gold else AMBER
    shadow_op = "0.30" if gold else "0.28"

    # talas: kratko podizanje + svetleci prsten + shine, kruzi redom (begin zavisi od idx)
    P = 5.0
    s = 0.05
    keys = [0.0, s, s + 0.14, s + 0.85, s + 1.0, P]
    kt = ";".join(("%.4f" % (k / P)).rstrip("0").rstrip(".") if k > 0 else "0" for k in keys)
    begin = 0.45 + idx * 0.22

    # shine klizi preko dugmeta u istom trenutku kad je prsten upaljen
    sx0, sx1 = -70, W + 30
    sh_kt = "0;%.4f;%.4f;1" % ((s + 0.08) / P, (s + 0.62) / P)
    sh_vals = f"{sx0} 0;{sx0} 0;{sx1} 0;{sx1} 0"

    baseline = 31 + size * 0.355

    return W, f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {CH}" width="{W}" height="{CH}" role="img" aria-label="{label}">
  <style>
    .hov-lift{{transition:transform .2s ease}}
    .hov-glow{{opacity:0;transition:opacity .25s ease}}
    .lab{{transition:fill .2s ease}}
    svg:hover .hov-lift{{transform:translateY(-3px)}}
    svg:hover .hov-glow{{opacity:1}}
    svg:hover .lab{{fill:#FFFFFF}}
  </style>
  <defs>
    <linearGradient id="plumGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#2B2139"/><stop offset="1" stop-color="#1D1628"/>
    </linearGradient>
    <linearGradient id="goldGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#E8B26C"/><stop offset="1" stop-color="#D08B41"/>
    </linearGradient>
    <linearGradient id="shineG" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#FFFFFF" stop-opacity="0.55"/>
      <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <filter id="bs" x="-20%" y="-30%" width="140%" height="180%"><feGaussianBlur stdDeviation="4"/></filter>
    <filter id="glowF" x="-30%" y="-40%" width="160%" height="180%">
      <feGaussianBlur stdDeviation="3" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="bodyClip"><rect x="1.5" y="7" width="{W - 3}" height="48" rx="14"/></clipPath>
  </defs>
  <g class="hov-lift">
    <g opacity="0">
      <animate attributeName="opacity" from="0" to="1" begin="{0.06 * idx:.2f}s" dur="0.35s" fill="freeze"/>
      <g>
        <animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -3;0 -3;0 0;0 0" keyTimes="{kt}" dur="{P}s" begin="{begin:.2f}s" repeatCount="indefinite"/>
        <rect x="1.5" y="11" width="{W - 3}" height="48" rx="14" fill="#2A1B12" opacity="{shadow_op}" filter="url(#bs)"/>
        <rect x="1.5" y="7" width="{W - 3}" height="48" rx="14" fill="{body_fill}" stroke="{body_stroke}" stroke-width="1.2"/>
        <rect x="3" y="8.5" width="{W - 6}" height="45" rx="12.5" fill="none" stroke="#FFFFFF" stroke-opacity="0.07" stroke-width="1"/>
        <g transform="translate(27 31)">{icon_svg}</g>
        <path class="lab" d="{lab_d}" transform="translate({text_x:.1f} {baseline:.1f})" fill="{lab_col}"/>
        <!-- shine premaz (klizi kroz telo) -->
        <g clip-path="url(#bodyClip)">
          <rect x="-60" y="0" width="46" height="60" fill="url(#shineG)" transform="skewX(-18)" opacity="0.9">
            <animateTransform attributeName="transform" type="translate" values="{sh_vals}" keyTimes="{sh_kt}" dur="{P}s" begin="{begin:.2f}s" repeatCount="indefinite" additive="sum"/>
          </rect>
        </g>
        <!-- svetleci prsten (pulsira u talasu) -->
        <rect x="0.5" y="6" width="{W - 1}" height="50" rx="16" fill="none" stroke="{ring}" stroke-width="2.2" opacity="0" filter="url(#glowF)">
          <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt}" dur="{P}s" begin="{begin:.2f}s" repeatCount="indefinite"/>
        </rect>
        <!-- hover prsten (CSS :hover, radi kada je SVG ucitan direktno) -->
        <rect class="hov-glow" x="0.5" y="6" width="{W - 1}" height="50" rx="16" fill="none" stroke="{ring}" stroke-width="2.4" filter="url(#glowF)"/>
      </g>
    </g>
  </g>
</svg>
'''


BUTTONS = [
    ("btn_portfolio.svg", "PORTFOLIO", ic_globe(TEAL), False),
    ("btn_email.svg", "EMAIL", ic_mail(AMBER), False),
    ("btn_linkedin.svg", "LINKEDIN", ic_linkedin(), False),
    ("btn_instagram.svg", "INSTAGRAM", ic_insta(RUST), False),
    ("btn_pazarb2b.svg", "PazarB2B", ic_diamond(AMBER), False),
    ("btn_aegisvault.svg", "AegisVault", ic_diamond(TEAL), False),
    ("btn_cyberlab.svg", "Cyber-lab-PRO", ic_diamond(RUST), False),
    ("btn_shortstream.svg", "ShortStream", ic_diamond(AMBER), False),
    ("btn_sorting.svg", "Sorting Visualizer", ic_diamond(TEAL), False),
    ("btn_sayhi.svg", "SAY HI", ic_mail(INK), True),
]

for i, (fname, label, icon, gold) in enumerate(BUTTONS):
    W, svg = button(fname, label, icon, gold, idx=i)
    p = ROOT / fname
    p.write_text(svg, encoding="utf-8")
    print(f"{fname:24s} {W}x{CH}  {label}")
