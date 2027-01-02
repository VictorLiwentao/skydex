"""Coordinate conventions, Gaia propagation and local plate solutions."""

from functools import lru_cache
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
from astropy.wcs import FITSFixedWarning, WCS
from scipy.optimize import least_squares
from scipy.spatial import cKDTree

# POSS-II plate A26T has a malformed time in the DSS export. We use dates only.
warnings.filterwarnings("ignore", category=FITSFixedWarning)
HERE = Path(__file__).resolve().parent
ORIGIN = (94.25, 22 + 34 / 60)
YEARS = {"A": 1954.890, "B": 1997.026, "C": 1996.775}
DT = YEARS["B"] - YEARS["A"]
PIXSCALE = {"A": 1.70, "B": 1.01, "C": 1.01}
FIELDS = {
    "ne": (94.54, 22.72),
    "north": (94.36, 22.857),
    "east": (94.555, 22.534),
    "west": (94.006, 22.646),
}
PAIRS = [
    ("20180922504329", "20260924502940"),
    ("20180923518982", "20260922509907"),
    ("20181006454572", "20261007463472"),
]
DATES = [d for column in zip(*PAIRS) for d in column]
Y, X = np.mgrid[-338:339, -338:339].astype(float)


def plane(ra, dec):
    """0,0 at reference, east to the right, north up, one arcsec per unit."""
    w = WCS(naxis=2)
    w.wcs.crval = [ra, dec]
    w.wcs.crpix = [1.0, 1.0]
    w.wcs.cdelt = [1.0 / 3600, 1.0 / 3600]
    w.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    return w


CENTER = plane(*ORIGIN)
grid = plane(94.32, 22.55)
CELLS = {}
for i, x in enumerate([-972, -324, 324, 972]):
    for j, y in enumerate([-972, -324, 324, 972]):
        CELLS[f"cell{i}{j}"] = tuple(map(float, grid.all_pix2world(x, y, 0)))
SKY = {**CELLS, **FIELDS}


def projection(d, w):
    """Transform each displacement covector and its scalar reading together.

    The rows of J are the central coordinate changes per local east/north.
    A local normal n corresponds to J^-1 n in the central chart. Normalize
    both n and its projected displacement by the same positive scalar.
    """
    x = d.E.to_numpy()
    y = d.N.to_numpy()

    def central(e, n):
        return np.array(CENTER.all_world2pix(*w.all_pix2world(x + e, y + n, 0), 0)).T

    j = (
        np.stack([central(1.0, 0.0) - central(-1.0, 0.0), central(0.0, 1.0) - central(0.0, -1.0)], axis=1)
        * 0.5
    )
    n = np.linalg.solve(j, d[["nx", "ny"]].to_numpy()[..., None])[..., 0]
    norm = np.linalg.norm(n, axis=1)
    d = d.copy()
    d[["ra", "dec"]] = np.array(w.all_pix2world(x, y, 0)).T
    d[["x", "y"]] = central(0.0, 0.0)
    d[["u", "v"]] = n / norm[:, None]
    d["norm"] = norm
    return d


@lru_cache(maxsize=2)
def catalog(cache):
    return pd.read_csv(cache / "gaia.csv").sort_values("source_id").reset_index(drop=True)


def stars(cache, w, t):
    g = catalog(cache)
    dec = g.dec + g.pmdec.fillna(0.0) * (t - 2017.5) / 3.6e6
    ra = g.ra + g.pmra.fillna(0.0) * (t - 2017.5) / 3.6e6 / np.cos(np.radians(g.dec))
    e, n = w.all_world2pix(ra.to_numpy(), dec.to_numpy(), 0)
    q = g.assign(E=e, N=n)
    q = q[(q.E.abs() < 560) & (q.N.abs() < 560)].copy().reset_index(drop=True)
    xy = q[["E", "N"]].to_numpy()
    q["nearest"] = cKDTree(xy).query(xy, k=2)[0][:, 1]
    return q


def design(x, y):
    return np.stack([np.ones_like(x), y / 320.0, x / 320.0], axis=-1)


def centroid_table(st, image, camera, w, pix, ccd=False):
    """Fit Gaussian plus planar sky to predicted stellar positions on native pixels."""
    m = max(3, int(round(9.0 / pix)))
    v, u = np.mgrid[-m : m + 1, -m : m + 1]
    q = st[
        (st.ruwe < 1.4)
        & (st.nearest > 8)
        & st.phot_g_mean_mag.between(11.5, 18.0, inclusive="neither")
        & (st.pmra_error < 0.5)
        & (st.pmdec_error < 0.5)
    ].copy()
    x, y = camera.all_world2pix(*w.all_pix2world(q.E.to_numpy(), q.N.to_numpy(), 0), 0)
    q["x0"] = x
    q["y0"] = y
    q = q[(x > m + 3) & (y > m + 3) & (x < image.shape[1] - 4 - m) & (y < image.shape[0] - 4 - m)]
    rows = []
    for r in q.itertuples():
        i, j = round(r.x0), round(r.y0)
        stamp = image[v + j, u + i]
        if not np.all(np.isfinite(stamp)):
            continue
        scale = max(np.percentile(stamp, 98) - np.median(stamp), np.std(stamp), 1.0e-6)
        f = (stamp - np.median(stamp)) / scale
        s0 = (1.10 if ccd else 1.55) / pix
        x0, y0 = r.x0 - i, r.y0 - j

        def residual(p):
            a, b, amp, sig, db, dx, dy = p
            model = amp * np.exp(-0.5 * ((u - a) ** 2 + (v - b) ** 2) / sig**2) + db + dx * u + dy * v
            return (model - f).ravel()

        lo = [x0 - 3 / pix, y0 - 3 / pix, 0.0, s0 * 0.45, -4.0, -2.0, -2.0]
        hi = [x0 + 3 / pix, y0 + 3 / pix, 8.0, s0 * 2.3, 4.0, 2.0, 2.0]
        z = least_squares(
            residual,
            [x0, y0, 1.0, s0, 0.0, 0.0, 0.0],
            bounds=(lo, hi),
            loss="soft_l1",
            f_scale=0.22,
            max_nfev=55,
        )
        a, b, amp, sig = z.x[:4]
        rms = np.sqrt(np.mean(z.fun**2))
        cov = np.linalg.pinv(z.jac.T @ z.jac)
        err = pix * rms * np.sqrt((cov[0, 0] + cov[1, 1]) / 2)
        e, n = w.all_world2pix(*camera.all_pix2world(i + a, j + b, 0), 0)
        rows.append(
            dict(
                source_id=r.source_id,
                E=r.E,
                N=r.N,
                G=r.phot_g_mean_mag,
                color=r.bp_rp,
                dE=e - r.E,
                dN=n - r.N,
                quality=amp / rms,
                err=err,
                sigma=sig * pix,
                nearest=r.nearest,
            )
        )
    return pd.DataFrame(rows)


def register(d, train=None, scale=0.08):
    z = d[["dE", "dN"]].to_numpy()
    A = design(d.E.to_numpy(), d.N.to_numpy())
    base = (d.quality > 4.0) & (d.err < 0.35) & (d.nearest > 9) & (d.G > 12.3) & (d.G < 17.6)
    if train is not None:
        base &= train
    keep = base.copy()
    weight = 1.0 / np.hypot(d.err, scale)
    for _ in range(8):
        assert keep.sum() >= 20, "Insufficient stellar calibrators"
        w = weight[keep].to_numpy()[:, None]
        coef = np.linalg.lstsq(A[keep] * w, z[keep] * w, rcond=None)[0]
        residual = z - A @ coef
        distance = np.linalg.norm(residual, axis=1)
        sig = np.median(distance[keep]) / np.sqrt(2 * np.log(2))
        keep = base & (distance < max(3.2 * sig, 0.13))
    return coef, keep, residual


def coords(camera, w, coef):
    offset = design(X, Y) @ coef
    return camera.all_world2pix(*w.all_pix2world(X + offset[..., 0], Y + offset[..., 1], 0), 0)


def held(d):
    """Predict each star with all stars from its 120 arcsec block removed."""
    cell = np.int32(np.floor((d.E + 380) / 120) * 7 + np.floor((d.N + 380) / 120))
    predicted = np.empty((len(d), 2))
    for j in np.unique(cell):
        _, _, res = register(d, train=cell != j)
        predicted[cell == j] = res[cell == j]
    q = d.copy()
    q["errE"], q["errN"] = predicted.T
    return q[
        (q.quality > 5) & (q.err < 0.27) & (q.nearest > 9) & q.G.between(12.3, 17.6, inclusive="neither")
    ]


def stellar_delta(early, late, field):
    a = held(early)
    b = held(late)
    q = a.merge(b[["source_id", "errE", "errN"]], on="source_id", suffixes=("", "2"))
    q["dE"] = q.errE2 - q.errE
    q["dN"] = q.errN2 - q.errN
    q = q[(q.dE.abs() < 1.0) & (q.dN.abs() < 1.0)]
    return q[["source_id", "G", "color", "E", "N", "dE", "dN"]].assign(field=field)


def sky_mask(catalogs, factor=1.0, ccd=False):
    good = np.ones_like(X, dtype=bool)
    for cat in catalogs:
        for r in cat.itertuples():
            g = r.phot_g_mean_mag
            rad = factor * (
                np.clip(5.0 + 0.92 * (17.9 - g) + 0.46 * max(13.0 - g, 0.0) ** 2, 4.5, 56.0)
                if ccd
                else np.clip(6.0 + 0.85 * (17.5 - g) + 0.7 * max(12.5 - g, 0.0) ** 2, 5.3, 55.0)
            )
            if abs(r.E) > 338 + rad or abs(r.N) > 338 + rad:
                continue
            reg = np.s_[
                max(0, int(336 + r.N - rad)) : int(341 + r.N + rad),
                max(0, int(336 + r.E - rad)) : int(341 + r.E + rad),
            ]
            good[reg] &= (X[reg] - r.E) ** 2 + (Y[reg] - r.N) ** 2 > rad**2
    return good


def write_csv(table, path):
    table.to_csv(path, index=False, float_format="%.12g")
