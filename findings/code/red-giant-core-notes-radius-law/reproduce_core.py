"""Fits, frozen tests and controls for the core tick law, from the attached tables (about a minute).

Usage: python3 reproduce_core.py [OUT_DIR]   (writes results_core.json)
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from core_law import FORMS, fit, mad, stats, tick
from scipy.interpolate import LinearNDInterpolator

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
S, V, X, G = (pd.read_csv(HERE / f"{n}.csv") for n in ("stars", "larger_giants", "extra_gaia", "model_points"))
FROZEN = json.load(open(HERE / "frozen_constants.json"))
train, test = S[S.half == "search"], S[S.half == "test"].reset_index(drop=True)
gaia = test[test.eR_gaia < 0.03]
out = {}


def pack(d, radius="R"):
    return dict(R=d[radius].values, M=d.M.values, D=d.Dnu.values, L=d[radius].values ** 2 * (d.teff.values / 5772) ** 4, z=d.feh.values, y=d.DPi1.values)


def table(name, q):
    print(name)
    out[name] = {k: stats(q["y"], f(q, FROZEN[k])) for k, (f, _) in FORMS.items()}
    for k, s in out[name].items():
        print(f"   {k:22s}", s)


def resample(q, seed):
    i = np.random.default_rng(seed).integers(0, len(q["y"]), len(q["y"]))
    return {k: a[i] for k, a in q.items()}


q = pack(train)
print("refit on the search half against the frozen constants")
out["constants"] = {}
for k, (f, start) in FORMS.items():
    x, _ = fit(q, f, start)
    out["constants"][k] = dict(refit=x.round(4).tolist(), frozen=np.round(FROZEN[k], 4).tolist())
    if k in ("a + b/R", "a + b/R + c z", "A R^b M^c"):
        out["constants"][k]["error"] = np.std([fit(resample(q, s), f, x)[0] for s in range(25)], axis=0).round(4).tolist()
    print("  ", k, out["constants"][k])
table("search half", q)
table("T1 other half", pack(test))
table("T2 other half, Gaia radii", pack(gaia, "R_gaia"))
table("T3 larger giants", pack(V))

# How sure is the gain over the published cubic in Dnu? Resample the test stars.
for name, d in (("T1", pack(test)), ("T2", pack(gaia, "R_gaia"))):
    diff = []
    for s in range(1000):
        b = resample(d, s)
        diff.append(100 * (mad(b["y"] / FORMS["cubic in Dnu"][0](b, FROZEN["cubic in Dnu"])) - mad(b["y"] / tick(b["R"]))))
    out[f"{name} scatter of cubic minus law"] = dict(mean=round(np.mean(diff), 2), low=round(np.quantile(diff, 0.025), 2), high=round(np.quantile(diff, 0.975), 2))
    print(name, "cubic minus law, scatter in percent", out[f"{name} scatter of cubic minus law"])

q = pack(test)
x, _ = fit(q, *FORMS["A R^b M^c"])
err = np.std([fit(resample(q, s), FORMS["A R^b M^c"][0], x)[0] for s in range(25)], axis=0)
out["T4 mass exponent"] = [round(x[2], 4), round(err[2], 4)]
out["refit on the other half"] = fit(q, *FORMS["a + b/R"])[0].round(2).tolist()
out["refit on the other half, Gaia radii"] = fit(pack(gaia, "R_gaia"), *FORMS["a + b/R"])[0].round(2).tolist()

# Control: swap radii among 12 neighbours in Dnu.
order = test.sort_values("Dnu").reset_index(drop=True)
rng = np.random.default_rng(0)
out["radii shuffled among neighbours in Dnu"] = round(np.mean([stats(order.DPi1.values, tick(order.groupby(order.index // 12).R.transform(lambda s: rng.permutation(s.values))))["scatter"] for _ in range(50)]), 2)
# Control: which mix of mass and radius works best? Scatter of (M^a R)^b on the other half.
scan = {}
for a in (-1, -0.5, -1 / 3, -0.2, -0.1, 0, 0.1, 0.2, 1 / 3, 0.5):
    f = lambda q, p, a=a: p[0] * (q["M"] ** a * q["R"] / 6) ** p[1]
    p, _ = fit(q, f, [76.3, -0.38])
    scan[round(a, 2)] = stats(q["y"], f(q, p))["scatter"]
out["scatter for (M^a R)^b"] = scan

# Not in the plan: 435 further stars with a radius from Gaia's luminosity.
out["extra stars, Gaia luminosity radii"] = stats(X.DPi1.values, tick(X.R_lum.values))
out["extra stars, uncorrected seismic radii"] = stats(X.DPi1.values, tick(X.R_li.values))

# Not in the plan: MIST stellar models, thinned to equal steps in radius on the way up.
idx = []
for _, s in G[G.M < 1.45].groupby(["feh", "M"]):
    s = s.sort_values("core_mass", kind="stable")
    for r in np.linspace(4, 8, 12):
        j = (s.R - r).abs().idxmin()
        if abs(s.R[j] / r - 1) < 0.03:
            idx.append(j)
m = G.loc[idx]
out["models 4 to 8 Suns, law not refitted"] = stats(m.DPi1.values, tick(m.R.values))
out["models, with iron term"] = stats(m.DPi1.values, tick(m.R.values, m.feh.values))
out["models refitted"] = fit(dict(R=m.R.values, z=m.feh.values, y=m.DPi1.values), *FORMS["a + b/R + c z"])[0].round(2).tolist()

# Not in the plan: is the failure at large radii the red giant bump?
bump = []
for (z, mass), s in G.groupby(["feh", "M"]):
    r = s.sort_values("core_mass", kind="stable").R.values
    back = np.where(np.diff(r) < 0)[0]
    if len(back):
        bump.append((mass, z, r[back[0]]))
bump = np.array(bump)
where = LinearNDInterpolator(bump[:, :2], bump[:, 2])
for name, d in (("larger giants", V), ("other half", test)):
    e = 100 * (d.DPi1 / tick(d.R) - 1)
    x_ = d.R / where(d.M.clip(0.9, 1.6), d.feh.clip(-0.5, 0.25))
    cut = pd.cut(x_, [0, 0.6, 0.7, 0.8, 0.9, 2])
    out[f"{name} by radius / bump radius in models"] = {str(k): dict(n=len(g), median=round(g.median(), 2), below_5=int((g < -5).sum()), above_5=int((g > 5).sum())) for k, g in e.groupby(cut, observed=True)}
e = 100 * (V.DPi1 / tick(V.R) - 1)
out["larger giants, all"] = dict(below_5=int((e < -5).sum()), above_5=int((e > 5).sum()), median_of_low=round(e[e < -5].median(), 2))
# Red giants in eclipsing pairs, values from single papers, not the catalogues named in the plan (T6 could not be run).
PAIRS = {"KIC 8129189": (4.296, 85.0), "KIC 9970396": (8.0, 68.98), "KIC 8430105": (7.475, 111.7)}
out["eclipsing pairs, measured and law"] = {k: [r, p, round(float(tick(r)), 1)] for k, (r, p) in PAIRS.items()}
for k in list(out)[5:]:
    print(k, json.dumps(out[k]))
(OUT / "results_core.json").write_text(json.dumps(out, indent=1))
