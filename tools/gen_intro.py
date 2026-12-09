#!/usr/bin/env python3
"""
Generates the section-level illustration at the top of the Research section (svg.motif) and
writes it into index.html.      python3 tools/gen_intro.py     (numpy, scipy)

Conceptual summary of the section (no numbers, all schematic):
  01 foam cladding for blast mitigation (dominant): blast pressure -> cover plate -> cellular foam with a
     compacted zone and a compaction front -> protected SDOF structure; incident vs transmitted load P(t)
  02 modeling and evaluation of the foam-cladded system: coupled response (SDOF + foam), simplified
     methodology / response history, pressure-impulse performance map
  03 separate experimental study: UHPC beam in four-point bending, steel fibers, crack bridging detail
Concepts from Wattad & Grisaro (Eng. Struct. 2024; J. Build. Eng. 2024; IJIE 2026; J. Eng. Mech. 2026;
Mech. Mater. 2026) and the fib Congress 2026 paper. No published figure is reproduced.
"""
import re, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gen_motivation as M
ROOT = pathlib.Path(__file__).resolve().parent.parent
F = 'font-family="Archivo, system-ui, sans-serif" fill="currentColor" stroke="none"'
f = M.f
M.rng = np.random.default_rng(5)
rng = np.random.default_rng(8)


def T(x, y, s, size=5.2, anchor="start", ls=".5", op=1):
    return f'<text x="{x}" y="{y}" font-size="{size}" letter-spacing="{ls}" text-anchor="{anchor}" opacity="{op}" {F}>{s}</text>'


def build():
    o = []
    # ---------------------------------------------------------------- defs
    o.append('''<defs>
<pattern id="inWall" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V4" stroke="currentColor" stroke-width=".8" opacity=".8"/></pattern>
<marker id="inHead" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5" markerHeight="5" orient="auto"><path d="M1 1L7 4L1 7" fill="none" stroke="currentColor" stroke-width="1.2"/></marker>
</defs>''')
    # headings
    o.append(T(8, 12, "01 · FOAM CLADDING", 5.6, ls=".9"))
    o.append(T(8, 166, "02 · MODELING AND PERFORMANCE EVALUATION", 5.6, ls=".9"))
    o.append(T(296, 12, "03 · SEPARATE STUDY", 5.6, ls=".9"))
    o.append('<path d="M281 8V222" stroke-width=".7" stroke-dasharray="2 3" opacity=".5"/>')

    # ---------------------------------------------------------------- 01 foam
    FX0, FX1, FY0, FY1, XF = 62.0, 196.0, 70.0, 128.0, 112.0
    # blast
    for y in (84, 99, 114):
        o.append(f'<path d="M10 {y}H44" stroke-width="1.1" marker-end="url(#inHead)"/>')
    o.append('<path d="M26 70Q19 99 26 128M16 74Q10 99 16 124" stroke-width=".9" opacity=".6"/>')
    o.append(T(8, 63, "BLAST"))
    # cover plate
    o.append(f'<rect x="55" y="{FY0-3}" width="7" height="{FY1-FY0+6}" fill="currentColor" fill-opacity=".6" stroke-width="1"/>')
    # compacted zone: dense, squashed cells
    sc = M.jitter_grid(FX0, FY0, XF, FY1, 3.4, 7.0, 0.22)
    ec = M.voronoi_edges(sc, (FX0, FY0, XF, FY1))
    o.append(f'<rect x="{FX0}" y="{FY0}" width="{XF-FX0}" height="{FY1-FY0}" fill="currentColor" fill-opacity=".30" stroke="none"/>')
    o.append(f'<path d="{M.path_d(ec)}" stroke-width=".7" opacity=".95"/>')
    # intact zone
    sn = M.jitter_grid(XF, FY0, FX1, FY1, 10.5, 9.0, 0.30)
    en = M.voronoi_edges(sn, (XF, FY0, FX1, FY1))
    o.append(f'<rect x="{XF}" y="{FY0}" width="{FX1-XF}" height="{FY1-FY0}" fill="currentColor" fill-opacity=".07" stroke="none"/>')
    o.append(f'<path d="{M.wavy(en, 0.5)}" stroke-width=".75" opacity=".85"/>')
    o.append(f'<rect x="{FX0}" y="{FY0}" width="{FX1-FX0}" height="{FY1-FY0}" stroke-width="1.1"/>')
    # compaction front
    o.append(f'<path d="M{XF} {FY0-6}V{FY1+6}" stroke-width="1.3" stroke-dasharray="3 2"/>')
    o.append(f'<path d="M{XF-9} {FY0-10}H{XF+9}" stroke-width="1" marker-end="url(#inHead)"/>')
    o.append(T(XF, FY0-14, "COMPACTION FRONT", 4.9, "middle"))
    o.append(T(FX0, FY1+14, "METALLIC FOAM CLADDING", 5.2))
    # protected structure + SDOF resistance
    cy = (FY0 + FY1) / 2
    o.append(f'<rect x="{FX1}" y="{FY0-5}" width="20" height="{FY1-FY0+10}" fill="#1b1b1b" stroke-width="1.5"/>')
    o.append(f'<path d="M{FX1+20} {cy}H{FX1+27}l4 -6 6 12 6 -12 6 12 6 -12 4 6H262" stroke-width="1.1"/>')
    o.append(f'<rect x="262" y="{FY0-12}" width="5" height="{FY1-FY0+24}" fill="url(#inWall)" stroke-width="1"/>')
    o.append(T(FX1 + 2, FY1 + 14, "STRUCTURE", 5.2))
    # transmitted vs incident load P(t)
    px0, py0, pw, ph = 150.0, 48.0, 110.0, 30.0
    o.append(f'<path d="M{px0} {py0-ph-4}V{py0}H{px0+pw}" stroke-width=".8" opacity=".8"/>')
    inc = f'M{px0} {py0}L{px0+4} {py0-ph}C{px0+12} {py0-ph*.55} {px0+22} {py0-6} {px0+38} {py0}'
    tr = f'M{px0+8} {py0}C{px0+22} {py0-ph*.46} {px0+34} {py0-ph*.5} {px0+50} {py0-ph*.36}C{px0+68} {py0-ph*.22} {px0+82} {py0-5} {px0+98} {py0}'
    o.append(f'<path d="{inc}" stroke-width="1" stroke-dasharray="2.5 2" opacity=".85"/>')
    o.append(f'<path d="{tr}" stroke-width="1.6"/>')
    o.append(T(px0 + 1, py0 - ph - 6, "P(t)", 5.6, ls=".5").replace('<text', '<text font-style="italic"'))
    o.append(T(px0 + 41, py0 - 21, "INCIDENT", 4.6, op=.85))
    o.append(T(px0 + 66, py0 - 15, "TRANSMITTED", 4.6))
    o.append(f'<path d="M{FX1+10} {FY0-9}V{py0+3}" stroke-width=".8" stroke-dasharray="1.6 2" marker-end="url(#inHead)" opacity=".8"/>')

    # arrow 01 -> 02
    o.append('<path d="M36 148V158" stroke-width="1" marker-end="url(#inHead)"/>')

    # ---------------------------------------------------------------- 02 modeling row
    bx = [8, 96, 184]; by0, bh, bw = 172, 36, 74
    labels = ["COUPLED RESPONSE", "SIMPLIFIED METHOD", "P–I PERFORMANCE"]
    for x, lab in zip(bx, labels):
        o.append(f'<rect x="{x}" y="{by0}" width="{bw}" height="{bh}" fill="currentColor" fill-opacity=".05" stroke-width="1"/>')
        o.append(T(x + bw / 2, by0 + bh + 9, lab, 4.8, "middle"))
    for xa in (82, 170):
        o.append(f'<path d="M{xa+1} {by0+bh/2}H{xa+13}" stroke-width="1" marker-end="url(#inHead)"/>')
    # box1: foam + mass + spring + wall (SDOF with attached foam)
    x, y = bx[0], by0 + bh / 2
    o.append(f'<rect x="{x+8}" y="{y-9}" width="3" height="18" fill="currentColor" fill-opacity=".6" stroke-width=".8"/>')
    o.append(f'<rect x="{x+11}" y="{y-9}" width="20" height="18" fill="currentColor" fill-opacity=".14" stroke-width=".9" stroke-dasharray="1.5 1.5"/>')
    o.append(f'<rect x="{x+31}" y="{y-10}" width="12" height="20" fill="#1b1b1b" stroke-width="1.2"/>')
    o.append(f'<path d="M{x+43} {y}h4l3 -4 4 8 4 -8 3 4h4" stroke-width=".9"/>')
    o.append(f'<rect x="{x+66}" y="{y-12}" width="3" height="24" fill="url(#inWall)" stroke-width=".8"/>')
    # box2: response history y(t) with peak
    x = bx[1]; y1 = by0 + bh - 6
    o.append(f'<path d="M{x+9} {by0+5}V{y1}H{x+bw-8}" stroke-width=".8" opacity=".8"/>')
    o.append(f'<path d="M{x+9} {y1}C{x+22} {y1-6} {x+30} {by0+8} {x+40} {by0+8}C{x+50} {by0+8} {x+56} {y1-10} {x+bw-9} {y1-12}" stroke-width="1.5"/>')
    o.append(f'<circle cx="{x+40}" cy="{by0+8}" r="1.8" fill="#1b1b1b" stroke-width="1"/>')
    o.append(f'<path d="M{x+40} {by0+8}V{y1}" stroke-width=".6" stroke-dasharray="1.5 1.8" opacity=".8"/>')
    # box3: P-I map: iso-damage curve with a hill, shaded safe region
    x = bx[2]; x0, x1, yb, yt = x + 10, x + bw - 8, by0 + bh - 6, by0 + 5
    o.append(f'<path d="M{x0} {yt}V{yb}H{x1}" stroke-width=".8" opacity=".8"/>')
    curve = f'M{x0+3} {yt+3}C{x0+6} {yb-14} {x0+14} {yb-17} {x0+26} {yb-15}C{x0+34} {yb-14} {x0+34} {yb-20} {x0+40} {yb-20}C{x0+48} {yb-20} {x0+52} {yb-8} {x1-2} {yb-5}'
    o.append(f'<path d="{curve}L{x1-2} {yb}L{x0+3} {yb}Z" fill="currentColor" fill-opacity=".14" stroke="none"/>')
    o.append(f'<path d="{curve}" stroke-width="1.5"/>')
    o.append(T(x1 + 1, yb + 4, "I", 4.8, "end").replace('<text', '<text font-style="italic"'))
    o.append(T(x0 - 2, yt + 3, "P", 4.8, "end").replace('<text', '<text font-style="italic"'))

    # ---------------------------------------------------------------- 03 UHPC (visually secondary)
    g = ['<g opacity=".92">']
    bxl, bxr, byt, byb = 300.0, 408.0, 92.0, 118.0
    g.append(f'<rect x="{bxl}" y="{byt}" width="{bxr-bxl}" height="{byb-byt}" fill="currentColor" fill-opacity=".08" stroke-width="1.2"/>')
    # fibers (short random dashes)
    for _ in range(46):
        fx = rng.uniform(bxl + 3, bxr - 3); fy = rng.uniform(byt + 2.5, byb - 2.5); a = rng.uniform(0, np.pi); L = 3.2
        g.append(f'<path d="M{f(fx-np.cos(a)*L/2)} {f(fy-np.sin(a)*L/2)}l{f(np.cos(a)*L)} {f(np.sin(a)*L)}" stroke-width=".55" opacity=".7"/>')
    # supports
    for sx in (bxl + 10, bxr - 10):
        g.append(f'<path d="M{sx} {byb}l-6 9h12z" stroke-width="1"/><path d="M{sx-9} {byb+9}h18" stroke-width="1"/>')
    # loads: spreader + two load points
    l1, l2 = 336.0, 372.0
    g.append(f'<path d="M{l1} 70H{l2}M{(l1+l2)/2} 70V58" stroke-width="1.1"/>')
    for lx in (l1, l2):
        g.append(f'<path d="M{lx} 70V{byt-1}" stroke-width="1.1" marker-end="url(#inHead)"/>')
    g.append(T((l1 + l2) / 2 + 5, 62, "P", 5.6).replace('<text', '<text font-style="italic"'))
    # crack in the constant-moment zone
    cx = (l1 + l2) / 2
    g.append(f'<path d="M{cx-1.2} {byb}L{cx-0.6} {byt+9}L{cx} {byt+4}L{cx+0.6} {byt+9}L{cx+1.2} {byb}" stroke-width="1"/>')
    for yy in (byb - 4, byb - 9, byb - 14):
        g.append(f'<path d="M{cx-4.5} {yy+1}L{cx+4.5} {yy-1}" stroke-width=".9"/>')
    g.append(T((bxl + bxr) / 2, byb + 17, "FOUR-POINT BENDING", 4.9, "middle"))
    # magnified detail
    mx, my, mr = 354.0, 177.0, 24.0
    g.append(f'<path d="M{cx-2.5} {byb-1}L{mx-14} {my-mr+3}M{cx+2.5} {byb-1}L{mx+14} {my-mr+3}" stroke-width=".6" stroke-dasharray="1.5 2" opacity=".7"/>')
    g.append(f'<circle cx="{mx}" cy="{my}" r="{mr}" fill="#1b1b1b" stroke-width="1.2"/>')
    g.append(f'<path d="M{mx-4} {my-mr+1}L{mx-8} {my-4}L{mx-12} {my+mr-1}M{mx+4} {my-mr+1}L{mx+8} {my-4}L{mx+12} {my+mr-1}" stroke-width="1.3" opacity=".95"/>')
    for k, yy in enumerate((my - 14, my - 6, my + 3, my + 11)):
        w = 9 + k * 1.2
        g.append(f'<path d="M{mx-w-3} {yy+ (1.4 if k%2 else -1.2)}L{mx+w+3} {yy+(-1.4 if k%2 else 1.2)}" stroke-width="1.5"/>')
    g.append(T(mx, my + mr + 9, "FIBER BRIDGING", 4.9, "middle"))
    g.append(T(296, 22, "UHPC BEAM · EXPERIMENTAL", 4.9))
    g.append('</g>')
    o += g
    return ('<svg class="motif motif--intro" viewBox="0 0 420 232" fill="none" stroke="currentColor" stroke-width="1.25" '
            'role="img" aria-label="Research overview: aluminum foam cladding under blast loading, modeled through coupled response, '
            'a simplified methodology and pressure–impulse performance maps, and a separate experimental study of UHPC beams with steel fibers.">\n'
            + "\n".join(o) + "\n</svg>")


if __name__ == '__main__':
    p = ROOT / 'index.html'
    html = p.read_text()
    m = re.search(r'<svg class="motif[^"]*" viewBox="0 0 [\d ]+".*?</svg>', html, re.S)
    assert m
    svg = build()
    p.write_text(html[:m.start()] + svg + html[m.end():])
    print('replaced; bytes', len(svg))
