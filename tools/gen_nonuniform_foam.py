#!/usr/bin/env python3
"""
Generates the inline SVG for the research card "Non-uniform foam claddings"
and writes it into index.html (between the card's <svg ...> and </svg>).

    python3 tools/gen_nonuniform_foam.py

Needs numpy and scipy (only for this one-off drawing step, not for the site).
Cells are an irregular Voronoi tessellation; density is shown through cell-wall
thickness (solid fraction), not through cell size. The compacted region uses
the same kind of tessellation, flattened and densified.
"""
import re, pathlib
import numpy as np
from scipy.spatial import Voronoi

ROOT = pathlib.Path(__file__).resolve().parent.parent
rng = np.random.default_rng(7)

# geometry (viewBox 400 x 250)
FX0, FX1, FY0, FY1 = 37.0, 247.0, 52.0, 152.0     # foam block
XF = 112.0                                           # compaction front position


def clip(p, q, box):
    x0, y0, x1, y1 = box
    (ax, ay), (bx, by) = p, q
    dx, dy = bx - ax, by - ay
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, ax - x0), (dx, x1 - ax), (-dy, ay - y0), (dy, y1 - ay)):
        if pp == 0:
            if qq < 0:
                return None
        else:
            r = qq / pp
            if pp < 0:
                t0 = max(t0, r)
            else:
                t1 = min(t1, r)
            if t0 > t1:
                return None
    return (ax + t0 * dx, ay + t0 * dy), (ax + t1 * dx, ay + t1 * dy)


def voronoi_edges(sites, box):
    x0, y0, x1, y1 = box
    ghosts = [sites]
    for ax, v in ((0, x0), (0, x1), (1, y0), (1, y1)):
        g = sites.copy()
        g[:, ax] = 2 * v - g[:, ax]
        ghosts.append(g)
    pts = np.vstack(ghosts)
    vor = Voronoi(pts)
    out = []
    for (a, b), rv in zip(vor.ridge_points, vor.ridge_vertices):
        if -1 in rv or (a >= len(sites) and b >= len(sites)):
            continue
        seg = clip(tuple(vor.vertices[rv[0]]), tuple(vor.vertices[rv[1]]), box)
        if seg and np.hypot(seg[1][0] - seg[0][0], seg[1][1] - seg[0][1]) > 0.4:
            out.append(seg)
    return out


def jitter_grid(x0, x1, y0, y1, dx, dy, j):
    xs = np.arange(x0 + dx / 2, x1, dx)
    ys = np.arange(y0 + dy / 2, y1, dy)
    P = np.array([(x, y) for x in xs for y in ys], float)
    P += rng.uniform(-j, j, P.shape) * np.array([dx, dy])
    return P


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def path_d(segs):
    return "".join(f"M{f(a[0])} {f(a[1])}L{f(b[0])} {f(b[1])}" for a, b in segs)


# ---- non-compacted foam: irregular cells, wall thickness grows with z (density)
nc_sites = jitter_grid(XF, FX1, FY0, FY1, 11.0, 10.5, 0.33)
nc_edges = voronoi_edges(nc_sites, (XF, FY0, FX1, FY1))
bins = 5
groups = [[] for _ in range(bins)]
for a, b in nc_edges:
    xm = (a[0] + b[0]) / 2
    groups[min(bins - 1, int((xm - XF) / (FX1 - XF) * bins))].append((a, b))
nc_paths = []
for i, g in enumerate(groups):
    w = 0.35 + 2.0 * ((i + 0.5) / bins) ** 1.2
    nc_paths.append(f'<path d="{path_d(g)}" stroke-width="{w:.2f}"/>')

# ---- compacted foam: same kind of tessellation, flattened and densified
c_sites = jitter_grid(FX0, XF, FY0, FY1, 3.0, 8.0, 0.35)
c_edges = voronoi_edges(c_sites, (FX0, FY0, XF, FY1))
c_path = path_d(c_edges)

# ---- inset curves (shared z-axis with the foam; each curve normalised to its own maximum)
IX0, IX1, IY0, IY1 = FX0, FX1, 196.0, 240.0
s = np.linspace(0, 1, 40)
rho = 0.10 + 0.20 * (0.15 * s + 0.85 * s ** 1.15)          # relative density rho/rho_s, rising with z
rho_n = rho / rho.max()
sig = rho ** 1.5
sig_n = sig / sig.max()                                      # plateau stress ~ rho^n (Gibson-Ashby type), n≈1.5
eps = 1 - 1.4 * rho                                          # densification strain falls as density rises
eps_n = eps / eps.max()
rho_u = np.full_like(s, rho.mean() / rho.max())              # uniform reference


def curve(v, ytop=IY0 + 3):
    pts = [(IX0 + (IX1 - IX0) * si, IY1 - (IY1 - ytop) * vi) for si, vi in zip(s, v)]
    return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts)


FONT = 'font-family="Archivo, sans-serif" fill="currentColor" stroke="none"'

svg = f'''<svg viewBox="0 0 400 250" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">
            <defs>
              <linearGradient id="nufSolid" x1="0" x2="1" y1="0" y2="0">
                <stop offset="0" stop-color="currentColor" stop-opacity=".02"/>
                <stop offset="1" stop-color="currentColor" stop-opacity=".2"/>
              </linearGradient>
              <pattern id="nufHatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
                <path d="M0 0v6" stroke-width=".8" opacity=".55"/>
              </pattern>
            </defs>

            <!-- incoming pressure wave: curved wavefronts travelling toward the cover plate -->
            <g stroke-width="1" fill="none">
              <path d="M8 62q-7 38 0 80" opacity=".3"/>
              <path d="M15 58q-8 42 0 88" opacity=".5"/>
              <path d="M22 55q-9 47 0 94" opacity=".8"/>
            </g>
            <path d="M3 102h9M8 98l4 4-4 4" stroke-width="1" opacity=".7"/>
            <text x="3" y="26" font-size="6" letter-spacing="1" {FONT}>BLAST WAVE</text>

            <!-- non-compacted foam: irregular cells, wall thickness (solid fraction) rises with z -->
            <rect x="{XF}" y="{FY0}" width="{FX1-XF}" height="{FY1-FY0}" fill="url(#nufSolid)" stroke="none"/>
            <g stroke-linecap="round" opacity=".92">
              {chr(10).join("              " + p for p in nc_paths).strip()}
            </g>

            <!-- compacted foam: collapsed, densified cell layers -->
            <rect x="{FX0}" y="{FY0}" width="{XF-FX0}" height="{FY1-FY0}" fill="currentColor" fill-opacity=".5" stroke="none"/>
            <path d="{c_path}" stroke-width="1" opacity=".95" stroke-linecap="round"/>

            <!-- foam outline, cover plate, protected structure -->
            <rect x="{FX0}" y="{FY0}" width="{FX1-FX0}" height="{FY1-FY0}" stroke-width=".9" opacity=".8"/>
            <rect x="31.5" y="49" width="5.5" height="106" fill="currentColor" fill-opacity=".55" stroke-width="1.1"/>
            <rect x="251" y="44" width="34" height="116" stroke-width="1.5"/>
            <rect x="251" y="44" width="34" height="116" fill="url(#nufHatch)" stroke="none"/>
            <text x="260" y="176" font-size="9" letter-spacing="2" {FONT}>PS</text>

            <!-- compaction front (moves toward the PS) -->
            <path d="M{XF} 44V160" stroke-width="2.2"/>
            <path d="M{XF} 160h26M132 156l6 4-6 4" stroke-width="1.25"/>
            <text x="{XF+6}" y="36" font-size="6" letter-spacing="1" {FONT}>COMPACTION FRONT</text>
            <text x="{(FX0+XF)/2:.0f}" y="47" font-size="6" letter-spacing="1" text-anchor="middle" opacity=".85" {FONT}>COMPACTED</text>
            <text x="{(XF+FX1)/2:.0f}" y="47" font-size="6" letter-spacing="1" text-anchor="middle" opacity=".85" {FONT}>NON-COMPACTED</text>

            <!-- cover plate label + thickness coordinate -->
            <path d="M34 155v18" stroke-width=".8" opacity=".7"/>
            <text x="3" y="37" font-size="6" letter-spacing="1" {FONT}>COVER PLATE</text>
            <path d="M{FX0+8} 168H{FX1}M{FX1-5} 165l5 3-5 3" stroke-width="1"/>
            <text x="{FX0}" y="177" font-size="6.5" font-style="italic" {FONT}>z</text>

            <!-- inset: distributions through the thickness, aligned with the foam above -->
            <g opacity=".35" stroke-width=".7"><path d="M{FX0} 150V{IY1}M{FX1} 150V{IY1}"/></g>
            <path d="M{XF} {IY0-2}V{IY1}" stroke-width=".7" stroke-dasharray="2 3" opacity=".5"/>
            <path d="M{IX0} {IY0-2}V{IY1}H{IX1+4}" stroke-width="1" opacity=".8"/>
            <path d="{curve(rho_u)}" stroke-width=".9" stroke-dasharray="3 3" opacity=".6"/>
            <path d="{curve(rho_n)}" stroke-width="1.7"/>
            <path d="{curve(sig_n)}" stroke-width="1.1" opacity=".75"/>
            <path d="{curve(eps_n)}" stroke-width="1.3" stroke-dasharray="1 2.6" stroke-linecap="round"/>
            <text x="{IX1+7}" y="{IY1+3}" font-size="6.5" font-style="italic" {FONT}>z</text>

            <!-- key and note -->
            <g {FONT} font-size="6.5">
              <path d="M300 200h14" stroke="currentColor" stroke-width="1.7" fill="none"/><text x="319" y="202.5">ρ(z)</text>
              <path d="M300 212h14" stroke="currentColor" stroke-width="1.1" opacity=".75" fill="none"/><text x="319" y="214.5">σ<tspan font-size="5" dy="1.5">pl</tspan><tspan dy="-1.5">(z)</tspan></text>
              <path d="M300 224h14" stroke="currentColor" stroke-width="1.3" stroke-dasharray="1 2.6" stroke-linecap="round" fill="none"/><text x="319" y="226.5">ε<tspan font-size="5" dy="1.5">D</tspan><tspan dy="-1.5">(z)</tspan></text>
              <path d="M300 236h14" stroke="currentColor" stroke-width=".9" stroke-dasharray="3 3" opacity=".6" fill="none"/><text x="319" y="238.5" opacity=".8">UNIFORM ρ</text>
              <text x="298" y="62" letter-spacing=".8" opacity=".9">ILLUSTRATIVE</text>
              <text x="298" y="72" letter-spacing=".8" opacity=".9">GRADIENT: ρ RISES</text>
              <text x="298" y="82" letter-spacing=".8" opacity=".9">TOWARD THE PS.</text>
              <text x="298" y="97" letter-spacing=".8" opacity=".6">ONE POSSIBLE</text>
              <text x="298" y="107" letter-spacing=".8" opacity=".6">CONFIGURATION,</text>
              <text x="298" y="117" letter-spacing=".8" opacity=".6">NOT A UNIVERSAL</text>
              <text x="298" y="127" letter-spacing=".8" opacity=".6">OPTIMUM.</text>
            </g>
          </svg>'''

p = ROOT / "index.html"
html = p.read_text(encoding="utf8")
i = html.index('id="research-nonuniform"')
a = html.index("<svg", i)
b = html.index("</svg>", a) + len("</svg>")
html = html[:a] + svg + html[b:]
p.write_text(html, encoding="utf8")
print("replaced; svg bytes:", len(svg))
