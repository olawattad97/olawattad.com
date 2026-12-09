#!/usr/bin/env python3
"""
Generates the inline SVG for the research card "P–I diagrams and heat maps"
and writes it into index.html (card id research-pi).

    python3 tools/gen_pi_heatmap.py        (needs numpy, scipy, matplotlib)

SOURCE (traced by eye, schematic - no numerical data are reproduced):
  Wattad & Grisaro, J. Eng. Mech. 152(4), 04026009 (2026), DOI 10.1061/JENMDT.EMENG-8316
  Left  : Fig. 3(a), load-of-performance LoP1. Four curves: unprotected structure,
          unprotected + additional mass (mass-equivalent reference), U-AF-cladded,
          nU-AF-cladded. nU-AF: local "hill" (Po.3), then a slope change at Po.5
          where the foam changes from state A to full compaction (state B).
  Right : Fig. 16(a), R_H5 = PD(nU-AF) / PD(U-AF), PD = peak displacement.
          R<1 beneficial, R=1 neutral, R>1 unfavorable (nU-AF worse than U-AF).
          Qualitative field built from the published pattern: neutral at low impulse,
          a vertical R>1 band, a hyperbola-shaped R<1 band, and an R>1 hot spot just
          above the plateau-stress level at the loaded end.
"""
import re, pathlib
import numpy as np
from scipy.interpolate import PchipInterpolator
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
F = 'font-family="Archivo, system-ui, sans-serif" fill="currentColor" stroke="none"'

# ---- panel geometry (viewBox 400 x 250) ------------------------------------
LX0, LX1, PY0, PY1 = 34.0, 190.0, 30.0, 164.0          # left plot box (x, y)
LI0, LI1 = 10.0, 23.0                                   # impulse range shown (left)
HX0, HX1 = 222.0, 382.0                                 # heat-map box
HI0, HI1 = 3.5, 30.0                                    # impulse range (source Fig. 16)
PMAX = 50.0
PL = 3.3                                                # plateau-stress level (schematic)


def lx(i): return LX0 + (i - LI0) / (LI1 - LI0) * (LX1 - LX0)
def ly(p): return PY1 - p / PMAX * (PY1 - PY0)
def hx(i): return HX0 + (i - HI0) / (HI1 - HI0) * (HX1 - HX0)


def smooth(pts, n=80, fx=lx, fy=ly):
    pts = np.array(pts, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    t = np.linspace(0, d[-1], n)
    x = PchipInterpolator(d, pts[:, 0])(t)
    y = PchipInterpolator(d, pts[:, 1])(t)
    return 'M' + 'L'.join(f'{fx(a):.1f} {fy(b):.1f}' for a, b in zip(x, y))


TAIL = [(14.0, 3.7), (15.0, 3.2), (16.0, 2.8), (18, 2.4), (20, 2.2), (23.5, 2.0)]
unprot = smooth([(11.55, 50), (11.57, 30), (11.6, 16), (11.65, 10), (11.8, 6.2), (12.3, 4.4),
                 (13.5, 3.3), (16, 2.5), (20, 2.1), (23.5, 1.9)])
mass = smooth([(12.55, 50), (12.57, 30), (12.62, 18), (12.72, 11), (12.95, 7), (13.3, 5.2),
               (14, 3.9), (16, 2.8), (20, 2.2), (23.5, 2.0)])
uaf = smooth([(16.1, 50), (16.12, 30), (16.15, 18), (16.22, 11), (16.32, 6.5), (16.45, 3.3),
              (17.0, 2.6), (20, 2.2), (23.5, 2.0)])
nuaf_a = smooth([(19.95, 50), (20.15, 42), (20.4, 33), (20.8, 24), (21.2, 17), (21.45, 13.2), (21.55, 11.4)], 60)
nuaf_b = smooth([(21.55, 11.4), (20.0, 13.3), (19.2, 15.4), (18.5, 17.7), (17.8, 20), (17.2, 22.6),
                 (16.6, 25.4), (16.0, 27.0), (15.55, 25.9), (15.2, 23.8), (14.85, 20), (14.5, 15.8),
                 (14.1, 11.4), (13.7, 7.6), (13.4, 5.0), (13.5, 4.4)] + TAIL, 140)
PO3 = (lx(16.0), ly(27.0)); PO5 = (lx(21.55), ly(11.4))


# ---- heat-map field (qualitative, after Fig. 16a) --------------------------
def sig(x): return 1 / (1 + np.exp(-x))


def field(I, P):
    q = 1 / np.maximum(P - PL, 0.4)
    # vertical R>1 band, its right edge bends right as P falls
    Il, Ir = 9.4, 12.3 + 60 * q
    A = 0.23 * sig((I - Il) / 0.35) * sig((Ir - I) / 1.1) * sig((P - 6) / 1.5)
    # hot spot just above the loaded-end plateau stress, strongest at high impulse
    H = (0.78 * sig((I - 11.2) / 1.2) * np.exp(-np.maximum(P - PL, 0) / 2.7)
         * (0.35 + 0.65 * np.clip((I - 11) / 18, 0, 1)) * (P > PL))
    # hyperbola-shaped R<1 band: sharp on the impulsive side, broad on the other
    Ic = 19.0 + 24 * q ** 1.1
    d = I - Ic
    w = np.where(d < 0, 1.3, 3.8 + 8 * q)
    D = 0.40 * np.exp(-(d / w) ** 2) * (P > PL)
    S = 0.0 * sig((d - 3.5) / 2.0) * (P > PL)
    return 1 + A + H - D - S


def gray(R):
    if R >= 1:
        t = min((R - 1) / 0.5, 1); L = 0.55 - 0.47 * t
    else:
        t = min((1 - R) / 0.4, 1); L = 0.55 + 0.42 * t
    v = int(round(255 * L))
    return f'#{v:02x}{v:02x}{v:02x}'


def heatmap():
    I = np.linspace(HI0, HI1, 140); P = np.linspace(PL, PMAX, 120)
    X, Y = np.meshgrid(I, P)
    Z = field(X, Y)
    levels = [0.4, 0.62, 0.72, 0.82, 0.91, 0.97, 1.03, 1.10, 1.20, 1.32, 1.46, 1.62, 1.9]
    fig, ax = plt.subplots()
    cs = ax.contourf(X, Y, Z, levels=levels)
    out = []
    for i, lo in enumerate(levels[:-1]):
        col = gray((lo + levels[i + 1]) / 2)
        segs = cs.allsegs[i]
        if not segs:
            continue
        d = ''
        for s in segs:
            if len(s) < 3: continue
            d += 'M' + 'L'.join(f'{hx(a):.1f} {ly(b):.1f}' for a, b in s[::2]) + 'Z'
        out.append(f'<path d="{d}" fill="{col}" stroke="{col}" stroke-width=".4"/>')
    c1 = ax.contour(X, Y, Z, levels=[1.0])
    ones = ''
    for s in c1.allsegs[0]:
        ones += 'M' + 'L'.join(f'{hx(a):.1f} {ly(b):.1f}' for a, b in s[::3])
    plt.close(fig)
    return '\n            '.join(out), ones


def build():
    bands, one = heatmap()
    plate_y = ly(PL)
    grad = ''.join(f'<rect x="{HX0 + k*(HX1-HX0)/24:.1f}" y="206" width="{(HX1-HX0)/24+.3:.1f}" height="5" '
                   f'fill="{gray(1.6 - k*(1.6-0.55)/23)}" stroke="none"/>' for k in range(24))
    return f'''<svg viewBox="0 0 400 250" fill="none" stroke="currentColor" stroke-width="1.5" role="img" aria-labelledby="pi-t pi-d">
            <title id="pi-t">Pressure–impulse diagrams and a performance heat map for foam-cladded structures</title>
            <desc id="pi-d">Schematic after Wattad and Grisaro, J. Eng. Mech. 2026. Left: pressure–impulse curves for one damage level. The unprotected, mass-equivalent and uniform-foam curves have a vertical impulsive asymptote and a horizontal quasi-static asymptote; the non-uniform foam curve rises to a local hill, then drops and changes slope where the foam becomes fully compacted. Right: schematic heat map of the ratio of peak displacement for the non-uniform to the uniform foam cladding over the same pressure–impulse plane, with beneficial, neutral and unfavorable regions.</desc>
            <defs><pattern id="piHatch" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(40)"><path d="M0 0V4" stroke="currentColor" stroke-width=".7" opacity=".75"/></pattern>
            <clipPath id="piClipL"><rect x="{LX0}" y="{PY0}" width="{LX1-LX0}" height="{PY1-PY0}"/></clipPath>
            <clipPath id="piClipR"><rect x="{HX0}" y="{PY0}" width="{HX1-HX0}" height="{PY1-PY0}"/></clipPath></defs>
            <text x="{LX0}" y="18" font-size="6" letter-spacing="1" {F}>P–I CURVES · ONE DAMAGE LEVEL</text>
            <text x="{HX0}" y="18" font-size="6" letter-spacing="1" {F}>HEAT MAP · R = PD nU-AF / PD U-AF</text>
            <!-- left panel -->
            <path d="M{LX0} {PY0}V{PY1}H{LX1}" stroke-width=".9" opacity=".7"/>
            <text x="{LX0-6}" y="{PY0+4}" font-size="7" font-style="italic" text-anchor="end" {F}>P</text>
            <text x="{LX1}" y="{PY1+11}" font-size="7" font-style="italic" text-anchor="end" {F}>I</text>
            <g clip-path="url(#piClipL)">
              <path d="{unprot}" stroke-width="1" stroke-dasharray="1 2.5" opacity=".7"/>
              <path d="{mass}" stroke-width="1.3" stroke-dasharray="4 2.5"/>
              <path d="{uaf}" stroke-width="1.4" opacity=".6"/>
              <path d="{nuaf_a}" stroke-width="2.2"/>
              <path d="{nuaf_b}" stroke-width="2.2"/>
            </g>
            <circle cx="{PO3[0]:.1f}" cy="{PO3[1]:.1f}" r="2.3" fill="#262626" stroke-width="1.2"/>
            <circle cx="{PO5[0]:.1f}" cy="{PO5[1]:.1f}" r="2.3" fill="#262626" stroke-width="1.2"/>
            <text x="{PO3[0]-4:.1f}" y="{PO3[1]-6:.1f}" font-size="5.8" letter-spacing=".8" text-anchor="middle" {F}>HILL</text>
            <text x="{LX1}" y="{PO5[1]+14:.1f}" font-size="5.8" letter-spacing=".8" text-anchor="end" {F}>FULL COMPACTION</text>
            <path d="M{PO5[0]:.1f} {PO5[1]+3:.1f}V{PO5[1]+8:.1f}" stroke-width=".7" opacity=".7"/>
            <!-- right panel -->
            <g clip-path="url(#piClipR)">
              <rect x="{HX0}" y="{PY0}" width="{HX1-HX0}" height="{PY1-PY0}" fill="{gray(1.0)}" stroke="none"/>
              {bands}
              <path d="{one}" stroke-width=".8" stroke-dasharray="3 2" opacity=".9"/>
              <rect x="{HX0}" y="{plate_y:.1f}" width="{HX1-HX0}" height="{PY1-plate_y:.1f}" fill="url(#piHatch)" stroke="none" opacity=".55"/>
              <path d="M{HX0} {plate_y:.1f}H{HX1}" stroke-width="1" stroke-dasharray="4 2"/>
            </g>
            <path d="M{HX0} {PY0}V{PY1}H{HX1}V{PY0}H{HX0}" stroke-width=".9" opacity=".7"/>
            <text x="{HX0-6}" y="{PY0+4}" font-size="7" font-style="italic" text-anchor="end" {F}>P</text>
            <text x="{HX1}" y="{PY1+11}" font-size="7" font-style="italic" text-anchor="end" {F}>I</text>
            <!-- legends -->
            <g {F}>
              <path d="M{LX0} 186H{LX0+16}" stroke="currentColor" stroke-width="1" stroke-dasharray="1 2.5" opacity=".7"/>
              <text x="{LX0+20}" y="188.2" font-size="5.6" letter-spacing=".6">UNPROTECTED</text>
              <path d="M{LX0+80} 186H{LX0+96}" stroke="currentColor" stroke-width="1.3" stroke-dasharray="4 2.5"/>
              <text x="{LX0+100}" y="188.2" font-size="5.6" letter-spacing=".6">+ ADDED MASS (REF.)</text>
              <path d="M{LX0} 197H{LX0+16}" stroke="currentColor" stroke-width="1.4" opacity=".6"/>
              <text x="{LX0+20}" y="199.2" font-size="5.6" letter-spacing=".6">U-AF</text>
              <path d="M{LX0+80} 197H{LX0+96}" stroke="currentColor" stroke-width="2.2"/>
              <text x="{LX0+100}" y="199.2" font-size="5.6" letter-spacing=".6">nU-AF</text>
              <text x="{LX0}" y="212" font-size="5.2" letter-spacing=".5" opacity=".75">SAFE: LEFT OF / BELOW A CURVE</text>
            </g>
            {grad}
            <path d="M{HX0+0.57*(HX1-HX0):.1f} 204V213" stroke-width=".9"/>
            <g {F} font-size="5.2" letter-spacing=".4">
              <text x="{HX0}" y="223">R&gt;1 UNFAVORABLE</text>
              <text x="{HX0+0.57*(HX1-HX0)+6:.1f}" y="223">R=1</text>
              <text x="{HX1}" y="223" text-anchor="end">R&lt;1 BENEFICIAL</text>
            </g>
            <text x="200" y="243" font-size="5.4" letter-spacing=".7" text-anchor="middle" {F} opacity=".7">SCHEMATIC · TRACED FROM J. ENG. MECH. 2026</text>
          </svg>'''


if __name__ == '__main__':
    p = ROOT / 'index.html'
    html = p.read_text()
    m = re.search(r'(<article[^>]*id="research-pi".*?)(<svg .*?</svg>)', html, re.S)
    assert m
    svg = build()
    html = html[:m.start(2)] + svg + html[m.end(2):]
    p.write_text(html)
    print('replaced; svg bytes:', len(svg))
