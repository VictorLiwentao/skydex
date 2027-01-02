"""The cross-instrument closure check. Stay on the original CCD validation grid."""

import argparse
from pathlib import Path
import pandas as pd
from common import DATES, FIELDS, YEARS, sky_mask, write_csv
from plates import raster
from modern import registered
from motion import transfer, measure, project_on_locked
import psf


def compare(cache, out):
    locks = pd.read_csv(out / "lock.csv")
    rows = []
    for tag in FIELDS:
        print("Mixed comparison", tag, flush=True)
        h = locks[locks.field == tag].reset_index(drop=True)
        a, sa, _, w = raster(cache, "A", tag)
        b, sb, _, _ = raster(cache, "B", tag)
        for day in (DATES[0], DATES[3]):
            d = registered(cache, "r" + day, tag, sigma=2.8)
            z = d["image"]
            st = d["stars"]
            m = sky_mask([sa, sb, st], factor=1.5) & d["valid"]
            kc, _ = psf.kernel(st, z, r0=10, mag=(13.6, 16.8), minsep=13.0, valid=d["valid"])
            for label, old, stars in [("A", a, sa), ("B", b, sb)]:
                kp, _ = psf.kernel(stars, old, r0=10, mag=(13.6, 16.8), minsep=13.0)
                u, v = psf.apply(old, z, kp, kc)
                # Put CCD on the old intensity scale for symmetric contrast clipping.
                t = transfer(v, u, m)
                data = h[["E", "N", "field"]].copy()
                for key, first, second, sign in [("q", u, t, 1.0), ("reverse", t, u, -1.0)]:
                    q, _ = measure(first, second, m, w, lock=h)
                    data[key] = project_on_locked(h, q, sign=sign)
                    if key == "q":
                        data = data.merge(
                            q[["E", "N", "rho", "amp", "coverage"]], on=["E", "N"], how="left"
                        )
                rows.append(data.assign(plate=label, end=day, dt=d["t"] - YEARS[label]))
    write_csv(pd.concat(rows, ignore_index=True), out / "mixed.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("outdir", type=Path)
    args = parser.parse_args()
    compare(args.cache, args.outdir)
