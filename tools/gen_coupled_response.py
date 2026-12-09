#!/usr/bin/env python3
"""
Generates the inline SVG for the research card "Coupled foam-structure response"
and writes it into index.html (card id research-coupled).

    python3 tools/gen_coupled_response.py

Two-stage schematic (t and t + dt) of the foam-cladded SDOF system.
All geometry is exaggerated for legibility; nothing is to scale or numeric.
Variables: u = cover-plate displacement, s = compaction-front position,
y = protected-structure displacement, all measured from the initial
(t = 0) positions marked by the dashed reference lines.
"""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
F = 'font-family="Archivo, system-ui, sans-serif" fill="currentColor" stroke="none"'
X0, XP0, WALL = 45.0, 190.0, 330.0   # initial plate face, initial PS face, fixed wall
PW, MW, MH, FH = 5.0, 26.0, 48.0, 36.0


def arrow(x1, y1, x2, y2, w=1, op=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke-width="{w}" opacity="{op}"'
            f'{d} marker-end="url(#cpHead)"/>')


def dim(xa, xb, y, label, lx=None):
    """dimension: dashed-free thin double line with end ticks and a label"""
    lx = xb + 3 if lx is None else lx
    return (f'<path d="M{xa:.1f} {y}H{xb:.1f}M{xa:.1f} {y-2.5}V{y+2.5}M{xb:.1f} {y-2.5}V{y+2.5}" stroke-width=".9"/>'
            f'<text x="{lx:.1f}" y="{y+2.2}" font-size="7" font-style="italic" {F}>{label}</text>')


def spring(x1, x2, y, n=8, a=6):
    pts = [(x1, y)]
    L = x2 - x1
    for i in range(n):
        pts.append((x1 + L * (i + .5) / n, y + (a if i % 2 == 0 else -a)))
    pts.append((x2, y))
    return 'M' + 'L'.join(f'{x:.1f} {yy:.1f}' for x, yy in pts)


def row(cy, u, s, y, prev, tag, ptag, last):
    xp = X0 + u                      # plate left face
    xf = X0 + s                      # compaction front
    xm = XP0 + y                     # PS (mass) left face
    top, bot = cy - FH / 2, cy + FH / 2
    mt, mb = cy - MH / 2, cy + MH / 2
    o = []
    o.append(f'<text x="4" y="{cy-44 if not last else cy-40}" font-size="7.5" letter-spacing="1" {F}>{tag}</text>')
    # initial-position reference lines
    o.append(f'<path d="M{X0} {mt-20}V{mb+4}" stroke-width=".7" stroke-dasharray="2 3" opacity=".55"/>')
    o.append(f'<path d="M{XP0} {mt-12}V{mb+4}" stroke-width=".7" stroke-dasharray="2 3" opacity=".55"/>')
    # previous positions (second row)
    if prev:
        pu, ps, py = prev
        for xx, a, b in ((X0 + pu, top - 8, bot + 4), (X0 + ps, top - 8, bot + 4), (XP0 + py, mt - 8, mb + 4)):
            o.append(f'<path d="M{xx:.1f} {a:.1f}V{b:.1f}" stroke-width=".8" stroke-dasharray="1 3" opacity=".8"/>')
    # external pressure
    for dy in (-11, 0, 11):
        o.append(arrow(10, cy + dy, xp - 3, cy + dy, 1.2))
    o.append(f'<text x="8" y="{cy-17}" font-size="7" font-style="italic" {F}>{ptag}</text>')
    # compacted + non-compacted foam
    o.append(f'<rect x="{xp+PW:.1f}" y="{top}" width="{xf-xp-PW:.1f}" height="{FH}" fill="url(#cpDense)" stroke-width="1.2"/>')
    o.append(f'<rect x="{xf:.1f}" y="{top}" width="{xm-xf:.1f}" height="{FH}" fill="url(#cpCells)" stroke-width="1" '
             f'stroke-opacity=".7"/>')
    o.append(f'<path d="M{xf:.1f} {top-5}V{bot+5}" stroke-width="2" />')                # compaction front
    # cover plate
    o.append(f'<rect x="{xp:.1f}" y="{top-4}" width="{PW}" height="{FH+8}" fill="currentColor" fill-opacity=".55" stroke-width="1.2"/>')
    # protected structure: SDOF mass, ground, spring to fixed support
    o.append(f'<rect x="{xm:.1f}" y="{mt}" width="{MW}" height="{MH}" fill="#1b1b1b" stroke-width="1.6"/>')
    o.append(f'<text x="{xm+MW/2:.1f}" y="{cy+2.5}" font-size="8" font-style="italic" text-anchor="middle" {F}>m</text>')
    o.append(f'<path d="M{xm-4:.1f} {mb+3.5}H{xm+MW+4:.1f}" stroke-width=".9" opacity=".7"/>')
    o.append(f'<path d="{spring(xm+MW, WALL, cy)}" stroke-width="1.2"/>')
    o.append(f'<path d="M{WALL} {cy-26}V{cy+26}" stroke-width="1.6"/>'
             + ''.join(f'<path d="M{WALL} {cy-24+i*8}l7 -6" stroke-width=".9" opacity=".7"/>' for i in range(7)))
    # transmitted stress at the foam / PS interface
    for dy in (-7, 7):
        o.append(arrow(xm - 17, cy + dy, xm - 2, cy + dy, 1, .9, '2 2'))
    # kinematic dimensions (from initial reference lines)
    o.append(dim(X0, xp, mt - 14, 'u'))
    o.append(dim(X0, xf, mt - 6 if False else mt - 6, 's', lx=xf + 3))
    o.append(dim(XP0, xm, mt - 6, 'y', lx=xm + 3) if False else dim(XP0, xm, mt - 14, 'y'))
    # remaining non-compacted thickness
    o.append(f'<path d="M{xf:.1f} {bot+11}H{xm:.1f}M{xf:.1f} {bot+8}V{bot+14}M{xm:.1f} {bot+8}V{bot+14}" stroke-width=".9"/>'
             f'<text x="{(xf+xm)/2:.1f}" y="{bot+21}" font-size="7" font-style="italic" text-anchor="middle" {F}>h</text>')
    return '\n            '.join(o)


def build():
    r1 = dict(cy=66, u=10, s=50, y=8)
    r2 = dict(cy=168, u=28, s=92, y=24)
    svg = f'''<svg viewBox="0 0 400 250" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">
            <defs>
              <marker id="cpHead" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5" markerHeight="5" orient="auto"><path d="M1 1L7 4L1 7" fill="none" stroke="currentColor" stroke-width="1.2"/></marker>
              <pattern id="cpCells" width="9" height="8" patternUnits="userSpaceOnUse"><path d="M0 4L2.5 0.5H6.5L9 4L6.5 7.5H2.5Z" fill="none" stroke="currentColor" stroke-width=".7" opacity=".6"/></pattern>
              <pattern id="cpDense" width="3.5" height="3.5" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><rect width="3.5" height="3.5" fill="currentColor" fill-opacity=".22" stroke="none"/><path d="M0 0V3.5" stroke="currentColor" stroke-width="1" opacity=".85"/></pattern>
            </defs>
            {row(prev=None, tag="t", ptag="P(t)", last=False, **r1)}
            {row(prev=(r1["u"], r1["s"], r1["y"]), tag="t + Δt", ptag="P(t+Δt)", last=True, **r2)}
            <text x="{X0+PW+8}" y="116" font-size="5.8" letter-spacing=".9" {F}>COMPACTED</text>
            <text x="{XP0-70}" y="116" font-size="5.8" letter-spacing=".9" {F}>NON-COMPACTED</text>
            <text x="{WALL-90}" y="30" font-size="5.8" letter-spacing=".9" {F}>P  EXTERNAL</text>
            <text x="{WALL-90}" y="40" font-size="5.8" letter-spacing=".9" {F} opacity=".8">σ  TRANSMITTED TO PS</text>
            <text x="200" y="244" font-size="6" letter-spacing=".9" text-anchor="middle" {F} opacity=".8">COMPACTION AND STRUCTURAL MOTION EVOLVE TOGETHER</text>
          </svg>'''
    return svg


if __name__ == '__main__':
    p = ROOT / 'index.html'
    html = p.read_text()
    m = re.search(r'(<article[^>]*id="research-coupled".*?)(<svg .*?</svg>)', html, re.S)
    assert m
    html = html[:m.start(2)] + build() + html[m.end(2):]
    p.write_text(html)
    print('replaced; svg bytes:', len(build()))
