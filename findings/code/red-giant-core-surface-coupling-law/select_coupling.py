"""Builds coupling_stars.csv, second_team.csv, larger_giants.csv and extra_stars.csv from the public tables.

Usage: python3 select_coupling.py DIR [OUT_DIR]
DIR holds li.csv (Li et al. 2024, zenodo.org/records/13207485, table with ';'), apokasc3.csv
(VizieR J/ApJS/276/69 table4, comma separated), kz.tsv (VizieR J/ApJ/954/152 table1) and
mo.tsv (VizieR J/A+A/600/A1), the last two as given by the asu-tsv service.
metal_poor.csv is typed from Table 2 of Kuszlewicz et al. (2023).
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR, HERE = Path(sys.argv[1]), Path(__file__).resolve().parent
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE


def vizier(name):
    rows = [t.split("\t") for t in open(DIR / name).read().split("\n") if t and t[0] != "#"]
    return pd.DataFrame(rows[3:], columns=rows[0]).apply(pd.to_numeric, errors="coerce")


A = pd.read_csv(DIR / "apokasc3.csv").drop_duplicates("KIC")
A["MH"] = A["[Fe/H]"] + np.log10(0.694 * 10 ** A["[a/Fe]"] + 0.306)
A = A.rename(columns={"Mass": "M", "Radius": "R", "Numax": "numax", "Teff": "teff"})
L = pd.read_csv(DIR / "li.csv", sep=";").replace([9999, 99999, -9999], np.nan)
L = L.rename(columns={"delta_Pi": "DPi1", "delta_nu": "Dnu"})
L = L[L.e_delta_Pi < 0.3]
s = L.drop(columns="numax").merge(A[["KIC", "M", "R", "teff", "numax", "MH"]], on="KIC")
s = s[(s.M < 1.6) & s.MH.notna() & s.q.gt(0)]
s["half"] = np.where(s.KIC % 2 == 0, "search", "test")
s[["KIC", "half", "DPi1", "q", "e_q", "Dnu", "M", "R", "teff", "numax", "MH"]].round(5).to_csv(OUT / "coupling_stars.csv", index=False)
full = pd.read_csv(DIR / "li.csv", sep=";")
K = vizier("kz.tsv").rename(columns={"[M/H]": "MH", "Mass": "M"})
K = K.merge(full[["KIC", "delta_nu"]], on="KIC", how="left").merge(A[["KIC", "DNu"]], on="KIC", how="left")
K["Dnu"] = K.delta_nu.fillna(K.DNu)
K["e_q"] = (K.e_q + K.E_q) / 2
k = K[~K.KIC.isin(s.KIC[s.half == "search"]) & K.MH.notna() & (K.M < 1.6) & (K.e_q / K.q < 0.12) & K.Dnu.notna()]
k[["KIC", "DPi1", "q", "e_q", "Dnu", "M", "MH"]].round(5).to_csv(OUT / "second_team.csv", index=False)
V = vizier("mo.tsv").drop(columns="Mass").merge(A[["KIC", "EvolSt", "M", "MH"]], on="KIC")
v = V[(V.DPi1 < 78) & (V.Dnu < 8) & ~V.KIC.isin(full.KIC) & (V.EvolSt == "RGB") & (V.M < 1.6) & V.MH.notna() & (V.q > 0)]
v[["KIC", "DPi1", "q", "e_q", "Dnu", "M", "MH"]].round(5).to_csv(OUT / "larger_giants.csv", index=False)
x = L[(L.KIC % 2 == 1) & ~L.KIC.isin(A.KIC[A.M.notna()]) & (L.mass < 1.6) & L["Fe/H"].notna()].rename(columns={"Fe/H": "FeH"})
x[["KIC", "DPi1", "q", "e_q", "Dnu", "mass", "FeH"]].round(5).to_csv(OUT / "extra_stars.csv", index=False)
print(s.half.value_counts().to_dict(), len(k), len(v), len(x))
