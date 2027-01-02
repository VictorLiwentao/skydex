"""Independent optical expansion test from Winkler et al. (2009), Table 2."""

from registration import nvector, read, RADS, immp, dot, psr, Time
import numpy as np, pandas as pd

base = ((11 + 24 / 60 + 31 / 3600) * 15, -(59 + 15 / 60 + 30 / 3600))
obasis = np.stack(nvector(*base))[[1, 2, 0], :].T


def gnom(ra, dec):
    r = nvector(ra, dec)[0] @ obasis
    return r[..., 0:2] / r[..., 2:] * 1 / RADS


def radec(v):
    z = obasis[:, 2] + (v * RADS) @ obasis[:, :2].T
    return np.stack(
        (
            np.rad2deg(np.arctan2(z[..., 1], z[..., 0])) % 360,
            np.rad2deg(np.arcsin(z[..., 2] / np.sqrt(immp(z)))),
        ),
        axis=-1,
    )


def expansion(z, w, excess=0.0, unweighted=False):
    # w shape B,N counting knot multiplicities. Returns E,N center and age in kyr.
    s = z[["sx", "sy"]].values
    x = z[["x", "y"]].values
    mu = z[["mux", "muy"]].values
    a = np.ones_like(s) if unweighted else 1 / (s**2 + excess**2)
    h = w @ a
    xbar = (w @ (x * a)) / h
    mbar = (w @ (mu * a)) / h
    cov = w @ (x * mu * a) - h * xbar * mbar
    var = w @ (x * x * a) - h * xbar * xbar
    t = var.sum(1) / cov.sum(1)
    c = xbar - t[:, None] * mbar
    return np.column_stack((c, t))


def trial(z, n=50000, **kwargs):
    rng = np.random.default_rng(292)
    count = rng.multinomial(len(z), np.ones(len(z)) / len(z), size=n)
    return expansion(z, count, **kwargs)


def predicted(ra, dec, result, tepoch=2017.5):
    # Measured star location x(tepoch), SN center x(2000 - t), t in kyr.
    return (gnom(ra, dec) - result[:, :2]) / (result[:, 2:] + (tepoch - 2000.0) / 1000)


def estimate(ra, dec):
    z = read("knots")
    assert len(z) == 67
    rows = []
    for name, params in [
        ("quoted", {}),
        ("5mas", {"excess": 5}),
        ("unweighted", {"unweighted": True}),
    ]:
        x = expansion(z, np.ones((1, len(z))), **params)
        b = trial(z, **params)
        mu = predicted(ra, dec, b)
        v = predicted(ra, dec, x)[0]
        # Fermi timing at the frequency reference epoch in Ray et al. Table 7.
        # It has a timing-noise caveat and is used as a location check only.
        tepoch = Time(54683.281414, format="mjd", scale="tdb").jyear
        fermi = predicted(*psr, x, tepoch=tepoch)[0]
        cov = np.cov(mu.T)
        sig = np.std(b, axis=0)
        r = radec(x[:, :2])[0]
        # Quoted errors are smaller than the observed scatter. Use knot bootstrap above.
        resid = z[["mux", "muy"]].values - (z[["x", "y"]].values - x[0, :2]) / x[0, 2]
        reduced = np.sum((resid / z[["sx", "sy"]].values) ** 2) / (2 * len(z) - 3)
        rows.append(
            dict(
                method=name,
                e0=x[0, 0],
                n0=x[0, 1],
                ra_c=r[0],
                de_c=r[1],
                t=x[0, 2],
                sig_t=sig[2],
                sig_e0=sig[0],
                sig_n0=sig[1],
                mu_E=v[0],
                mu_N=v[1],
                sig_E=np.sqrt(cov[0, 0]),
                sig_N=np.sqrt(cov[1, 1]),
                covEN=cov[0, 1],
                chi2_per_dof=reduced,
                fermi_E=fermi[0],
                fermi_N=fermi[1],
            )
        )
    return pd.DataFrame(rows)


def sectors(ra, dec):
    # Spatial sensitivity and alternate rest-frame interpretation. Sectors follow the observed knot locations.
    z = read("knots")
    a = expansion(z, np.ones((1, len(z))))[0]
    d = z[["x", "y"]].values - a[:2]
    bearing = np.degrees(np.arctan2(d[:, 0], d[:, 1])) % 360
    rows = []
    for width in (45, 90, 180):
        for start in np.arange(0, 360, 30):
            keep = (bearing - start) % 360 >= width
            q = expansion(z, keep[None, :].astype(float))
            mu = predicted(ra, dec, q)[0]
            rows.append(
                dict(
                    remove_from=start,
                    span=width,
                    n=int(keep.sum()),
                    age=q[0, 2],
                    e0=q[0, 0],
                    n0=q[0, 1],
                    mu_E=mu[0],
                    mu_N=mu[1],
                )
            )
    return pd.DataFrame(rows)
