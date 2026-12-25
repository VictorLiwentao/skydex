"""Checks behind the KIC 7505473 companion claim. Needs numpy; the Kepler part also needs astropy and a network.
Run from anywhere:  python3 check_companion.py [--kepler]"""
import csv, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STAR = dict(ra=283.413932, dec=43.162975, epoch=2017.5, pmra=-34.984, pmdec=-77.862, plx=24.847 + 0.053)  # Gaia DR4, bias-corrected
DWARF = dict(ra=283.415779, dec=43.169813, epoch=2026.77)
MAG = dict(J=(17.733, 0.041), K=(18.150, 0.228), W1=(17.211, 0.049), W2=(15.774, 0.039))  # UHS (Vega), CatWISE2020


def rows(name):
    with open(os.path.join(HERE, name)) as f:
        return list(csv.DictReader(l for l in f if not l.startswith("#")))


# 1. Motion of the faint object
p = rows("positions.csv")
t, e, n, s = (np.array([float(r[k]) for r in p]) for k in ("epoch", "east", "north", "error"))
A, w = np.c_[np.ones_like(t), t - 2020], 1 / s**2
cov = np.linalg.inv((A * w[:, None]).T @ A)
pe, pn = (1e3 * (cov @ (A * w[:, None]).T @ v)[1] for v in (e, n))
err = 1e3 * np.sqrt(cov[1, 1])
print(f"motion of the faint object  {pe:.1f}, {pn:.1f} +- {err:.1f} mas/yr")
print(f"motion of the star          {STAR['pmra']:.1f}, {STAR['pmdec']:.1f}")
chi = ((pe - STAR["pmra"]) ** 2 + (pn - STAR["pmdec"]) ** 2) / err**2
print(f"difference: chi-square {chi:.1f} for 2 axes; standing still would give {(pe**2 + pn**2) / err**2:.0f}")

# 2. Separation
dt = DWARF["epoch"] - STAR["epoch"]
cd = np.cos(np.radians(STAR["dec"]))
dx = (DWARF["ra"] - STAR["ra"]) * cd * 3600 - STAR["pmra"] * dt / 1e3
dy = (DWARF["dec"] - STAR["dec"]) * 3600 - STAR["pmdec"] * dt / 1e3
D = 1000 / STAR["plx"]
print(f"separation {np.hypot(dx, dy):.1f} arcsec = {np.hypot(dx, dy) * D:.0f} au at {D:.1f} pc")

# 3. Chance match: stars at 24 to 77 pc in the field (GCNS), motion within 8 mas/yr, within 26 arcsec
g = rows("nearby_stars.csv")
v = np.array([[float(r[k]) for k in ("parallax", "parallax_error", "pmra", "pmdec")] for r in g])
k = (v[:, 0] > 13) & (v[:, 0] < 42) & (v[:, 0] > 10 * v[:, 1])
near = (np.hypot(v[k, 2] - pe, v[k, 3] - pn) < 20).sum() * (8 / 20) ** 2
area = 24.5 * np.cos(np.radians(44.5)) * 17
print(f"chance matches expected per dwarf: {near / area * np.pi * (26 / 3600) ** 2:.1e}")

# 4. Type from brightness at the star's distance
mu = 5 * np.log10(D / 10)
k_ = [{q: float(r[q]) if r[q] else np.nan for q in ("spt", "J", "K", "W1", "W2", "dist_pc")} for r in rows("known_dwarfs.csv")]
K = {q: np.array([r[q] for r in k_]) for q in k_[0]}
m = 5 * np.log10(K["dist_pc"] / 10)
obs = [MAG["J"][0] - mu, MAG["W2"][0] - mu, MAG["W1"][0] - MAG["W2"][0], MAG["J"][0] - MAG["K"][0]]
print("M_J %.2f  M_W2 %.2f  W1-W2 %.2f  J-K %.2f" % tuple(obs))
print("type   n   M_J  M_W2  W1-W2  J-K   (medians of known dwarfs within 60 pc)")
for x in range(10, 19):
    q = abs(K["spt"] - x) <= 0.5
    print("T%d  %3d  %s" % (x - 10, q.sum(), "  ".join("%5.2f" % np.nanmedian(u[q]) for u in (K["J"] - m, K["W2"] - m, K["W1"] - K["W2"], K["J"] - K["K"]))))

# 5. Two spin periods in the Kepler light curve
if "--kepler" in sys.argv:
    from astropy.io import fits
    from astropy.timeseries import LombScargle
    from scipy.ndimage import median_filter
    base = "https://archive.stsci.edu/missions/kepler/lightcurves/0075/007505473/kplr007505473-%s_llc.fits"
    T, F = [], []
    for q in ("2012277125453", "2013011073258", "2013098041711", "2013131215648"):
        d = fits.getdata(base % q, 1)
        ok = (d["SAP_QUALITY"] == 0) & np.isfinite(d["PDCSAP_FLUX"])
        T.append(d["TIME"][ok]); F.append(d["PDCSAP_FLUX"][ok] / np.median(d["PDCSAP_FLUX"][ok]))
    t, y = np.concatenate(T).astype(float), np.concatenate(F).astype(float)
    print("largest flare: %.1f times the normal brightness (30-minute average)" % y.max())
    r = y - median_filter(y, 97)
    ok = abs(r) < 3 * 1.4826 * np.median(abs(r))
    t, r = t[ok], r[ok]
    f = np.linspace(1.5, 24, 300000)
    for i in range(2):
        L = LombScargle(t, r)
        b = f[L.power(f).argmax()]
        fine = np.linspace(b - 0.003, b + 0.003, 3001)
        b = fine[L.power(fine).argmax()]
        L2 = LombScargle(t, r, nterms=2)
        print("period %.5f d, strength %.2f" % (1 / b, L.power(b)))
        r = r - L2.model(t, b)
