#!/usr/bin/env python3
"""
Generates the inline SVG for the research card "Why metallic foams"
and writes it into index.html (card id research-motivation).

    python3 tools/gen_motivation.py        (numpy + scipy)

Fully procedural vector illustration (no raster assets):
  - oblique cut-away of a sacrificial cladding: blast pressure fronts, thin metallic
    cover plate, irregular (Voronoi) cellular foam, compacted zone with collapsed cells,
    compaction front, deformable protected structure; two magnified cell details
  - schematic compressive stress-strain curve (elastic / plateau / densification)
  - schematic incident vs transmitted pressure-time curves (lower peak, longer duration,
    similar impulse, possible additional load after full compaction)
Mechanics are qualitative (Gibson-Ashby type foam response; shock-front compaction as in
Wattad & Grisaro, Eng. Struct. 2024 / J. Build. Eng. 2024 / Mech. Mater. 2026).
No numerical values are shown.
"""
import re, pathlib
import numpy as np
from scipy.spatial import Voronoi

ROOT = pathlib.Path(__file__).resolve().parent.parent
rng = np.random.default_rng(21)
F = 'font-family="Archivo, system-ui, sans-serif" fill="currentColor" stroke="none"'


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


def jitter_grid(x0, y0, x1, y1, dx, dy, j):
    xs = np.arange(x0 + dx / 2, x1, dx)
    ys = np.arange(y0 + dy / 2, y1, dy)
    P = np.array([(x, y) for x in xs for y in ys], float)
    P += rng.uniform(-j, j, P.shape) * np.array([dx, dy])
    return P




def jitter_grid(x0, y0, x1, y1, dx, dy, j):
    xs = np.arange(x0 + dx / 2, x1, dx)
    ys = np.arange(y0 + dy / 2, y1, dy)
    P = np.array([(x, y) for x in xs for y in ys], float)
    P += rng.uniform(-j, j, P.shape) * np.array([dx, dy])
    return P


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def path_d(segs, off=(0, 0)):
    return ''.join(f'M{f(a[0]+off[0])} {f(a[1]+off[1])}L{f(b[0]+off[0])} {f(b[1]+off[1])}' for a, b in segs)


def wavy(segs, amp, off=(0, 0)):
    """walls as slightly buckled curves (one quadratic control point, random side)"""
    out = ''
    for a, b in segs:
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = np.hypot(dx, dy) or 1
        s = rng.uniform(-1, 1) * amp
        cx, cy = mx - dy / L * s, my + dx / L * s
        out += (f'M{f(a[0]+off[0])} {f(a[1]+off[1])}Q{f(cx+off[0])} {f(cy+off[1])} '
                f'{f(b[0]+off[0])} {f(b[1]+off[1])}')
    return out


# ---- cut-away geometry (viewBox 400 x 250) ---------------------------------
FX0, FX1, FY0, FY1 = 38.0, 170.0, 56.0, 132.0
XF = 90.0                                  # compaction front (front face)
DX, DY = 13.0, -9.0                        # oblique depth offset


def front_face():
    # non-compacted foam: irregular cells, walls get thicker/denser with depth into the foam
    box = (XF, FY0, FX1, FY1)
    P = jitter_grid(*box, 9.2, 9.2, 0.38)
    edges = voronoi_edges(P, box)
    bins = 3
    groups = [[] for _ in range(bins)]
    for a, b in edges:
        mx = (a[0] + b[0]) / 2
        groups[min(bins - 1, int((mx - XF) / (FX1 - XF) * bins))].append((a, b))
    nc = ''
    for i, g in enumerate(groups):
        w = 0.55 + 0.25 * i
        nc += f'<path d="{path_d(g)}" stroke-width="{w:.2f}" stroke-linecap="round"/>'
        nc_back = f'<path d="{path_d(g, (1.4, -1.0))}" stroke-width="{w*.7:.2f}" opacity=".28"/>'
        nc = nc_back + nc
    # compacted region: cells crushed along the loading direction, collapsed walls
    cbox = (FX0, FY0, XF, FY1)
    C = jitter_grid(*cbox, 3.4, 6.2, 0.32)
    cedges = voronoi_edges(C, cbox)
    cw = wavy(cedges, 0.7)
    comp = (f'<path d="{path_d(cedges, (1.0, -0.8))}" stroke-width=".7" opacity=".3"/>'
            f'<path d="{cw}" stroke-width="1.15"/>')
    return nc, comp


def detail(cx, cy, r, collapsed, clip_id):
    box = (cx - r, cy - r, cx + r, cy + r)
    if collapsed:
        P = jitter_grid(*box, 6.0, 12.0, 0.3)
        segs = voronoi_edges(P, box)
        walls = wavy(segs, 2.2)
        sw = 1.6
        fill = '<rect x="{0}" y="{1}" width="{2}" height="{2}" fill="currentColor" fill-opacity=".30" stroke="none"/>'
    else:
        P = jitter_grid(*box, 14.0, 14.0, 0.32)
        segs = voronoi_edges(P, box)
        walls = wavy(segs, 0.8)
        sw = .9
        fill = '<rect x="{0}" y="{1}" width="{2}" height="{2}" fill="currentColor" fill-opacity=".05" stroke="none"/>'
    return (f'<clipPath id="{clip_id}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
            f'<g clip-path="url(#{clip_id})">{fill.format(cx-r, cy-r, 2*r)}<path d="{walls}" stroke-width="{sw}" stroke-linecap="round"/></g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke-width="1"/>')


def build():
    nc, comp = front_face()
    ps_x0, ps_x1, ps_y0, ps_y1 = 170.0, 204.0, 46.0, 142.0
    o = []
    o.append('''<svg viewBox="0 0 400 250" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">
            <defs>
              <marker id="mfHead" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5" markerHeight="5" orient="auto"><path d="M1 1L7 4L1 7" fill="none" stroke="currentColor" stroke-width="1.2"/></marker>
              <pattern id="mfConc" width="6" height="6" patternUnits="userSpaceOnUse"><path d="M1 1h0M4 3h0M2.5 5h0M5.2 .6h0" stroke="currentColor" stroke-width=".7" stroke-linecap="round" opacity=".55"/></pattern>
              <pattern id="mfTop" width="5" height="4.5" patternUnits="userSpaceOnUse"><path d="M0 2.2L1.3 .3H3.7L5 2.2L3.7 4.2H1.3Z" fill="none" stroke="currentColor" stroke-width=".45" opacity=".55"/></pattern>
              <pattern id="mfTopC" width="2.6" height="2.6" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><path d="M0 0V2.6" stroke="currentColor" stroke-width=".8" opacity=".8"/></pattern>
            </defs>''')
    # --- pressure fronts (curved) + direction arrows
    for i, x in enumerate((9, 16, 23)):
        o.append(f'<path d="M{x+4} 52Q{x-4} 94 {x+4} 136" stroke-width="{1.5-0.2*i:.1f}" opacity="{1-0.22*i:.2f}"/>')
    o.append('<path d="M6 94H14" stroke-width="1.2" marker-end="url(#mfHead)"/>')
    # --- protected structure (deformable): dashed undeformed outline + bowed front face
    o.append(f'<path d="M{ps_x0} {ps_y0}H{ps_x1}V{ps_y1}H{ps_x0}Z" stroke-width=".7" stroke-dasharray="2 2.5" opacity=".5"/>')
    o.append(f'<path d="M{ps_x0} {ps_y0}L{ps_x1} {ps_y0}Q{ps_x1+5} 94 {ps_x1} {ps_y1}H{ps_x0}Z" fill="currentColor" fill-opacity=".12" stroke-width="1.5"/>')
    o.append(f'<path d="M{ps_x0} {ps_y0}L{ps_x1} {ps_y0}Q{ps_x1+5} 94 {ps_x1} {ps_y1}H{ps_x0}Z" fill="url(#mfConc)" stroke="none"/>')
    o.append(f'<path d="M{ps_x0} {ps_y0}L{ps_x0+DX} {ps_y0+DY}H{ps_x1+DX}L{ps_x1} {ps_y0}" stroke-width="1.2" fill="currentColor" fill-opacity=".07"/>')
    o.append(f'<path d="M{ps_x1+DX} {ps_y0+DY}Q{ps_x1+DX+5} {94+DY} {ps_x1+DX} {ps_y1+DY}L{ps_x1} {ps_y1}" stroke-width="1.2" opacity=".8"/>')
    # --- foam block: top face, front face
    o.append(f'<path d="M{FX0} {FY0}H{FX1}L{FX1+DX} {FY0+DY}H{FX0+DX}Z" fill="url(#mfTop)" stroke-width="1.1"/>')
    o.append(f'<path d="M{FX0} {FY0}H{XF}L{XF+DX} {FY0+DY}H{FX0+DX}Z" fill="url(#mfTopC)" stroke="none"/>')
    o.append(f'<rect x="{FX0}" y="{FY0}" width="{FX1-FX0}" height="{FY1-FY0}" fill="currentColor" fill-opacity=".06" stroke="none"/>')
    o.append(f'<rect x="{FX0}" y="{FY0}" width="{XF-FX0}" height="{FY1-FY0}" fill="currentColor" fill-opacity=".30" stroke="none"/>')
    o.append(comp); o.append(nc)
    o.append(f'<path d="M{FX0} {FY0}V{FY1}H{FX1}V{FY0}" stroke-width="1.2"/>')
    # --- compaction front (distinct from the pressure wave)
    o.append(f'<path d="M{XF} {FY0-5}Q{XF-2.5} 80 {XF+1} 96Q{XF+2.5} 114 {XF} {FY1+5}" stroke-width="2.2"/>')
    o.append(f'<path d="M{XF} {FY0} L{XF+DX} {FY0+DY}" stroke-width="1.2" stroke-dasharray="2.5 2"/>')
    o.append(f'<path d="M{XF+5} {FY1+9}H{XF+27}" stroke-width="1.2" marker-end="url(#mfHead)"/>')
    # --- thin metallic cover plate
    o.append(f'<path d="M{FX0-6} {FY0-5}L{FX0} {FY0-5}L{FX0+DX} {FY0-5+DY}H{FX0-6+DX}Z" fill="currentColor" fill-opacity=".6" stroke-width="1"/>')
    o.append(f'<rect x="{FX0-6}" y="{FY0-5}" width="6" height="{FY1-FY0+10}" fill="currentColor" fill-opacity=".6" stroke-width="1.2"/>')
    # --- labels
    L = lambda x, y, t, a='start', s=5.0: f'<text x="{x}" y="{y}" font-size="{s}" letter-spacing=".5" text-anchor="{a}" {F}>{t}</text>'
    o.append(L(4, 38, 'BLAST PRESSURE'))
    o.append(L(40, 29, 'COVER PLATE'))
    o.append(L(XF + 3, 27, 'COMPACTION FRONT'))
    o.append(L(64, 150, 'COMPACTED', 'middle'))
    o.append(L(133, 150, 'NON-COMPACTED', 'middle'))
    o.append(L(190, 26, 'PROTECTED', 'middle'))
    o.append(L(190, 32, 'STRUCTURE', 'middle'))
    o.append(L(XF + 30, FY1 + 11.5, 'FRONT TRAVEL', 'start', 4.6))
    # leaders from foam to magnified details
    o.append('<path d="M64 122L58 178" stroke-width=".6" opacity=".7"/><path d="M130 120L138 178" stroke-width=".6" opacity=".7"/>')
    # magnified details
    o.append(detail(56, 200, 25, True, 'mfClipA'))
    o.append(detail(140, 200, 25, False, 'mfClipB'))
    o.append(L(56, 234, 'COLLAPSED CELL WALLS', 'middle', 4.8))
    o.append(L(140, 234, 'INTACT CELLS', 'middle', 4.8))
    o.append(L(98, 243, 'ENERGY ABSORPTION ALONE DOES NOT GUARANTEE DAMAGE MITIGATION', 'middle', 4.6))
    # ---------------- stress–strain (right, top)
    ox, oy, sx = 262.0, 112.0, 0
    o.append(f'<path d="M{ox} {oy}V22M{ox} {oy}H394" stroke-width=".9" opacity=".8"/>')
    o.append(f'<text x="{ox-3}" y="26" font-size="7" font-style="italic" text-anchor="end" {F}>σ</text>')
    o.append(f'<text x="392" y="{oy+9}" font-size="7" font-style="italic" text-anchor="end" {F}>ε</text>')
    curve = (f'M{ox} {oy}L{ox+8} 62Q{ox+10} 56 {ox+16} 55.5L{ox+80} 52Q{ox+93} 51 {ox+99} 40'
             f'Q{ox+104} 30 {ox+108} 18')
    o.append(f'<path d="{curve}L{ox+108} {oy}Z" fill="currentColor" fill-opacity=".14" stroke="none"/>')
    o.append(f'<path d="{curve}" stroke-width="1.9"/>')
    o.append(f'<path d="M{ox} 54H{ox+90}" stroke-width=".7" stroke-dasharray="2 2.5"/>')
    o.append(f'<text x="{ox-3}" y="52" font-size="6.5" font-style="italic" text-anchor="end" {F}>σ<tspan font-size="4.6" dy="1.2">pl</tspan></text>')
    o.append(f'<path d="M{ox+96} 38V{oy}" stroke-width=".7" stroke-dasharray="2 2.5"/>')
    o.append(f'<text x="{ox+96}" y="{oy+9}" font-size="6.5" font-style="italic" text-anchor="middle" {F}>ε<tspan font-size="4.6" dy="1.2">D</tspan></text>')
    o.append(f'<path d="M{ox+12} 62V{oy}M{ox+92} 52V{oy}" stroke-width=".5" stroke-dasharray="1 2.5" opacity=".5"/>')
    o.append(L(ox + 1.5, 131, 'ELASTIC', 'start', 4.4))
    o.append(L(ox + 52, 131, 'PLATEAU', 'middle', 4.4))
    o.append(L(ox + 130, 131, 'DENSIFICATION', 'end', 4.4))
    o.append(L(ox + 6, 16, 'SCHEMATIC CONSTITUTIVE RESPONSE', 'start', 5.0))
    o.append(L(ox + 5, 88, 'QUASI-STATIC: AREA ≠ DYNAMIC', 'start', 4.4))
    o.append(L(ox + 5, 94, 'SHOCK-COMPACTION ENERGY', 'start', 4.4))
    # ---------------- pressure–time (right, bottom)
    px, py = 262.0, 222.0
    o.append(f'<path d="M{px} {py}V140M{px} {py}H394" stroke-width=".9" opacity=".8"/>')
    o.append(f'<text x="{px-3}" y="146" font-size="7" font-style="italic" text-anchor="end" {F}>P</text>')
    o.append(f'<text x="392" y="{py+9}" font-size="7" font-style="italic" text-anchor="end" {F}>t</text>')
    o.append(f'<path d="M{px+2} {py}V152L{px+44} {py}" stroke-width="1.1" stroke-dasharray="3 2"/>')
    o.append(f'<path d="M{px+2} {py}L{px+5} 192H{px+50}L{px+53} {py}" stroke-width="1.9"/>')
    o.append(f'<path d="M{px+53} {py}Q{px+58} {py-16} {px+64} {py}" stroke-width="1.1" stroke-dasharray="1.5 2"/>')
    o.append(L(px + 14, 152, 'INCIDENT', 'start', 4.8))
    o.append(L(px + 58, 186, 'TRANSMITTED · LOWER PEAK', 'start', 4.6))
    o.append(L(px + 70, 205, 'POSSIBLE LOAD AFTER', 'start', 4.4))
    o.append(L(px + 70, 211, 'FULL COMPACTION', 'start', 4.4))
    o.append(L(px, 238, 'QUALITATIVE · LONGER DURATION · SIMILAR IMPULSE', 'start', 4.4))
    o.append('</svg>')
    return '\n            '.join(o)


if __name__ == '__main__':
    p = ROOT / 'index.html'
    html = p.read_text()
    m = re.search(r'(<article[^>]*id="research-motivation".*?)(<svg .*?</svg>)', html, re.S)
    assert m
    svg = build()
    p.write_text(html[:m.start(2)] + svg + html[m.end(2):])
    print('replaced; svg bytes:', len(svg))
