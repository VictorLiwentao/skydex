"""Two-dimensional plate matching and a separate one-dimensional profile check."""

import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter, map_coordinates, spline_filter
from scipy.optimize import least_squares
from scipy.stats import binned_statistic
from common import X, Y, ORIGIN


def transfer(a, b, m):
    q = np.r_[0, 0.001, 0.005, np.arange(0.01, 0.99, 0.02), 0.99, 0.995, 0.999, 1.0]
    bins = np.quantile(a[m], q)
    xa = binned_statistic(a[m], a[m], bins=bins, statistic="median").statistic
    xb = binned_statistic(a[m], b[m], bins=bins, statistic="median").statistic
    return np.interp(a, xa, xb)


def measure(a, b, mask, w, legacy=False, lock=None, xfer=True, bound=3.8):
    """Return native chart offsets. No selection cut depends on their sign."""
    selecting = lock is None
    if selecting:
        edges = 288 if legacy else 306
        centers = [(x, y) for y in range(-edges, edges + 1, 36) for x in range(-edges, edges + 1, 36)]
    else:
        centers = list(zip(lock.E, lock.N))
    a = a.astype(float)
    b = b.astype(float)
    if xfer:
        a = transfer(a, b, mask)
    a = gaussian_filter(a, 0.9)
    b = gaussian_filter(b, 0.9)
    spline = spline_filter(b)
    gy, gx = np.gradient(a)
    ce, cn = w.all_world2pix(*ORIGIN, 0)
    rows = []
    h = 20
    counts = dict(total=len(centers), covered=0, oriented=0, solved=0, selected=0)
    for x0, y0 in centers:
        box = np.s_[338 + y0 - h : 338 + y0 + h + 1, 338 + x0 - h : 338 + x0 + h + 1]
        m = mask[box]
        if m.mean() < (0.52 if selecting else 0.22):
            continue
        counts["covered"] += 1
        x = X[box][m]
        y = Y[box][m]
        u = (x - x0) / h
        v = (y - y0) / h
        gradient = np.column_stack([gx[box][m], gy[box][m]])
        eig, vectors = np.linalg.eigh(gradient.T @ gradient / len(x))
        rms = np.sqrt(eig.sum())
        dom = eig[1] / max(eig.sum(), 1.0e-20)
        if selecting and (rms <= 100 or dom <= 0.72):
            continue
        counts["oriented"] += 1
        nx, ny = vectors[:, 1]
        if nx * (x0 - ce) + ny * (y0 - cn) < 0:
            nx, ny = -nx, -ny
        weights = np.exp(-0.45 * (u * u + v * v))
        early = a[box][m]
        model = np.column_stack([np.ones(len(x)), u, v, early - early.mean()])
        pinv = np.linalg.pinv(model)

        def sample(p):
            dx, dy = p
            return map_coordinates(spline, [338 + y + dy, 338 + x + dx], order=3, prefilter=False)

        def objective(p):
            late = sample(p)
            return (late - model @ (pinv @ late)) * weights

        fit = least_squares(
            objective,
            np.zeros(2),
            loss="soft_l1",
            f_scale=120.0,
            bounds=(-bound, bound),
            max_nfev=38,
            ftol=3.0e-6,
        )
        dx, dy = fit.x
        late = sample(fit.x)
        amp = (pinv @ late)[-1]
        rho = np.corrcoef(late, early)[0, 1]
        counts["solved"] += 1
        if selecting and not (rho > 0.80 and 0.4 < amp < 1.6):
            continue
        counts["selected"] += 1
        rows.append(
            dict(
                E=x0,
                N=y0,
                nx=nx,
                ny=ny,
                coverage=m.mean(),
                dom=dom,
                grad=rms,
                amp=amp,
                rho=rho,
                dE=dx,
                dN=dy,
                q=dx * nx + dy * ny,
            )
        )
    return pd.DataFrame(rows), counts


def project_on_locked(lock, variant, sign=1):
    t = lock[["E", "N", "nx", "ny"]].merge(variant[["E", "N", "dE", "dN"]], how="left", on=["E", "N"])
    return sign * (t.dE * t.nx + t.dN * t.ny).to_numpy()


def slit(a, b, m, row):
    """Compare tangentially averaged profiles via derivative correlation."""
    ds, u = np.mgrid[-15:15.1:1.0, -24:24.01:0.50]
    x = row.E + row.nx * u - row.ny * ds + 338
    y = row.N + row.ny * u + row.nx * ds + 338
    ok = map_coordinates(m.astype(float), [y, x], order=1) > 0.999
    good = ok.sum(axis=0) > 9
    if good.mean() < 0.82:
        return np.nan, np.nan

    def derivative(f):
        val = map_coordinates(f, [y, x], order=3, prefilter=False)
        val = (ok * val).sum(axis=0) / np.maximum(ok.sum(axis=0), 1)
        val = np.interp(np.arange(len(val)), np.where(good)[0], val[good])
        return np.gradient(gaussian_filter(val, 1.7))

    da, db = derivative(a), derivative(b)
    shift = np.arange(-6, 7)
    corr = np.array([np.corrcoef(da[9:-9], db[9 + j : -9 + j])[0, 1] for j in shift])
    k = np.nanargmax(corr)
    if k in (0, 12):
        return shift[k] * 0.5, corr[k]
    slope = (corr[k + 1] - corr[k - 1]) / 2.0
    curvature = corr[k + 1] + corr[k - 1] - 2 * corr[k]
    return (shift[k] - slope / curvature) * 0.5, corr[k]
