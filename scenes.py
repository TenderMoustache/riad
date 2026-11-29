"""Room interiors drawn as scenes: what you see standing inside, facing one wall.

Each scene is an SVG 600x390. Furniture is wrapped in links to the detail pages.
Fills use classes (f-*) mapped to colour tokens in assets/style.css, so light and
dark mode both work. Use {{SCENE:name}} in src/rooms/*.html.
"""
import html
import random
import re

import trees

W, H = 600, 390
FLOOR = 330  # wall meets floor


def zellige_defs():
    corners = "".join(f'<path class="f-z2 thin" d="M{x} {y - 5} L{x + 5} {y} L{x} {y + 5} L{x - 5} {y} Z"/>'
                      for x in (0, 30) for y in (0, 30))
    return f'''<defs>
  <pattern id="zellige" width="30" height="30" patternUnits="userSpaceOnUse">
    <rect width="30" height="30" class="f-linen" style="stroke:none"/>
    <g transform="translate(15 15)">
      <rect x="-7" y="-7" width="14" height="14" class="f-z1 thin"/>
      <rect x="-7" y="-7" width="14" height="14" transform="rotate(45)" class="f-z1 thin"/>
      <circle r="3" class="f-z3 thin"/>
    </g>{corners}
  </pattern>
</defs>'''


def backdrop():
    arches = "".join(f"M{x} 22 a6 6 0 0 1 12 0 " for x in range(6, W - 6, 16))
    floor_lines = "".join(f"M{x} {FLOOR} L{x - 20 + x // 15} {H} " for x in range(40, W, 60))
    return f'''{zellige_defs()}
<rect x="0" y="0" width="{W}" height="{FLOOR}" class="f-plaster" style="stroke:none"/>
<rect x="0" y="0" width="{W}" height="22" class="f-cedar"/>
<path class="thin s-paper" d="{arches}"/>
<rect x="0" y="236" width="{W}" height="6" class="f-z3 thin"/>
<rect x="0" y="242" width="{W}" height="{FLOOR - 242}" style="fill:url(#zellige)" class="thin"/>
<rect x="0" y="{FLOOR}" width="{W}" height="{H - FLOOR}" class="f-floor" style="stroke:none"/>
<path class="thin s-soft" d="M0 {FLOOR + 22} H{W} {floor_lines}"/>
<path d="M0 {FLOOR} H{W}"/>'''


def link(href, label, sub, hit, body, lx, ly):
    x, y, w, h = hit
    label = html.escape(label)
    return f'''<a href="{href}" aria-label="{label}">
  {body}
  <rect class="hit" x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/>
  <text x="{lx}" y="{ly}" class="label">{label}</text>
  <text x="{lx}" y="{ly + 15}" class="sub">{sub}</text>
</a>'''


def glass(x, base, tea=True):
    g = f'<path class="f-glass thin" d="M{x} {base} l-2.5 -15 h11 l-2.5 15 Z"/>'
    if tea:
        g += f'<path class="f-tea thin" d="M{x + 0.4} {base - 1} l-1.4 -8 h8 l-1.4 8 Z"/>'
    return g


def teapot(cx, base):
    """A Moroccan teapot: round belly, tall neck, conical lid, long spout."""
    return f'''<path class="f-brass" d="M{cx - 14} {base} C{cx - 20} {base - 14} {cx - 18} {base - 28} {cx} {base - 30} C{cx + 18} {base - 28} {cx + 20} {base - 14} {cx + 14} {base} Z"/>
<path class="f-brass" d="M{cx - 8} {base - 30} L{cx - 5} {base - 40} H{cx + 5} L{cx + 8} {base - 30} Z"/>
<path class="f-brass" d="M{cx - 6} {base - 40} L{cx} {base - 54} L{cx + 6} {base - 40} Z"/>
<circle class="f-brass" cx="{cx}" cy="{base - 57}" r="2.6"/>
<path class="spout" d="M{cx - 15} {base - 14} C{cx - 26} {base - 16} {cx - 28} {base - 32} {cx - 38} {base - 38}"/>
<path d="M{cx + 15} {base - 26} C{cx + 28} {base - 26} {cx + 28} {base - 6} {cx + 14} {base - 6}"/>'''


def fountain_side(cx, base, s=1.0):
    """The courtyard fountain from the side: a tiled star basin, a bowl on a column, a low jet."""
    w, bh = 46 * s, 12 * s
    return f'''<rect x="{cx - w:.1f}" y="{base - bh:.1f}" width="{2 * w:.1f}" height="{bh:.1f}" style="fill:url(#zellige)" class="thin"/>
<rect x="{cx - w - 2:.1f}" y="{base - bh - 3:.1f}" width="{2 * w + 4:.1f}" height="3" class="f-z3 thin"/>
<rect x="{cx - 3 * s:.1f}" y="{base - bh - 20 * s:.1f}" width="{6 * s:.1f}" height="{20 * s:.1f}" class="f-linen thin"/>
<path class="f-linen thin" d="M{cx - 16 * s:.1f} {base - bh - 20 * s:.1f} Q{cx} {base - bh - 8 * s:.1f} {cx + 16 * s:.1f} {base - bh - 20 * s:.1f} Z"/>
<path class="f-water" style="stroke:none" d="M{cx - 15 * s:.1f} {base - bh - 21 * s:.1f} H{cx + 15 * s:.1f} L{cx + 13 * s:.1f} {base - bh - 19 * s:.1f} H{cx - 13 * s:.1f} Z"/>
<path class="thin s-water" d="M{cx} {base - bh - 21 * s:.1f} q-1 -9 -7 -12 M{cx} {base - bh - 21 * s:.1f} q1 -9 7 -12 M{cx} {base - bh - 21 * s:.1f} v-14"/>
<path class="thin s-water" d="M{cx - 17 * s:.1f} {base - bh - 19 * s:.1f} q-3 6 -2 {bh + 16 * s:.1f} M{cx + 17 * s:.1f} {base - bh - 19 * s:.1f} q3 6 2 {bh + 16 * s:.1f}"/>'''


def courtyard_window(key, x, y, w, h, floor_y, items, arch=True):
    """A horseshoe-arched window onto the courtyard (المراح). items: ("tree", kind, cx, r) or ("fountain", cx, s),
    in scene coordinates; the view behind is the far gallery, the sky and the tiled courtyard floor."""
    r = w / 2
    shape = (f"M{x + 4} {y + h} V{y + r + 4} A{r} {r} 0 1 1 {x + w - 4} {y + r + 4} V{y + h} Z" if arch
             else f"M{x} {y + h} V{y} H{x + w} V{y + h} Z")
    far = "".join(f'<path class="f-screen thin" style="fill-opacity:.35" d="M{ax} {floor_y - 6} V{floor_y - 36} a9 10 0 0 1 18 0 V{floor_y - 6} Z"/>'
                  for ax in range(int(x) - 10, int(x + w) + 10, 26))
    view = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="f-sky" style="stroke:none"/>',
            f'<rect x="{x}" y="{floor_y - 52}" width="{w}" height="{52}" class="f-plaster" style="stroke:none"/>',
            f'<rect x="{x}" y="{floor_y - 56}" width="{w}" height="5" class="f-z3" style="stroke:none"/>', far,
            f'<rect x="{x}" y="{floor_y - 6}" width="{w}" height="{y + h - floor_y + 6}" class="f-floor-tile" style="stroke:none"/>']
    for it in items:
        if it[0] == "tree":
            view.append(trees.tree_side(it[1], it[2], floor_y, it[3]))
        else:
            view.append(fountain_side(it[1], floor_y, it[2]))
    bars = "".join(f"M{bx:.1f} {y + 6} V{y + h}" for bx in (x + w * 0.33, x + w * 0.67))
    return f'''<clipPath id="win-{key}"><path d="{shape}"/></clipPath>
<g clip-path="url(#win-{key})">{"".join(view)}<path class="grille" d="{bars} M{x} {y + h * 0.62:.1f} H{x + w}"/></g>
<path class="win-frame" d="{shape}"/>
<rect x="{x - 8}" y="{y + h}" width="{w + 16}" height="7" class="f-cedar thin"/>'''


def wast_ed_dar():
    plates = "".join(f'<circle class="f-linen" cx="{x}" cy="{y}" r="13"/><circle class="thin s-z2" cx="{x}" cy="{y}" r="9"/>'
                     for y in (114, 156, 198) for x in (70, 120))
    cabinet = f'''<path class="f-cedar" d="M34 80 H156 L150 66 H40 Z"/>
<rect x="40" y="80" width="110" height="240" class="f-cedar"/>
<rect x="48" y="88" width="45" height="168" class="f-glass"/><rect x="97" y="88" width="45" height="168" class="f-glass"/>
{plates}
<path class="thin" d="M48 128 H142 M48 170 H142 M48 212 H142"/>
<rect x="48" y="264" width="94" height="46" class="f-cedar"/>
<circle class="f-brass" cx="80" cy="287" r="3"/><circle class="f-brass" cx="110" cy="287" r="3"/>
<rect x="44" y="320" width="10" height="10" class="f-cedar"/><rect x="136" y="320" width="10" height="10" class="f-cedar"/>'''

    hem = "".join(f" q-5.5 6 -11 0" for _ in range(20))
    door = courtyard_window("wast-door", 258, 82, 84, 154, 222, [("tree", "lemon", 266, 30), ("fountain", 312, 0.8)])
    table = f'''{door}
{"".join(f'<rect x="{x - 14}" y="214" width="28" height="56" rx="4" class="f-cedar"/><path class="thin" d="M{x - 8} 222 V262 M{x + 8} 222 V262"/>' for x in (250, 300, 350))}
<path class="f-linen" d="M200 268 H400 L410 280 H190 Z"/>
<path class="f-linen" d="M190 280 H410 V304{hem} V280 Z"/>
<rect x="200" y="304" width="8" height="26" class="f-cedar"/><rect x="392" y="304" width="8" height="26" class="f-cedar"/>
{"".join(f'<ellipse class="f-linen" cx="{x}" cy="274" rx="16" ry="3.6"/><ellipse class="thin s-z2" cx="{x}" cy="274" rx="10" ry="2"/>' for x in (250, 300, 350))}
{"".join(glass(x, 274, tea=False) for x in (268, 318, 368))}'''

    tray = f'''<path class="f-cedar" d="M418 296 V318 Q480 332 542 318 V296 Z"/>
<path class="thin s-paper" d="{"".join(f"M{x} 318 a6 7 0 0 1 12 0 " for x in range(424, 536, 14))}"/>
<ellipse class="f-cedar" cx="480" cy="296" rx="62" ry="11"/>
<ellipse class="f-brass" cx="480" cy="290" rx="48" ry="8"/>
{teapot(466, 290)}
{glass(496, 291)}{glass(512, 292)}{glass(436, 292)}
<circle class="f-leaf thin" cx="520" cy="270" r="2.5"/><circle class="f-leaf thin" cx="524" cy="267" r="2"/>'''

    return (backdrop()
            + courtyard_window("wast", 444, 62, 72, 132, 186, [("tree", "orange", 480, 32)])
            + link("../publications.html#peer-reviewed", "peer-reviewed", "the china cabinet", (28, 56, 134, 334), cabinet, 95, 362)
            + link("../publications.html#working-papers", "working papers", "the set table", (182, 70, 236, 320), table, 300, 362)
            + link("../letters.html", "letters", "the tea tray", (414, 210, 136, 180), tray, 480, 362))


def jar(x, fill, tag):
    return f'''<rect x="{x}" y="206" width="26" height="34" rx="4" class="f-glass"/>
<rect x="{x + 2}" y="218" width="22" height="20" rx="2" class="{fill}" style="stroke:none"/>
<rect x="{x - 1}" y="200" width="28" height="7" rx="2" class="f-cedar"/>
<rect x="{x + 3}" y="222" width="20" height="11" class="f-linen thin"/>
<text x="{x + 13}" y="230.5" class="jar-text">{tag}</text>'''


def matbakh():
    shelf = f'''<rect x="30" y="140" width="180" height="6" class="f-cedar"/>
{"".join(f'<ellipse class="f-linen" cx="{x}" cy="134" rx="13" ry="6"/>' for x in (54, 86))}
<path class="f-terracotta" d="M118 140 l4 -14 h22 l4 14 Z"/><path class="f-z2" d="M164 140 q-2 -18 12 -18 q14 0 12 18 Z"/>'''

    counter = f'''<rect x="30" y="240" width="300" height="10" class="f-linen"/>
<rect x="30" y="250" width="300" height="80" class="f-cedar"/>
<path class="thin" d="M105 254 V326 M180 254 V326 M255 254 V326"/>
{"".join(f'<circle class="f-brass" cx="{x}" cy="290" r="2.6"/>' for x in (95, 115, 170, 190, 245, 265))}'''

    jars = (jar(44, "f-terracotta", "csv") + jar(80, "f-lemon", "R") + jar(116, "f-leaf", "py")
            + jar(152, "f-bark", "nlogo"))

    stove = f'''<path class="f-terracotta" d="M245 240 L250 214 H290 L295 240 Z"/>
<path class="thin s-paper" d="M256 228 h28"/>
<path class="f-terracotta" d="M238 214 Q270 222 302 214 L299 207 H241 Z"/>
<path class="f-terracotta" d="M246 207 Q262 196 266 168 H274 Q278 196 294 207 Z"/>
<circle class="f-terracotta" cx="270" cy="165" r="4"/>
<path class="thin s-soft" d="M262 156 q-6 -10 0 -20 q6 -10 0 -20 M279 154 q6 -10 0 -20 q-6 -10 0 -18"/>'''

    fridge = f'''<rect x="420" y="110" width="120" height="220" rx="16" class="f-linen"/>
<path d="M420 172 H540"/>
<rect x="524" y="128" width="5" height="30" rx="2" class="f-brass"/><rect x="524" y="186" width="5" height="52" rx="2" class="f-brass"/>
<rect x="440" y="196" width="28" height="24" class="f-lemon thin" transform="rotate(-6 454 208)"/>
<rect x="476" y="210" width="26" height="22" class="f-paper thin" transform="rotate(5 489 221)"/>
<rect x="446" y="236" width="24" height="20" class="f-sky thin" transform="rotate(3 458 246)"/>
<path class="thin s-soft" d="M445 205 h18 M445 211 h14 M480 218 h18 M480 224 h12 M450 244 h14"/>
<circle class="f-pomegranate thin" cx="454" cy="198" r="3"/><circle class="f-z2 thin" cx="489" cy="212" r="3"/>
<rect x="430" y="326" width="10" height="4" class="f-cedar"/><rect x="520" y="326" width="10" height="4" class="f-cedar"/>'''

    window = courtyard_window("matbakh", 324, 52, 74, 140, 184, [("tree", "pomegranate", 361, 32)])
    return (backdrop() + window + shelf + counter
            + link("../projects.html#counter", "data & code", "on the counter", (28, 186, 182, 204), jars, 118, 362)
            + link("../projects.html#stove", "current work", "on the stove", (222, 110, 106, 280), stove, 272, 362)
            + link("../projects.html#fridge", "ideas on ice", "in the fridge", (410, 100, 140, 290), fridge, 480, 362))


def bit_jlas():
    rng = random.Random("books")
    books = ""
    for shelf_y in (130, 160, 190):
        x = 470
        while x < 528:
            w = rng.choice((5, 6, 7, 8))
            h = rng.randint(17, 24)
            fill = rng.choice(("f-cushion", "f-z1", "f-z2", "f-z3", "f-linen", "f-cedar"))
            books += f'<rect x="{x}" y="{shelf_y - h}" width="{w}" height="{h}" class="{fill} thin"/>'
            x += w + 1
    niche = f'''<path class="f-soft" d="M462 190 V96 A40 44 0 1 1 538 96 V190 Z"/>
{books}
<path class="thin" d="M462 130 H538 M462 160 H538"/><path d="M462 190 H538"/>'''

    backs = "".join(f'<rect x="{x}" y="206" width="70" height="58" rx="14" class="{"f-cushion" if i % 2 == 0 else "f-z3"}"/>'
                    for i, x in enumerate(range(30, 400, 75)))
    sofa = f'''{backs}
<rect x="26" y="262" width="384" height="24" rx="5" class="f-cushion"/>
<rect x="26" y="286" width="384" height="44" class="f-linen"/>
<path class="thin s-z1" d="M26 296 H410 M26 320 H410"/><path class="thin s-z3" d="M26 308 H410"/>
<path class="f-cedar" d="M146 318 V340 Q220 356 294 340 V318 Z"/>
<ellipse class="f-cedar" cx="220" cy="318" rx="74" ry="12"/>
{glass(196, 316)}{glass(214, 317)}{glass(232, 316)}
<ellipse class="f-linen" cx="262" cy="315" rx="16" ry="4"/>
<path class="f-z3 thin" d="M254 312 q4 -6 8 0 M264 312 q4 -6 8 0"/>'''

    tv = f'''<rect x="450" y="290" width="100" height="40" class="f-cedar"/>
<path class="thin" d="M500 294 V326"/>
<path d="M490 240 l-7 -10 M510 240 l7 -10"/>
<rect x="460" y="240" width="80" height="50" rx="6" class="f-linen"/>
<rect x="467" y="246" width="56" height="38" rx="4" class="f-screen"/>
<path class="thin s-lemon" d="M471 276 C480 270 486 262 495 256 M495 256 C500 262 508 266 519 262 M486 263 L478 252 M502 262 L506 278"/>
<circle class="f-brass thin" cx="531" cy="256" r="2.5"/><circle class="f-brass thin" cx="531" cy="266" r="2.5"/>'''

    lantern = """<path class="thin" d="M220 22 V64"/>
<path class="f-brass" d="M212 64 h16 l6 12 h-28 Z"/>
<path class="f-lemon" d="M208 76 h24 l-3 30 h-18 Z"/>
<path class="thin" d="M214 76 l-1 30 M220 76 V106 M226 76 l1 30"/>
<path class="f-brass" d="M209 106 h22 l-5 8 h-12 Z"/><circle class="f-brass" cx="220" cy="118" r="2.5"/>"""
    window = courtyard_window("bit-jlas", 282, 50, 140, 140, 182, [("fountain", 320, 0.8), ("tree", "fig", 382, 38)])
    return (backdrop() + window + lantern
            + link("../talks.html#talks", "talks", "around the table", (22, 196, 392, 194), sofa, 220, 370)
            + link("../teaching.html", "teaching", "the bookshelf", (452, 46, 96, 180), niche, 500, 207)
            + link("../talks.html#watch", "media", "the screen", (444, 218, 112, 172), tv, 500, 362))


def minaret(x, base, top, w=11, band="f-tile"):
    """A Fassi minaret: square shaft, tile band, crenellated top, small lantern, brass finial."""
    cren = "".join(f'<rect x="{x + i * w / 4:.1f}" y="{top - 3}" width="{w / 8:.1f}" height="3" class="f-house-1 thin"/>' for i in range(4))
    lw = w * 0.45
    return (f'<rect x="{x}" y="{top}" width="{w}" height="{base - top}" class="f-house-1 thin"/>'
            f'<rect x="{x}" y="{top + 4}" width="{w}" height="{max(4, (base - top) * 0.12):.1f}" class="{band} thin"/>'
            f'<path class="thin s-soft" d="M{x + w / 2:.1f} {top + (base - top) * 0.35:.1f} v{(base - top) * 0.12:.1f}"/>'
            f'{cren}<rect x="{x + (w - lw) / 2:.1f}" y="{top - 9}" width="{lw:.1f}" height="9" class="f-house-1 thin"/>'
            f'<path class="thin" d="M{x + w / 2:.1f} {top - 9} V{top - 17}"/>'
            + "".join(f'<circle class="f-brass" style="stroke:none" cx="{x + w / 2:.1f}" cy="{top - 11 - 2.6 * k:.1f}" r="{1.3 - 0.25 * k:.2f}"/>' for k in range(3)))


def fes_view():
    """Fes el-Bali seen from a medina roof: the far slope of the bowl, green tile roofs of the
    Qaraouiyine and the zawiya of Moulay Idriss, minarets, the Merenid Tombs on the ridge,
    olive groves, and the Middle Atlas behind (snow-capped in winter)."""
    rng = random.Random("fes")
    out = []
    # Middle Atlas, far and pale
    ridge = "M0 150 L40 132 L80 140 L130 118 L170 134 L220 126 L270 140 L330 120 L380 136 L440 124 L500 138 L560 122 L600 132 V236 H0 Z"
    out.append(f'<path class="f-hill-far thin" d="{ridge}"/>')
    out.append('<path class="season s-winter f-snow" style="stroke:none" d="M120 122 L130 118 L140 123 L134 126 L126 124 Z '
               'M322 124 L330 120 L340 125 L333 127 Z M434 127 L440 124 L448 128 L441 130 Z M553 125 L560 122 L568 126 L561 128 Z"/>')

    # near hills: the Merenid ridge on the left, the slope rising again on the right
    def hill_y(x):
        if x < 300:
            return 140 + 35 * ((x - 110) / 190) ** 2 if x > 110 else 140 + 30 * ((110 - x) / 110) ** 2
        return 175 - 30 * ((x - 300) / 300) ** 1.2
    pts = " ".join(f"L{x} {hill_y(x):.1f}" for x in range(0, W + 1, 10))
    out.append(f'<path class="f-hill thin" d="M0 236 {pts} V236 Z"/>')
    olives = "".join(f'<circle class="f-olive" style="stroke:none" cx="{x:.0f}" cy="{hill_y(x) + rng.uniform(4, 16):.0f}" r="{rng.uniform(1.4, 2.4):.1f}"/>'
                     for x in [rng.uniform(0, W) for _ in range(70)])
    out.append(olives)
    # Merenid Tombs: broken domed ruins on the ridge
    out.append('<path class="f-ruin thin" d="M92 141 V128 H106 V141 Z M98 141 V134 a3 3 0 0 1 6 0 Z"/>'
               '<path class="f-ruin thin" d="M112 141 V124 a9 9 0 0 1 18 0 V141 Z"/><path class="thin" d="M117 141 V133 a4 4 0 0 1 8 0 V141"/>'
               '<path class="f-ruin thin" d="M134 142 V131 H141 L144 136 V142 Z"/>')

    # the medina: thousands of flat roofs, drawn far to near
    tints = ("f-house-1", "f-house-2", "f-house-3")
    houses = []
    for _ in range(320):
        x = rng.uniform(-10, W)
        d = rng.random() ** 0.8
        top_line = max(hill_y(x) + 12, 166)  # the Merenid ridge stays bare above the walls
        if top_line > 228:
            continue
        w = 7 + 13 * d
        h = 5 + 9 * d
        y = top_line + d * (232 - top_line) - h
        houses.append((d, x, y, w, h))
    houses.sort()

    def house(d, x, y, w, h):
        g = f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h + 2:.1f}" class="{rng.choice(tints)} hairline"/>'
        if d > 0.55 and rng.random() < 0.35:
            g += f'<rect x="{x + w * 0.3:.1f}" y="{y + h * 0.45:.1f}" width="{w * 0.12:.1f}" height="{h * 0.3:.1f}" class="f-screen" style="stroke:none"/>'
        if d > 0.5 and rng.random() < 0.12:  # satellite dishes, as on every Fes roof
            g += (f'<path class="hairline" d="M{x + w * 0.7:.1f} {y} v-3"/>'
                  f'<circle class="f-house-1 hairline" cx="{x + w * 0.7:.1f}" cy="{y - 4.5:.1f}" r="2.2"/>')
        return g

    back = [h for h in houses if h[0] < 0.62]
    front = [h for h in houses if h[0] >= 0.62]
    out.extend(house(*h) for h in back)

    # landmarks in the middle distance
    gables = "".join(f'<path class="f-tile thin" d="M{x} 199 L{x + 10} 190 L{x + 20} 199 Z"/>' for x in range(222, 342, 20))
    out.append(f'<rect x="220" y="199" width="124" height="10" class="f-house-1 thin"/>{gables}')  # Qaraouiyine
    out.append(minaret(300, 199, 162, 9))
    out.append('<rect x="350" y="200" width="34" height="10" class="f-house-1 thin"/><path class="f-tile thin" d="M348 200 L367 182 L386 200 Z"/>')  # Moulay Idriss
    out.append(minaret(390, 210, 150, 11, "f-tile"))
    out.append(minaret(176, 200, 176, 7))
    out.append(minaret(420, 196, 172, 7))

    out.extend(house(*h) for h in front)
    return "\n".join(out)


def stah():
    rng = random.Random("medina")
    merlons = "".join(f'<rect x="{x}" y="222" width="14" height="10" class="f-plaster thin"/>' for x in range(4, W, 28))

    def slots(line, base, sag, xs):
        """Empty peg positions along a sagging line; assets/roof.js hangs things on them."""
        return "".join(f'<g class="slot" data-line="{line}" transform="translate({x} {base + sag * (1 - ((x + 23 - 232) / 172) ** 2):.0f})"></g>'
                       for x in xs)
    line1 = f'<path class="thin" d="M60 84 Q232 124 404 84"/>' + slots(1, 84, 20, (92, 152, 212, 272, 332))
    line2 = f'<path class="thin" d="M60 252 Q232 272 404 252"/>' + slots(2, 252, 10, (100, 160, 220, 280, 340))

    stairs = f'''<rect x="450" y="150" width="120" height="180" class="f-plaster"/>
<rect x="444" y="142" width="132" height="10" class="f-plaster"/>
<path class="f-screen" d="M482 330 V232 A28 30 0 0 1 538 232 V330 Z"/>
<path class="thin s-soft" d="M486 312 H534 M490 296 H530"/>'''

    pot = lambda x: (f'<path class="f-terracotta" d="M{x - 14} 330 l-4 -24 h36 l-4 24 Z"/>'
                     + "".join(f'<circle class="f-leaf thin" cx="{x + dx}" cy="{300 + dy}" r="6"/>' for dx, dy in ((-8, -2), (6, -4), (0, -12), (-2, 2)))
                     + "".join(f'<circle class="f-pom-flower thin" cx="{x + dx}" cy="{296 + dy}" r="2.6"/>' for dx, dy in ((-6, -10), (8, -12), (2, -2))))
    return f'''<rect id="sky" x="0" y="0" width="{W}" height="236" class="f-sky" style="stroke:none"/>
<g id="stars"></g>
<g id="moon" style="display:none"><title>The moon over Fes</title><circle r="11" class="moon-dark"/><path class="moon-lit lit"/></g>
<circle id="sun" cx="96" cy="58" r="22" class="f-z3 thin"/>
{fes_view()}
<rect x="0" y="232" width="{W}" height="48" class="f-plaster"/>{merlons}
<rect x="0" y="280" width="{W}" height="{H - 280}" class="f-floor" style="stroke:none"/>
<path class="thin s-soft" d="{"".join(f"M{x} 280 L{x - 30} {H} " for x in range(40, W + 40, 50))} M0 320 H{W} M0 360 H{W}"/>
<path d="M0 280 H{W}"/>
<rect x="54" y="70" width="6" height="250" class="f-cedar"/><rect x="404" y="70" width="6" height="250" class="f-cedar"/>
<g id="clothesline">{line1}{line2}</g>
<text x="232" y="352" class="label">poetry &amp; photographs</text>
<text x="232" y="367" class="sub">on the line, different every visit</text>
{pot(30)}{pot(430)}
{link("../index.html", "down to the house", "the stairs", (440, 136, 140, 254), stairs, 510, 362)}'''


def skifa():
    """Standing in the entrance passage, looking through the arch into the courtyard (facing south):
    lemon and orange near, fig and pomegranate far, the fountain between. Fountain = CV, any tree = about."""
    x0, x1, top = 70, 530, 40
    r = (x1 - x0) / 2
    arch = f"M{x0 + 8} {FLOOR} V{top + r + 8} A{r} {r} 0 1 1 {x1 - 8} {top + r + 8} V{FLOOR} Z"
    horizon = 196
    tiles = "".join(f"M{300 + (x - 300) * 0.35:.0f} {horizon} L{x} {FLOOR} " for x in range(-200, 801, 50))
    tiles += "".join(f"M0 {y} H{W} " for y in (206, 220, 240, 266, 298))
    arcade = "".join(f'<path class="f-screen thin" style="fill-opacity:.35" d="M{ax} {horizon} V{horizon - 50} a14 15 0 0 1 28 0 V{horizon} Z"/>'
                     for ax in range(40, 560, 44))
    view = f'''<rect x="0" y="0" width="{W}" height="{horizon}" class="f-sky" style="stroke:none"/>
<rect x="0" y="{horizon - 80}" width="{W}" height="80" class="f-plaster thin"/>
<rect x="0" y="{horizon - 86}" width="{W}" height="6" class="f-z3 thin"/>
<rect x="0" y="{horizon - 98}" width="{W}" height="12" class="f-cedar thin"/>{arcade}
<rect x="0" y="{horizon}" width="{W}" height="{FLOOR - horizon}" class="f-floor-tile" style="stroke:none"/>
<path class="thin s-soft" d="{tiles}"/>'''

    def tree_link(kind, cx, base, rr, name):
        hit = (cx - rr * 1.15, base - rr * 2.9, rr * 2.3, rr * 2.9)
        body = trees.tree_side(kind, cx, base, rr)
        return (f'<a href="../about.html" aria-label="About me (the {name} tree)"><title>About · the {name} tree</title>{body}'
                f'<rect class="hit" x="{hit[0]:.0f}" y="{hit[1]:.0f}" width="{hit[2]:.0f}" height="{hit[3]:.0f}" rx="6"/></a>')

    far = tree_link("fig", 205, 214, 30, "fig") + tree_link("pomegranate", 395, 214, 30, "pomegranate")
    fountain = link("../cv.html", "CV", "the fountain", (226, 196, 148, 96), fountain_side(300, 282, 1.45), 300, 310)
    near = tree_link("lemon", 128, 312, 50, "lemon") + tree_link("orange", 472, 312, 50, "orange")

    return f'''{zellige_defs()}<clipPath id="skifa-arch"><path d="{arch}"/></clipPath>
<rect x="0" y="0" width="{W}" height="{H}" class="f-floor" style="stroke:none"/>
<g clip-path="url(#skifa-arch)">{view}{far}{fountain}{near}</g>
<path class="f-plaster" style="fill-rule:evenodd" d="M0 0 H{W} V{FLOOR} H0 Z {arch}"/>
<path class="win-frame" d="{arch}"/>
<rect x="0" y="0" width="{W}" height="22" class="f-cedar"/>
<path class="thin s-paper" d="{"".join(f"M{x} 22 a6 6 0 0 1 12 0 " for x in range(6, W - 6, 16))}"/>
<rect x="0" y="{FLOOR}" width="{W}" height="{H - FLOOR}" class="f-floor" style="stroke:none"/><path d="M0 {FLOOR} H{W}"/>
<text x="128" y="{FLOOR + 32}" class="label">about</text>
<text x="128" y="{FLOOR + 47}" class="sub">any of the trees</text>
<text x="472" y="{FLOOR + 32}" class="label">about</text>
<text x="472" y="{FLOOR + 47}" class="sub">any of the trees</text>'''


SCENES = {"skifa": skifa, "wast-ed-dar": wast_ed_dar, "matbakh": matbakh, "bit-jlas": bit_jlas, "stah": stah}


def expand(text, title):
    def svg(m):
        body = SCENES[m.group(1)]()
        return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{title}">\n{body}\n</svg>')
    return re.sub(r"\{\{SCENE:([\w-]+)\}\}", svg, text)
