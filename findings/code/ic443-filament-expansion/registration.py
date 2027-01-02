"""Register native detector images independently to moving Gaia references."""

import argparse
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from common import FIELDS, SKY, CELLS, YEARS, PIXSCALE, DATES, HERE, stars, plane, centroid_table

GREEN_PAIRS = [
    ("20180916516076", "20261019428438"),
    ("20180918495463", "20260918508079"),
    ("20180915486991", "20260917475046"),
]
GREEN_DATES = [d for col in zip(*GREEN_PAIRS) for d in col]


@lru_cache(maxsize=3)
def plate(cache, name):
    a, h = fits.getdata(cache / f"{name}.fits", header=True)
    return a, h, WCS(h)


def cropped_plate(cache, name, tag):
    """Extract a cell from the DSS frame. CNPIX is essential to the DSS WCS."""
    a, h, w = plate(cache, name)
    if tag in FIELDS:
        d = pd.read_csv(HERE / "windows.csv")
        row = d[(d.plate == name) & (d.field == tag)].iloc[0]
        x0, y0, dx, dy = [int(row[k]) for k in ("column", "row", "width", "height")]
        x1, y1 = x0 + dx, y0 + dy
    else:
        cx, cy = map(lambda x: round(float(x)), w.all_world2pix(*SKY[tag], 0))
        m = int(np.ceil(372.0 / PIXSCALE[name]))
        x0, y0 = max(0, cx - m), max(0, cy - m)
        x1, y1 = min(a.shape[1], cx + m + 1), min(a.shape[0], cy + m + 1)
    z = a[y0:y1, x0:x1].astype(float)
    hh = h.copy()
    hh["CNPIX1"] += x0
    hh["CNPIX2"] += y0
    hh["CRPIX1"] -= x0
    hh["CRPIX2"] -= y0
    sub = WCS(hh)
    np.testing.assert_allclose(
        sub.all_pix2world(100.0, 100.0, 0),
        w.all_pix2world(x0 + 100.0, y0 + 100.0, 0),
        atol=1.0e-9,
        rtol=0.0,
    )
    return z, sub, YEARS[name], PIXSCALE[name]


def ccd_image(cache, name, tag):
    z, h = fits.getdata(cache / f"{tag}_{name}.fits", header=True)
    year = 2000.0 + (h["OBSJD"] - 2451545.0) / 365.25
    return z.astype(float), WCS(h), year, 1.0


def image(cache, name, tag):
    return (cropped_plate if name in YEARS else ccd_image)(cache, name, tag)


def solve_for(cache, name, tag, fresh=False):
    path = cache / "registration" / f"{tag}_{name}.csv"
    a, w, t, pix = image(cache, name, tag)
    local = plane(*SKY[tag])
    st = stars(cache, local, t)
    if fresh or not path.exists():
        path.parent.mkdir(exist_ok=True)
        print("Gaia tie", tag, name, flush=True)
        d = centroid_table(st, a, w, local, pix, ccd=name not in YEARS)
        d.to_csv(path, index=False)
    return a, w, local, t, pix, st, pd.read_csv(path)


def run(cache, group="all", fresh=False):
    if group in ("plates", "all"):
        for tag in list(CELLS) + list(FIELDS):
            for name in ("AB" if tag in FIELDS else "ABC"):
                solve_for(cache, name, tag, fresh)
    for band, dates in [("r", DATES), ("g", GREEN_DATES)]:
        if group not in ("all", band):
            continue
        for tag in FIELDS:
            if tag == "west" and band == "g":
                continue
            for d in dates:
                solve_for(cache, band + d, tag, fresh)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--group", choices=["plates", "r", "g", "all"], default="all")
    p.add_argument("--fresh", action="store_true")
    a = p.parse_args()
    run(a.cache, a.group, a.fresh)
