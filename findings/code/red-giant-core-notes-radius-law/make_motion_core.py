"""Writes core_notes.svg: a red giant grows while the notes of its core move closer together."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from core_law import tick

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "core_notes.svg"
W, H, SEC = 1080, 640, 14
SOFT, FAINT, WHITE, BLUE, GOLD = "#a9aeb8", "#343840", "#efefef", "#6aabf1", "#ffc861"
LOOP = f'dur="{SEC}s" repeatCount="indefinite"'
text = lambda x, y, s, size, fill=SOFT, w=400, a="middle": f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{a}">{s}</text>'
# The star grows from 4 to 8 Suns in 10 s, rests, and shrinks back quickly.
clock = np.r_[0, 0.04, np.linspace(0.04, 0.78, 25)[1:], 0.92, 1]
size = np.r_[4, 4, np.linspace(4, 8, 25)[1:], 8, 4]
KEYS = ";".join(f"{t:.4f}" for t in clock)
move = lambda name, v, d=1: f'<animate attributeName="{name}" values="{";".join(f"{x:.{d}f}" for x in v)}" keyTimes="{KEYS}" {LOOP}/>'
rng = np.random.default_rng(8)
b = [
    f'<rect width="{W}" height="{H}" fill="#101216"/>',
    '<defs><radialGradient id="s" cx=".5" cy=".5"><stop offset="0" stop-color="#ffd9a0"/><stop offset=".55" stop-color="#f08a3c"/><stop offset="1" stop-color="#b8431f"/></radialGradient>'
    '<radialGradient id="c"><stop offset="0" stop-color="#fff"/><stop offset=".35" stop-color="#bfe0ff"/><stop offset="1" stop-color="#6aabf1" stop-opacity="0"/></radialGradient></defs>',
]
b += [f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fff" opacity="{o:.2f}"/>' for x, y, r, o in zip(rng.uniform(0, 500, 50), rng.uniform(90, 420, 50), rng.uniform(0.4, 1.2, 50), rng.uniform(0.15, 0.55, 50))]
b.append(text(24, 40, "As a red giant swells, the notes of its core", 20, WHITE, 600, "start") + text(24, 64, "move closer together. Its radius tells how close.", 20, WHITE, 600, "start"))
CX, CY, SCALE = 262, 254, 19
b.append(f'<circle cx="{CX}" cy="{CY}" r="{4 * SCALE}" fill="url(#s)">{move("r", size * SCALE)}</circle>')
for k in range(3):  # waves leaving the core
    b.append(f'<circle cx="{CX}" cy="{CY}" r="6" fill="none" stroke="#dff0ff" stroke-width="1.6"><animate attributeName="r" values="6;44" dur="2.4s" begin="{0.8 * k:.1f}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".9;0" dur="2.4s" begin="{0.8 * k:.1f}s" repeatCount="indefinite"/></circle>')
b.append(f'<circle cx="{CX}" cy="{CY}" r="17" fill="url(#c)"/>')
# The comb: periods of the core's waves, evenly spaced by the law's value.
LX, LY, NOTES = 262, 496, 7
for k in range(-(NOTES // 2), NOTES // 2 + 1):
    x = LX + k * tick(size) * 0.72
    b.append(f'<line x1="{x[0]:.1f}" x2="{x[0]:.1f}" y1="{LY - 22}" y2="{LY + 22}" stroke="{BLUE}" stroke-width="5" stroke-linecap="round">{move("x1", x)}{move("x2", x)}</line>')
x = LX + tick(size) * 0.72
b.append(f'<path d="M{LX} {LY + 36}H{x[0]:.1f}" stroke="{GOLD}" stroke-width="3"><animate attributeName="d" values="{";".join(f"M{LX} {LY + 36}H{v:.1f}" for v in x)}" keyTimes="{KEYS}" {LOOP}/></path>')
b.append(text(LX, LY + 84, "Each bar is a note of the core, placed by its period.", 15) + text(LX, LY + 104, "In any one star the steps are equal.", 15))
# Changing read-outs, one per whole step of the radius.
edges = [0, *[float(np.interp(r, size[1:27], clock[1:27])) for r in (4.5, 5.5, 6.5, 7.5)], 0.93, 1]
for i, r in enumerate((4, 5, 6, 7, 8)):
    v = ["0"] * 6
    v[i] = "1"
    v[5] = "1" if i == 0 else "0"
    b.append(f'<g opacity="{1 if i == 0 else 0}"><animate attributeName="opacity" calcMode="discrete" values="{";".join(v)};{v[5]}" keyTimes="{";".join(f"{t:.4f}" for t in edges)}" {LOOP}/>' + text(CX, 440, f"{r} times the Sun's radius", 17, WHITE, 600) + text(LX, LY + 58, f"step: {tick(r):.0f} seconds", 17, GOLD, 600) + "</g>")
# The chart.
X0, X1, Y0, Y1 = 610, 1050, 100, 556
px = lambda r: X0 + (X1 - X0) * (np.asarray(r) - 3.8) / 4.6
py = lambda p: Y1 - (Y1 - Y0) * (np.asarray(p) - 64) / 30
for v in (65, 70, 75, 80, 85, 90):
    b += [f'<line x1="{X0}" x2="{X1}" y1="{py(v):.1f}" y2="{py(v):.1f}" stroke="{FAINT}"/>', text(X0 - 10, py(v) + 5, v, 15, a="end")]
b += [text(px(v), Y1 + 24, v, 15) for v in (4, 5, 6, 7, 8)]
b += [text((X0 + X1) / 2, Y1 + 48, "radius of the star (Suns)", 15), text(X0 - 34, 78, "step between the notes (seconds)", 15, a="start")]
s = pd.read_csv(HERE / "stars.csv").query("half == 'test'")
s = s[s.DPi1.between(64.5, 93.5) & s.R.between(3.85, 8.35)]
b.append(f'<path d="{"".join(f"M{x:.0f} {y:.0f}h0" for x, y in zip(px(s.R), py(s.DPi1)))}" stroke="{BLUE}" stroke-width="6" stroke-linecap="round" opacity=".5"/>')
g = np.linspace(3.9, 8.3, 60)
b.append(f'<path d="M{" ".join(f"{x:.1f},{y:.1f}" for x, y in zip(px(g), py(tick(g))))}" fill="none" stroke="{GOLD}" stroke-width="3"/>')
b.append(text(X1, 150, "49 + 162 / radius", 22, GOLD, 600, "end") + f'<circle cx="{X1 - 238}" cy="172" r="4.5" fill="{BLUE}"/>' + text(X1, 177, "515 stars the law had not seen", 15, a="end"))
b.append(f'<circle cx="{px(4):.1f}" cy="{py(tick(4)):.1f}" r="11" fill="none" stroke="{WHITE}" stroke-width="3.5">{move("cx", px(size))}{move("cy", py(tick(size)))}</circle>')
OUT.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,Segoe UI,Helvetica,Arial,sans-serif">' + "".join(b) + "</svg>")
print(OUT, OUT.stat().st_size)
