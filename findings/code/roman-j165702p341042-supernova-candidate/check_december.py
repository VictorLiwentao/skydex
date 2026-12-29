#!/usr/bin/env python3
"""Did the transient at RA 254.25948, Dec +34.17845 fade between October and December 2026?

Downloads public Roman level-2 exposures from MAST (about 200 MB each, deleted after a small cut-out is
taken), and measures the source and the other compact sources within 11 arcsec to 45 arcsec in the same
way on every date: an aperture of 0.33 arcsec radius with a local sky ring, no correction for the light
outside the aperture. The median of the exposures is used for each date.

Needs: numpy scipy asdf gwcs lz4 requests.
"""
import argparse, json, os, tempfile
from concurrent.futures import ThreadPoolExecutor
import asdf, numpy as np, requests
from scipy.ndimage import gaussian_filter, maximum_filter

RA, DEC = 254.259478, 34.178450
LINK = "https://mast.stsci.edu/search/roman/api/v0.1/retrieve_product?product_name={}_cal.asdf"
BAD = 1 | 2 | 1024 | 2048 | 4096 | 8192 | 32768
HALF, PIX = 420, 0.11
HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    """cut-out in nJy per pixel, the pixel of its corner, and the exposure's sky coordinates"""
    for attempt in range(4):
        try:
            to = requests.get(LINK.format(name), allow_redirects=False, timeout=90).headers["Location"].replace(":443/", "/")
            with tempfile.NamedTemporaryFile(suffix=".asdf") as t:
                with requests.get(to, stream=True, timeout=300) as r:
                    r.raise_for_status()
                    for b in r.iter_content(1 << 20):
                        t.write(b)
                t.flush()
                with asdf.open(t.name) as f:
                    m = f["roman"]["meta"]
                    w, p = m["wcs"], m["photometry"]
                    x, y = [float(v) for v in w.invert(RA, DEC, with_bounding_box=False)]
                    x0, y0 = max(0, int(x) - HALF), max(0, int(y) - HALF)
                    s = np.s_[y0:int(y) + HALF, x0:int(x) + HALF]
                    d = np.array(f["roman"]["data"][s], float)
                    d[(np.array(f["roman"]["dq"][s]) & BAD) > 0] = np.nan
                    return d * float(p["conversion_megajanskys"]) * float(p["pixel_area"]) * 1e15, x0, y0, w
        except Exception as e:
            err = e
    print("lost", name, type(err).__name__)


def phot(im, x, y, radius=3.0):
    xi, yi, h = int(round(x)), int(round(y)), 14
    if min(xi, yi) < h or xi + h >= im.shape[1] or yi + h >= im.shape[0]:
        return np.nan
    a = im[yi - h:yi + h + 1, xi - h:xi + h + 1]
    yy, xx = np.mgrid[-h:h + 1, -h:h + 1]
    r = np.hypot(xx - (x - xi), yy - (y - yi))
    ring, w = (r > 8) & (r < 14) & np.isfinite(a), np.clip(radius + .5 - r, 0, 1)
    if ring.sum() < 150 or not np.isfinite(a[w > 0]).all():
        return np.nan
    return float(np.nansum((a - np.median(a[ring])) * w))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filters", default="f087,f146")
    ap.add_argument("--exposures", type=int, default=8, help="at most this many per date")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    listing, out = json.load(open(os.path.join(HERE, "exposures.json"))), {}
    for f in a.filters.split(","):
        E = {}
        for date, names in sorted(listing[f].items()):
            pick = [names[i] for i in np.unique(np.linspace(0, len(names) - 1, a.exposures).astype(int))]
            with ThreadPoolExecutor(a.workers) as ex:
                E[date] = [e for e in ex.map(load, pick) if e]
        # compact sources are found on one exposure of 29 October
        d, x0, y0, w = E["2026-10-29"][0]
        g = gaussian_filter(np.nan_to_num(d - np.nanmedian(d)), 1.0)
        yy, xx = np.where((g == maximum_filter(g, 21)) & (g > 6 * 1.48 * np.median(np.abs(g))))
        ra, dec = w(xx + x0, yy + y0, with_bounding_box=False)
        away = np.hypot((ra - RA) * np.cos(np.radians(DEC)), dec - DEC) * 3600
        ra, dec = np.r_[RA, ra[away > 1]], np.r_[DEC, dec[away > 1]]
        flux = {}
        for date, es in E.items():
            v = []
            for im, x0, y0, w in es:
                x, y = w.invert(ra, dec, with_bounding_box=False)
                v.append([phot(im, p - x0, q - y0) for p, q in zip(x, y)])
            v = np.array(v)
            n = np.isfinite(v).sum(0)
            with np.errstate(all="ignore"):
                flux[date] = np.where(n > 1, np.nanmedian(v, 0), np.nan), n
        o, (F1, E1) = {}, flux["2026-10-29"]
        for date, (F, N) in flux.items():
            q = (F / F1)[1:][(F1[1:] > .5 * F1[0]) & (F1[1:] < 2e5)]
            q = q[np.isfinite(q)]
            # noise of the date, from empty places
            rng = np.random.default_rng(1)
            b = np.array([[phot(im, *p) for p in rng.uniform(60, min(im.shape) - 60, (400, 2))] for im, *_ in E[date]])
            s = [1.48 * np.nanmedian(np.abs(k - np.nanmedian(k))) for k in b]
            o[date] = dict(exposures=int(N[0]), flux_njy=None if np.isnan(F[0]) else round(float(F[0])), error=round(float(1.25 * np.median(s) / np.sqrt(max(N[0], 1)))),
                           ratio_to_29_october=None if np.isnan(F[0]) else round(float(F[0] / F1[0]), 2), comparison_sources=len(q),
                           comparison_median_ratio=round(float(np.median(q)), 3), comparison_scatter=round(float(1.48 * np.median(np.abs(q - np.median(q)))), 3),
                           comparison_smallest=round(float(q.min()), 2), comparison_largest=round(float(q.max()), 2))
            print(f, date, json.dumps(o[date]), flush=True)
        out[f] = o
    json.dump(out, open("results_december.json", "w"), indent=1)


if __name__ == "__main__":
    main()
