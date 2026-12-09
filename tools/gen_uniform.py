#!/usr/bin/env python3
"""
Generates the inline SVG for the research card "Uniform foam efficiency" (id research-uniform)
and writes it into index.html.      python3 tools/gen_uniform.py     (numpy, scipy)

Source: Wattad & Grisaro, Eng. Struct. 308 (2024) 118047, Sec. 4.1-4.2, Fig. 1, Fig. 6, Tables 3-4.
 Left  - the three systems compared in the paper: foam-protected structure (Mcp + M0 + Mb),
         a system with an additional mass equal to the foam-clad mass but no energy absorption,
         and the unprotected structure (Mb). All SDOF, same resistance R(y).
 Right - displacement-time histories of Example 1 (p = 10 MPa, I = 25,000 kPa.ms, Table 4).
         Curves are a hand trace of the published Fig. 6 (schematic, not data); the peak values
         (20.0, 16.4, 12.2 cm) and the slope change at ~7.4 ms (foam fully compacted) are quoted
         from the paper's text.
"""
import re, pathlib
import numpy as np
from scipy.interpolate import PchipInterpolator
ROOT = pathlib.Path(__file__).resolve().parent.parent
F = 'font-family="Archivo, system-ui, sans-serif" fill="currentColor" stroke="none"'
PX0, PX1, PY0, PY1 = 214.0, 372.0, 34.0, 184.0
T1, Y1 = 24.0, 22.0
def px(t): return PX0 + t / T1 * (PX1 - PX0)
def py(y): return PY1 - y / Y1 * (PY1 - PY0)

def path(ts, ys, n=60):
    f = PchipInterpolator(ts, ys)
    tt = np.linspace(ts[0], ts[-1], n)
    return 'M' + ' L'.join(f'{px(t):.1f} {py(f(t)):.1f}' for t in tt)

def sub(a, b): return f'{a}<tspan font-size="70%" dy="1.3">{b}</tspan><tspan dy="-1.3"></tspan>'

def curves():
    unp = path([0, 2, 4, 8, 12, 16, 20, 22], [0, 1.0, 3.6, 9.6, 15, 18.5, 19.8, 20.0])
    mas = path([0, 2, 4, 8, 12, 16, 19, 22], [0, 0.9, 3.0, 8.0, 12.6, 15.4, 16.3, 16.4])
    a1 = path([0, 2, 4, 6, 7.4], [0, 0.15, 0.7, 1.7, 2.7], 30)
    a2 = path([7.4, 9, 12, 16, 20, 22], [2.7, 3.9, 7.0, 10.3, 12.0, 12.2], 40)
    return unp, mas, a1 + ' ' + a2.replace('M', 'L', 1)

def row(cy, kind):
    h = 24; y0 = cy - h / 2
    s = ''
    # load arrows
    s += f'<path d="M10 {cy-6}H30M10 {cy}H30M10 {cy+6}H30" stroke-width="1" marker-end="url(#unHead)"/>'
    if kind == 'A':
        s += f'<path d="M34 {cy-6}H70M34 {cy}H70M34 {cy+6}H70" stroke-width="1" marker-end="url(#unHead)"/>'
    if kind == 'B':
        s += f'<rect x="36" y="{y0}" width="38" height="{h}" fill="url(#unDense)" stroke-width="1.1"/>'
        s += f'<text x="55" y="{cy+2}" font-size="5.4" font-style="italic" text-anchor="middle" {F} fill="#1b1b1b" stroke="none"></text>'
    if kind == 'C':
        s += f'<rect x="36" y="{y0-2}" width="5" height="{h+4}" fill="currentColor" fill-opacity=".55" stroke-width="1"/>'
        s += f'<rect x="41" y="{y0}" width="33" height="{h}" fill="currentColor" fill-opacity=".1" stroke-width="1"/>'
        s += f'<rect x="41" y="{y0}" width="33" height="{h}" fill="url(#unCells)" stroke="none"/>'
    s += f'<rect x="74" y="{y0-2}" width="28" height="{h+4}" fill="#1b1b1b" stroke-width="1.5"/>'
    s += f'<path d="M102 {cy}H112L116 {cy-5}L122 {cy+5}L128 {cy-5}L134 {cy+5}L140 {cy-5}L144 {cy}H152" stroke-width="1.1"/>'
    s += f'<rect x="152" y="{y0-6}" width="5" height="{h+12}" fill="url(#unWall)" stroke-width="1.1"/>'
    # mass labels
    ly = y0 + h + 9
    s += f'<text x="88" y="{ly}" font-size="5.6" font-style="italic" text-anchor="middle" {F}>{sub("M","b")}</text>'
    if kind == 'B':
        s += f'<text x="55" y="{ly}" font-size="5.6" font-style="italic" text-anchor="middle" {F}>{sub("M","0")}+{sub("M","cp")}</text>'
    if kind == 'C':
        s += f'<text x="38.5" y="{ly}" font-size="5.6" font-style="italic" text-anchor="middle" {F}>{sub("M","cp")}</text>'
        s += f'<text x="58" y="{ly}" font-size="5.6" font-style="italic" text-anchor="middle" {F}>{sub("M","0")}</text>'
    s += f'<text x="127" y="{cy-9}" font-size="5.4" font-style="italic" text-anchor="middle" {F}>R(y)</text>'
    return s

def build():
    unp, mas, afc = curves()
    rows = [(50, 'A', 'UNPROTECTED', 'PD', '3'), (110, 'B', 'MASS-EQUIVALENT · NO FOAM ABSORPTION', 'PD', '2'),
            (170, 'C', 'FOAM-CLADDED', 'PD', '1')]
    left = ''
    for cy, k, name, _, idx in rows:
        left += f'<text x="8" y="{cy-22}" font-size="5.6" letter-spacing=".6" {F}>{name} · {sub("PD", idx)}</text>' + row(cy, k)
    xs = [px(t) for t in (0, 5, 10, 15, 20)]
    ticks = ''.join(f'<path d="M{px(t):.1f} {PY1}v3" stroke-width=".8"/><text x="{px(t):.1f}" y="{PY1+10}" font-size="5.2" text-anchor="middle" {F}>{t}</text>' for t in (0, 5, 10, 15, 20))
    yt = ''.join(f'<path d="M{PX0-3} {py(v):.1f}h3" stroke-width=".8"/><text x="{PX0-5}" y="{py(v)+1.8:.1f}" font-size="5.2" text-anchor="end" {F}>{v}</text>' for v in (0, 10, 20))
    pk = [(22, 20.0, 'unp'), (22, 16.4, 'mas'), (22, 12.2, 'af')]
    marks = ''.join(f'<circle cx="{px(t):.1f}" cy="{py(y):.1f}" r="2.2" fill="#1b1b1b" stroke-width="1.2"/><text x="{px(t)+5:.1f}" y="{py(y)+1.8:.1f}" font-size="5.4" {F}>{y:.1f}</text>' for t, y, _ in pk)
    kx = px(7.4)
    return f'''<svg viewBox="0 0 400 250" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">
            <defs>
              <pattern id="unCells" width="6" height="5.4" patternUnits="userSpaceOnUse"><path d="M0 2.7L1.6 .3H4.4L6 2.7L4.4 5.1H1.6Z" fill="none" stroke="currentColor" stroke-width=".5" opacity=".6"/></pattern>
              <pattern id="unDense" width="3.2" height="3.2" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><rect width="3.2" height="3.2" fill="currentColor" fill-opacity=".25" stroke="none"/><path d="M0 0V3.2" stroke="currentColor" stroke-width=".9" opacity=".85"/></pattern>
              <pattern id="unWall" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V4" stroke="currentColor" stroke-width=".8" opacity=".8"/></pattern>
              <marker id="unHead" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5" markerHeight="5" orient="auto"><path d="M1 1L7 4L1 7" fill="none" stroke="currentColor" stroke-width="1.2"/></marker>
            </defs>
            <text x="8" y="16" font-size="6" letter-spacing=".9" {F}>THREE SYSTEMS · SAME STRUCTURE</text>
            <text x="{PX0-12}" y="16" font-size="6" letter-spacing=".9" {F}>DISPLACEMENT–TIME · EXAMPLE 1</text>
            {left}
            <path d="M{PX0} {PY0}V{PY1}H{PX1+4}" stroke-width=".9" opacity=".85"/>
            {ticks}{yt}
            <text x="{PX1+4}" y="{PY1+18}" font-size="6" font-style="italic" text-anchor="end" {F}>t [ms]</text>
            <text x="{PX0-5}" y="{PY0-5}" font-size="6" font-style="italic" text-anchor="end" {F}>y [cm]</text>
            <path d="M{kx:.1f} {PY1}V{py(2.7)-6:.1f}" stroke-width=".7" stroke-dasharray="1.8 2.2" opacity=".7"/>
            <path d="{unp}" stroke-width="1.2" opacity=".9"/>
            <path d="{mas}" stroke-width="1.5" stroke-dasharray="4 2.4"/>
            <path d="{afc}" stroke-width="2.2" stroke-linecap="round"/>
            {marks}
            <text x="{kx+3:.1f}" y="{PY1-4}" font-size="5" letter-spacing=".3" {F}>≈7.4 ms · FOAM FULLY COMPACTED</text>
            <g {F}>
              <path d="M{PX0+6} 44h14" stroke="currentColor" stroke-width="1.2" opacity=".9"/><text x="{PX0+24}" y="46" font-size="5.2" letter-spacing=".4">{sub("PD","3")} · UNPROTECTED</text>
              <path d="M{PX0+6} 53h14" stroke="currentColor" stroke-width="1.5" stroke-dasharray="4 2.4"/><text x="{PX0+24}" y="55" font-size="5.2" letter-spacing=".4">{sub("PD","2")} · MASS-EQUIVALENT</text>
              <path d="M{PX0+6} 62h14" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><text x="{PX0+24}" y="64" font-size="5.2" letter-spacing=".4">{sub("PD","1")} · FOAM-CLADDED</text>
              <text x="{PX0-12}" y="214" font-size="5.8" letter-spacing=".4">REDUCTION = 1 − {sub("PD","1")}/{sub("PD","2")}  (FOAM ABSORPTION ONLY)</text>
              <text x="{PX0-12}" y="223" font-size="5.8" letter-spacing=".4">REDUCTION = 1 − {sub("PD","1")}/{sub("PD","3")}  (VS UNPROTECTED)</text>
              <text x="8" y="214" font-size="5" letter-spacing=".4" opacity=".8">p = 10 MPa · I = 25,000 kPa·ms (TABLE 4)</text>
              <text x="8" y="223" font-size="5" letter-spacing=".4" opacity=".8">RC MEMBER, SDOF · PEAKS AS REPORTED</text>
              <text x="8" y="244" font-size="5" letter-spacing=".5" opacity=".7">SCHEMATIC TRACE OF PUBLISHED FIG. 6 — NOT MEASURED DATA</text>
            </g>
          </svg>'''

if __name__ == '__main__':
    p = ROOT / 'index.html'
    html = p.read_text()
    m = re.search(r'(<article[^>]*id="research-uniform".*?)(<svg .*?</svg>)', html, re.S)
    assert m
    svg = build()
    p.write_text(html[:m.start(2)] + svg + html[m.end(2):])
    print('replaced; svg bytes:', len(svg))
