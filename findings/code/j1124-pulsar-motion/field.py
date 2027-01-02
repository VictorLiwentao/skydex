"""Gaia consequences. All comparisons are angular and conditional on an adopted clock.
The G=15.36 example was found during exploration. It is not a published association.
"""

import numpy as np, pandas as pd
from registration import read, nvector, RADS, psr, immp, dot, solve, allI
from optical import obasis, gnom, estimate

ILLUSTRATION = 5339170881903707136
LITERATURE = [
    5339171053702282112,
    5339171019342516608,
    5339171019342516352,
    5339170847543846656,
    5339170847543834240,
    5339170847543832320,
    5339170847543831168,
    5339170808840074752,
]
KMS = 1.022712165045695e-3  # pc traversed in 1 kyr at 1 km/s


def then(g, kyr, radial=0.0, distance=6200.0):
    n, p, q = nvector(g.ra.to_numpy(), g.dec.to_numpy())
    tau = np.asarray(kyr)
    m = p * g.pmra.to_numpy()[:, None] + q * g.pmdec.to_numpy()[:, None]
    # Linear space motion, using present space velocity and distance. Positive RV recedes.
    r = (
        n * (1.0 - np.atleast_1d(tau)[:, None] * KMS * radial / distance)
        - RADS * np.atleast_1d(tau)[:, None] * m
    ) @ obasis
    return r[:, :2] / (r[:, 2:] * RADS)


def summarize_signs(g, p):
    # Equal-sized circular search apertures at a fixed 2 kyr. No priors for distance or luminosity are applied.
    ref = gnom(p["ra17"], p["dec17"])
    rows = []
    for magnitude in (17.5, 18.3):
        q = g[g.pmra.notna() & g.pmdec.notna() & (g.phot_g_mean_mag < magnitude)]
        yy = then(q, 2.0)
        negative = np.linalg.norm(yy - (ref - 2.0 * np.array([-16.8, -12.0])), axis=1)
        positive = np.linalg.norm(yy - (ref - 2.0 * np.array([16.8, -12.0])), axis=1)
        y = -2.0 * np.array([-16.8, -12.0])
        theta = np.arange(360) * np.pi / 180.0
        cloud = ref + np.linalg.norm(y) * np.stack([np.cos(theta), np.sin(theta)], axis=1)
        minima = np.array([np.min(np.linalg.norm(yy - r, axis=1)) for r in cloud])
        for radius in (3, 5, 10, 20, 30):
            rows.append(
                dict(
                    G_limit=magnitude,
                    n=len(q),
                    aperture_arcsec=radius,
                    negative=int(np.sum(negative < radius)),
                    positive=int(np.sum(positive < radius)),
                    both=int(np.sum((negative < radius) & (positive < radius))),
                    rotations_with_star=int(np.sum(minima < radius)),
                    rotations=360,
                )
            )
    return pd.DataFrame(rows)


def field(p, opt):
    z = opt.iloc[0]
    center = np.array([z.e0, z.n0])
    t = z.t + 0.0175
    s = read("stars")
    f = read("faint")
    # No parallax cut. Keep objects lacking motions in the denominator.
    g = pd.concat([s, f], ignore_index=True)
    assert len(g) == g.source_id.nunique()
    x = gnom(g.ra.values, g.dec.values)
    valid = g.pmra.notna() & g.pmdec.notna()
    xy = then(g, t)
    dist = np.linalg.norm(xy - center, axis=1)
    g["offset"] = dist
    g["present"] = np.linalg.norm(x - center, axis=1)
    areas = []
    for label, sel in [
        ("17.5", g.phot_g_mean_mag < 17.5),
        ("18.3", g.phot_g_mean_mag < 18.3),
        ("all", np.ones(len(g), bool)),
    ]:
        q = g[sel & valid].nsmallest(1, "offset").iloc[0]
        n = len(g[sel])
        missing = len(g[sel & ~valid])
        k = int(g.loc[sel & valid, "offset"].idxmin())
        # Rotate the adopted birth position around the current pulsar. This measures local crowding only.
        b = gnom(p["ra17"], p["dec17"])
        theta = np.arange(360) * np.pi / 180.0
        rot = b + np.linalg.norm(b - center) * np.stack([np.cos(theta), np.sin(theta)], axis=1)
        near = np.array([np.min(np.linalg.norm(xy[sel & valid] - r, axis=1)) for r in rot])
        areas.append(
            dict(
                limit=label,
                returned=n,
                with_pm=int((sel & valid).sum()),
                missing=missing,
                missing_min=g.loc[sel & ~valid, "present"].min(),
                min_sep=q.offset,
                source_id=g.source_id.loc[k],
                G=q.phot_g_mean_mag,
                angles_closer=int((near <= q.offset).sum()),
                median_control=np.median(near),
            )
        )
    dr3 = read("dr3")
    p3 = then(dr3, -0.0015)
    b = g.set_index("source_id").loc[dr3.source_id].reset_index()
    sep = 1e3 * np.linalg.norm(then(b, 0.0) - p3, axis=1)
    assert np.max(sep) < 25
    short = pd.DataFrame(
        dict(
            source_id=b.source_id,
            match_mas=sep,
            DR3_G=dr3.phot_g_mean_mag,
            DR4_G=b.phot_g_mean_mag,
            raw_pi=b.parallax,
            minus_bias=b.parallax - b.tentative_parallax_bias,
            ruwe=b.ruwe,
            offset=b.offset,
            DR3_offset=np.linalg.norm(then(dr3, t - 0.0015) - center, axis=1),
        )
    )
    # Favor close approaches. Extreme radial motion, clock and zero-point sensitivities are separate from statistical errors.
    for tag, cen, age in [
        ("optical", center, t),
        ("extra_scatter", opt.iloc[1][["e0", "n0"]].values.astype(float), opt.iloc[1].t + 0.0175),
        ("equal_weights", opt.iloc[2][["e0", "n0"]].values.astype(float), opt.iloc[2].t + 0.0175),
        ("LSR", center + np.array([6.2, -1.7]) * t, t),
    ]:
        for vel in [-500, 0, 500]:
            d = np.linalg.norm(then(b, age, radial=vel, distance=5400) - cen, axis=1)
            short[tag + "_" + str(vel)] = d
    # A conservative triangle inequality for the G=15.36 example. Restrict to the nominal optical origin and age here.
    # Allow a 0.2 mas/yr systematic vector plus three standard deviations along the worst measured axis and 50 mas of position error.
    cov = np.zeros((len(b), 2, 2))
    cov[:, 0, 0] = b.pmra_error**2
    cov[:, 1, 1] = b.pmdec_error**2
    cov[:, 1, 0] = cov[:, 0, 1] = b.pmra_pmdec_corr * b.pmra_error * b.pmdec_error
    short["pm_allowance"] = 0.05 + 1.002 * t * (0.2 + 3 * np.sqrt(np.linalg.eigvalsh(cov)[:, 1]))
    short["stress_min"] = (
        short[["optical_-500", "optical_0", "optical_500"]].min(axis=1) - short.pm_allowance
    )
    # Holding the same pulsar position and nominal two-thousand-year time, compare signs only.
    ref = gnom(p["ra17"], p["dec17"])
    for tag, mu in [
        ("negative", [-16.8, -12]),
        ("positive", [16.8, -12]),
        ("acis", [p["pmra"], p["pmdec"]]),
    ]:
        short[tag + "_2kyr"] = np.linalg.norm(then(b, 2.0) - (ref - 2.0 * np.array(mu)), axis=1)
    # Show whether the illustration is an artefact of our particular reference point or age within the 2–3 kyr interval.
    rows = []
    st = b[b.source_id == ILLUSTRATION]
    for origins, ref in [("xray", gnom(p["ra17"], p["dec17"])), ("timing", gnom(*psr))]:
        for age in [1.5, 2.0, 2.5, 3.0]:
            r = then(st, age)[0]
            for tag, mu in [
                ("negative", [-16.8, -12]),
                ("positive", [16.8, -12]),
                ("acis", [p["pmra"], p["pmdec"]]),
            ]:
                result = np.linalg.norm(r - (ref - age * np.array(mu)))
                rows.append(dict(ref=origins, age=age, motion=tag, separation=result))
    return pd.DataFrame(areas), short, pd.DataFrame(rows)


if __name__ == "__main__":
    p = solve(read("centroids"), allI)
    opt = estimate(p["ra17"], p["dec17"])
    a, b, c = field(p, opt)
    print(a.round(3).to_string(index=False))
    print(
        b[
            [
                "source_id",
                "match_mas",
                "offset",
                "DR3_offset",
                "stress_min",
                "LSR_0",
                "negative_2kyr",
                "positive_2kyr",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )
    print(c[c.ref == "xray"].round(3).to_string(index=False))
    print(opt.round(4).to_string(index=False))
