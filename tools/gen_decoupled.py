#!/usr/bin/env python3
"""
Generates the inline SVG for the research card "Simplified decoupled methodology"
and writes it into index.html (card id research-decoupled).

    python3 tools/gen_decoupled.py        (numpy only)

Based on Wattad & Grisaro, Int. J. Impact Eng. 212 (2026) 105666:
  Fig. 2  - decoupled approach: (a) foam compaction against a rigid/reaction wall,
            (b) equivalent loading sigma_eff(t) (+ initial velocity v_fc) on the
            SDOF structure with mass M_b* = M_b + M_foam + M_cp and resistance R(y)
  Fig. 3/13 - effective load profiles: plateau stress only; plateau + remaining
            blast load; with / without added velocity (plastic impact at full compaction)
  Fig. 12 - non-uniform foam discretised into uniform-density slices rho_1..rho_N
  Fig. 13/14 - graded foam gives a stepwise sigma_eff(t) built slice by slice
            (here: decreasing steps for a density that decreases away from the loaded end)
All shapes are schematic; no numerical results are shown or implied.
"""
import re, pathlib
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent
F = 'font-family="Archivo, system-ui, sans-serif" fill="currentColor" stroke="none"'
BG = '#1b1b1b'


def arr(x1, y1, x2, y2, w=1.1, op=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke-width="{w}" opacity="{op}"{d} marker-end="url(#dmHead)"/>'


def spring(x1, x2, y, n=7, a=5.5):
    pts = [(x1, y)] + [(x1 + (x2 - x1) * (i + .5) / n, y + (a if i % 2 == 0 else -a)) for i in range(n)] + [(x2, y)]
    return 'M' + 'L'.join(f'{x:.1f} {yy:.1f}' for x, yy in pts)


def response():
    t = np.linspace(0, 1, 90)
    y = np.where(t < .42, np.sin(np.pi / 2 * t / .42),
                 .62 + .38 * np.cos(2 * np.pi * (t - .42) / .34) * np.exp(-(t - .42) * 3.2))
    x0, x1, y0, y1 = 270, 388, 212, 150
    return 'M' + 'L'.join(f'{x0+(x1-x0)*a:.1f} {y0-(y0-y1)*.88*b:.1f}' for a, b in zip(t, y)), y0 - (y0 - y1) * .88


def build():
    resp, ymax_y = response()
    sub = lambda s, n: f'{s}<tspan font-size="4.6" dy="1.2">{n}</tspan>'
    # slices: x edges
    s0, s1, s2, s3 = 58, 84, 110, 136
    top, bot = 66, 98
    out = f'''<svg viewBox="0 0 400 250" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">
            <defs>
              <marker id="dmHead" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5" markerHeight="5" orient="auto"><path d="M1 1L7 4L1 7" fill="none" stroke="currentColor" stroke-width="1.2"/></marker>
              <pattern id="dmCells" width="7" height="6.2" patternUnits="userSpaceOnUse"><path d="M0 3.1L1.9 .4H5.1L7 3.1L5.1 5.8H1.9Z" fill="none" stroke="currentColor" stroke-width=".55" opacity=".6"/></pattern>
              <pattern id="dmDense" width="3.2" height="3.2" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><rect width="3.2" height="3.2" fill="currentColor" fill-opacity=".25" stroke="none"/><path d="M0 0V3.2" stroke="currentColor" stroke-width=".9" opacity=".85"/></pattern>
              <pattern id="dmWall" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V4" stroke="currentColor" stroke-width=".8" opacity=".8"/></pattern>
            </defs>
            <!-- stage frames -->
            <rect x="2" y="8" width="150" height="112" rx="3" stroke-width=".8" opacity=".45"/>
            <rect x="256" y="8" width="142" height="112" rx="3" stroke-width=".8" opacity=".45"/>
            <rect x="2" y="126" width="250" height="110" rx="3" stroke-width=".8" opacity=".3" stroke-dasharray="2 3"/>
            <rect x="256" y="126" width="142" height="110" rx="3" stroke-width=".8" opacity=".45"/>
            <text x="8" y="19" font-size="6" letter-spacing=".9" {F}>1 · FOAM ON A RIGID WALL</text>
            <text x="262" y="19" font-size="6" letter-spacing=".9" {F}>2 · STRUCTURE (SDOF)</text>
            <!-- P(t) mini graph -->
            <path d="M8 56V30M8 56H34" stroke-width=".9" opacity=".8"/>
            <path d="M8 31L28 55.5" stroke-width="1.2"/>
            <text x="12" y="30" font-size="6.5" font-style="italic" {F}>P(t)</text>
            <!-- external pressure on cover plate -->
            {arr(38,72,52,72)}{arr(38,82,52,82)}{arr(38,92,52,92)}
            <!-- foam assembly -->
            <rect x="52" y="{top-3}" width="6" height="{bot-top+6}" fill="currentColor" fill-opacity=".55" stroke-width="1.1"/>
            <rect x="{s0}" y="{top}" width="{s1-s0}" height="{bot-top}" fill="url(#dmDense)" stroke-width="1.1"/>
            <rect x="{s1}" y="{top}" width="14" height="{bot-top}" fill="url(#dmDense)" stroke-width="1.1"/>
            <rect x="98" y="{top}" width="{s2-98}" height="{bot-top}" fill="currentColor" fill-opacity=".30" stroke-width="1.1"/>
            <rect x="98" y="{top}" width="{s2-98}" height="{bot-top}" fill="url(#dmCells)" stroke="none"/>
            <rect x="{s2}" y="{top}" width="{s3-s2}" height="{bot-top}" fill="currentColor" fill-opacity=".14" stroke-width="1.1"/>
            <rect x="{s2}" y="{top}" width="{s3-s2}" height="{bot-top}" fill="url(#dmCells)" stroke="none" opacity=".8"/>
            <path d="M{s1} {top}V{bot}M{s2} {top}V{bot}" stroke-width=".9" stroke-dasharray="2 2"/>
            <path d="M98 {top-5}V{bot+4}" stroke-width="2"/>
            <rect x="{s3}" y="{top-8}" width="7" height="{bot-top+16}" fill="url(#dmWall)" stroke-width="1.3"/>
            <text x="{(s0+s1)/2}" y="{bot+9}" font-size="6.5" font-style="italic" text-anchor="middle" {F}>{sub('ρ','1')}</text>
            <text x="{(s1+s2)/2}" y="{bot+9}" font-size="6.5" font-style="italic" text-anchor="middle" {F}>{sub('ρ','2')}</text>
            <text x="{(s2+s3)/2}" y="{bot+9}" font-size="6.5" font-style="italic" text-anchor="middle" {F}>{sub('ρ','3')}</text>
            <text x="98" y="{top-9}" font-size="5.2" letter-spacing=".6" text-anchor="middle" {F}>COMPACTION FRONT</text>
            <text x="76" y="{bot+19}" font-size="4.8" letter-spacing=".3" text-anchor="middle" {F}>COMPACTED</text>
            <text x="117" y="{bot+19}" font-size="4.8" letter-spacing=".3" text-anchor="middle" {F}>NON-COMPACTED</text>
            <text x="149" y="{top-13}" font-size="5.2" letter-spacing=".5" text-anchor="end" {F}>RIGID</text>
            <text x="46" y="{top-9}" font-size="5.2" letter-spacing=".5" text-anchor="middle" {F}>M<tspan font-size="4.4" dy="1">cp</tspan></text>

            <!-- sigma_eff(t) staircase (middle) -->
            <path d="M164 106V30M164 106H246" stroke-width=".9" opacity=".8"/>
            <text x="168" y="30" font-size="6.5" font-style="italic" {F}>{sub('σ','eff')}(t)</text>
            <text x="244" y="114" font-size="6.5" font-style="italic" text-anchor="end" {F}>t</text>
            <path d="M164 46H184V60H202V74H216" stroke-width="1.6"/>
            <path d="M184 46V106M202 60V106M216 74V106" stroke-width=".6" stroke-dasharray="1.5 2.5" opacity=".7"/>
            <path d="M216 74V50L238 106" stroke-width="1.1" stroke-dasharray="3 2"/>
            <text x="166" y="43" font-size="5.6" font-style="italic" {F}>{sub('σ','1')}</text>
            <text x="185" y="57" font-size="5.6" font-style="italic" {F}>{sub('σ','2')}</text>
            <text x="203" y="71" font-size="5.6" font-style="italic" {F}>{sub('σ','3')}</text>
            <text x="222" y="46" font-size="4.8" letter-spacing=".4" {F}>REMAINING</text>
            <text x="222" y="52" font-size="4.8" letter-spacing=".4" {F}>P(t), IF ANY</text>
            <text x="158" y="119" font-size="4.8" letter-spacing=".4" {F}>STEPS FOLLOW THE DENSITY PROFILE</text>
            {arr(146,82,162,82,1,.9,'3 2')}
            <!-- transfer into stage 2 -->
            {arr(250,86,262,86,1.4)}
            <!-- stage 2: SDOF -->
            {arr(262,72,276,72)}{arr(262,82,276,82)}{arr(262,92,276,92)}
            <rect x="278" y="62" width="34" height="38" fill="{BG}" stroke-width="1.6"/>
            <text x="295" y="84.5" font-size="7" font-style="italic" text-anchor="middle" {F}>M<tspan font-size="4.8" dy="1.4">b*</tspan></text>
            <path d="M277 103H314" stroke-width=".8" opacity=".7"/>
            <path d="{spring(312, 372, 81)}" stroke-width="1.2"/>
            <rect x="372" y="54" width="7" height="54" fill="url(#dmWall)" stroke-width="1.3"/>
            <text x="342" y="66" font-size="6.5" font-style="italic" text-anchor="middle" {F}>R(y)</text>
            <path d="M278 52H300" stroke-width=".9"/><path d="M278 49V55M300 49V55" stroke-width=".9"/>
            <text x="303" y="53.5" font-size="6.5" font-style="italic" {F}>y(t)</text>
            <text x="327" y="114" font-size="5" letter-spacing=".4" text-anchor="middle" {F}>NONLINEAR · FIXED SUPPORT</text>

            <!-- information transferred -->
            <text x="8" y="137" font-size="5.8" letter-spacing=".9" {F}>PASSED TO STAGE 2</text>
            <path d="M8 148H22" stroke-width="1.6"/><text x="28" y="150" font-size="6.5" font-style="italic" {F}>{sub('σ','eff')}(t)</text>
            <text x="64" y="150" font-size="5.4" letter-spacing=".5" {F}>LOAD HISTORY · SLICE BY SLICE</text>
            <path d="M8 168H22M8 164V172M22 164V172" stroke-width=".9"/><text x="28" y="170" font-size="6.5" font-style="italic" {F}>M<tspan font-size="4.8" dy="1.2">b*</tspan></text>
            <text x="64" y="170" font-size="5.4" letter-spacing=".5" {F}>BODY + COVER PLATE + FOAM MASS</text>
            {arr(8,188,22,188,1.1,1,'1.5 2')}<text x="28" y="190" font-size="6.5" font-style="italic" {F}>{sub('v','fc')}</text>
            <text x="64" y="190" font-size="5.4" letter-spacing=".5" {F}>ONLY IF FOAM FULLY COMPACTS</text>
            <text x="64" y="197" font-size="5.4" letter-spacing=".5" {F}>(PLASTIC IMPACT → INITIAL VELOCITY)</text>
            <text x="8" y="222" font-size="5.2" letter-spacing=".6" {F} opacity=".8">SCENARIO-DEPENDENT: PROFILE FOLLOWS</text>
            <text x="8" y="229" font-size="5.2" letter-spacing=".6" {F} opacity=".8">DENSITY DISTRIBUTION AND LOAD DURATION</text>

            <!-- response -->
            <path d="M270 216V140M270 216H392" stroke-width=".9" opacity=".8"/>
            <text x="274" y="140" font-size="6.5" font-style="italic" {F}>y(t)</text>
            <text x="390" y="224" font-size="6.5" font-style="italic" text-anchor="end" {F}>t</text>
            <path d="{resp}" stroke-width="1.6"/>
            <path d="M270 {ymax_y:.1f}H388" stroke-width=".7" stroke-dasharray="2 2.5" opacity=".8"/>
            <text x="274" y="{ymax_y-3:.1f}" font-size="6.2" font-style="italic" {F}>{sub('y','max')}</text>
          </svg>'''
    return out


if __name__ == '__main__':
    p = ROOT / 'index.html'
    html = p.read_text()
    m = re.search(r'(<article[^>]*id="research-decoupled".*?)(<svg .*?</svg>)', html, re.S)
    assert m
    svg = build()
    p.write_text(html[:m.start(2)] + svg + html[m.end(2):])
    print('replaced; svg bytes:', len(svg))
