"""Writes core_talks.svg: core and surface trade their swing in two giants, and 515 stars fall onto one curve."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from coupling_law import coupling

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "core_talks.svg"
W, H, SEC = 1080, 640, 12
SOFT, FAINT, WHITE, BLUE, ORANGE, AQUA, GOLD = "#a9aeb8", "#343840", "#efefef", "#6aabf1", "#f47230", "#2ccfa8", "#ffc861"
LOOP = f'dur="{SEC}s" repeatCount="indefinite"'
text = lambda x, y, s, size, fill=SOFT, w=400, a="middle": f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{a}">{s}</text>'
rng = np.random.default_rng(9)
b = [
    f'<rect width="{W}" height="{H}" fill="#101216"/>',
    '<defs><radialGradient id="s"><stop offset="0" stop-color="#ffd9a0"/><stop offset=".55" stop-color="#f08a3c"/><stop offset="1" stop-color="#b8431f"/></radialGradient>'
    '<radialGradient id="c"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="#cfe8ff"/><stop offset="1" stop-color="#6aabf1" stop-opacity="0"/></radialGradient></defs>',
]
b += [f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fff" opacity="{o:.2f}"/>' for x, y, r, o in zip(rng.uniform(0, 500, 60), rng.uniform(80, 630, 60), rng.uniform(0.4, 1.2, 60), rng.uniform(0.12, 0.5, 60))]
b.append(text(24, 40, "The core of a red giant talks to its surface.", 20, WHITE, 600, "start") + text(24, 64, "In stars with less metal, it talks louder.", 20, WHITE, 600, "start"))
# Two coupled swings: the energy passes from core to surface and back, faster where the coupling is stronger.
t = np.linspace(0, 1, 145)
keys = ";".join(f"{x:.4f}" for x in t)
move = lambda name, v, d=1: f'<animate attributeName="{name}" values="{";".join(f"{x:.{d}f}" for x in v)}" keyTimes="{keys}" {LOOP}/>'
CX = 150
for cy, name, share, trades in ((205, "Metal poor", "a quarter of the Sun's metal", 3), (470, "Metal rich", "one and a half times the Sun's metal", 2)):
    q = coupling(80, np.log10(0.25 if trades == 3 else 1.5))
    core, skin = np.abs(np.cos(np.pi * trades * t)), np.abs(np.sin(np.pi * trades * t))
    wave = np.sin(2 * np.pi * 24 * t)
    b.append(f'<circle cx="{CX}" cy="{cy}" r="92" fill="url(#s)">{move("r", 92 + 9 * skin * wave)}</circle>')
    b.append(f'<circle cx="{CX}" cy="{cy}" r="34" fill="url(#c)">{move("r", 13 + 26 * core)}</circle>')
    b.append(text(272, cy - 62, name, 18, WHITE, 600, "start") + text(272, cy - 40, share, 15, a="start") + text(272, cy - 12, f"coupling q = {q:.2f}", 17, GOLD, 600, "start"))
    for j, (lab, v, col) in enumerate((("core", core, BLUE), ("surface", skin, ORANGE))):
        y = cy + 14 + 28 * j
        b.append(text(272, y + 11, lab, 15, a="start") + f'<rect x="334" y="{y}" width="126" height="13" rx="4" fill="{FAINT}"/><rect x="334" y="{y}" width="{126 * v[0]:.0f}" height="13" rx="4" fill="{col}">{move("width", 126 * v**2, 0)}</rect>')
b.append(text(24, 612, "Swing of core and surface, sketched; not to scale.", 15, a="start"))
# The chart: raw values, then with the effect of metal taken out.
X0, X1, Y0, Y1 = 610, 1050, 130, 556
px = lambda v: X0 + (X1 - X0) * (np.asarray(v) - 66) / 26
py = lambda v: Y1 - (Y1 - Y0) * (np.asarray(v) - 0.09) / 0.12
for v in (0.10, 0.12, 0.14, 0.16, 0.18, 0.20):
    b += [f'<line x1="{X0}" x2="{X1}" y1="{py(v):.1f}" y2="{py(v):.1f}" stroke="{FAINT}"/>', text(X0 - 10, py(v) + 5, f"{v:.2f}", 15, a="end")]
b += [text(px(v), Y1 + 24, v, 15) for v in (70, 75, 80, 85, 90)]
b.append(text((X0 + X1) / 2, Y1 + 48, "step between the notes of the core (seconds)", 15) + text(X0 - 44, 108, "coupling between core and surface", 15, a="start"))
s = pd.read_csv(HERE / "coupling_stars.csv").query("half == 'test'")
s = s.assign(level=s.q * coupling(80, 0) / coupling(80, s.MH))
s = s[s.q.between(0.091, 0.209) & s.level.between(0.091, 0.209) & s.DPi1.between(66.5, 91.5)]
dots = lambda d, col: "".join(f"M{x:.0f} {y:.0f}h0" for x, y in zip(px(d.DPi1), py(d[col])))
times = 'keyTimes="0;.3;.5;.88;1" calcMode="spline" keySplines="0 0 1 1;.4 0 .2 1;0 0 1 1;.4 0 .2 1"'
for lo, hi, col in ((-1.2, -0.2, BLUE), (-0.2, 0.1, AQUA), (0.1, 0.6, ORANGE)):
    d = s[s.MH.between(lo, hi, inclusive="left")]
    u, v = dots(d, "q"), dots(d, "level")
    b.append(f'<path d="{u}" stroke="{col}" stroke-width="6" stroke-linecap="round" opacity=".62"><animate attributeName="d" values="{u};{u};{v};{v};{u}" {times} {LOOP}/></path>')
g = np.linspace(66.5, 91.5, 50)
fade = lambda v: f'<animate attributeName="opacity" values="{v}" keyTimes="0;.42;.54;.88;.96;1" {LOOP}/>'
b.append(f'<path d="M{" ".join(f"{x:.1f},{y:.1f}" for x, y in zip(px(g), py(coupling(g))))}" fill="none" stroke="{GOLD}" stroke-width="3.5" opacity="0">{fade("0;0;1;1;0;0")}</path>')
b.append(f'<g opacity="1">{fade("1;1;0;0;1;1")}' + text(X1, 72, "515 stars as measured", 18, WHITE, 600, "end") + "</g>")
b.append(f'<g opacity="0">{fade("0;0;1;1;0;0")}' + text(X1, 72, "with the metal effect taken out: one curve", 18, GOLD, 600, "end") + "</g>")
for i, (lab, col) in enumerate((("metal poor", BLUE), ("in between", AQUA), ("metal rich", ORANGE))):
    b.append(f'<circle cx="{X1 - 100}" cy="{Y1 - 64 + 24 * i}" r="5" fill="{col}"/>' + text(X1 - 86, Y1 - 59 + 24 * i, lab, 15, a="start"))
OUT.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,Segoe UI,Helvetica,Arial,sans-serif">' + "".join(b) + "</svg>")
print(OUT, OUT.stat().st_size)
