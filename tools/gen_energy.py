#!/usr/bin/env python3
"""
Generates the inline SVG for the research card "Energy absorption and damage mitigation"
and writes it into index.html (card id research-energy).

    python3 tools/gen_energy.py        (numpy only)

Source: Wattad & Grisaro, Mech. Mater. 223 (2026) 105835.
 Left  - closed energy balance of the coupled foam-structure system, notation of the paper:
         W_P external work; E_s,AF energy absorbed by the foam; E_k,AF foam kinetic energy;
         E_s,PS structural strain energy; E_k,PS structural kinetic energy; a plastic loss at
         the impact of fully compacted foam on the structure (only when full compaction
         occurs). Shown at peak displacement (E_k,PS = 0). Segment widths are SCHEMATIC.
 Right - nU-AF results of Fig. 10(a): eta_E (foam energy absorption ratio) vs eta_PD
         (peak displacement reduction, referenced to a mass-equivalent uncladded system
         M_b + M_foam). Envelope and states A-D are a stippled trace of the published pattern;
         published text values used: eta_PD max ~68 %, worsening up to ~8.4 %, reduction
         needs eta_E > ~60 %, no worsening above ~83 %, eta_PD >= 50 % needs eta_E > ~90 %.
"""
import re, pathlib
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent
F = 'font-family="Archivo, system-ui, sans-serif" fill="currentColor" stroke="none"'
rng = np.random.default_rng(11)

# right panel plot box
RX0, RX1, RY0, RY1 = 226.0, 390.0, 36.0, 178.0
E0, E1, D0, D1 = 60.0, 100.0, -12.0, 72.0
def rx(e): return RX0 + (e - E0) / (E1 - E0) * (RX1 - RX0)
def ry(d): return RY1 - (d - D0) / (D1 - D0) * (RY1 - RY0)


def in_poly(pt, poly):
    x, y = pt; c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def cloud(poly, n, dens=None):
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    pts = []
    while len(pts) < n:
        p = (rng.uniform(min(xs), max(xs)), rng.uniform(min(ys), max(ys)))
        if in_poly(p, poly) and (dens is None or rng.random() < dens(p)):
            pts.append(p)
    return 'M' + 'M'.join(f'{rx(a):.1f} {ry(b):.1f}h0' for a, b in pts)


def sub(a, b, size=4.6, dy=1.2):
    return f'{a}<tspan font-size="{size}" dy="{dy}">{b}</tspan>'


def build():
    # traced envelopes (data coordinates), after Fig. 10(a)-(e)
    polyB = [(77, -8.4), (68, -2), (63, 12), (70, 27), (85, 49), (98, 68), (99.5, 40), (98.5, 5), (92, 0)]
    polyA = [(70, 0.5), (84, 0.3), (92, 0.5), (99, 0.5), (99.5, 46), (96.5, 44), (92, 30), (87.5, 12), (80, 2)]
    polyC = [(96, 47), (99.5, 46), (99.5, 63), (97, 62)]
    polyD = [(97, 60), (99.5, 61), (99.5, 68), (97.5, 67)]
    B = cloud(polyB, 560, lambda p: 0.35 + 0.65 * (p[0] - 62) / 38)
    A = cloud(polyA, 230, lambda p: 0.5 + 0.5 * (p[0] - 70) / 30)
    C = cloud(polyC, 24); D = cloud(polyD, 16)
    zero = ry(0)
    bar_y, bar_h = 118, 20
    segs = [('sAF', 8, 126), ('kAF', 126, 134), ('loss', 134, 158), ('sPS', 158, 186)]
    X = {k: (a, b) for k, a, b in segs}
    top, bot = 44, 78
    return f'''<svg viewBox="0 0 400 250" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">
            <defs>
              <pattern id="enHatch" width="3.4" height="3.4" patternUnits="userSpaceOnUse" patternTransform="rotate(40)"><rect width="3.4" height="3.4" fill="{'#1b1b1b'}" stroke="none"/><path d="M0 0V3.4" stroke="currentColor" stroke-width="1" opacity=".9"/></pattern>
              <pattern id="enDots" width="3.4" height="3.4" patternUnits="userSpaceOnUse"><circle cx="1.7" cy="1.7" r=".6" fill="currentColor" stroke="none" opacity=".9"/></pattern>
              <pattern id="enCells" width="7" height="6.2" patternUnits="userSpaceOnUse"><path d="M0 3.1L1.9 .4H5.1L7 3.1L5.1 5.8H1.9Z" fill="none" stroke="currentColor" stroke-width=".55" opacity=".6"/></pattern>
              <pattern id="enDense" width="3.2" height="3.2" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><rect width="3.2" height="3.2" fill="currentColor" fill-opacity=".25" stroke="none"/><path d="M0 0V3.2" stroke="currentColor" stroke-width=".9" opacity=".85"/></pattern>
              <pattern id="enWall" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V4" stroke="currentColor" stroke-width=".8" opacity=".8"/></pattern>
              <marker id="enHead" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5" markerHeight="5" orient="auto"><path d="M1 1L7 4L1 7" fill="none" stroke="currentColor" stroke-width="1.2"/></marker>
            </defs>
            <text x="8" y="16" font-size="6" letter-spacing=".9" {F}>ENERGY PARTITION · AT PEAK DISPLACEMENT</text>
            <text x="226" y="16" font-size="6" letter-spacing=".9" {F}>η{sub('','E')} vs η{sub('','PD')} · nU-AF</text>
            <!-- system schematic -->
            <path d="M10 {top+8}H22M10 {top+17}H22M10 {top+26}H22" stroke-width="1.1" marker-end="url(#enHead)"/>
            <text x="8" y="{top-2}" font-size="7" font-style="italic" {F}>{sub('W','P')}</text>
            <rect x="24" y="{top-2}" width="5" height="{bot-top+4}" fill="currentColor" fill-opacity=".55" stroke-width="1.1"/>
            <rect x="29" y="{top}" width="36" height="{bot-top}" fill="url(#enDense)" stroke-width="1.1"/>
            <rect x="65" y="{top}" width="52" height="{bot-top}" fill="currentColor" fill-opacity=".14" stroke-width="1.1"/>
            <rect x="65" y="{top}" width="52" height="{bot-top}" fill="url(#enCells)" stroke="none"/>
            <path d="M65 {top-4}V{bot+4}" stroke-width="2"/>
            <rect x="117" y="{top-3}" width="26" height="{bot-top+6}" fill="#1b1b1b" stroke-width="1.5"/>
            <path d="M143 {(top+bot)/2}L148 {(top+bot)/2-5}L154 {(top+bot)/2+5}L160 {(top+bot)/2-5}L166 {(top+bot)/2+5}L172 {(top+bot)/2-5}L178 {(top+bot)/2}" stroke-width="1.1"/>
            <rect x="178" y="{top-6}" width="6" height="{bot-top+12}" fill="url(#enWall)" stroke-width="1.2"/>
            <text x="47" y="{bot+10}" font-size="4.8" letter-spacing=".3" text-anchor="middle" {F}>COMPACTED</text>
            <text x="91" y="{bot+10}" font-size="4.8" letter-spacing=".3" text-anchor="middle" {F}>NON-COMPACTED</text>
            <text x="130" y="{bot+10}" font-size="4.8" letter-spacing=".3" text-anchor="middle" {F}>PS</text>
            <!-- connectors: components -> energy bar -->
            <path d="M47 {bot+13}V{bar_y-12}H{(X['sAF'][0]+X['sAF'][1])/2:.1f}V{bar_y-2}" stroke-width=".7" stroke-dasharray="1.5 2" opacity=".8"/>
            <path d="M130 {bot+13}V{bar_y-12}H{(X['sPS'][0]+X['sPS'][1])/2:.1f}V{bar_y-2}" stroke-width=".7" stroke-dasharray="1.5 2" opacity=".8"/>
            <!-- stacked energy bar -->
            <text x="8" y="{bar_y-5}" font-size="6.2" font-style="italic" {F}>{sub('W','P')} =</text>
            <rect x="{X['sAF'][0]}" y="{bar_y}" width="{X['sAF'][1]-X['sAF'][0]}" height="{bar_h}" fill="currentColor" fill-opacity=".5" stroke-width="1.1"/>
            <rect x="{X['kAF'][0]}" y="{bar_y}" width="{X['kAF'][1]-X['kAF'][0]}" height="{bar_h}" fill="url(#enHatch)" stroke-width="1.1"/>
            <rect x="{X['loss'][0]}" y="{bar_y}" width="{X['loss'][1]-X['loss'][0]}" height="{bar_h}" fill="url(#enDots)" stroke-width="1" stroke-dasharray="2.5 2"/>
            <rect x="{X['sPS'][0]}" y="{bar_y}" width="{X['sPS'][1]-X['sPS'][0]}" height="{bar_h}" fill="currentColor" fill-opacity=".22" stroke-width="1.1"/>
            <text x="{(X['sAF'][0]+X['sAF'][1])/2}" y="{bar_y+bar_h/2+2.3}" font-size="6.4" font-style="italic" text-anchor="middle" {F} fill="#1b1b1b" stroke="none">{sub('E','s,AF')}</text>
            <text x="{(X['sPS'][0]+X['sPS'][1])/2}" y="{bar_y+bar_h/2+2.3}" font-size="6.4" font-style="italic" text-anchor="middle" {F}>{sub('E','s,PS')}</text>
            <!-- brackets / sublabels -->
            <path d="M{X['sAF'][0]} {bar_y+bar_h+4}V{bar_y+bar_h+7}H{X['sAF'][1]}V{bar_y+bar_h+4}" stroke-width=".9"/>
            <text x="{(X['sAF'][0]+X['sAF'][1])/2}" y="{bar_y+bar_h+15}" font-size="5.4" letter-spacing=".5" text-anchor="middle" {F}>FOAM-ABSORBED SHARE → η{sub('','E')}</text>
            <path d="M{X['kAF'][0]} {bar_y-4}V{bar_y-7}H{X['loss'][1]}V{bar_y-4}" stroke-width=".7" opacity=".0"/>
            <!-- key -->
            <g {F}>
              <rect x="8" y="166" width="10" height="6" fill="currentColor" fill-opacity=".5" stroke="currentColor" stroke-width=".9"/>
              <text x="22" y="171.5" font-size="5.2" letter-spacing=".4">ABSORBED / STORED · {sub('E','s,AF')}, {sub('E','s,PS')}</text>
              <rect x="8" y="178" width="10" height="6" fill="url(#enHatch)" stroke="currentColor" stroke-width=".9"/>
              <text x="22" y="183.5" font-size="5.2" letter-spacing=".4">KINETIC · {sub('E','k,AF')} (E<tspan font-size="4.6" dy="1.2">k,PS</tspan><tspan dy="-1.2"> = 0 AT PEAK)</tspan></text>
              <rect x="8" y="190" width="10" height="6" fill="url(#enDots)" stroke="currentColor" stroke-width=".9" stroke-dasharray="2 1.5"/>
              <text x="22" y="195.5" font-size="5.2" letter-spacing=".4">IRREVERSIBLE LOSS AT IMPACT*</text>
              <text x="8" y="209" font-size="5" letter-spacing=".4" opacity=".8">* ONLY IF THE FOAM FULLY COMPACTS</text>
              <text x="8" y="218" font-size="5" letter-spacing=".4" opacity=".8">QUALITATIVE · NOT TO SCALE</text>
              <text x="8" y="232" font-size="5.6" letter-spacing=".6">η{sub('','E')}: SHARE OF INPUT ENERGY ABSORBED BY THE FOAM</text>
              <text x="8" y="241" font-size="5.6" letter-spacing=".6">η{sub('','PD')}: PEAK DISPLACEMENT REDUCTION VS</text>
              <text x="8" y="249" font-size="5.6" letter-spacing=".6">MASS-EQUIVALENT UNCLADDED STRUCTURE</text>
            </g>
            <!-- right panel -->
            <rect x="{RX0}" y="{zero:.1f}" width="{RX1-RX0}" height="{RY1-zero:.1f}" fill="currentColor" fill-opacity=".08" stroke="none"/>
            <path d="M{RX0} {RY0}V{RY1}H{RX1}" stroke-width=".9" opacity=".8"/>
            <path d="M{RX0} {zero:.1f}H{RX1}" stroke-width=".8" stroke-dasharray="3 2.5"/>
            <path d="M{" L".join(f"{rx(a):.1f} {ry(b):.1f}" for a,b in polyB)}Z" stroke-width=".6" stroke-dasharray="1.5 2.5" opacity=".5"/>
            <path d="{B}" stroke-width="1.5" stroke-linecap="round" opacity=".55"/>
            <path d="{A}" stroke-width="1.6" stroke-linecap="round" opacity=".95"/>
            <path d="{C}" stroke-width="1.9" stroke-linecap="round"/>
            <path d="{D}" stroke-width="2.2" stroke-linecap="round"/>
            <path d="M{rx(83):.1f} {RY1}V{RY1-4}M{rx(90):.1f} {RY1}V{RY1-4}" stroke-width=".9"/>
            <text x="{rx(83):.1f}" y="{RY1+9}" font-size="5.2" text-anchor="middle" {F}>≈83</text>
            <text x="{rx(90):.1f}" y="{RY1+9}" font-size="5.2" text-anchor="middle" {F}>≈90</text>
            <text x="{rx(60):.1f}" y="{RY1+9}" font-size="5.2" text-anchor="middle" {F}>60</text>
            <text x="{rx(100):.1f}" y="{RY1+9}" font-size="5.2" text-anchor="middle" {F}>100</text>
            <text x="{RX1}" y="{RY1+18}" font-size="6.4" font-style="italic" text-anchor="end" {F}>η{sub('','E')} [%]</text>
            <text x="{RX0-4}" y="{RY0+3}" font-size="6.4" font-style="italic" text-anchor="end" {F}>η{sub('','PD')}</text>
            <text x="{RX0-3}" y="{zero+2:.1f}" font-size="5.2" text-anchor="end" {F}>0</text>
            <text x="{RX0+3}" y="{zero-2.5:.1f}" font-size="5" letter-spacing=".4" {F}>0 = MASS-EQUIVALENT REF.</text>
            <text x="{RX0+3}" y="{zero+7.5:.1f}" font-size="5" letter-spacing=".4" {F}>UNFAVORABLE</text>
            <text x="{RX0+4}" y="{RY0+9}" font-size="5.2" letter-spacing=".4" {F}>NOT ONE CURVE:</text>
            <text x="{RX0+4}" y="{RY0+16}" font-size="5.2" letter-spacing=".4" {F}>SCATTER BY LOAD CASE</text>
            <text x="{RX0+4}" y="{RY0+23}" font-size="5.2" letter-spacing=".4" {F}>AND FOAM STATE</text>
            <text x="{rx(94):.1f}" y="{ry(68)-3:.1f}" font-size="5.2" text-anchor="end" {F}>MAX ≈68%</text>
            <!-- state key -->
            <g {F}>
              <path d="M{RX0+4} 206h0" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" opacity=".55"/>
              <path d="M{RX0+54} 206h0" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>
              <path d="M{RX0+90} 206h0" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>
              <path d="M{RX0+126} 206h0" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>
              <text x="{RX0+9}" y="208" font-size="5.2" letter-spacing=".4">STATE B</text>
              <text x="{RX0+59}" y="208" font-size="5.2" letter-spacing=".4">A</text>
              <text x="{RX0+95}" y="208" font-size="5.2" letter-spacing=".4">C</text>
              <text x="{RX0+131}" y="208" font-size="5.2" letter-spacing=".4">D</text>
              <text x="{RX0}" y="222" font-size="5" letter-spacing=".4" opacity=".8">STATES: FULL COMPACTION / PHASE OF PEAK</text>
              <text x="{RX0}" y="230" font-size="5" letter-spacing=".4" opacity=".8">SCHEMATIC TRACE · Mech. Mater. 2026</text>
            </g>
          </svg>'''


if __name__ == '__main__':
    p = ROOT / 'index.html'
    html = p.read_text()
    m = re.search(r'(<article[^>]*id="research-energy".*?)(<svg .*?</svg>)', html, re.S)
    assert m
    svg = build()
    p.write_text(html[:m.start(2)] + svg + html[m.end(2):])
    print('replaced; svg bytes:', len(svg))
