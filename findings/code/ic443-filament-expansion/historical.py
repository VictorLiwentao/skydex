"""Test whether the filter offset repeats on other publicly released exposures."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter, spline_filter

from common import stars, plane, FIELDS, centroid_table, register, coords, sky_mask, write_csv
from plates import raster
from motion import measure, project_on_locked, slit, transfer
from modern import stars_for_check
import psf


def register_band(cache, tag, frame, w):
    data, h = fits.getdata(cache / f"{tag}_{frame}.fits", header=True)
    detector = WCS(h)
    pixel = float(abs(np.linalg.det(detector.pixel_scale_matrix)) ** 0.5) * 3600.0
    ccd = frame in ("Pg", "Pr")
    epoch = 2012.5 if ccd else Time(h["DATE-OBS"], scale="utc").jyear
    target = 1.7 if ccd else 2.8
    catalog = stars(cache, w, epoch)
    ref = centroid_table(catalog, data, detector, w, pixel, ccd=ccd)
    coef, keep, _ = register(ref, scale=0.07)
    x, y = coords(detector, w, coef)
    smooth = np.sqrt(max(0.0, target**2 - np.median(ref.sigma[keep]) ** 2)) / pixel
    bad = maximum_filter((~np.isfinite(data)).astype(float), size=19)
    valid = map_coordinates(bad, [y, x], order=0, mode="constant", cval=1.0) == 0
    data = np.nan_to_num(data - np.nanmedian(data))
    image = map_coordinates(gaussian_filter(data, smooth), [y, x], order=3, mode="nearest")
    return dict(image=image, valid=valid, stars=catalog)


def historical_red(cache, tag, plate):
    data, catalog, _, _ = raster(cache, plate, tag)
    return dict(image=data, valid=np.ones_like(data, dtype=bool), stars=catalog)


def measure_pairs(red, blue, w, locations):
    """Blue relative to red. Positive values point outward, even for the older blue frame."""
    catalogs = [q["stars"] for q in (red, blue)]
    m = sky_mask(catalogs, factor=1.5) & red["valid"] & blue["valid"]

    def normalized(image):
        return (image - np.median(image[m])) * 1000.0 / np.std(image[m])

    def kernel(frame):
        return psf.kernel(
            frame["stars"], frame["image"], r0=10, mag=(13.6, 16.8), minsep=13.0, valid=frame["valid"]
        )

    kr, ir = kernel(red)
    kb, ib = kernel(blue)
    a, b = psf.apply(red["image"], blue["image"], kr, kb)
    a, b = normalized(a), normalized(b)
    calibration = stars_for_check(red, blue, a, b, ir | ib)
    d = locations[["field", "E", "N", "nx", "ny"]].copy()
    for first, second, label, sign in [
        (a, b, "q", 1.0),
        (b, a, "reverse", -1.0),
        (a - gaussian_filter(a, 22.0), b - gaussian_filter(b, 22.0), "highpass", 1.0),
        (normalized(red["image"]), normalized(blue["image"]), "gaussian", 1.0),
        (transfer(a, b, m), b, "remap", 1.0),
        # A nonlinear intensity transformation alone with no spatial change.
        (a, transfer(a, b, m), "intensity", 1.0),
    ]:
        fitted, _ = measure(first, second, m, w, lock=locations, xfer=False, bound=8.0)
        d[label] = project_on_locked(locations, fitted, sign=sign)
        if label == "q":
            d = d.merge(fitted[["E", "N", "rho", "coverage"]], on=["E", "N"], how="left")
    aa, bb = spline_filter(a), spline_filter(b)
    d[["slit", "corr"]] = [slit(aa, bb, m, r) for r in locations.itertuples()]
    dx, dy = calibration[["dE", "dN"]].median()
    d["corrected"] = d.q - d.nx * dx - d.ny * dy
    return d.drop(columns=["nx", "ny"]), calibration


def study(cache, out):
    lock = pd.read_csv(out / "lock.csv")
    pairs = []
    tests = []
    for tag in ("north", "ne", "east"):
        w = plane(*FIELDS[tag])
        positions = lock[lock.field == tag].reset_index(drop=True)
        for survey, red, blue in [("POSS-I", "A", "O"), ("POSS-II", "B", "J"), ("PS1", "Pr", "Pg")]:
            print("Historical color comparison", tag, survey, flush=True)
            a = register_band(cache, tag, red, w) if survey == "PS1" else historical_red(cache, tag, red)
            b = register_band(cache, tag, blue, w)
            d, c = measure_pairs(a, b, w, positions)
            pairs.append(d.assign(survey=survey))
            tests.append(c.assign(field=tag, survey=survey))
    write_csv(pd.concat(pairs, ignore_index=True), out / "historic.csv")
    write_csv(pd.concat(tests, ignore_index=True), out / "historic_stars.csv")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("outdir", type=Path)
    args = p.parse_args()
    study(args.cache, args.outdir)
