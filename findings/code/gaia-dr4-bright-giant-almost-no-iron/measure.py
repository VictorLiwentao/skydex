"""Measures the two strongest calcium lines in the Gaia spectra of spectra.csv (numpy only, MIT licence)."""
import csv, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.reader(open(os.path.join(here, "spectra.csv"))))
names, d = rows[0][1:], np.array(rows[1:], float)
wl = d[:, 0]
for n, f in zip(names, d[:, 1:].T):
    out = []
    for line in (854.444, 866.452):                       # vacuum wavelengths [nm]
        near = abs(wl - line) < 1.0; core = abs(wl - line) < 0.25; side = near & (abs(wl - line) > 0.4)
        level = np.median(f[side]); noise = np.std(f[side])/level
        out.append((np.sum(1 - f[core]/level)*0.25, noise*0.25*np.sqrt(core.sum())))   # width [angstrom]
    print(f"{n:20s} calcium lines: " + "  ".join(f"{w:.2f} +/- {e:.2f} A" for w, e in out) + f"   together {sum(w for w, _ in out):.2f}")
