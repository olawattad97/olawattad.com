#!/usr/bin/env python3
"""
Generates the inline SVG for the research card "UHPC beams with steel fibers"
and writes it into index.html (card id research-uhpc).

    python3 tools/gen_uhpc.py        (numpy only)

Source: Wattad, Brodsky & Grisaro, 7th fib Congress, Lisbon (2026).
 Setup (Fig. 1): 200 x 300 mm section, clear span 2.1 m, 4-point bending; spreader beam
   splits the actuator load into two loads 700 mm from each support (700 mm constant-
   moment zone); 100 mm overhangs; 2 bottom bars (dia 18) + top bars. Drawn to the
   paper's proportions (100-700-700-700-100 mm = 2.3 m).
 Fibers: 2 % by volume - short, long, or hybrid (1 % short + 1 % long). Published max crack
   openings: short ~9 mm, hybrid ~16 mm, long ~30 mm (wedge widths drawn in that ratio).
 DIC: random speckle pattern + target markers (Fig. 2); distributed cracking in the plain
   UHPC beam vs. localisation into one dominant crack in fibre beams (Sec. 3.3). Schematic.
"""
import re, pathlib
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent
F = 'font-family="Archivo, system-ui, sans-serif" fill="currentColor" stroke="none"'
rng = np.random.default_rng(5)

# ---- main setup geometry (1 mm = K units) ----------------------------------
K = 360 / 2300.0
X0 = 20.0                                   # left end of beam
def X(mm): return X0 + mm * K
XS1, XS2 = X(100), X(2200)                  # supports
XL1, XL2 = X(800), X(1500)                  # loading points
XM = X(1150)
YT, YB = 70.0, 70.0 + 300 * K               # undeformed top / bottom of beam
GROUND = 140.0
DELTA = 4.5                                 # exaggerated midspan deflection


def w(x):
    if x <= XS1 or x >= XS2: return 0.0
    t = (x - XS1) / (XS2 - XS1)
    return DELTA * np.sin(np.pi * t) ** 1.3


def beam_paths():
    xs = np.linspace(X0, X0 + 2300 * K, 90)
    top = ' '.join(f'{x:.1f} {YT + w(x):.1f}' for x in xs)
    bot = ' '.join(f'{x:.1f} {YB + w(x):.1f}' for x in xs[::-1])
    return f'M{top}L{bot}Z'


def cracks():
    out = []
    # constant-moment zone: several flexural cracks, one dominant (midspan)
    xs = [152, 163, 174, 186, 213, 225, 237, 248]
    for x in xs:
        h = rng.uniform(17, 26)
        yb = YB + w(x)
        pts = [(x, yb)]
        for k in range(1, 5):
            pts.append((x + rng.uniform(-1.3, 1.3), yb - h * k / 4))
        out.append(('M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in pts), .75, .75))
    # dominant midspan crack (wedge, widest at tension face)
    yb = YB + w(XM)
    L = [(XM - 1.6, yb), (XM - .9, yb - 12), (XM - 1.4, yb - 24), (XM - .3, yb - 35)]
    R = [(XM + 1.6, yb), (XM + 1.0, yb - 12), (XM + 1.5, yb - 24), (XM - .3, yb - 35)]
    wedge = 'M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in L + R[::-1][1:]) + 'Z'
    # shear-span cracks: shorter, leaning toward the loading point
    sh = []
    for x, side in ((48, 1), (62, 1), (77, 1), (92, 1), (108, 1), (122, 1), (277, -1), (292, -1), (307, -1), (322, -1), (337, -1), (351, -1)):
        h = rng.uniform(9, 17); yb2 = YB + w(x)
        lean = side * 0.35 * h
        sh.append(f'M{x:.1f} {yb2:.1f}L{x+lean*0.4:.1f} {yb2-h*.5:.1f}L{x+lean:.1f} {yb2-h:.1f}')
    return out, wedge, sh


def speckle(x, y, wd, ht, n, seed):
    r = np.random.default_rng(seed)
    pts = [(x + r.uniform(0, wd), y + r.uniform(0, ht)) for _ in range(n)]
    return 'M' + 'M'.join(f'{a:.1f} {b:.1f}h0' for a, b in pts)


def fiber_cell(x0, y0, wd, ht, kind, opening):
    """crack wedge with bridging fibers; opening = relative width at the mouth"""
    cx = x0 + wd / 2
    m = opening / 2
    L = f'M{cx-m*.35:.1f} {y0}L{cx-m:.1f} {y0+ht}'
    R = f'M{cx+m*.35:.1f} {y0}L{cx+m:.1f} {y0+ht}'
    o = [f'<path d="{L}{R}" stroke-width="1.1"/>']
    o.append(f'<path d="M{cx-m*.35:.1f} {y0}H{cx+m*.35:.1f}" stroke-width=".6" opacity=".4"/>')
    rr = np.random.default_rng(int(opening * 10))
    def fibers(n, length, ends_out=False):
        s = ''
        for k in range(n):
            yy = y0 + 6 + (ht - 12) * (k + .5) / n
            half = (m * .35 + (m - m * .35) * (yy - y0) / ht)
            ang = rr.uniform(-.35, .35)
            dx = np.cos(ang) * length / 2; dy = np.sin(ang) * length / 2
            cxx = cx + rr.uniform(-1.2, 1.2)
            if ends_out:   # partly pulled out: one end free inside the opening
                s += f'M{cxx-dx-half*0.0:.1f} {yy-dy:.1f}L{cxx+dx*.2:.1f} {yy+dy*.2:.1f}'
            else:
                s += f'M{cxx-dx:.1f} {yy-dy:.1f}L{cxx+dx:.1f} {yy+dy:.1f}'
        return s
    if kind == 'short':
        out = fibers(4, 10)
        out2 = ''
    elif kind == 'long':
        out = fibers(4, 34); out2 = ''
    else:
        out = fibers(3, 34); out2 = fibers(3, 10)
    o.append(f'<path d="{out}" stroke-width="1.15"/>')
    if out2: o.append(f'<path d="{out2}" stroke-width="1.15" opacity=".75"/>')
    return ''.join(o)


def build():
    cr, wedge, sh = cracks()
    beam = beam_paths()
    dl = w(XL1); dr = w(XL2)
    sup_y = GROUND
    yl1, yl2 = YT + dl, YT + dr
    # spreader beam
    sp_y = 52.0 + (dl + dr) / 2
    o = []
    o.append(f'''<svg viewBox="0 0 400 250" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">
            <defs>
              <pattern id="uhConc" width="6" height="6" patternUnits="userSpaceOnUse"><path d="M1 1h0M4 3h0M2.5 5h0M5.2 .6h0" stroke="currentColor" stroke-width=".7" stroke-linecap="round" opacity=".5"/></pattern>
              <pattern id="uhGround" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V4" stroke="currentColor" stroke-width=".8" opacity=".7"/></pattern>
              <marker id="uhHead" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5" markerHeight="5" orient="auto"><path d="M1 1L7 4L1 7" fill="none" stroke="currentColor" stroke-width="1.2"/></marker>
            </defs>
            <!-- undeformed outline -->
            <rect x="{X0}" y="{YT}" width="{2300*K:.1f}" height="{YB-YT:.1f}" stroke-width=".6" stroke-dasharray="2 3" opacity=".4"/>
            <!-- beam -->
            <path d="{beam}" fill="currentColor" fill-opacity=".10" stroke-width="1.5"/>
            <path d="{beam}" fill="url(#uhConc)" stroke="none"/>''')
    # reinforcement
    ybar = lambda off: ' '.join(f'{x:.1f} {YB - off + w(x):.1f}' for x in np.linspace(X0 + 6, X0 + 2300 * K - 6, 60))
    o.append(f'<path d="M{ybar(8)}" stroke-width="2.4" fill="none"/>')
    o.append(f'<path d="M{ybar(8).replace(f"{YB-8:.1f}", f"{YB-8:.1f}")}" stroke="none"/>')
    o.append(f'<path d="M{ybar(41)}" stroke-width=".9" stroke-dasharray="4 2" opacity=".6" fill="none"/>')
    # cracks
    for d, wd, op in cr:
        o.append(f'<path d="{d}" stroke-width="{wd}" opacity="{op}"/>')
    for d in sh:
        o.append(f'<path d="{d}" stroke-width=".6" opacity=".6"/>')
    o.append(f'<path d="{wedge}" fill="#1b1b1b" stroke-width="1"/>')
    # supports: rollers + base
    for xs in (XS1, XS2):
        o.append(f'<circle cx="{xs:.1f}" cy="{YB+3.6:.1f}" r="3.4" fill="#1b1b1b" stroke-width="1.2"/>')
        o.append(f'<path d="M{xs-9:.1f} {GROUND}L{xs-5:.1f} {YB+9:.1f}H{xs+5:.1f}L{xs+9:.1f} {GROUND}Z" fill="currentColor" fill-opacity=".3" stroke-width="1.2"/>')
    o.append(f'<path d="M12 {GROUND}H388" stroke-width="1.2"/>')
    o.append(f'<path d="M12 {GROUND}H388" stroke="none"/>')
    # loading points + spreader beam + actuator
    for xl, yl in ((XL1, yl1), (XL2, yl2)):
        o.append(f'<circle cx="{xl:.1f}" cy="{yl-3.6:.1f}" r="3.2" fill="#1b1b1b" stroke-width="1.2"/>')
        o.append(f'<path d="M{xl:.1f} {yl-6.8:.1f}V{sp_y+6:.1f}" stroke-width="1.2"/>')
    o.append(f'<rect x="{XL1-6:.1f}" y="{sp_y:.1f}" width="{XL2-XL1+12:.1f}" height="6" fill="currentColor" fill-opacity=".45" stroke-width="1.3"/>')
    o.append(f'<path d="M{XL1+8:.1f} {sp_y+6:.1f}H{XL2-8:.1f}" stroke="none"/>')
    for k in range(1, 5):
        xx = XL1 + (XL2 - XL1) * k / 5
        o.append(f'<path d="M{xx:.1f} {sp_y:.1f}V{sp_y+6:.1f}" stroke-width=".7" opacity=".6"/>')
    # actuator
    ay = sp_y
    o.append(f'<rect x="{XM-7:.1f}" y="{ay-26:.1f}" width="14" height="26" fill="#1b1b1b" stroke-width="1.4"/>')
    o.append(f'<path d="M{XM-7:.1f} {ay-17:.1f}H{XM+7:.1f}" stroke-width=".8"/>')
    o.append(f'<path d="M{XM:.1f} {ay-26:.1f}V{ay-38:.1f}" stroke-width="2"/>')
    o.append(f'<path d="M{XM-9:.1f} {ay-38:.1f}H{XM+9:.1f}" stroke-width="2.2"/>')
    o.append(f'<path d="M{XM:.1f} 6V14" stroke-width="1.4" marker-end="url(#uhHead)"/>')
    o.append(f'<text x="{XM+6:.1f}" y="12" font-size="7" font-style="italic" {F}>P</text>')
    o.append(f'<text x="{XL1-8:.1f}" y="{sp_y-3:.1f}" font-size="5" letter-spacing=".5" text-anchor="end" {F}>P/2</text>')
    o.append(f'<text x="{XL2+8:.1f}" y="{sp_y-3:.1f}" font-size="5" letter-spacing=".5" text-anchor="start" {F}>P/2</text>')
    # dimensions
    dy = 146.0
    def dim(a, b, label):
        return (f'<path d="M{a:.1f} {dy}H{b:.1f}M{a:.1f} {dy-2}V{dy+2}M{b:.1f} {dy-2}V{dy+2}" stroke-width=".7"/>'
                f'<text x="{(a+b)/2:.1f}" y="{dy+7}" font-size="5.2" text-anchor="middle" {F}>{label}</text>')
    o.append(dim(XS1, XL1, '700') + dim(XL1, XL2, '700') + dim(XL2, XS2, '700'))
    # DIC window + magnifier callouts
    dx0, dx1 = XM + 14, XM + 52
    o.append(f'<path d="{speckle(dx0, YT+4, dx1-dx0, YB-YT-8, 90, 3)}" stroke-width="1" stroke-linecap="round" opacity=".7"/>')
    o.append(f'<rect x="{dx0}" y="{YT+2}" width="{dx1-dx0}" height="{YB-YT-4:.1f}" stroke-width=".8" stroke-dasharray="2.5 2"/>')
    yb = YB + w(XM)
    o.append(f'<circle cx="{XM:.1f}" cy="{yb-4:.1f}" r="7" stroke-width=".8" stroke-dasharray="2.5 2"/>')
    # leaders to details (thin)
    o.append(f'<path d="M{XM-6:.1f} {yb+1:.1f}L100 161" stroke-width=".6" opacity=".7"/>')
    o.append(f'<path d="M{dx1:.1f} {YB-3:.1f}L{dx1+8:.1f} 161" stroke-width=".6" opacity=".7"/>')
    # --- detail 1: fibre bridging
    o.append(f'<rect x="4" y="154" width="190" height="92" rx="3" stroke-width=".8" opacity=".45"/>')
    o.append(f'<text x="9" y="164" font-size="5.6" letter-spacing=".8" {F}>FIBER BRIDGING · 2 % BY VOLUME</text>')
    cells = [('short', 'SHORT', 9, 12), ('hyb', 'HYBRID', 16, 23), ('long', 'LONG', 30, 40)]
    cw = 60
    for i, (kind, lab, mm, op) in enumerate(cells):
        x0 = 8 + i * 61
        o.append(f'<rect x="{x0}" y="171" width="{cw-3}" height="56" fill="url(#uhConc)" stroke="none" opacity=".8"/>')
        o.append(fiber_cell(x0, 171, cw - 3, 56, kind, op * 0.9))
        o.append(f'<text x="{x0+(cw-3)/2:.1f}" y="236" font-size="5.2" letter-spacing=".5" text-anchor="middle" {F}>{lab}</text>')
        o.append(f'<text x="{x0+(cw-3)/2:.1f}" y="243" font-size="5.2" text-anchor="middle" {F} opacity=".85">≈{mm} mm</text>')
    # --- detail 2: DIC
    o.append(f'<rect x="204" y="154" width="192" height="92" rx="3" stroke-width=".8" opacity=".45"/>')
    o.append(f'<text x="209" y="164" font-size="5.6" letter-spacing=".8" {F}>DIC · MEASURED SURFACE STRAIN (SCHEMATIC)</text>')
    for j, (y0, lab, loc) in enumerate(((177, 'DISTRIBUTED CRACKING', False), (208, 'LOCALIZED · DOMINANT CRACK', True))):
        x0, wd, ht = 209, 160, 22
        o.append(f'<rect x="{x0}" y="{y0}" width="{wd}" height="{ht}" fill="currentColor" fill-opacity=".08" stroke-width="1"/>')
        # strain bands (vertical, localised) - grey intensity
        centres = [(.50, 1.0)] if loc else [(.18, .45), (.32, .5), (.46, .6), (.60, .55), (.74, .45), (.88, .35)]
        bands = ''
        for c, a in centres:
            cx = x0 + wd * c; bw = 7 if loc else 5
            bands += (f'<path d="M{cx-bw:.1f} {y0}L{cx-bw*.2:.1f} {y0+ht}H{cx+bw*.2:.1f}L{cx+bw:.1f} {y0}Z" '
                      f'fill="currentColor" fill-opacity="{.55*a:.2f}" stroke="none"/>')
        o.append(bands)
        if loc:
            o.append(f'<path d="M{x0+wd*.5:.1f} {y0}V{y0+ht}" stroke-width=".9"/>')
        o.append(f'<path d="{speckle(x0+1, y0+1, wd-2, ht-2, 150, 20+j)}" stroke-width="1" stroke-linecap="round" opacity=".6"/>')
        o.append(f'<text x="{x0}" y="{y0-2.5}" font-size="4.9" letter-spacing=".5" {F}>{lab}</text>')
    # markers + camera outline
    for mx, my in ((222, 188), (350, 188), (222, 219), (350, 219)):
        o.append(f'<circle cx="{mx}" cy="{my}" r="2.2" stroke-width=".7"/>')
    o.append(f'<path d="M373 196h13v8h-13zM386 198l5 -3v10l-5 -3" stroke-width=".9"/><path d="M373 200L370 190M373 200L370 212" stroke-width=".5" opacity=".6" stroke-dasharray="1.5 1.5"/>')
    o.append(f'<text x="209" y="243" font-size="4.9" letter-spacing=".4" {F}>RANDOM SPECKLE · TARGET MARKERS (○)</text>')
    o.append('</svg>')
    return '\n            '.join(o)


if __name__ == '__main__':
    p = ROOT / 'index.html'
    html = p.read_text()
    m = re.search(r'(<article[^>]*id="research-uhpc".*?)(<svg .*?</svg>)', html, re.S)
    assert m
    svg = build()
    p.write_text(html[:m.start(2)] + svg + html[m.end(2):])
    print('replaced; svg bytes:', len(svg))
