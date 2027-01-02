"""Optional end-to-end Chandra event replay and sky images.

Requires the offline analysis tables and a writable work directory. The source
URL and SHA-256 for each observational file are pinned in observations.csv.
Run this module directly with --help for data volume and options.
"""

import argparse, gzip, hashlib, io, time
import numpy as np, pandas as pd
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from scipy.optimize import minimize
from scipy.special import softmax
from astropy.io import fits
from astropy.coordinates import get_body_barycentric
from PIL import Image
import requests
from registration import (
    BASE,
    Path,
    Time,
    read,
    obs,
    hold,
    allI,
    groups,
    header,
    epoch,
    nvector,
    RADS,
    project,
    F,
    immp,
    dot,
    solve,
    sensitivity,
    register,
)


def obtain(r):
    j = int(r.obsid)
    dest = work / f"{j}.npz"
    if dest.exists():
        print("Using local event cache", j, flush=True)
        return
    print("Retrieving", r.url, flush=True)
    if not r.url.startswith("https://heasarc.gsfc.nasa.gov/FTP/chandra/data/byobsid/"):
        raise ValueError("Unexpected archive root")
    ans = requests.get(r.url, timeout=240)
    ans.raise_for_status()
    raw = ans.content
    if hashlib.sha256(raw).hexdigest() != r.sha256:
        raise ValueError(f"Archive file changed for {j}")
    with fits.open(io.BytesIO(gzip.decompress(raw)), memmap=False) as hd:
        ev = hd["EVENTS"]
        h = ev.header
        t = ev.data
        for key, value in header(j).items():
            if key.startswith(("TCRPX", "TCRVL", "TCTYP", "TCDLT")):
                assert h[key] == value
        assert int(h["OBS_ID"]) == j and len(t) == r.event_rows
        ok = (t["energy"] > 200) & (t["energy"] < 9000)
        assert int(ok.sum()) == r.subset_rows
        np.savez_compressed(
            dest,
            x=t["x"][ok].astype("f4"),
            y=t["y"][ok].astype("f4"),
            energy=t["energy"][ok].astype("f4"),
        )
    time.sleep(2)


def events(j):
    h = header(j)
    v = np.load(work / f"{j}.npz")
    u = (v["x"].astype(float) - h["TCRPX11"]) * np.deg2rad(h["TCDLT11"])
    w = (v["y"].astype(float) - h["TCRPX12"]) * np.deg2rad(h["TCDLT12"])
    n, p, q = np.stack(nvector(h["TCRVL11"], h["TCRVL12"])) @ F
    a = (n[2] + p[2] * u + q[2] * w) * RADS
    xy = np.column_stack([(n[k] + p[k] * u + q[k] * w) / a for k in [0, 1]])
    return xy, v["energy"]


def track(j, g):
    # Linear barycentric direction with annual parallax. The sign of a negative
    # stellar parallax is retained, a <1 mas effect in this field.
    n, p, q = nvector(g.ra.to_numpy(), g.dec.to_numpy())
    t = Time(epoch(j), format="jyear", scale="tt")
    earth = get_body_barycentric("earth", t).xyz.to_value("AU")
    d = (epoch(j) - 2017.5) * (
        p * g.pmra.fillna(0).to_numpy()[:, None] + q * g.pmdec.fillna(0).to_numpy()[:, None]
    )
    n = n + (d - earth * g.parallax.fillna(0).to_numpy()[:, None]) * RADS / 1000.0
    a = n @ F
    return a[:, :2] / (a[:, 2:] * RADS)


def part(j, t):
    xy, en = events(j)
    c = track(j, t)
    # Index nearby events in a fixed aperture around each source.
    d, l = cKDTree(c).query(xy, distance_upper_bound=10)
    rows = {}
    for k, u in enumerate(t.itertuples()):
        z = l == k
        rows[u.id] = np.column_stack([xy[z] - c[k], en[z]])
    rows.update(center=c, ids=t.id.to_numpy(dtype="U8"))
    np.savez_compressed(work / f"points{j}.npz", **rows)


def loc(x, h, guess=None):
    # Gaussian kernel maximum for source core against locally slow background.
    c = np.zeros(2) if guess is None else guess
    for s, it in [(max(1.5 * h, 0.75), 12), (h, 55)]:
        for _ in range(it):
            z = x - c
            d2 = immp(z)
            w = np.exp(-d2 / (2 * s * s))
            if w.sum() < 1e-6:
                return None
            step = w @ z / w.sum()
            c = c + step
            if np.linalg.norm(step) < 1e-6:
                break
    z = x - c
    w = np.exp(-immp(z) / (2 * h * h))
    m = np.eye(2) * w.sum() - (z.T * w) @ z / h**2
    ve = (z.T * w**2) @ z
    if np.linalg.eigvalsh(m)[0] <= 1e-8:
        return None
    im = np.linalg.inv(m)
    cov = im @ ve @ im
    neff = w.sum() ** 2 / (w @ w)
    return c, cov, neff, w.sum()


def measure(
    j, psig=0.38, scale=1.2, lo=1200, hi=7000, reflo=500, refhi=7000, partnum=None, tag="base"
):
    t = read("anchors")
    h = header(j)
    f = np.load(work / f"points{j}.npz")
    if f is None:
        return pd.DataFrame()
    centers = f["center"]
    assert np.all(t.id.to_numpy() == f["ids"])
    offaxis = np.sqrt(immp(centers - project(h["RA_NOM"], h["DEC_NOM"]))) / 60
    rows = []
    for k, r in enumerate(t.itertuples()):
        z = f[r.id]
        target = r.id == "P"
        if target:
            p = z[(z[:, 2] >= lo) & (z[:, 2] < hi), :2]
            width = psig
        else:
            p = z[(z[:, 2] >= reflo) & (z[:, 2] < refhi), :2]
            width = (0.4 + 0.018 * offaxis[k] ** 2) * scale
        if partnum is not None:
            p = p[partnum::2]
        if len(p) < 8:
            continue
        # The pulsar timing position is only good to ~2 arcsec. Seed with the dominant local hard X-ray peak.
        if target:
            hist, edges, _ = np.histogram2d(p[:, 0], p[:, 1], bins=80, range=[(-4, 4), (-4, 4)])
            q = np.unravel_index(gaussian_filter(hist, 2.0).argmax(), hist.shape)
            guess = edges[list(q)] + 0.05
        else:
            guess = np.zeros(2)
        fit = loc(p, width, guess)
        if fit is None:
            continue
        c, C, neff, nw = fit
        rows.append(
            dict(
                obs=j,
                epoch=epoch(j),
                id=r.id,
                source_id=r.source_id,
                blind=r.blind,
                ruwe=r.ruwe,
                tag=tag,
                e0=centers[k, 0],
                n0=centers[k, 1],
                off=offaxis[k],
                width=width,
                E=c[0] * 1e3,
                N=c[1] * 1e3,
                se=1e3 * np.sqrt(C[0, 0]),
                sn=1e3 * np.sqrt(C[1, 1]),
                covEN=C[0, 1] * 1e6,
                neff=neff,
                ncore=nw,
                net=len(p),
            )
        )
    return pd.DataFrame(rows)


def allmeas(ids, **kw):
    u = pd.concat([measure(j, **kw) for j in ids], ignore_index=True)
    return u


def keep(q):
    return (q.id == "P") | (
        (q.ncore > 6) & (np.hypot(q.E, q.N) < 2000) & (q.se < 550) & (q.sn < 550) & (q.off < 10)
    )


def choices():
    yield "base", {}
    for s in [0.23, 0.30, 0.48, 0.6, 0.8, 1.0]:
        yield ("psig%.2f" % s, dict(psig=s))
    for s in [0.8, 1.0, 1.5, 1.8, 2.2]:
        yield ("refsig%.2f" % s, dict(scale=s))
    for lo, hi in [
        (500, 7000),
        (1500, 7000),
        (2000, 7000),
        (2500, 7000),
        (1200, 3000),
        (3000, 7000),
    ]:
        yield "target%d_%d" % (lo, hi), dict(lo=lo, hi=hi)
    for lo, hi in [(300, 7000), (700, 7000), (1000, 7000), (500, 2500)]:
        yield "refs%d_%d" % (lo, hi), dict(reflo=lo, refhi=hi)
    for subs in [0, 1]:
        yield f"split{subs}", dict(partnum=subs)


def process():
    rows = []
    for name, params in choices():
        u = allmeas(obs + hold, **params)
        for key in ["published", "holdout", "allACISI", "oldbase", "all"]:
            for rot in [False, True]:
                r = solve(u, groups[key], rot=rot)
                if r:
                    rows.append(dict(test=name, group=key, **r))
                    if key == "allACISI" and not rot:
                        print(
                            name,
                            np.round(
                                [
                                    r[k]
                                    for k in ["pmra", "pmdec", "se", "sn", "pa", "nref", "nobs"]
                                ],
                                2,
                            ),
                            flush=True,
                        )
        if name == "base":
            for s, ps in [(0, 0), (30, 10), (100, 20), (140, 30), (200, 40)]:
                for key in ("published", "holdout", "allACISI"):
                    for rot in [False, True]:
                        r = solve(u, groups[key], rot=rot, sys=s, psys=ps)
                        if r:
                            rows.append(dict(test="floor%i" % s, group=key, **r))
            for key in ("published", "holdout", "allACISI"):
                for rot in [False, True]:
                    r = solve(u, groups[key], rot=rot, robust=False)
                    if r:
                        rows.append(dict(test="noreweight", group=key, **r))
    pd.DataFrame(rows).to_csv(work / "variants.csv", index=False)


def objective(theta, x, width, radius, single=False):
    u = x - theta[:2]
    z = x - theta[2:4]
    sx, sy = np.exp(theta[4:6])
    rho = np.tanh(theta[6])
    A = np.array([[sx**-2, -rho / sx / sy], [-rho / sx / sy, sy**-2]]) / (1 - rho**2)
    rz = z @ A
    f = softmax([theta[7], theta[8], 0.0])
    c = f[0] / (2 * np.pi * width**2) * np.exp(-0.5 * immp(u) / width**2)
    e = f[1] / (2 * np.pi * sx * sy * np.sqrt(1 - rho**2)) * np.exp(-0.5 * dot(z, rz))
    # The nebula is modeled only by a resolved local excess. 4" >> core; extension sensitivity via aperture.
    t = c + e + f[2] / (np.pi * radius**2)
    wc = c / t
    we = e / t
    score = np.empty((len(x), 9))
    score[:, :2] = wc[:, None] * u / width**2
    score[:, 2:4] = we[:, None] * rz
    score[:, 4:6] = we[:, None] * (z * rz - 1)
    score[:, 6] = we * sx * sy * (1 - rho**2) * (rz[:, 0] * rz[:, 1] - A[0, 1])
    score[:, 7] = wc - f[0]
    score[:, 8] = we - f[1]
    if single:
        return score
    return -np.log(t).sum(), -score.sum(0)


def model(z, center, width=0.22, radius=4.0, lo=1200, hi=7000):
    x = z[(z[:, 2] >= lo) & (z[:, 2] < hi), :2] - center
    x = x[immp(x) < radius * radius]
    bounds = [
        (-0.5, 0.5),
        (-0.5, 0.5),
        (-1, 1),
        (-1, 1),
        (np.log(0.38), np.log(1.7)),
        (np.log(0.32), np.log(1.7)),
        (-1.5, 1.5),
        (-6, 6),
        (-6, 6),
    ]
    init = np.array([0.0, 0.0, 0.0, 0.0, np.log(0.7), np.log(0.5), -0.2, 0.0, 0.7])
    b = minimize(
        objective,
        init,
        args=(x, width, radius),
        bounds=bounds,
        jac=True,
        method="L-BFGS-B",
        options={"maxiter": 200, "ftol": 1e-11},
    )
    yh = b.x
    # Covariance profile and sandwich estimates include nuisance covariance.
    eye = np.eye(len(yh)) * 1e-5

    def grad(theta):
        return objective(theta, x, width, radius)[1]

    H = np.stack([(grad(yh + e) - grad(yh - e)) / 2e-5 for e in eye], axis=1)
    h = np.linalg.inv(H)
    s = objective(yh, x, width, radius, True)
    K = h @ (s.T @ s) @ h
    valid = np.linalg.eigvalsh(H).min() > 0 and b.success
    params = softmax([yh[7], yh[8], 0])
    desc = dict(
        fitok=valid,
        loss=b.fun,
        n=len(x),
        fcore=params[0],
        fneb=params[1],
        x0=1000 * yh[0],
        y0=1000 * yh[1],
        x1=1000 * yh[2],
        y1=1000 * yh[3],
        neb_a=np.exp(yh[4]),
        neb_b=np.exp(yh[5]),
        neb_rho=np.tanh(yh[6]),
        serr=np.sqrt(abs(h[0, 0])) * 1e3,
        nerr=np.sqrt(abs(h[1, 1])) * 1e3,
    )
    return center + yh[:2], K[:2, :2], desc


def updates(q, params):
    z = q.copy()
    rows = []
    for i, r in q[q.id == "P"].iterrows():
        j = int(r.obs)
        b = np.load(work / f"points{j}.npz")["P"]
        p, k, d = model(b, np.array([r.E, r.N]) / 1000.0, **params)
        rows.append(dict(obs=j, **d))
        z.loc[i, ["E", "N", "se", "sn", "covEN"]] = [
            p[0] * 1000,
            p[1] * 1000,
            1000 * np.sqrt(k[0, 0]),
            1000 * np.sqrt(k[1, 1]),
            k[0, 1] * 1e6,
        ]
    return z, pd.DataFrame(rows)


def check_psf(q):
    tests = [
        ("psf%.2f" % w, dict(width=w))
        for w in [0.16, 0.18, 0.20, 0.22, 0.24, 0.26, 0.28, 0.30, 0.32]
    ]
    tests += [
        ("r3", dict(radius=3.0)),
        ("r5", dict(radius=5.0)),
        ("hard", dict(lo=2300)),
        ("soft", dict(hi=3000)),
        ("broad", dict(lo=500)),
    ]
    fits = []
    stats = []
    for label, kw in tests:
        z, v = updates(q, kw)
        v["case"] = label
        fits.append(v)
        if label == "psf0.22":
            z[z.id == "P"].to_csv(work / "core_nebula.csv", index=False)
        for g, ids in groups.items():
            for rot in [False, True]:
                sol = solve(z, ids, rot=rot)
                if sol is not None:
                    stats.append(dict(test=label, group=g, **sol))
                    if g == "allACISI" and not rot:
                        print(
                            label,
                            np.round(
                                [sol[k] for k in ["pmra", "pmdec", "se", "sn", "pa"]]
                                + [v.fitok.sum(), v.fcore.median(), v.neb_a.median()],
                                3,
                            ),
                            flush=True,
                        )
    pd.concat(fits, ignore_index=True).to_csv(work / "components.csv", index=False)
    pd.DataFrame(stats).to_csv(work / "alternative.csv", index=False)


field = 684.0
pix = 512


def mosaics(u):
    p = solve(u, allI)
    center = project(p["ra17"], p["dec17"])
    b, _ = register(u)
    b.to_csv(work / "boresight.csv", index_label="obsid")
    bands = [
        (500, 1100),
        (1100, 1700),
        (1700, 5000),
        (580, 710),
        (880, 950),
        (1280, 1430),
        (1810, 2050),
        (2400, 2620),
    ]
    cube = np.zeros((len(bands), pix, pix), dtype=np.int32)
    for j in allI:
        t = b.loc[j]
        x, en = events(j)
        x -= center + np.array([t.x, t.y])
        # Image rows increase to the south and columns increase to the west.
        v = np.floor((0.5 - x / field) * pix).astype(int)
        ok = (v.min(axis=1) >= 0) & (v.max(axis=1) < pix)
        idx = v[:, 0] + pix * v[:, 1]
        for k, (lo, hi) in enumerate(bands):
            z = ok & (en >= lo) & (en < hi)
            cube[k] += np.bincount(idx[z], minlength=pix * pix).reshape(pix, pix).astype(int)
    render(cube)


def stretch(v, smooth=1.6, no=1.0):
    z = np.array([gaussian_filter(u.astype(float), smooth) for u in v])
    f = np.percentile(z, 99.85, axis=(1, 2))
    bg = np.percentile(z, 5, axis=(1, 2))
    m = np.maximum(z - bg[:, None, None] * no, 0) / f[:, None, None]
    return np.moveaxis(m, 0, -1)


def render(c):
    for name, v in [("broad", c[:3]), ("lines", [c[3] + c[4], c[5], c[6] + c[7]])]:
        z = stretch(v, 1.15)
        a = (np.arcsinh(z * 13) / np.arcsinh(13)).clip(0, 1)
        img = Image.fromarray(np.round(a * 255).astype(np.uint8))
        img.save(work / (name + ".webp"), quality=91, method=6)


def main():
    global work
    parser = argparse.ArgumentParser(
        description="Optional public event-list reconstruction. About 945 MB of downloads. Use a new directory for a full hash-checked replay."
    )
    parser.add_argument("workdir", type=Path, help="Use a directory outside findings/")
    parser.add_argument(
        "--variants",
        action="store_true",
        help="Run all centroid and two-component sensitivity checks",
    )
    parser.add_argument("--skip-images", action="store_true")
    args = parser.parse_args()
    work = args.workdir.resolve()
    work.mkdir(parents=True, exist_ok=True)
    anchors = read("anchors")
    for r in read("observations").itertuples():
        obtain(r)
        part(int(r.obsid), anchors)
    u = allmeas(obs + hold)
    u.to_csv(work / "centroids.csv", index=False)
    a = read("centroids")
    assert np.array_equal(u[["obs", "id"]].values, a[["obs", "id"]].values)
    cols = ["E", "N", "se", "sn", "covEN", "e0", "n0", "ncore"]
    np.testing.assert_allclose(u[cols].values, a[cols].values, atol=5e-5, rtol=1e-6)
    print("Centroids verified for the 16 exposures")
    print("ACIS-I", solve(u, allI), flush=True)
    if not args.skip_images:
        mosaics(u)
    if args.variants:
        process()
        check_psf(u)


if __name__ == "__main__":
    main()
