"""Quantify the within-season change of morphology between two ZTF filters."""

import argparse
from pathlib import Path
import pandas as pd
from scipy.ndimage import spline_filter
from common import DATES, FIELDS, plane, sky_mask, write_csv
from registration import GREEN_DATES
from modern import registered, stars_for_check
from motion import measure, slit, project_on_locked
import psf


def study(cache, out):
    sample = pd.read_csv(out / "lock.csv")
    allrows = []
    for tag in ("north", "ne", "east"):
        w = plane(*FIELDS[tag])
        lock = sample[sample.field == tag]
        for i, (red, green) in enumerate(zip(DATES, GREEN_DATES)):
            print("Filter comparison", tag, red, green, flush=True)
            r = registered(cache, "r" + red, tag)
            g = registered(cache, "g" + green, tag)
            a, b = r["image"], g["image"]
            kr, ia = psf.kernel(r["stars"], a, valid=r["valid"])
            kg, ib = psf.kernel(g["stars"], b, valid=g["valid"])
            u, v = psf.apply(a, b, kr, kg)
            chk = stars_for_check(r, g, u, v, ia | ib)
            valid = sky_mask([r["stars"], g["stars"]], factor=1.5, ccd=True) & r["valid"] & g["valid"]
            # Reverse direction uses the same untransformed images.
            fitted, _ = measure(u, v, valid, w, lock=lock, xfer=False, bound=8.0)
            rev, _ = measure(v, u, valid, w, lock=lock, xfer=False, bound=8.0)
            data = lock[["E", "N", "field"]].copy()
            data["q"] = project_on_locked(lock, fitted)
            data["reverse"] = project_on_locked(lock, rev, sign=-1.0)
            aa, bb = spline_filter(u), spline_filter(v)
            data[["slit", "z"]] = [slit(aa, bb, valid, t) for t in lock.itertuples()]
            data = data.merge(fitted[["E", "N", "rho", "coverage"]], on=["E", "N"], how="left")
            allrows.append(
                data.assign(
                    i=i, dt_days=(g["t"] - r["t"]) * 365.25, starE=chk.dE.median(), starN=chk.dN.median()
                )
            )
    write_csv(pd.concat(allrows, ignore_index=True), out / "filters.csv")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("outdir", type=Path)
    a = p.parse_args()
    study(a.cache, a.outdir)
