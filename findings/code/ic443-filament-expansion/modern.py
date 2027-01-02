"""Measure independently acquired ZTF pairs on a plate-defined sample."""

import argparse
from itertools import combinations
from pathlib import Path
import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter
from common import X, Y, FIELDS, DATES, register, coords, sky_mask, write_csv
from registration import solve_for, GREEN_DATES
import psf


def registered(cache, name, tag, sigma=1.45):
    raw, w, local, t, pix, st, ref = solve_for(cache, name, tag)
    hdr = fits.getheader(cache / f"{tag}_{name}.fits")
    mask = np.load(cache / f"{tag}_{name}.npz")["mask"]
    beta, keep, _ = register(ref, scale=0.027)
    x, y = coords(w, local, beta)
    smooth = np.sqrt(max(0.0, sigma**2 - np.median(ref.sigma[keep]) ** 2))
    # Ignore only track and detected-source mask labels when testing for defects.
    bad = maximum_filter(((mask & 0xF7FC) > 0).astype(float), size=7)
    good = map_coordinates(bad, [y, x], order=0, mode="constant", cval=1.0) == 0
    good &= (x > 8) & (x < raw.shape[1] - 9) & (y > 8) & (y < raw.shape[0] - 9)
    track = map_coordinates((mask & 1).astype(float), [y, x], order=0) > 0
    raw = (raw - np.nanmedian(raw)) * 10 ** (0.4 * (26.0 - hdr["MAGZP"]))
    f = map_coordinates(gaussian_filter(raw, smooth), [y, x], order=3, mode="nearest")
    assert np.isfinite(f).all()
    return dict(
        image=f, track=track, valid=good, stars=st, t=t, airmass=hdr["AIRMASS"], seeing=hdr["SEEING"]
    )


def box(e, n, h):
    return np.s_[338 + int(n) - h : 338 + int(n) + h + 1, 338 + int(e) - h : 338 + int(e) + h + 1]


def robust(A, y, weights):
    v = weights.copy()
    for _ in range(6):
        normal = A.T @ (v[:, None] * A)
        if np.linalg.cond(normal) > 1.0e11:
            return None
        coeff = np.linalg.solve(normal, A.T @ (v * y))
        residual = y - A @ coeff
        scale = max(0.9, np.median(np.abs(residual)) / 0.6745)
        v = weights / np.sqrt(1.0 + (residual / (1.45 * scale)) ** 2)
    return coeff


def flow(a, b, m, lock):
    """First-order shifts on a symmetric difference, with plane and gain terms."""
    mean = (a + b) / 2.0
    diff = b - a
    gy, gx = np.gradient(mean)
    h = 20
    rows = []
    for r in lock.itertuples():
        sl = box(r.E, r.N, h)
        ok = m[sl]
        if ok.mean() < 0.35:
            continue
        u = (X[sl][ok] - r.E) / h
        v = (Y[sl][ok] - r.N) / h
        x = gx[sl][ok]
        y = gy[sl][ok]
        z = mean[sl][ok]
        basis = np.column_stack([np.ones(len(z)), u, v, z - z.mean(), -x, -y])
        wt = np.exp(-0.5 * (u * u + v * v))
        beta = robust(basis, diff[sl][ok], wt)
        if beta is None:
            continue
        nx, ny = r.nx, r.ny
        dx, dy = beta[4:]
        grad = np.sqrt(np.mean((x * nx + y * ny) ** 2))
        corr = np.corrcoef(a[sl][ok], b[sl][ok])[0, 1]
        rows.append(
            dict(E=r.E, N=r.N, q=nx * dx + ny * dy, dE=dx, dN=dy, coverage=ok.mean(), rho=corr, grad=grad)
        )
    return pd.DataFrame(rows, columns=["E", "N", "q", "dE", "dN", "coverage", "rho", "grad"])


def stars_for_check(first, second, a, b, training):
    st = first["stars"].merge(
        second["stars"][["source_id", "E", "N"]], on="source_id", suffixes=("", "2")
    )
    st = st[
        (st.E.abs() < 315)
        & (st.N.abs() < 315)
        & (st.ruwe < 1.35)
        & st.phot_g_mean_mag.between(12.0, 17.65)
        & (st.nearest > 11)
        & (st.pmra_error < 0.35)
    ]
    result = []
    for r in st.itertuples():
        if r.source_id in training:
            continue
        s = box(round(r.E), round(r.N), 10)
        if np.mean(first["valid"][s] & second["valid"][s]) < 0.85:
            continue
        u = X[s] - r.E
        v = Y[s] - r.N
        z = (a[s] + b[s]) / 2
        gy, gx = np.gradient(z)
        basis = np.column_stack(
            [np.ones(z.size), u.ravel(), v.ravel(), z.ravel(), -gx.ravel(), -gy.ravel()]
        )
        beta = robust(basis, (b[s] - a[s]).ravel(), np.exp(-0.5 * (u * u + v * v) / 25.0).ravel())
        if beta is None:
            continue
        dx, dy = beta[4:]
        result.append(
            dict(
                source_id=r.source_id,
                G=r.phot_g_mean_mag,
                color=r.bp_rp,
                dE=dx - r.E2 + r.E,
                dN=dy - r.N2 + r.N,
            )
        )
    return pd.DataFrame(result)


def estimate_kernels(epochs, tag):
    out = []
    for r in epochs:
        st = r["stars"]
        image = r["image"]
        valid = r["valid"]
        k = {}
        for key, opts in [
            ("base", {}),
            ("r5", dict(r0=5)),
            ("r10", dict(r0=10)),
            ("red", dict(mag=(12.7, 17.0))),
            ("blue", dict(mag=(12.7, 17.0))),
        ]:
            stars = st
            if key == "red":
                stars = st[st.bp_rp >= 1.65]
            if key == "blue":
                stars = st[st.bp_rp < 1.65]
            k[key] = psf.kernel(stars, image, valid=valid, **opts)
        out.append(k)
    return out


def joined(data, variant, key):
    return data.merge(variant[["E", "N", "q"]].rename(columns={"q": key}), on=["E", "N"], how="left")


def measurements(cache, lock, tag, band):
    dates = DATES if band == "r" else GREEN_DATES
    epochs = [registered(cache, band + d, tag) for d in dates]
    masks = [sky_mask([r["stars"]], ccd=True) & r["valid"] for r in epochs]
    padded = [sky_mask([r["stars"]], factor=1.5, ccd=True) & r["valid"] for r in epochs]
    kernels = estimate_kernels(epochs, tag)
    pairs = []
    controls = []
    star_rows = []
    for i, j in combinations(range(6), 2):
        print("ZTF", band, tag, i, j, flush=True)
        a, b = epochs[i], epochs[j]
        fa, fb = a["image"], b["image"]
        m = masks[i] & masks[j]
        k, l = kernels[i]["base"], kernels[j]["base"]
        u, v = psf.apply(fa, fb, k[0], l[0])
        stars = stars_for_check(a, b, u, v, k[1] | l[1])
        dx, dy = stars[["dE", "dN"]].median()
        data = flow(u, v, m, lock)
        data = data.merge(lock[["E", "N", "nx", "ny"]], on=["E", "N"])
        data["clean"] = data.q - data.nx * dx - data.ny * dy
        attrs = dict(field=tag, band=band, i=i, j=j, dt=b["t"] - a["t"])
        if j != i + 3:
            controls.append(data[["E", "N", "q", "clean"]].assign(**attrs))
            continue
        raw = flow(fa, fb, m, lock)
        data = joined(data, raw, "raw")
        data = joined(data, flow(u, v, padded[i] & padded[j], lock), "mask15")
        allowed = m & ~(a["track"] | b["track"])
        data = joined(data, flow(u, v, allowed, lock), "no_track")
        for key in ["r5", "r10", "red", "blue"]:
            ua, ub = psf.apply(fa, fb, kernels[i][key][0], kernels[j][key][0])
            data = joined(data, flow(ua, ub, m, lock), key)
        for label, epoch in [("track1", a), ("track2", b)]:
            data[label] = [epoch["track"][box(r.E, r.N, 20)].mean() for r in data.itertuples()]
        pairs.append(data.drop(columns=["nx", "ny"]).assign(**attrs))
        rawcheck = stars_for_check(a, b, fa, fb, k[1] | l[1])
        stars = stars.merge(
            rawcheck[["source_id", "dE", "dN"]], on="source_id", suffixes=("", "_raw"), how="left"
        )
        star_rows.append(stars.assign(**attrs))
    return [pd.concat(q, ignore_index=True) for q in [pairs, controls, star_rows]]


def run(cache, outdir, band):
    lock = pd.read_csv(outdir / "lock.csv")
    rows = []
    for tag in FIELDS:
        if tag == "west" and band == "g":
            continue
        rows.append(measurements(cache, lock[lock.field == tag], tag, band))
    for key, q in zip(["pairs", "controls", "starcheck"], zip(*rows)):
        write_csv(pd.concat(q, ignore_index=True), outdir / f"{band}_{key}.csv")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("outdir", type=Path)
    p.add_argument("band", choices=["r", "g"])
    args = p.parse_args()
    run(args.cache, args.outdir, args.band)
