"""Courtyard trees seen from above, one drawing per season.

tree(kind, cx, cy) returns an SVG <g> holding four season groups
(.s-winter, .s-spring, .s-summer, .s-autumn); CSS shows the one matching
<html data-season>. Kinds: orange, lemon (evergreen), pomegranate, fig
(deciduous). Positions come from a seeded RNG, so builds are stable.
"""
import math
import random

SEASONS = ("winter", "spring", "summer", "autumn")


def _pt(cx, cy, r, a):
    return cx + r * math.cos(a), cy + r * math.sin(a)


def canopy(cx, cy, r, rng, cls, bumps=11):
    """A scalloped crown outline: arcs bulging outward between points on a wobbly circle."""
    pts = []
    for i in range(bumps):
        a = 2 * math.pi * i / bumps + rng.uniform(-0.08, 0.08)
        pts.append(_pt(cx, cy, r * rng.uniform(0.86, 0.98), a))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(bumps):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % bumps]
        rr = math.hypot(x2 - x1, y2 - y1) * 0.58
        d += f" A{rr:.1f} {rr:.1f} 0 0 1 {x2:.1f} {y2:.1f}"
    return f'<path class="{cls}" d="{d} Z"/>'


def leaf_strokes(cx, cy, r, rng, n=9):
    """Short curved strokes that read as foliage texture."""
    out = []
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi)
        x, y = _pt(cx, cy, r * math.sqrt(rng.uniform(0.05, 0.6)), a)
        t = rng.uniform(0, math.pi)
        dx, dy = 4 * math.cos(t), 4 * math.sin(t)
        out.append(f"M{x - dx:.1f} {y - dy:.1f} q{dx + dy * 0.4:.1f} {dy - dx * 0.4:.1f} {2 * dx:.1f} {2 * dy:.1f}")
    return f'<path class="t-ink-soft" d="{" ".join(out)}"/>'


def scatter(cx, cy, r, rng, n, min_gap=7.5):
    """n points spread inside the crown without piling up."""
    pts, tries = [], 0
    while len(pts) < n and tries < 2000:
        tries += 1
        a = rng.uniform(0, 2 * math.pi)
        x, y = _pt(cx, cy, r * math.sqrt(rng.uniform(0.04, 1)), a)
        if all(math.hypot(x - px, y - py) >= min_gap for px, py in pts):
            pts.append((x, y))
    return pts


def fruits(pts, cls, rx=3.6, ry=None, crown=False, rng=None):
    out = []
    for x, y in pts:
        if ry:
            rot = rng.uniform(0, 180) if rng else 0
            out.append(f'<ellipse class="{cls}" cx="{x:.1f}" cy="{y:.1f}" rx="{rx}" ry="{ry}" transform="rotate({rot:.0f} {x:.1f} {y:.1f})"/>')
        else:
            out.append(f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{rx}"/>')
        if crown:  # pomegranate calyx
            out.append(f'<path class="t-ink" d="M{x - 1.4:.1f} {y - rx + 0.3:.1f} l1.4 -1.8 1.4 1.8"/>')
    return "".join(out)


def blossoms(pts):
    return "".join(f'<circle class="t-blossom" cx="{x:.1f}" cy="{y:.1f}" r="2.3"/>'
                   f'<circle class="t-pollen" cx="{x:.1f}" cy="{y:.1f}" r="0.8"/>' for x, y in pts)


def branches(cx, cy, r, rng, n=6, thick=1.3):
    """Bare winter limbs radiating from the trunk, each forking once or twice."""
    d = []
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.3, 0.3)
        mx, my = _pt(cx, cy, r * 0.5, a)
        d.append(f"M{cx:.1f} {cy:.1f} L{mx:.1f} {my:.1f}")
        for da in (-0.45, 0.4):
            ex, ey = _pt(mx, my, r * rng.uniform(0.32, 0.45), a + da)
            d.append(f"M{mx:.1f} {my:.1f} L{ex:.1f} {ey:.1f}")
            if rng.random() < 0.6:
                fx, fy = _pt(ex, ey, r * 0.14, a + da + rng.choice((-0.6, 0.6)))
                d.append(f"M{ex:.1f} {ey:.1f} L{fx:.1f} {fy:.1f}")
    return (f'<path class="t-branch" style="stroke-width:{thick}" d="{" ".join(d)}"/>'
            f'<circle class="t-trunk" cx="{cx}" cy="{cy}" r="{thick * 2.4:.1f}"/>')


FIG_LEAF = ("M0 0 C-3 -3 -10 -3 -9 -9 C-8 -12 -4 -10 -3 -12 C-3 -17 -1 -19 0 -19 "
            "C1 -19 3 -17 3 -12 C4 -10 8 -12 9 -9 C10 -3 3 -3 0 0 Z")


def fig_leaves(cx, cy, r, rng, cls, n=10, scale=1.0, keep=1.0):
    out = []
    for i in range(n):
        if rng.random() > keep:
            continue
        a = 2 * math.pi * i / n + rng.uniform(-0.15, 0.15)
        x, y = _pt(cx, cy, r * 0.45 * rng.uniform(0.85, 1.1), a)
        deg = math.degrees(a) + 90
        s = scale * 1.3 * rng.uniform(0.9, 1.1)
        out.append(f'<path class="{cls}" d="{FIG_LEAF}" transform="translate({x:.1f} {y:.1f}) rotate({deg:.0f}) scale({s:.2f})"/>')
    for k in range(3 if keep >= 0.9 else 1):
        a = rng.uniform(0, 2 * math.pi)
        x, y = _pt(cx, cy, r * 0.12, a)
        out.append(f'<path class="{cls}" d="{FIG_LEAF}" transform="translate({x:.1f} {y:.1f}) rotate({rng.uniform(0, 360):.0f}) scale({scale * 0.8:.2f})"/>')
    return "".join(out)


def tree(kind, cx, cy, r=42):
    groups = []
    for season in SEASONS:
        rng = random.Random(f"{kind}-{season}")
        g = []
        if kind in ("orange", "lemon"):
            leaf = "t-leaf" if kind == "orange" else "t-leaf-2"
            g.append(canopy(cx, cy, r, rng, leaf))
            g.append(leaf_strokes(cx, cy, r, rng))
            if kind == "orange":
                if season == "winter":
                    g.append(fruits(scatter(cx, cy, r * 0.82, rng, 12), "t-orange", 3.8))
                elif season == "spring":
                    g.append(blossoms(scatter(cx, cy, r * 0.85, rng, 13, 6)))
                    g.append(fruits(scatter(cx, cy, r * 0.7, rng, 3), "t-orange", 3.8))
                elif season == "summer":
                    g.append(fruits(scatter(cx, cy, r * 0.8, rng, 9), "t-green-fruit", 2.8))
                else:
                    g.append(fruits(scatter(cx, cy, r * 0.82, rng, 11), "t-turning", 3.5))
            else:
                if season == "winter":
                    g.append(fruits(scatter(cx, cy, r * 0.82, rng, 10), "t-lemon", 4.4, 3.1, rng=rng))
                elif season == "spring":
                    g.append(blossoms(scatter(cx, cy, r * 0.85, rng, 10, 6)))
                    g.append(fruits(scatter(cx, cy, r * 0.7, rng, 4), "t-lemon", 4.4, 3.1, rng=rng))
                elif season == "summer":
                    g.append(fruits(scatter(cx, cy, r * 0.8, rng, 8), "t-green-fruit", 3.6, 2.6, rng=rng))
                else:
                    g.append(fruits(scatter(cx, cy, r * 0.82, rng, 9), "t-lemon-pale", 4.2, 3, rng=rng))
        elif kind == "pomegranate":
            if season == "winter":
                g.append(branches(cx, cy, r, rng, n=7, thick=1.1))
            else:
                leaf = {"spring": "t-leaf-young", "summer": "t-leaf", "autumn": "t-leaf-autumn"}[season]
                g.append(canopy(cx, cy, r * 0.92, rng, leaf, bumps=14))
                g.append(leaf_strokes(cx, cy, r * 0.92, rng, 12))
                if season == "spring":
                    g.append(fruits(scatter(cx, cy, r * 0.8, rng, 10, 7), "t-pom-flower", 2.6))
                elif season == "summer":
                    g.append(fruits(scatter(cx, cy, r * 0.75, rng, 6), "t-pom-young", 3.4, crown=True))
                else:
                    g.append(fruits(scatter(cx, cy, r * 0.78, rng, 8, 8.5), "t-pomegranate", 4.2, crown=True))
        elif kind == "fig":
            if season == "winter":
                g.append(branches(cx, cy, r * 0.95, rng, n=5, thick=1.8))
            elif season == "spring":
                g.append(branches(cx, cy, r * 0.95, rng, n=5, thick=1.8))
                g.append(fig_leaves(cx, cy, r, rng, "t-leaf-young", scale=0.6))
            elif season == "summer":
                g.append(fig_leaves(cx, cy, r, rng, "t-leaf"))
                g.append(fruits(scatter(cx, cy, r * 0.7, rng, 7, 8), "t-fig", 3.4))
            else:
                g.append(branches(cx, cy, r * 0.95, rng, n=5, thick=1.8))
                g.append(fig_leaves(cx, cy, r, rng, "t-leaf-autumn", keep=0.65))
                g.append(fruits(scatter(cx, cy, r * 0.6, rng, 3, 8), "t-fig", 3.4))
        groups.append(f'<g class="season s-{season}">{"".join(g)}</g>')
    return f'<g class="tree-{kind}" aria-hidden="true">{"".join(groups)}</g>'


# ---------- seen from the side, through a window (room scenes) ----------

def _squash(pts, cy, k):
    return [(x, cy + (y - cy) * k) for x, y in pts]


def bare(x, y, rng, length, thick, spread=0.5, depth=4, angle=0.0):
    """Upward-forking limbs; returns path strings grouped by thickness."""
    out = []

    def grow(x, y, a, ln, th, dep):
        ex, ey = x + ln * math.sin(a), y - ln * math.cos(a)
        out.append((th, f"M{x:.1f} {y:.1f} L{ex:.1f} {ey:.1f}"))
        if dep:
            for da in (-spread * rng.uniform(0.6, 1.1), spread * rng.uniform(0.6, 1.1)):
                grow(ex, ey, a + da, ln * rng.uniform(0.62, 0.78), th * 0.62, dep - 1)
    grow(x, y, angle, length, thick, depth)
    return "".join(f'<path class="t-branch" style="stroke-width:{th:.2f}" d="{d}"/>' for th, d in out)


def trunk(cx, base, top, w):
    return f'<path class="t-trunk" d="M{cx - w:.1f} {base} Q{cx - w * 0.4:.1f} {(base + top) / 2:.1f} {cx - w * 0.5:.1f} {top:.1f} H{cx + w * 0.5:.1f} Q{cx + w * 0.4:.1f} {(base + top) / 2:.1f} {cx + w:.1f} {base} Z"/>'


TONES = {"leaf": ("t-deep", "t-leaf", "t-light"), "leaf2": ("t-deep", "t-leaf-2", "t-light"),
         "young": ("t-young-deep", "t-leaf-young", "t-young-light"), "autumn": ("t-autumn-deep", "t-leaf-autumn", "t-autumn-light")}


def crown(cx, cy, r, rng, tone, k=0.85, bumps=12):
    """A layered crown: shaded underside, the main mass, sunlit clusters to the upper left."""
    deep, mid, light = TONES[tone]
    hi = []
    for _ in range(5):
        a = rng.uniform(math.pi * 1.0, math.pi * 1.6)
        x, y = _pt(cx, cy, r * rng.uniform(0.25, 0.55), a)
        hi.append(canopy(x, y, r * rng.uniform(0.22, 0.34), rng, light, 6))
    return (f'<g transform="translate({cx} {cy}) scale(1 {k}) translate({-cx} {-cy})">'
            f'{canopy(cx + r * 0.05, cy + r * 0.06, r, rng, deep, bumps)}'
            f'{canopy(cx - r * 0.05, cy - r * 0.07, r * 0.86, rng, mid + " t-mid", bumps)}'
            f'{"".join(hi)}{leaf_strokes(cx, cy, r, rng, 14)}</g>')


def shiny(pts, cls, rx, ry=None, crown=False, rng=None):
    """Fruit with a small highlight."""
    return fruits(pts, cls, rx, ry, crown, rng) + "".join(
        f'<circle class="t-shine" cx="{x - rx * 0.35:.1f}" cy="{y - rx * 0.35:.1f}" r="{rx * 0.3:.1f}"/>' for x, y in pts)


def tree_side(kind, cx, base, r=30):
    """One tree in elevation, four season groups, same palette as the plan view."""
    groups = []
    for season in SEASONS:
        rng = random.Random(f"side-{kind}-{season}")
        cy = base - 1.75 * r
        sq = lambda pts: _squash(pts, cy, 0.85)
        g = [f'<ellipse class="t-shadow" cx="{cx}" cy="{base + 1}" rx="{r * 0.95:.1f}" ry="{r * 0.1:.1f}"/>']
        if kind in ("orange", "lemon"):
            g.append(trunk(cx, base, cy + r * 0.4, r * 0.12))
            g.append(crown(cx, cy, r, rng, "leaf" if kind == "orange" else "leaf2"))
            if kind == "orange":
                fr = {"winter": (12, "t-orange", 3.4), "spring": (3, "t-orange", 3.4),
                      "summer": (9, "t-green-fruit", 2.6), "autumn": (11, "t-turning", 3.2)}[season]
                if season == "spring":
                    g.append(blossoms(sq(scatter(cx, cy, r * 0.85, rng, 12, 6))))
                g.append(shiny(sq(scatter(cx, cy, r * 0.8, rng, fr[0])), fr[1], fr[2]))
            else:
                fr = {"winter": (10, "t-lemon"), "spring": (4, "t-lemon"),
                      "summer": (8, "t-green-fruit"), "autumn": (9, "t-lemon-pale")}[season]
                if season == "spring":
                    g.append(blossoms(sq(scatter(cx, cy, r * 0.85, rng, 10, 6))))
                g.append(shiny(sq(scatter(cx, cy, r * 0.8, rng, fr[0])), fr[1], 3.9, 2.8, rng=rng))
        elif kind == "pomegranate":
            for a in (-0.35, 0.0, 0.3):  # a shrubby tree on several stems
                g.append(bare(cx + a * 6, base, rng, r * 0.75, 2.2, 0.45, 3 if season == "winter" else 2, a))
            if season != "winter":
                leaf = {"spring": "young", "summer": "leaf", "autumn": "autumn"}[season]
                g.append(crown(cx, cy + r * 0.1, r * 0.95, rng, leaf, 0.8, 15))
                if season == "spring":
                    g.append(shiny(sq(scatter(cx, cy, r * 0.8, rng, 10, 7)), "t-pom-flower", 2.4))
                elif season == "summer":
                    g.append(shiny(sq(scatter(cx, cy, r * 0.75, rng, 6)), "t-pom-young", 3.2, crown=True))
                else:
                    g.append(shiny(sq(scatter(cx, cy, r * 0.78, rng, 8, 8)), "t-pomegranate", 4, crown=True))
        elif kind == "fig":
            g.append(trunk(cx, base, base - r * 0.7, r * 0.16))
            limbs = "".join(bare(cx, base - r * 0.65, rng, r * 0.6, 3, 0.55, 3, a) for a in (-0.7, 0.05, 0.75))
            if season != "summer":
                g.append(limbs)
            n, keep = {"spring": (16, 1), "summer": (30, 1), "autumn": (22, 0.65), "winter": (0, 0)}[season]
            tones = {"spring": ("t-young-deep", "t-leaf-young", "t-young-light"), "summer": ("t-deep", "t-leaf", "t-light"),
                     "autumn": ("t-autumn-deep", "t-leaf-autumn", "t-autumn-light")}.get(season, ("",))
            for x, y in sq(scatter(cx, cy, r * 1.05, rng, n, 6)):
                if rng.random() > keep:
                    continue
                sc = (0.45 if season == "spring" else 0.85) * rng.uniform(0.85, 1.1)
                cls = tones[0 if y > cy + r * 0.2 else 2 if y < cy - r * 0.35 and rng.random() < 0.7 else 1]  # shade below, sun above
                g.append(f'<path class="{cls}" d="{FIG_LEAF}" transform="translate({x:.1f} {y + 8:.1f}) rotate({rng.uniform(-50, 50):.0f}) scale({sc:.2f})"/>')
            if season in ("summer", "autumn"):
                g.append(shiny(sq(scatter(cx, cy, r * 0.7, rng, 6 if season == "summer" else 3, 8)), "t-fig", 3, 3.6, rng=rng))
        groups.append(f'<g class="season s-{season}">{"".join(g)}</g>')
    return f'<g aria-hidden="true">{"".join(groups)}</g>'


def expand(text):
    """Replace {{TREE:kind:cx:cy}} placeholders with drawings."""
    import re
    return re.sub(r"\{\{TREE:(\w+):(\d+):(\d+)\}\}",
                  lambda m: tree(m.group(1), int(m.group(2)), int(m.group(3))), text)
