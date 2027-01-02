"""Look for a fast beat in one star, straight from the public TESS full pictures (200-second sectors, 56 and later).

  python3 find_beats.py 43.19077 48.96023            # TYC 3305-789-1
  python3 find_beats.py 174.40401 -46.70952 --max 3  # Przybylski's Star

Needs numpy, astropy and tess-point (pip install numpy astropy tess-point). Only the few pixels around the star are
downloaded from the public TESS bucket (stpubdata on Amazon S3), about 10 MB per sector.
This is the entry's second measurement: fixed 3 x 3 pixel aperture, background from the outer ring, 80-minute running
mean removed, plain Fourier sums, noise from the median, and the powers of all sectors added up."""
import argparse, io, re, urllib.request
import numpy as np
from astropy.io import fits
from astropy.coordinates import get_body_barycentric
from astropy.time import Time
from tess_stars2px import tess_stars2px_function_entry as where

BUCKET = "https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/mast/tess-s%04d-%d-%d-cube.fits"

def get(url, start, n):
    for attempt in range(4):
        try:
            q = urllib.request.Request(url, headers={"Range": "bytes=%d-%d" % (start, start + n - 1)})
            return urllib.request.urlopen(q, timeout=60).read()
        except Exception as e:
            if getattr(e, "code", 0) in (403, 404) or attempt == 3:
                raise

def header(block, p):
    """FITS header that starts at byte p, and the byte where its data start"""
    e = p
    while True:
        card = block[e:e + 2880]; e += 2880
        if any(card[i:i + 8] == b"END     " for i in range(0, 2880, 80)):
            return fits.Header.fromstring(block[p:e].decode("ascii")), e

def sector(s, cam, ccd, col, row, ra, dec):
    url = BUCKET % (s, cam, ccd)
    block = get(url, 0, 2880 * 12)
    h, p = header(block, 0)
    while h.get("NAXIS", 0) == 0:
        h, p = header(block, p)
    n2, nt, nx, ny = (h["NAXIS%d" % i] for i in (1, 2, 3, 4))
    x0, y0 = int(round(col)) - 4, int(round(row)) - 4
    if x0 < 0 or y0 < 0 or x0 + 7 > nx or y0 + 7 > ny:
        return None
    step = 4 * n2 * nt
    cube = np.array([np.frombuffer(get(url, p + ((y0 + j) * nx + x0) * step, 7 * step), ">f4").reshape(7, nt, n2)[:, :, 0] for j in range(7)], float)
    # table of picture times behind the cube
    q = p + (step * nx * ny + 2879) // 2880 * 2880
    th, e = header(get(url, q, 2880 * 60), 0)
    off, col_at = 0, {}
    size = {"L": 1, "B": 1, "I": 2, "J": 4, "K": 8, "E": 4, "D": 8, "A": 1}
    for i in range(1, th["TFIELDS"] + 1):
        m = re.match(r"(\d*)([A-Z])", th["TFORM%d" % i]); w = size[m[2]] * int(m[1] or 1)
        col_at[th["TTYPE%d" % i]] = (off, m[2], w); off += w
    raw = np.frombuffer(get(url, q + e, th["NAXIS1"] * th["NAXIS2"]), "u1").reshape(-1, th["NAXIS1"])
    kind = {"D": ">f8", "J": ">i4", "I": ">i2", "E": ">f4", "K": ">i8"}
    a, b, dq = (np.frombuffer(raw[:, o:o + w].tobytes(), kind[t]).astype(float) for o, t, w in (col_at[k] for k in ("TSTART", "TSTOP", "DQUALITY")))
    good = np.isfinite(cube).all((0, 1)) & (a > 0) & (dq == 0)
    t = (a[good] + b[good]) / 2 + 2457000
    # time stamps for the centre of the solar system
    g = np.linspace(t.min(), t.max(), 60)
    pos = get_body_barycentric("earth", Time(g, format="jd", scale="tdb")).xyz.to_value("AU")
    r, d = np.radians(ra), np.radians(dec)
    t = t - 2457000 + np.interp(t, g, np.array([np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]) @ pos) * 499.004784 / 86400
    return t, cube[:, :, good]

def light(t, cube):
    mean = cube.mean(2)
    k = np.unravel_index(mean[2:5, 2:5].argmax(), (3, 3)); a, b = k[0] + 2, k[1] + 2
    ring = np.ones((7, 7), bool); ring[1:6, 1:6] = False
    f = cube[a - 1:a + 2, b - 1:b + 2].sum((0, 1)) - 9 * np.median(cube[ring], 0)
    f = f / f.mean() - 1
    z = np.full(len(t), np.nan)
    cuts = np.r_[0, np.where(np.diff(t) > 0.02)[0] + 1, len(t)]
    for u, v in zip(cuts[:-1], cuts[1:]):
        if v - u >= 80:
            q = f[u:v]
            z[u:v] = q - np.convolve(np.r_[q[12:0:-1], q, q[-2:-14:-1]], np.ones(25) / 25, "valid")
    k = np.isfinite(z); t, z = t[k], z[k] * 1e3
    k = abs(z) < 4 * 1.4826 * np.median(abs(z))
    return t[k], z[k]

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ra", type=float); ap.add_argument("dec", type=float); ap.add_argument("--max", type=int, default=6)
    o = ap.parse_args()
    F = np.arange(58, 216, 0.01); total = np.zeros(len(F)); used = 0
    P = where(1, o.ra, o.dec)
    for s, cam, ccd, x, y in zip(P[3], P[4], P[5], P[6], P[7]):
        if not 56 <= s <= 105 or used >= o.max:
            continue
        try:
            got = sector(int(s), int(cam), int(ccd), float(x), float(y), o.ra, o.dec)
        except Exception as e:
            print("sector", s, "not available:", e); continue
        if got is None or len(got[0]) < 1000:
            continue
        t, z = light(*got); t = t - t.mean(); p = np.empty(len(F))
        for j in range(0, len(F), 500):
            p[j:j + 500] = abs(np.exp(-2j * np.pi * np.outer(F[j:j + 500], t)) @ z) ** 2 / len(t) / z.var()
        k = p.argmax(); print("sector %d: %.2f beats per day (%.2f min), strength %.3f thousandths, power %.0f" % (s, F[k], 1440 / F[k], 2 * np.sqrt(p[k] * z.var() / len(t)), p[k]), flush=True)
        total += p / np.median(p) * np.log(2); used += 1
    if used:
        k = total.argmax(); print("all %d sectors: %.2f beats per day, one every %.2f minutes; mirror rate %.2f per day" % (used, F[k], 1440 / F[k], 432 - F[k]))
