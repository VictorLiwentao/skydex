"""Figures from the attached tables. Usage: python3 make_figures_coupling.py [OUT_DIR]"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from coupling_law import coupling

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "axes.edgecolor": "#bbbbbb", "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left", "axes.titlesize": 12.5, "axes.titleweight": "bold"})
S, K, P = (pd.read_csv(HERE / f"{n}.csv") for n in ("coupling_stars", "second_team", "metal_poor"))
T = S[S.half == "test"]


def dress(ax, **k):
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)
    ax.set(**k)


fig, (a, c) = plt.subplots(1, 2, figsize=(12, 4.9), dpi=130, gridspec_kw=dict(wspace=0.24))
g = np.linspace(66, 92, 100)
for lo, hi, z, col, mk, lab in ((-1.2, -0.2, -0.35, BLUE, "o", "metal poor, below 0.6 of the Sun"), (-0.2, 0.1, -0.04, AQUA, "s", "in between"), (0.1, 0.6, 0.2, ORANGE, "D", "metal rich, above 1.3 times the Sun")):
    q = T[T.MH.between(lo, hi, inclusive="left")]
    a.plot(q.DPi1, q.q, mk, ms=4.5, color=col, alpha=0.5, mew=0)
    a.plot(g, coupling(g, z), color="white", lw=4.5)
    a.plot(g, coupling(g, z), color=col, lw=2.3, marker=mk, markevery=[-1], ms=6, label=lab)
dress(a, xlabel="step between the notes of the core, ΔΠ₁ (seconds)", ylabel="coupling factor q", title="515 stars kept aside, and the law", xlim=(65.5, 93), ylim=(0.085, 0.215))
a.legend(frameon=False, fontsize=9.5, loc="upper left")
c.plot([0.08, 0.4], [0.08, 0.4], color=INK, lw=1.3)
c.errorbar(coupling(K.DPi1, K.MH), K.q, K.e_q, fmt="D", ms=4, color=ORANGE, ecolor="#f4723040", mew=0, alpha=0.6, label="199 stars, second team")
c.plot(coupling(T.DPi1, T.MH), T.q, "o", ms=4, color=BLUE, alpha=0.5, mew=0, label="515 stars kept aside")
c.errorbar(coupling(P.DPi1, P.MH), P.q, P.e_q, fmt="s", ms=8, color=AQUA, mec="white", mew=1, label="6 very metal-poor stars")
c.annotate("KIC 8144907, 1/500\nof the Sun's metal", (0.382, 0.309), (-8, -42), textcoords="offset points", ha="center", color=SOFT, fontsize=10)
c.annotate("KIC 4671239", (0.244, 0.291), (0, 28), textcoords="offset points", ha="center", color=SOFT, fontsize=10)
dress(c, xlabel="q from the law", ylabel="measured q", title="Law against measurement", xlim=(0.08, 0.42), ylim=(0.06, 0.4))
c.legend(frameon=False, fontsize=9.5, loc="upper left")
fig.savefig(OUT / "coupling_tests.webp", bbox_inches="tight", pil_kwargs=dict(quality=86))

fig, (a, c) = plt.subplots(1, 2, figsize=(12, 4.6), dpi=130, gridspec_kw=dict(wspace=0.26))
F = pd.read_csv(HERE / "pysr_front_coupling.csv")
F = F[F.run < 2].groupby("complexity").score.min().cummin()
a.plot(F.index, F, "-o", color=BLUE, lw=2, ms=8, mec="white", mew=1.5)
a.annotate("this law", (7, F[7]), (4, 12), textcoords="offset points", weight="bold")
dress(a, xlabel="length of the formula (PySR complexity)", ylabel="misfit score", title="What the search found", ylim=(0, 2.1))
e = 100 * (T.q / coupling(T.DPi1, T.MH) - 1)
k = e.abs() < 15
b = pd.cut(T.M[k], [0.9, 1.05, 1.15, 1.25, 1.35, 1.45, 1.6])
s = e[k].groupby(b, observed=True).agg(["median", "size", "std"])
c.plot(T.M[k], e[k], "o", ms=4, color="#8b93a1", alpha=0.35, mew=0)
c.errorbar(T.M[k].groupby(b, observed=True).median(), s["median"], 1.25 * s["std"] / np.sqrt(s["size"]), fmt="o", ms=8, color=BLUE, mec="white", mew=1.2, lw=1.6, label="median")
c.axhline(0, color=INK, lw=1.2)
dress(c, xlabel="mass of the star (Suns)", ylabel="measured minus law (%)", title="What is left depends a little on mass", xlim=(0.9, 1.6), ylim=(-15, 15))
c.legend(frameon=False, fontsize=9.5, loc="upper right")
fig.savefig(OUT / "search_and_mass.webp", bbox_inches="tight", pil_kwargs=dict(quality=86))
