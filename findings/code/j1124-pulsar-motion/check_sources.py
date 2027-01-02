"""Optional source checks. See README for public archive downloads and required filenames."""

from pathlib import Path
import argparse, tarfile, io, re, subprocess, hashlib
import numpy as np, pandas as pd
from scipy.ndimage import gaussian_filter, uniform_filter, maximum_filter
from scipy.spatial import cKDTree
from registration import read, BASE, project, psr, immp, ejecta
from optical import gnom
import rebuild


def pulsar(f):
    # Do not extract a tarball onto disk. Read only the named database member.
    with tarfile.open(f, "r:gz") as ar:
        text = ar.extractfile("psrcat_tar/psrcat.db").read().decode("latin1")
    print(text.splitlines()[0])
    block = next(b for b in text.split("@") if re.search(r"(?m)^PSRJ\s+J1124-5916\b", b))
    print("ATNF rows for J1124-5916")
    for row in block.splitlines():
        if row.startswith(("PSRJ ", "PMRA ", "PMDEC ", "RAJ ", "DECJ ")):
            print(row)
    if "CATALOGUE 2.9.0" in text[:100]:
        assert re.search(r"PMRA\s+-17\s+6\s+lppg22", block)
        assert re.search(r"PMDEC\s+-12\s+4\s+lppg22", block)
    else:
        print("Different archive version. Check whether the catalogue has been updated.")


def winkler(f):
    txt = subprocess.run(
        ["pdftotext", "-layout", str(f), "-"], check=True, capture_output=True
    ).stdout.decode()
    rows = [
        s.split()
        for s in txt.splitlines()
        if re.match(r"^ +[0-9]{1,2} +[-0-9]+\.[0-9] +[-0-9]+\.[0-9] ", s)
    ]
    np.testing.assert_allclose(np.asarray(rows, dtype=float), read("knots").values)
    print("All 67 filaments match Table 2")


def blind(j, g):
    xp, en = rebuild.events(j)
    x = xp[(en > 500) & (en < 7000)]
    good = np.max(np.abs(x), axis=1) < 780
    v = np.floor(x[good] + 780).astype(int)
    img = (
        np.bincount(v[:, 0] * 1560 + v[:, 1], minlength=1560**2).reshape(1560, 1560).astype(float)
    )
    smooth = gaussian_filter(img, 1.2)
    small = uniform_filter(img, 5) * 25
    ann = (uniform_filter(img, 17) * 17**2 - uniform_filter(img, 9) * 9**2) * 25 / (17**2 - 9**2)
    sig = (small - ann) / np.sqrt(ann + 2.0)
    q = (smooth == maximum_filter(smooth, 7)) & (sig > 5) & (small >= 10)
    ij = np.where(q)
    u = np.column_stack(ij).astype(float) - 779.5
    r = np.linalg.norm(u, axis=1)
    rr = np.linalg.norm(u - project(*psr), axis=1)
    ext = small[ij] - ann[ij]
    ix = (r > 290) & (r < 690)
    field = x[np.linalg.norm(x, axis=1) > 273]
    tree = cKDTree(field)
    gp = rebuild.track(j, g)
    tg = cKDTree(gp)
    rows = []
    for u0, R, net in zip(u[ix], r[ix], ext[ix]):
        pos = field[tree.query_ball_point(u0, 8.0)]
        if len(pos) < 5:
            continue
        scale = max(0.7, 0.18 * (R / 60) ** 2 / 10 + 0.45)
        c = u0.copy()
        for scale1 in [1.5 * scale] * 8 + [scale] * 20:
            d2 = immp(pos - c)
            wc = np.exp(-d2 / (2 * scale1**2))
            c = (wc @ pos) / wc.sum()
        sep, ii = tg.query(c, k=2)
        z = g.iloc[ii[0]]
        rows.append(
            dict(
                obs=j,
                E=c[0],
                N=c[1],
                r=R,
                n=len(pos),
                sn=net,
                sep=sep[0],
                sep2=sep[1],
                source_id=g.source_id.iloc[ii[0]],
                G=z.phot_g_mean_mag,
                pmra=z.pmra,
                pmdec=z.pmdec,
                ruwe=z.ruwe,
                dE=c[0] - gp[ii[0], 0],
                dN=c[1] - gp[ii[0], 1],
            )
        )
    return pd.DataFrame(rows).sort_values("sn", ascending=False)


def gaia(folder, events):
    jobs = read("gaia_queries")
    data = {}
    for r in jobs.itertuples():
        f = folder / (r.name + ".csv")
        q = pd.read_csv(f, low_memory=False)
        if len(q) != r.rows:
            print(r.name, "row count changed from", r.rows, "to", len(q))
        data[r.name] = q
    # Field sample, brightest and more distant anchors, and DR3 rematches.
    p = data["g292thin"]
    z = gnom(p.ra.to_numpy(), p.dec.to_numpy())
    idx = np.linalg.norm(z - gnom(*ejecta), axis=1) < 270
    selected = p[idx].set_index("source_id")
    stars = read("stars").set_index("source_id")
    faint = read("faint").set_index("source_id")
    assert sorted(selected.index) == sorted(list(stars.index) + list(faint.index))
    for y in [stars, faint, read("dr3").set_index("source_id")]:
        inputs = selected if len(y) > 9 else data["jdr3"].set_index("source_id")
        cols = ["ra", "dec", "pmra", "pmdec", "phot_g_mean_mag"]
        np.testing.assert_allclose(
            inputs.loc[y.index, cols].values, y[cols].values, atol=1e-8, rtol=5e-9
        )
    print("Full field selection and DR3 identifications checked")
    refs = read("anchors")
    refs = refs[refs.id != "P"].set_index("source_id")
    g = data["field11"]
    g = g[g.pmra.notna() & g.pmdec.notna()].copy()
    yes = np.max(np.abs(project(g.ra.to_numpy(), g.dec.to_numpy())), axis=1) < 1000
    g = g[yes].reset_index(drop=True)
    long = data["chandrarefs"]
    long = long[long.pmra.notna() & long.pmdec.notna()].copy()
    compare = (
        pd.concat([g, long], ignore_index=True).drop_duplicates("source_id").set_index("source_id")
    )
    cols = ["ra", "dec", "pmra", "pmdec", "parallax", "ruwe"]
    np.testing.assert_allclose(compare.loc[refs.index, cols].values, refs[cols].values, atol=1e-10)
    # Nearest match to Long et al. (2022) Table 3 after back-projection to 2016.0
    old = read("long_stars")
    xy = project(old.ra.to_numpy(), old.dec.to_numpy())
    observed = (
        project(long.ra.to_numpy(), long.dec.to_numpy()) - 0.0015 * long[["pmra", "pmdec"]].values
    )
    ds, ii = cKDTree(observed).query(xy)
    expected = refs.set_index("id", append=True).reset_index().set_index("id")
    assert (
        np.all(long.source_id.values[ii] == expected.loc[old.id].source_id.values)
        and ds.max() < 0.05
    )
    print("Long reference stars matched. Largest 2016 residual in mas", round(1000 * ds.max(), 3))
    if events:
        rebuild.work = events
        raw = pd.concat([blind(j, g) for j in [8221, 19892, 19899]], ignore_index=True)
        counts = raw[raw.sep < 1.3].groupby("source_id").obs.nunique()
        ids = sorted(counts[counts >= 2].index)
        assert ids == sorted(refs.index[refs.blind])
        print("Sources recovered in blind X-ray search:", len(ids))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--atnf", type=Path, help="Downloaded psrcat_pkg.tar.gz")
    p.add_argument("--winkler", type=Path, help="Downloaded arXiv:0810.1935 PDF. Needs pdftotext")
    p.add_argument(
        "--gaia", type=Path, help="Directory with TAP CSV submissions named like the .adql files"
    )
    p.add_argument(
        "--events",
        type=Path,
        help="Work cache from rebuild.py for optional blind source-list verification. Requires --gaia",
    )
    a = p.parse_args()
    if a.atnf:
        pulsar(a.atnf)
    if a.winkler:
        winkler(a.winkler)
    if a.gaia:
        gaia(a.gaia, a.events)
