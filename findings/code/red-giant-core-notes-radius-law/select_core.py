"""Builds stars.csv, larger_giants.csv, extra_gaia.csv and model_points.csv from the public tables.

Usage: python3 select_core.py DIR
DIR holds li.csv (Li et al. 2024, zenodo.org/records/13207485, table with ';'), apokasc3.csv
(VizieR J/ApJS/276/69 table4, comma separated), vrard.csv (VizieR J/A+A/588/A87, comma separated)
and mist/<feh>/*.track.eep (MIST v1.2, v/vcrit = 0, [Fe/H] m0.50, m0.25, p0.00, p0.25).
"""

import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR, HERE = Path(sys.argv[1]), Path(__file__).resolve().parent
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE
A = pd.read_csv(DIR / "apokasc3.csv").drop_duplicates("KIC")
A["R_gaia"] = 1 / A.InvRGaia.where(A.InvRGaia > 0)
A["eR_gaia"] = A.e_InvRGaia / A.InvRGaia
A = A.rename(columns={"Teff": "teff", "[Fe/H]": "feh"})[["KIC", "EvolSt", "Mass", "Radius", "teff", "feh", "R_gaia", "eR_gaia"]]
L = pd.read_csv(DIR / "li.csv", sep=";").replace([9999, 99999, -9999], np.nan)
D = L.merge(A, on="KIC", how="left")
good = D[(D.e_delta_Pi < 0.3) & D.feh.notna() & (D.Mass < 1.6)].copy()
good["half"] = np.where(good.KIC % 2 == 0, "search", "test")
good["L"] = good.Radius**2 * (good.teff / 5772) ** 4
cols = {"KIC": "KIC", "half": "half", "Radius": "R", "Mass": "M", "feh": "feh", "teff": "teff", "L": "L", "delta_nu": "Dnu", "numax": "numax", "delta_Pi": "DPi1", "e_delta_Pi": "e_DPi1", "R_gaia": "R_gaia", "eR_gaia": "eR_gaia"}
good.rename(columns=cols)[list(cols.values())].round(5).to_csv(OUT / "stars.csv", index=False)
V = pd.read_csv(DIR / "vrard.csv").merge(A, on="KIC")
v = V[~V.KIC.isin(L.KIC) & (V.Status == 0) & (V.Alias == 0) & (V.Measure == 2) & (V.Dnu < 8) & (V.EvolSt == "RGB") & (V.Mass < 1.6) & V.feh.notna() & (V.DPi1 < 130)].copy()
v["L"] = v.Radius**2 * (v.teff / 5772) ** 4
v = v.drop(columns="M").rename(columns={"Radius": "R", "Mass": "M"})
v[["KIC", "R", "M", "feh", "teff", "L", "Dnu", "DPi1", "e_DPi1", "R_gaia", "eR_gaia"]].round(5).to_csv(OUT / "larger_giants.csv", index=False)
x = D[D.Mass.isna() & (D.mass < 1.6) & (D.e_delta_Pi < 0.3) & (D.e_Lum < 0.025) & (D.ruwe < 1.2)].copy()
x["R_lum"] = 10 ** (x.Lum / 2) * (x.Teff / 5772) ** -2
x = x.drop(columns="teff").rename(columns={"mass": "M_li", "radius": "R_li", "delta_nu": "Dnu", "delta_Pi": "DPi1", "Lum": "logL", "e_Lum": "e_logL", "Teff": "teff"})
x[["KIC", "R_lum", "R_li", "M_li", "teff", "logL", "e_logL", "Dnu", "numax", "DPi1"]].round(5).to_csv(OUT / "extra_gaia.csv", index=False)
rows = []
for name, feh in {"m0.50": -0.5, "m0.25": -0.25, "p0.00": 0.0, "p0.25": 0.25}.items():
    for f in sorted(glob.glob(str(DIR / "mist" / name / "*M.track.eep"))):
        head = [t for t in open(f).read(20000).split("\n")[:15] if t.startswith("#")][-1].split()[1:]
        d = np.loadtxt(f)
        c = lambda n: d[:, head.index(n)]
        r = 10 ** c("log_R")
        k = (c("phase") == 2) & (r > 3.8) & (r < 13.5)
        if d[0, head.index("star_mass")] < 1.61 and round(d[0, head.index("star_mass")] * 100) % 10 == 0:
            rows += [(feh, round(d[0, head.index("star_mass")], 2), a, b, h) for a, b, h in zip(r[k], c("delta_Pg")[k], c("he_core_mass")[k])]
pd.DataFrame(rows, columns=["feh", "M", "R", "DPi1", "core_mass"]).round(5).to_csv(OUT / "model_points.csv", index=False)
print(good.half.value_counts().to_dict(), len(v), len(x), len(rows))
