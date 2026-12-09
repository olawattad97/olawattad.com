#!/usr/bin/env python3
"""
Generates three research cards and inserts them into index.html before the UHPC card:
  research-lmt      Lumped-mass foam model            (MODELING 2026, paper in preparation)
  research-regimes  Wave regimes in foam layers       (MODELING 2026, paper in preparation)
  research-lsdyna   Cross-verification with LS-DYNA   (VERIFICATION 2026, work in progress)
      python3 tools/gen_lmt_cards.py        (numpy, scipy)

All three drawings are procedural, schematic SVG. They carry no numerical results.
Card 2 takes its extents only from the validation table supplied for the card
(load ratios P0/sigma_pl and the front coverages stated there); card 3 is a workflow with
empty comparison axes. Notation: sigma_pl, eps_l, P(t), rho_LE, rho_FE.
"""
import re, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gen_motivation as M
ROOT = pathlib.Path(__file__).resolve().parent.parent
F = 'font-family="Archivo, system-ui, sans-serif" fill="currentColor" stroke="none"'
f = M.f


def sub(a, b, it=True):
    st = ' font-style="italic"' if it else ''
    return f'<tspan{st}>{a}</tspan><tspan font-size="70%" dy="1.4">{b}</tspan><tspan dy="-1.4"></tspan>'


def T(x, y, s, size=5.2, anchor="start", ls=".5", op=1, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" letter-spacing="{ls}" text-anchor="{anchor}" opacity="{op}" {extra} {F}>{s}</text>'


def defs(p):
    return f'''<defs>
<marker id="{p}Head" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5" markerHeight="5" orient="auto"><path d="M1 1L7 4L1 7" fill="none" stroke="currentColor" stroke-width="1.2"/></marker>
<pattern id="{p}Wall" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V4" stroke="currentColor" stroke-width=".8" opacity=".8"/></pattern>
</defs>'''


def spring(x0, x1, y, n=4, a=4.0):
    pts = [f'M{f(x0)} {f(y)}']
    seg = (x1 - x0) / (n * 2 + 1)
    x = x0 + seg
    pts.append(f'L{f(x)} {f(y)}')
    for k in range(n * 2):
        x += seg
        pts.append(f'L{f(x - seg/2)} {f(y + (a if k % 2 == 0 else -a))}')
    pts.append(f'L{f(x1)} {f(y)}')
    return ''.join(pts)


def svg(vb, label_id, body, p):
    return (f'<svg viewBox="{vb}" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">\n' + defs(p) + '\n' + body + '\n</svg>')


# =============================================================== card 1: lumped-mass model
def card_lmt():
    p = 'lm'; o = []
    WX, XF, XCP, XGH = 46.0, 252.0, 290.0, 346.0   # wall, front, cover plate (compacted), ghost original plate
    y0, y1 = 26.0, 56.0
    # header
    o.append(T(12, 12, "FROM CONTINUUM FOAM TO LUMPED CHAIN", 5.2, ls=".8"))
    # --- continuum cut-away
    o.append(f'<rect x="{WX-8}" y="{y0-5}" width="8" height="{y1-y0+10}" fill="url(#{p}Wall)" stroke-width="1"/>')
    sn = M.jitter_grid(WX, y0, XF, y1, 9.5, 8.0, 0.30); en = M.voronoi_edges(sn, (WX, y0, XF, y1))
    sc = M.jitter_grid(XF, y0, XCP, y1, 3.6, 6.0, 0.22); ec = M.voronoi_edges(sc, (XF, y0, XCP, y1))
    o.append(f'<rect x="{WX}" y="{y0}" width="{XF-WX}" height="{y1-y0}" fill="currentColor" fill-opacity=".06" stroke="none"/>')
    o.append(f'<path d="{M.wavy(en, 0.4)}" stroke-width=".7" opacity=".85"/>')
    o.append(f'<rect x="{XF}" y="{y0}" width="{XCP-XF}" height="{y1-y0}" fill="currentColor" fill-opacity=".32" stroke="none"/>')
    o.append(f'<path d="{M.path_d(ec)}" stroke-width=".6"/>')
    o.append(f'<rect x="{WX}" y="{y0}" width="{XCP-WX}" height="{y1-y0}" stroke-width="1.1"/>')
    o.append(f'<rect x="{XCP}" y="{y0-2}" width="5" height="{y1-y0+4}" fill="currentColor" fill-opacity=".6" stroke-width="1"/>')
    o.append(f'<path d="M{XGH} {y0-2}V{y1+2}" stroke-width=".6" stroke-dasharray="2 2.5" opacity=".5"/>')
    o.append(f'<path d="M{XF} {y0-7}V{y1+7}" stroke-width="1.3" stroke-dasharray="3 2"/>')
    # pressure P(t) on the cover plate
    for yy in (y0 + 5, (y0 + y1) / 2, y1 - 5):
        o.append(f'<path d="M{XGH+34} {yy}H{XCP+10}" stroke-width="1" marker-end="url(#{p}Head)"/>')
    o.append(T(XGH + 34, y0 - 4, sub("P", "(t)") .replace("<tspan", "<tspan", 1) if False else "<tspan font-style=\"italic\">P(t)</tspan>", 6.0, "end"))
    # --- lumped chain, same horizontal extent
    cy = 92.0; h = 15.0
    o.append(f'<rect x="{WX-8}" y="{cy-h/2-6}" width="8" height="{h+12}" fill="url(#{p}Wall)" stroke-width="1"/>')
    xs_un = list(np.linspace(WX, XF, 8))            # 7 unlocked elements
    xs_lk = list(np.linspace(XF, XCP, 5))           # 4 locked elements (shorter, tighter)
    # guide lines from the physical regions to the carts
    for x in (WX, XF, XCP):
        o.append(f'<path d="M{x} {y1+3}V{cy-h/2-3}" stroke-width=".6" stroke-dasharray="1.5 2" opacity=".7"/>')
    for k in range(len(xs_un) - 1):
        a, b = xs_un[k], xs_un[k + 1]
        o.append(f'<path d="{spring(a+4, b-4, cy, 3, 3.6)}" stroke-width="1"/>')
    for k in range(len(xs_lk) - 1):
        a, b = xs_lk[k], xs_lk[k + 1]
        o.append(f'<rect x="{f(a+2.5)}" y="{cy-3.5}" width="{f(b-a-5)}" height="7" fill="currentColor" fill-opacity=".38" stroke-width=".8"/>')
    for x in xs_un[:-1]:
        o.append(f'<rect x="{f(x-3.5)}" y="{cy-h/2}" width="7" height="{h}" fill="#1b1b1b" stroke-width="1.2"/>')
    for x in xs_lk[:-1]:
        o.append(f'<rect x="{f(x-3.0)}" y="{cy-h/2}" width="6" height="{h}" fill="currentColor" fill-opacity=".5" stroke-width="1"/>')
    o.append(f'<rect x="{XCP-3.5}" y="{cy-h/2}" width="7" height="{h}" fill="currentColor" fill-opacity=".5" stroke-width="1"/>')
    o.append(f'<rect x="{XCP+3.5}" y="{cy-h/2-3}" width="4" height="{h+6}" fill="currentColor" fill-opacity=".6" stroke-width="1"/>')
    for yy in (cy - 4, cy + 4):
        o.append(f'<path d="M{XGH+34} {yy}H{XCP+14}" stroke-width="1" marker-end="url(#{p}Head)"/>')
    # element j
    xj = (xs_un[3] + xs_un[4]) / 2
    o.append(f'<path d="M{xs_un[3]} {cy+h/2+4}V{cy+h/2+7}H{xs_un[4]}V{cy+h/2+4}" stroke-width=".8"/>')
    o.append(T(xj, cy + h / 2 + 16, "ELEMENT <tspan font-style=\"italic\">j</tspan>", 4.9, "middle"))
    o.append(T(XF, y0 - 11, "FRONT", 5.0, "middle"))
    o.append(T(WX - 4, y1 + 12, "WALL", 4.9, "middle", extra=""))
    o.append(T(XCP + 2, y1 + 12, "COVER PLATE", 4.9, "middle"))
    o.append(T(XGH + 34, cy + h / 2 + 16, "LOADED END", 4.9, "end"))
    o.append(T((WX + XF) / 2, y1 + 12, "UNLOCKED", 4.6, "middle", op=.8))
    o.append(T((XF + XCP) / 2, cy + h / 2 + 16, "LOCKED", 4.6, "middle", op=.8))
    # divider
    o.append('<path d="M12 128H388" stroke-width=".6" opacity=".4"/>')
    o.append(T(12, 140, "ELEMENT RULE AND WHAT IT PRODUCES", 5.2, ls=".8"))
    # --- element law (left)
    ox, oy, W, H = 34.0, 226.0, 120.0, 66.0
    o.append(f'<path d="M{ox} {oy-H-4}V{oy}H{ox+W+6}" stroke-width="1" marker-end="url(#{p}Head)"/>')
    o.append(f'<path d="M{ox} {oy-H-4}V{oy}" stroke-width="1"/>')
    ys = oy - 34.0; xe = ox + 14; xl = ox + 86
    o.append(f'<path d="M{ox} {oy}L{xe} {ys}L{xl} {ys-3}C{xl+10} {ys-6} {xl+16} {ys-26} {xl+20} {ys-32}" stroke-width="1.8"/>')
    o.append(f'<path d="M{ox} {ys}H{xe}M{xl} {oy}V{ys-3}" stroke-width=".6" stroke-dasharray="1.5 2"/>')
    o.append(T(ox - 3, ys + 2, sub("σ", "pl"), 6.0, "end"))
    o.append(T(xl, oy + 9, sub("ε", "l"), 6.0, "middle"))
    o.append(T(ox - 3, oy - H - 6, "σ", 6.0, "end", extra='font-style="italic"'))
    o.append(T(ox + W + 6, oy + 9, "ε", 6.0, "end", extra='font-style="italic"'))
    o.append(T(xl + 22, ys - 36, "LOCKS", 4.8, "start"))
    o.append(T(ox + 38, ys + 12, "PLATEAU", 4.6, "middle", op=.8))
    o.append(T(ox, oy + 20, "ELEMENT LAW · SCHEMATIC", 4.9))
    # --- x/L - t lock map (right)
    mx0, mx1, my0, my1 = 226.0, 376.0, 156.0, 226.0
    o.append(f'<path d="M{mx0} {my0-4}V{my1}H{mx1+6}" stroke-width="1" marker-end="url(#{p}Head)"/>')
    # staircase: carts lock in order N, N-1, N-2 ... ; front does not reach the wall
    n = 9
    xs = [mx1 - k * (mx1 - mx0) * 0.62 / n for k in range(n + 1)]
    ts = [my1 - 6 - k * (my1 - my0 - 14) / n * 0.95 for k in range(n + 1)]
    stair = f'M{xs[0]} {ts[0]}'
    for k in range(1, n + 1):
        stair += f'V{ts[k]}H{xs[k]}' if False else f'H{xs[k-1]}V{ts[k]}'.replace(f'H{xs[k-1]}', '')
    pts = [(xs[0], my1)]
    for k in range(n):
        pts.append((xs[k], ts[k + 1])); pts.append((xs[k + 1], ts[k + 1]))
    d = 'M' + ' L'.join(f'{f(x)} {f(y)}' for x, y in pts)
    fill = d + f' L{xs[n]} {my0} L{mx1} {my0} L{mx1} {my1} Z'
    o.append(f'<path d="{fill}" fill="currentColor" fill-opacity=".30" stroke="none"/>')
    o.append(f'<path d="{d}" stroke-width="1.5"/>')
    # closed-form front for the uniform case, dashed overlay
    o.append(f'<path d="M{mx1} {my1} L{xs[n]} {ts[n]}" stroke-width="1" stroke-dasharray="3 2.5" opacity=".95"/>')
    o.append(T(mx0 + 3, my1 + 9, "0 WALL", 4.6, "start"))
    o.append(T(mx1, my1 + 9, "1 LOADED END", 4.6, "end"))
    o.append(T(mx0 - 4, my0 + 2, "t", 6.0, "end", extra='font-style="italic"'))
    o.append(T(mx1 + 6, my1 - 4, "x/L", 5.4, "start", extra='font-style="italic"'))
    o.append(T((mx0 + mx1) / 2 + 16, my0 + 7, "LOCKED", 4.6, "middle", op=.85))
    o.append(T(mx0 + 8, my1 - 8, "NOT LOCKED", 4.6, "start", op=.75))
    o.append(T(mx0, oy + 20, "LOCK EVENTS · SCHEMATIC", 4.9))
    o.append(f'<path d="M{mx0+8} {my1-27}H{mx0+22}" stroke-width="1" stroke-dasharray="3 2.5"/>')
    o.append(T(mx0 + 26, my1 - 25, "UNIFORM = ONE SLICE,", 4.2, "start", ls=".2"))
    o.append(T(mx0 + 26, my1 - 19, "CLOSED FORM (SFT)", 4.2, "start", ls=".2"))
    return svg("0 0 400 250", "lmt", "\n".join(o), p)


# =============================================================== card 2: wave regimes
CASES = [
    # key, label, ratio, strip kind
    ("1", "SECOND SHOCK", "2.5", "V"),
    ("2", "DOMINANT REBOUND", "1.53", "lin"),
    ("3", "LOADED END INTACT", "0.84", "V"),
    ("4", "PURE REBOUND", "1.05", "uni"),
]


def regime_map(case, x0, y0, w, h, p, sw=1.5):
    """Draws the schematic lock map into box (x0,y0,w,h). x/L horizontal 0 wall -> 1 loaded end; time upward."""
    X = lambda u: x0 + u * w          # u = x/L
    Y = lambda v: y0 + h - v * h      # v = normalised time (schematic)
    o = []
    o.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="currentColor" fill-opacity=".05" stroke-width=".9"/>')
    dark = 'fill="currentColor" fill-opacity=".42" stroke="none"'
    fr = f'stroke="#fff" stroke-width="{sw}"'
    ah = f'marker-end="url(#{p}Head)"'
    if case == "1":
        # loaded-end front: sweeps in ~20 % of thickness then stops; second compaction nucleates at x/L~0.42, spreads both ways
        o.append(f'<path d="M{X(1)} {Y(0)}L{X(1)} {Y(1)}L{X(.80)} {Y(1)}L{X(.80)} {Y(.30)}Z" {dark}/>')
        o.append(f'<path d="M{X(.42)} {Y(.34)}L{X(.30)} {Y(1)}L{X(.56)} {Y(1)}Z" {dark}/>')
        o.append(f'<path d="M{X(1)} {Y(0)}L{X(.80)} {Y(.30)}" {fr} {ah}/>')
        o.append(f'<path d="M{X(.42)} {Y(.34)}L{X(.33)} {Y(.84)}" {fr} {ah}/><path d="M{X(.42)} {Y(.34)}L{X(.53)} {Y(.84)}" {fr} {ah}/>')
        o.append(f'<circle cx="{X(.42)}" cy="{Y(.34)}" r="1.8" fill="#1b1b1b" stroke="#fff" stroke-width="1"/>')
    elif case == "2":
        # wall front covers most of the thickness; loaded-end front covers less; they meet, full compaction
        o.append(f'<path d="M{X(0)} {Y(0)}L{X(.75)} {Y(.72)}L{X(.75)} {Y(.72)}L{X(1)} {Y(0)}L{X(1)} {Y(1)}L{X(0)} {Y(1)}Z" {dark}/>')
        o.append(f'<path d="M{X(0)} {Y(0)}L{X(.75)} {Y(.72)}" {fr} {ah}/>')
        o.append(f'<path d="M{X(1)} {Y(0)}L{X(.75)} {Y(.72)}" {fr} {ah}/>')
        o.append(f'<circle cx="{X(.75)}" cy="{Y(.72)}" r="1.8" fill="#1b1b1b" stroke="#fff" stroke-width="1"/>')
    elif case == "3":
        # loaded end stays elastic; compaction nucleates in the weak band and spreads to roughly 0.23-0.63
        o.append(f'<path d="M{X(.42)} {Y(.30)}L{X(.23)} {Y(.74)}L{X(.23)} {Y(1)}L{X(.63)} {Y(1)}L{X(.63)} {Y(.74)}Z" {dark}/>')
        o.append(f'<path d="M{X(.42)} {Y(.30)}L{X(.25)} {Y(.72)}" {fr} {ah}/><path d="M{X(.42)} {Y(.30)}L{X(.61)} {Y(.72)}" {fr} {ah}/>')
        o.append(f'<circle cx="{X(.42)}" cy="{Y(.30)}" r="1.8" fill="#1b1b1b" stroke="#fff" stroke-width="1"/>')
    else:
        # uniform foam: wall front covers about half, loaded-end front much less; a middle band never locks
        o.append(f'<path d="M{X(0)} {Y(0)}L{X(.50)} {Y(.78)}L{X(.50)} {Y(1)}L{X(0)} {Y(1)}Z" {dark}/>')
        o.append(f'<path d="M{X(1)} {Y(0)}L{X(.87)} {Y(.50)}L{X(.87)} {Y(1)}L{X(1)} {Y(1)}Z" {dark}/>')
        o.append(f'<path d="M{X(0)} {Y(0)}L{X(.50)} {Y(.78)}" {fr} {ah}/>')
        o.append(f'<path d="M{X(1)} {Y(0)}L{X(.87)} {Y(.50)}" {fr} {ah}/>')
    return "\n".join(o)


def strip(kind, x0, y0, w, h, gid):
    stops = {
        "V": [(0, .55), (.40, .12), (1, .55)],
        "lin": [(0, .10), (1, .60)],
        "uni": [(0, .32), (1, .32)],
    }[kind]
    g = f'<linearGradient id="{gid}" x1="0" x2="1" y1="0" y2="0">' + ''.join(
        f'<stop offset="{o}" stop-color="#fff" stop-opacity="{op}"/>' for o, op in stops) + '</linearGradient>'
    return g, f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="url(#{gid})" stroke-width=".8"/>'


def card_regimes():
    p = 'wr'; o = []
    PW, MH = 172.0, 52.0
    pos = [(14, 14), (210, 14), (14, 112), (210, 112)]
    grads = []
    for (c, (px, py)) in zip(CASES, pos):
        key, name, ratio, kind = c
        g, r = strip(kind, px, py, PW, 7.0, f'{p}G{key}')
        grads.append(g); o.append(r)
        o.append(regime_map(key, px, py + 11, PW, MH, p))
        o.append(T(px, py + 11 + MH + 9, f'<tspan font-weight="700">{key}</tspan>  {name}', 5.0, ls=".6"))
        o.append(T(px + PW, py + 11 + MH + 9, f'{sub("P","0")} / {sub("σ","pl")} = {ratio}', 5.2, "end", ls=".3"))
    # shared legend
    ly = 218.0
    o.append(f'<rect x="14" y="{ly-6}" width="12" height="8" fill="currentColor" fill-opacity=".42" stroke-width=".8"/>')
    o.append(T(30, ly + 1, "LOCKED (COMPACTED)", 4.6))
    o.append(f'<rect x="106" y="{ly-6}" width="12" height="8" fill="currentColor" fill-opacity=".05" stroke-width=".8"/>')
    o.append(T(122, ly + 1, "NEVER LOCKS / NOT YET", 4.6))
    o.append(f'<path d="M206 {ly-2}H222" stroke="#fff" stroke-width="1.5" marker-end="url(#{p}Head)"/>')
    o.append(T(226, ly + 1, "LOCKING FRONT (NOT THE STRESS WAVE)", 4.6))
    o.append(T(14, ly + 12, "x/L:  0 WALL → 1 LOADED END   ·   TIME ↑   ·   STRIP: FOAM DENSITY (LIGHTER = DENSER)", 4.2, ls=".3", op=.85))
    o.append(T(14, ly + 22, "SCHEMATIC, BASED ON MODEL OUTPUT  ·  STABLE UNDER MESH REFINEMENT (N = 30, 60, 120)", 4.2, ls=".3", op=.85))
    body = defs(p).replace('</defs>', ''.join(grads) + '</defs>') + "\n" + "\n".join(o)
    return f'<svg viewBox="0 0 400 250" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">\n{body}\n</svg>'


# =============================================================== card 3: LS-DYNA workflow
def mini_regime(case, x0, y0, w, h, p):
    return regime_map(case, x0, y0, w, h, p, 0.9)


def card_lsdyna():
    p = 'ld'; o = []
    o.append(T(12, 12, "COMMON INPUTS", 4.8, ls=".8"))
    o.append(T(142, 12, "TWO SOLVERS", 4.8, ls=".8"))
    o.append(T(290, 12, "COMPARISON", 4.8, ls=".8"))
    # ---- zone A: one parameter set (small cladded-system sketch + P(t))
    ax = 14.0
    y0, y1 = 44.0, 76.0
    o.append(f'<rect x="{ax}" y="{y0-5}" width="7" height="{y1-y0+10}" fill="url(#{p}Wall)" stroke-width="1"/>')
    o.append(f'<rect x="{ax+7}" y="{y0-1}" width="18" height="{y1-y0+2}" fill="#1b1b1b" stroke-width="1.4"/>')
    sn = M.jitter_grid(ax + 25, y0, ax + 70, y1, 6.5, 6.5, 0.28); en = M.voronoi_edges(sn, (ax + 25, y0, ax + 70, y1))
    o.append(f'<rect x="{ax+25}" y="{y0}" width="45" height="{y1-y0}" fill="currentColor" fill-opacity=".07" stroke-width="1"/>')
    o.append(f'<path d="{M.wavy(en, 0.3)}" stroke-width=".6" opacity=".85"/>')
    o.append(f'<rect x="{ax+70}" y="{y0-2}" width="4" height="{y1-y0+4}" fill="currentColor" fill-opacity=".6" stroke-width="1"/>')
    for yy in (y0 + 6, (y0 + y1) / 2, y1 - 6):
        o.append(f'<path d="M{ax+100} {yy}H{ax+80}" stroke-width="1" marker-end="url(#{p}Head)"/>')
    o.append(T(ax + 12, y1 + 12, "STRUCTURE", 4.2, "middle", ls=".3"))
    o.append(T(ax + 48, y1 + 12, "FOAM", 4.2, "middle", ls=".3"))
    o.append(T(ax + 74, y1 + 12, "COVER PLATE", 4.2, "start", ls=".2", extra=""))
    # P(t) pulse
    o.append(f'<path d="M{ax+8} 126V104H{ax+98}" stroke-width="1" marker-end="url(#{p}Head)"/>')
    o.append(f'<path d="M{ax+8} 126V104" stroke-width="1"/>')
    o.append(f'<path d="M{ax+8} 104H{ax+22}L{ax+24} 110C{ax+34} 111 {ax+46} 108 {ax+58} 104" stroke-width="1.5" opacity="0"/>')
    o.append(f'<path d="M{ax+8} 124L{ax+12} 100"  stroke-width="0"/>')
    o.append(f'<path d="M{ax+10} 124L{ax+12} 100C{ax+22} 106 {ax+34} 116 {ax+60} 124" stroke-width="1.6"/>')
    o.append(T(ax + 4, 98, "P(t)", 5.6, "end", extra='font-style="italic"'))
    o.append(T(ax + 98, 114, "t", 5.4, "end", extra='font-style="italic"'))
    o.append(T(ax, 140, "ONE PARAMETER SET", 5.0, ls=".6"))
    o.append(T(ax, 150, f'{sub("ρ","")}, {sub("σ","pl")}, {sub("ε","l")}, L, MASSES, P(t)', 4.4, ls=".2", op=.85))
    # arrows A -> solvers
    o.append(f'<path d="M{ax+108} 60H128V58" stroke-width="1"/>')
    o.append(f'<path d="M128 60V46H138" stroke-width="1" marker-end="url(#{p}Head)"/>')
    o.append(f'<path d="M128 60V118H138" stroke-width="1" marker-end="url(#{p}Head)"/>')
    # ---- zone B: lumped-mass chain (top) and FE mesh (bottom)
    bx = 142.0; bw = 118.0
    o.append(T(bx, 28, "LUMPED-MASS MODEL (MATLAB)", 4.6, ls=".4"))
    cy = 46.0; xs = np.linspace(bx + 6, bx + bw - 6, 8)
    o.append(f'<rect x="{bx}" y="{cy-9}" width="5" height="18" fill="url(#{p}Wall)" stroke-width="1"/>')
    for k in range(len(xs) - 1):
        a, b = xs[k], xs[k + 1]
        if k < 5:
            o.append(f'<path d="{spring(a+3, b-3, cy, 2, 3.2)}" stroke-width=".9"/>')
        else:
            o.append(f'<rect x="{f(a+2)}" y="{cy-2.5}" width="{f(b-a-4)}" height="5" fill="currentColor" fill-opacity=".7" stroke-width=".7"/>')
    for k, x in enumerate(xs):
        o.append(f'<rect x="{f(x-2.8)}" y="{cy-6}" width="5.6" height="12" fill="{"#1b1b1b" if k<6 else "currentColor"}" fill-opacity="{1 if k<6 else .85}" stroke-width="1"/>')
    o.append(f'<rect x="{bx+bw}" y="{cy-8}" width="3.5" height="16" fill="currentColor" fill-opacity=".6" stroke-width=".9"/>')
    # generator arrow .k file
    o.append(f'<path d="M{bx+bw/2} 60V86" stroke-width="1" marker-end="url(#{p}Head)"/>')
    o.append(T(bx + bw / 2 + 6, 70, "MATLAB GENERATOR", 4.2, "start", ls=".2"))
    o.append(T(bx + bw / 2 + 6, 78, ".k FILE", 4.8, "start", ls=".5", extra='font-weight="700"'))
    o.append(T(bx, 100, "FINITE-ELEMENT MODEL (LS-DYNA)", 4.6, ls=".4"))
    my0, my1 = 106.0, 138.0
    o.append(f'<rect x="{bx}" y="{my0-4}" width="5" height="{my1-my0+8}" fill="url(#{p}Wall)" stroke-width="1"/>')
    rng = np.random.default_rng(3)
    # structured, slightly irregular mesh: coarse over the intact part, finer and darker near the loaded end
    x_split = bx + bw * 0.66
    gx = np.arange(bx + 5, x_split, 6.5); gy = np.linspace(my0, my1, 6)
    sg = ''
    for xx in gx: sg += f'M{f(xx)} {my0}V{my1}'
    for yy in gy: sg += f'M{bx+5} {f(yy)}H{f(x_split)}'
    o.append(f'<path d="{sg}" stroke-width=".5" opacity=".75"/>')
    gx2 = np.arange(x_split, bx + bw, 2.8); gy2 = np.linspace(my0, my1, 12)
    sg2 = ''
    for xx in gx2: sg2 += f'M{f(xx)} {my0}V{my1}'
    for yy in gy2: sg2 += f'M{f(x_split)} {f(yy)}H{bx+bw}'
    o.append(f'<rect x="{f(x_split)}" y="{my0}" width="{f(bx+bw-x_split)}" height="{my1-my0}" fill="currentColor" fill-opacity=".30" stroke="none"/>')
    o.append(f'<path d="{sg2}" stroke-width=".45"/>')
    o.append(f'<rect x="{bx+5}" y="{my0}" width="{bw-5}" height="{my1-my0}" stroke-width="1"/>')
    o.append(f'<rect x="{bx+bw}" y="{my0-2}" width="3.5" height="{my1-my0+4}" fill="currentColor" fill-opacity=".6" stroke-width=".9"/>')
    o.append(T(bx, 152, "INDEPENDENT MODEL, SAME INPUTS", 4.4, ls=".3", op=.85))
    # arrows solvers -> comparison
    o.append(f'<path d="M{bx+bw+10} {cy}H{bx+bw+22}V76H{bx+bw+30}" stroke-width="1" marker-end="url(#{p}Head)"/>')
    o.append(f'<path d="M{bx+bw+10} {(my0+my1)/2}H{bx+bw+22}V100H{bx+bw+30}" stroke-width="1" marker-end="url(#{p}Head)"/>')
    o.append(T(bx + bw + 8, 134, "NODOUT", 4.2, "start", ls=".2"))
    # ---- zone C: empty axes, two placeholder lines
    cx0, cx1, cy0, cy1 = 296.0, 384.0, 36.0, 140.0
    o.append(f'<path d="M{cx0} {cy0}V{cy1}H{cx1}" stroke-width="1.1" marker-end="url(#{p}Head)"/>')
    o.append(f'<path d="M{cx0} {cy0}V{cy1}" stroke-width="1.1"/>')
    for k in range(1, 5):
        yy = cy1 - k * (cy1 - cy0) / 5
        o.append(f'<path d="M{cx0} {f(yy)}H{cx1-6}" stroke-width=".4" opacity=".35"/>')
    mid = (cy0 + cy1) / 2
    o.append(f'<path d="M{cx0+4} {mid-5}H{cx1-8}" stroke-width="1.2" stroke-dasharray="4 3" opacity=".9"/>')
    o.append(f'<path d="M{cx0+4} {mid+5}H{cx1-8}" stroke-width="1.2" stroke-dasharray="1.5 3" opacity=".65"/>')
    o.append(T((cx0 + cx1) / 2, mid - 14, "TO BE COMPARED", 4.8, "middle", ls=".5"))
    o.append(T(cx0 - 4, cy0 + 3, "y", 6.0, "end", extra='font-style="italic"'))
    o.append(T(cx1, cy1 + 9, "t", 6.0, "end", extra='font-style="italic"'))
    o.append(T(cx0 + 2, cy1 + 9, "DISPLACEMENT HISTORY, FRONT", 4.2, "start", ls=".1", op=.0))
    o.append(T(cx0, 152, "DISPLACEMENT, FRONT POSITION", 4.4, "start", ls=".2", op=.85))
    # ---- regimes tested row
    o.append('<path d="M12 164H388" stroke-width=".6" opacity=".4"/>')
    o.append(T(12, 178, "REGIMES TESTED", 4.8, ls=".8"))
    names = ["SECOND SHOCK", "DOMINANT REBOUND", "LOADED END INTACT", "PURE REBOUND"]
    for i, (c, nm) in enumerate(zip("1234", names)):
        x0 = 14 + i * 96
        o.append(regime_map(c, x0, 186, 40, 28, p, 0.8))
        o.append(T(x0 + 46, 197, f'<tspan font-weight="700">{c}</tspan>', 5.0, "start"))
        o.append(T(x0 + 46, 206, nm.split(" ")[0], 4.1, "start", ls=".2"))
        o.append(T(x0 + 46, 213, " ".join(nm.split(" ")[1:]), 4.1, "start", ls=".2"))
    o.append(T(14, 232, "MARKED AS IN PROGRESS · WORKFLOW ONLY · NO RESULTS SHOWN", 4.4, ls=".5", op=.9))
    return svg("0 0 400 250", "ld", "\n".join(o), p)


# =============================================================== html
CARDS = [
    dict(id="lmt", tag="Modeling", year="2026", title="Lumped-mass foam model", fn=card_lmt,
         alt="Illustration of a foam layer represented as a chain of lumped masses and nonlinear springs between a wall and a cover plate, with a compaction front separating locked from unlocked elements, a schematic element stress–strain law with plateau stress and densification strain, and a schematic map of elements locking in sequence from the loaded end, with a dashed closed-form front for uniform foam.",
         text="A foam layer can be discretized into a chain of small masses joined by nonlinear springs that follow the foam’s plateau and densification law. Under blast loading, each element locks when it reaches its own densification strain, so the compaction front, its speed and the load transmitted to the structure emerge from the model instead of being assumed. The same chain handles uniform and graded density, and its front is checked against the closed-form shock-front solution.",
         link="Paper in preparation"),
    dict(id="lsdyna", tag="Verification", year="2026", title="Cross-verification with LS-DYNA", fn=card_lsdyna,
         alt="Workflow diagram, work in progress: one parameter set defines a cladded system and its pressure pulse; a MATLAB generator writes an LS-DYNA keyword file so a lumped-mass model and an independent finite-element model receive the same inputs; their displacement and front histories go to an empty comparison frame marked to be compared; four wave regimes are listed as the cases tested. No results are shown.",
         text="To test the lumped-mass model against a general-purpose solver, the same foam, cover plate, structure and load are written into an LS-DYNA keyword file directly from the MATLAB parameters, and the nodal histories are read back and compared with the model’s own displacements and front. The aim is to check where the simplified model and a finite-element simulation agree and where they depart, not to replace one by the other.",
         link="Work in progress"),
]


def html_card(c, n):
    return f'''      <!-- {n} · {c["title"]} (generated by tools/gen_lmt_cards.py) -->
      <article class="work" id="research-{c["id"]}">
        <div class="meta"><span class="eyebrow">{c["tag"]}</span><span class="eyebrow">{c["year"]}</span></div>
        <h3>{c["title"]}</h3>
        <div class="media" role="img" aria-label="{c["alt"]}">
          {c["fn"]()}
        </div>
        <p>{c["text"]}</p>
        <p class="pubref">{c["link"]}</p>
      </article>

'''


if __name__ == '__main__':
    p = ROOT / 'index.html'
    s = p.read_text()
    # remove earlier versions, then insert before the UHPC card
    s = re.sub(r'      <!-- [^\n]*generated by tools/gen_lmt_cards\.py\) -->\n      <article class="work" id="research-(lmt|regimes|lsdyna)">.*?</article>\n\n', '', s, flags=re.S)
    marker = '      <!-- 8 · separate experimental thread'
    assert marker in s
    block = ''.join(html_card(c, f'8{"abc"[i]}') for i, c in enumerate(CARDS))
    s = s.replace(marker, block + marker, 1)
    p.write_text(s)
    print('inserted', len(block), 'bytes')
