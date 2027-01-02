"""Recover the optical ridges, historical selection and stellar controls."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter, map_coordinates, spline_filter
from common import (
    CELLS,
    FIELDS,
    X,
    Y,
    ORIGIN,
    register,
    coords,
    stellar_delta,
    projection,
    sky_mask,
    write_csv,
)
from registration import solve_for
from motion import measure, project_on_locked, slit
import psf


def raster(cache, name, tag):
    raw, w, local, t, pix, st, ref = solve_for(cache, name, tag)
    coef, keep, _ = register(ref)
    x, y = coords(w, local, coef)
    sig = np.sqrt(max(0.0, 2.8**2 - np.median(ref.sigma[keep]) ** 2)) / pix
    f = map_coordinates(gaussian_filter(raw, sig), [y, x], order=3, mode="nearest")
    assert np.isfinite(f).all()
    return f, st, ref, local


def dilation(image, mask, w, ppm):
    """Artificially stretch the 1997 plate AND its star mask about the adopted origin.
    This moves stellar wings too. Used only for a dynamic-range check.
    """
    a = ppm * 42.136e-6
    ce, cn = w.all_world2pix(*ORIGIN, 0)
    x = 338.0 + ce + (X - ce) / (1.0 + a)
    y = 338.0 + cn + (Y - cn) / (1.0 + a)
    return (
        map_coordinates(image, [y, x], order=3, mode="nearest"),
        map_coordinates(mask.astype(float), [y, x], order=0, mode="constant", cval=0.0) > 0.999,
    )


def study(cache, outdir):
    selections = {k: [] for k in ["primary", "alternate", "lock", "wide", "plus62", "plus100"]}
    controls = []
    counts = []
    for tag in list(CELLS) + list(FIELDS):
        print("Plate measurements", tag, flush=True)
        a, sa, ra, w = raster(cache, "A", tag)
        b, sb, rb, _ = raster(cache, "B", tag)
        m = sky_mask([sa, sb])

        def extract(key, image, mask, bound=3.8):
            d, row = measure(a, image, mask, w, legacy=tag in FIELDS, bound=bound)
            counts.append(dict(field=tag, run=key, **row))
            if len(d):
                d = projection(d, w)
                d["field"] = tag
                selections[key].append(d)
            return d

        if tag in FIELDS:
            extract("lock", b, m)
            continue
        controls.append(stellar_delta(ra, rb, tag))
        c, sc, rc, _ = raster(cache, "C", tag)
        lock = extract("primary", b, m)
        extract("alternate", c, sky_mask([sa, sc]))
        # Repeat the entire selection with ±9 arcsec bounds. Inject large
        # positive scale changes in the real 1997 raster as saturation tests.
        ma = sky_mask([sa])
        mb = sky_mask([sb])
        for key, ppm in [("wide", 0.0), ("plus62", 62.5), ("plus100", 100.0)]:
            shifted, valid = dilation(b, mb, w, ppm)
            extract(key, shifted, ma & valid, bound=9.0)
        if lock.empty:
            continue

        def fixed(key, u, v, mask, sign=1.0, xfer=True):
            fit, _ = measure(u, v, mask, w, lock=lock, xfer=xfer)
            lock[key] = project_on_locked(lock, fit, sign=sign)

        fixed("reverse", b, a, m, sign=-1.0)
        fixed("linear", a, b, m, xfer=False)
        more = sky_mask([sa, sb], factor=1.5)
        fixed("mask15", a, b, more)
        mc = m & sky_mask([sc])
        fixed("ac", a, c, mc)
        fixed("cb", c, b, mc)
        aa, bb = spline_filter(a), spline_filter(b)
        lock[["slit", "corr"]] = [slit(aa, bb, m, r) for r in lock.itertuples()]
        for key, mag in [("psf", (13.6, 16.8)), ("bright", (12.0, 15.7)), ("faint", (15.0, 17.4))]:
            ka, _ = psf.kernel(sa, a, r0=10, mag=mag, minsep=13.0)
            kb, _ = psf.kernel(sb, b, r0=10, mag=mag, minsep=13.0)
            u, v = psf.apply(a, b, ka, kb)
            fixed(key, u, v, more)
    outdir.mkdir(exist_ok=True, parents=True)
    for k, v in selections.items():
        write_csv(pd.concat(v, ignore_index=True), outdir / f"{k}.csv")
    write_csv(pd.concat(controls, ignore_index=True), outdir / "stars.csv")
    write_csv(pd.DataFrame(counts), outdir / "counts.csv")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("outdir", type=Path)
    a = p.parse_args()
    study(a.cache, a.outdir)
