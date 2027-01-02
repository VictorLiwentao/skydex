"""Independent check on the wavelength-versus-time comparison with 1-D profiles."""

import argparse
from pathlib import Path
import pandas as pd
from scipy.ndimage import spline_filter
from common import sky_mask, write_csv, DATES
from motion import slit
from plates import raster
from modern import registered
import psf


def compare(cache, out):
    sample = pd.read_csv(out / "lock.csv")
    rows = []
    for tag in ("ne", "north", "east"):
        print("Historical profiles", tag, flush=True)
        h = sample[sample.field == tag]
        a, sa, _, _ = raster(cache, "A", tag)
        b, sb, _, _ = raster(cache, "B", tag)
        mask = sky_mask([sa, sb], factor=1.5)
        aa, bb = spline_filter(a), spline_filter(b)
        d = h[["field", "E", "N"]].copy()
        d[["old", "old_corr"]] = [slit(aa, bb, mask, r) for r in h.itertuples()]
        z = registered(cache, "r" + DATES[3], tag, sigma=2.8)
        ka, _ = psf.kernel(sa, a, r0=10, mag=(13.6, 16.8), minsep=13.0)
        kz, _ = psf.kernel(z["stars"], z["image"], r0=10, mag=(13.6, 16.8), minsep=13.0, valid=z["valid"])
        u, v = psf.apply(a, z["image"], ka, kz)
        m = mask & sky_mask([z["stars"]], factor=1.5) & z["valid"]
        uu, vv = spline_filter(u), spline_filter(v)
        d[["long", "long_corr"]] = [slit(uu, vv, m, r) for r in h.itertuples()]
        rows.append(d)
    write_csv(pd.concat(rows, ignore_index=True), out / "profiles.csv")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("outdir", type=Path)
    a = p.parse_args()
    compare(a.cache, a.outdir)
