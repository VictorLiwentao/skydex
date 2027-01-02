"""Figures from the attached tables. Usage: python3 make_figures_core.py [OUT_DIR]"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from core_law import mad, tick

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "axes.edgecolor": "#bbbbbb", "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left", "axes.titlesize": 12.5, "axes.titleweight": "bold"})
S, V, G = pd.read_csv(HERE / "stars.csv"), pd.read_csv(HERE / "larger_giants.csv"), pd.read_csv(HERE / "model_points.csv")
T = S[S.half == "test"]


def dress(ax, **k):
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)
    ax.set(**k)


fig, (a, c) = plt.subplots(1, 2, figsize=(12, 4.9), dpi=130, gridspec_kw=dict(wspace=0.24))
g = np.linspace(3.9, 10.2, 200)
a.plot(T.R, T.DPi1, "o", ms=4.5, color=BLUE, alpha=0.55, mew=0, label="515 stars kept aside")
a.plot(V.R, V.DPi1, "D", ms=4.5, color=ORANGE, alpha=0.6, mew=0, label="149 larger giants, older catalogue")
for m, dash in ((1.0, (0, (5, 2))), (1.2, (0, (1, 1.5)))):
    s = G[(G.feh == 0) & (G.M == m)].sort_values("core_mass", kind="stable")
    s = s[s.R < 10.2]
    a.plot(s.R, s.DPi1, color=AQUA, lw=1.9, ls=dash, label=f"computer model, mass {m:.1f} Suns")
a.plot(g, tick(g), color="white", lw=5)
a.plot(g, tick(g), color=INK, lw=2.2, label="law: 49.1 + 162.4 / R")
dress(a, xlabel="radius R (Suns)", ylabel="period spacing of the core (seconds)", title="The law and the stars it had not seen", xlim=(3.8, 10.2), ylim=(56, 98))
a.legend(frameon=False, fontsize=9.5, loc="upper right")
c.axhspan(-1, 1, color="#f1f1f1", lw=0)
c.axhline(0, color=INK, lw=1.3)
for d, col, mk in ((T, BLUE, "o"), (V, ORANGE, "D")):
    c.plot(d.R, 100 * (d.DPi1 / tick(d.R) - 1), mk, ms=4.5, color=col, alpha=0.55, mew=0)
dress(c, xlabel="radius R (Suns)", ylabel="measured minus law (%)", title="Where it misses", xlim=(3.8, 10.2), ylim=(-16, 16))
fig.savefig(OUT / "law_and_misses.webp", bbox_inches="tight", pil_kwargs=dict(quality=86))

fig, (a, c) = plt.subplots(1, 2, figsize=(12, 4.6), dpi=130, gridspec_kw=dict(wspace=0.42))
F = pd.read_csv(HERE / "pysr_front_core.csv").groupby("complexity").score.min().cummin()
a.plot(F.index, F, "-o", color=BLUE, lw=2, ms=8, mec="white", mew=1.5)
a.annotate("this law", (5, F[5]), (6, 12), textcoords="offset points", weight="bold")
a.annotate("with iron", (9, F[9]), (0, -20), textcoords="offset points", weight="bold", ha="center")
dress(a, xlabel="length of the formula (PySR complexity)", ylabel="misfit score", title="What the search found", ylim=(0, 4))
e = 100 * (T.DPi1 / tick(T.R) - 1)
k = e.abs() < 5
cut = pd.cut(T.feh, [-1.2, -0.5, -0.35, -0.2, -0.1, 0, 0.1, 0.2, 0.45])
s = e[k].groupby(cut[k], observed=True).agg(["median", "size", mad])
x = T.feh[k].groupby(cut[k], observed=True).median()
c.plot(T.feh[k], e[k], "o", ms=4, color="#8b93a1", alpha=0.35, mew=0)
c.errorbar(x, s["median"], 1.25 * s["mad"] / np.sqrt(s["size"]), fmt="o", color=BLUE, ms=8, mec="white", mew=1.2, lw=1.6, label="median")
h = np.linspace(-1, 0.45, 50)
c.plot(h, 100 * (tick(5.7, h) / tick(5.7) - 1), color=ORANGE, lw=2.2, label="iron term found in the other half")
c.axhline(0, color=INK, lw=1)
dress(c, xlabel="iron abundance [Fe/H]", ylabel="measured minus law without iron (%)", title="Iron explains part of the scatter", xlim=(-1, 0.47), ylim=(-5, 5))
c.legend(frameon=False, fontsize=9.5, loc="lower right")
fig.savefig(OUT / "search_and_iron.webp", bbox_inches="tight", pil_kwargs=dict(quality=88))
