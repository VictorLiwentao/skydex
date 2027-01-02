"""Sensitivity to gas-line stratification, spatial clustering and CCD coverage."""

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from common import DT
from geometry import constraints, positive, vectors


def colors(folder, measured, lever):
    """How big could a stationary two-layer, two-passband effect be?

    The later response here is an explicit model, not a measured sensitivity
    for either POSS-II scan. Gas line fluxes include only reported transitions.
    """
    z = pd.read_csv(folder / "lines.csv")
    tm = z.POSS_Red.to_numpy()
    tm = tm / tm[2]
    tz = z.ZTF_r.to_numpy()
    tz = tz / tz[2]
    rows = []
    positions = np.linspace(-20, 20, 401)
    sigma = 3.0

    def combine(x, frac, offset):
        return (1.0 - frac) * np.exp(-0.5 * (x / sigma) ** 2) + frac * np.exp(
            -0.5 * ((x - offset) / sigma) ** 2
        )

    for aperture in ("3i", "3j", "3m"):
        f = z[aperture].to_numpy()
        for scenario, late in [("halfway", (tm + tz) * 0.5), ("broad", tz), ("flat", np.ones_like(tz))]:
            for label, displaced in [
                ("SII", z.wave_A > 6700),
                ("SII+OI", (z.wave_A > 6700) | (z.wave_A < 6400)),
            ]:

                def fraction(response):
                    a = f * response
                    return np.sum(a[displaced]) / np.sum(a)

                first, second = fraction(tm), fraction(late)
                for offset in [0.5, 1.0, 2.0, 5.0]:
                    old = combine(positions, first, offset)

                    def mismatch(delta):
                        new = combine(positions + delta, second, offset)
                        return 1.0 - np.corrcoef(old, new)[0, 1]

                    shift = minimize_scalar(mismatch, bounds=(-9.0, 9.0), method="bounded").x
                    rows.append(
                        dict(
                            aperture=aperture,
                            scenario=scenario,
                            layer=label,
                            early_fraction=first,
                            late_fraction=second,
                            offset=offset,
                            centroid=(second - first) * offset,
                            profile=shift,
                            cancel_observed=measured / (second - first),
                            mimic_slowdown=(measured - lever * 0.25 / 4000.0 * DT) / (second - first),
                        )
                    )
    return pd.DataFrame(rows)


def weighted_medians(samples, mass):
    order = np.argsort(samples, axis=1)
    a = np.take_along_axis(samples, order, axis=1)
    w = np.take_along_axis(mass, order, axis=1)
    hit = np.cumsum(w, axis=1) >= 0.5 * w.sum(axis=1)[:, None]
    return a[np.arange(len(a)), np.argmax(hit, axis=1)]


def arc_blocks(surveys, n_draws=2000):
    """Perturb whole sky blocks and calibration cells. No formal coverage claim."""
    out = []
    rng = np.random.default_rng(9851)
    for key, h in surveys.items():
        # Repeat observations of the same patch are not new sky samples.
        h = h[(h.angle < 90.0) & (h.radius > 900) & (h.radial > 0.7)].copy()
        if h.empty:
            continue
        h = h.groupby(["field", "E", "N"], as_index=False).agg(
            mu=("mu", "median"),
            x=("x", "first"),
            y=("y", "first"),
            u=("u", "first"),
            v=("v", "first"),
            angle=("angle", "first"),
            dt=("dt", "median"),
        )
        sector = (h.angle.to_numpy() // 30).astype(int)
        _, cell = np.unique(h.field.to_numpy(), return_inverse=True)
        sigma = 0.06 if key in ("AB", "AC") else 0.015
        for width in (120.0, 240.0, 360.0):
            _, group = np.unique(
                np.floor(h[["x", "y"]].to_numpy() / width).astype(int), axis=0, return_inverse=True
            )
            mass = rng.exponential(size=(n_draws, group.max() + 1))[:, group]
            err = rng.normal(0.0, sigma, size=(n_draws, cell.max() + 1, 2))[:, cell]
            sample = (
                h.mu.to_numpy()
                + np.sum(err * h[["u", "v"]].to_numpy(), axis=-1) * 1000.0 / h.dt.to_numpy()
            )
            med = []
            for s in range(3):
                k = sector == s
                draws = weighted_medians(sample[:, k], mass[:, k])
                med.append(draws)
                out.append(
                    dict(
                        survey=key,
                        block=width,
                        quantity=f"PA {30*s}",
                        patches=int(k.sum()),
                        blocks=len(np.unique(group[k])),
                        point=h.mu[k].median(),
                        p025=np.quantile(draws, 0.025),
                        p975=np.quantile(draws, 0.975),
                    )
                )
            for s in (1, 2):
                draws = med[0] - med[s]
                out.append(
                    dict(
                        survey=key,
                        block=width,
                        quantity=f"North minus PA {30*s}",
                        patches=int(np.sum((sector == 0) | (sector == s))),
                        blocks=len(np.unique(group[(sector == 0) | (sector == s)])),
                        point=h.mu[sector == 0].median() - h.mu[sector == s].median(),
                        p025=np.quantile(draws, 0.025),
                        p975=np.quantile(draws, 0.975),
                    )
                )
    return pd.DataFrame(out)


def camera_sensitivity(h, n_draws=1000):
    rng = np.random.default_rng(149)
    rows = []
    for i, d in h.groupby("i"):
        x, n, flip = vectors(d)
        m = constraints(x, n, full=False)
        years = d.dt.median()
        radius = np.sum(x * n, axis=1)
        readings = d.q.to_numpy() * flip / d.norm.to_numpy()
        _, cell = np.unique(d.field.to_numpy(), return_inverse=True)
        _, block = np.unique(np.floor(x / 240).astype(int), axis=0, return_inverse=True)
        ref = positive(m)
        for width in (0.0, 0.015):
            out = []
            for j in range(n_draws):
                w = positive(m, rng.exponential(size=block.max() + 1)[block])
                if w is None:
                    continue
                offset = rng.normal(0.0, width, size=(cell.max() + 1, 2))[cell]
                q = w @ (readings + np.sum(n * offset, axis=1))
                out.append(1.0e6 * q / ((w @ radius) * years))
            rows.append(
                dict(
                    pair=i,
                    within_field_shift=width,
                    n=len(d),
                    used=len(out),
                    west_weight=ref[d.field == "west"].sum(),
                    max_weight=ref.max(),
                    leverage=ref @ radius,
                    p025=np.quantile(out, 0.025),
                    p975=np.quantile(out, 0.975),
                )
            )
    return pd.DataFrame(rows)


def cross_comparison(mixed):
    from geometry import solve

    rows = []
    for (plate, day), x in mixed.groupby(["plate", "end"]):
        for subset, d in [
            ("all", x),
            ("high quality", x[(x.rho > 0.90) & (x.coverage > 0.52) & (x.amp > 0.4) & (x.amp < 1.6)]),
        ]:
            for name in ["q", "reverse"]:
                h = d.dropna(subset=[name])
                if len(h) < 10:
                    continue
                z = solve(h, h.dt.median(), name, full=False)
                rows.append(
                    dict(
                        plate=plate,
                        date=day,
                        subset=subset,
                        method=name,
                        n=len(h),
                        dt=h.dt.median(),
                        median=h[name].median(),
                        positive=(h[name] > 0).sum(),
                        lever=z["lever"] if z else np.nan,
                        ppm=z["ppm"] if z else np.nan,
                    )
                )
    return pd.DataFrame(rows)


def triangles(locked, mixed, ccd):
    """Four actual images, all six edges, one unchanging set of normals and weights."""
    from geometry import solve

    keys = ["field", "E", "N"]
    d = locked.copy().rename(columns={"q": "AB"})
    years = {"AB": DT}
    for (plate, date), f in mixed.groupby(["plate", "end"]):
        name = plate + str(date)[:4]
        years[name] = f.dt.median()
        q = f[keys + ["q", "coverage", "amp", "rho"]].copy()
        q["ok_" + name] = (q.coverage > 0.52) & (q.rho > 0.90) & q.amp.between(0.4, 1.6)
        d = d.merge(q[keys + ["q", "ok_" + name]].rename(columns={"q": name}), on=keys)
    q = ccd[ccd.i == 0]
    years["2018_2026"] = q.dt.median()
    d = d.merge(q[keys + ["q"]].rename(columns={"q": "2018_2026"}), on=keys).dropna(subset=list(years))
    good = d[[c for c in d if c.startswith("ok_")]].all(axis=1)
    for end in ["2018", "2026"]:
        d["AB" + end] = d.AB + d["B" + end] - d["A" + end]
    for start in ["A", "B"]:
        d[start + "18_26"] = d[start + "2018"] + d["2018_2026"] - d[start + "2026"]
    rows = []
    for label, h in [("all", d), ("quality", d[good])]:
        base = solve(h, DT, "AB", full=False)
        for key in [*years, "AB2018", "AB2026", "A18_26", "B18_26"]:
            y = h[key].to_numpy()
            mean = base["local"] @ y
            dt = years.get(key, np.nan)
            rows.append(
                dict(
                    set=label,
                    edge=key,
                    n=len(h),
                    years=dt,
                    median=np.median(y),
                    median_abs=np.median(abs(y)),
                    positive=(y > 0).sum(),
                    lever=base["lever"],
                    weighted=mean,
                    ppm=1.0e6 * mean / (base["lever"] * dt),
                )
            )
    return pd.DataFrame(rows)


def directional_checks(red, green):
    """Same-season controls scaled to an eight-year interval, with no bulk subtraction."""
    records = []
    for name, d in [("r", red), ("g", green)]:
        angle = np.degrees(np.arctan2(d.x, d.y)) % 360
        radius = np.hypot(d.x, d.y)
        radial = (d.x * d.u + d.y * d.v) / radius
        h = d.assign(sector=(angle // 30.0).astype(int) * 30)
        h = h[(radius > 900) & (radial > 0.70) & (angle < 90)]
        for (i, j, k), q in h.groupby(["i", "j", "sector"]):
            dt = q.dt.median()
            years = dt if dt > 1.0 else 8.0
            records.append(
                dict(
                    filter=name,
                    i=i,
                    j=j,
                    matched=j - i == 3,
                    sector=k,
                    n=len(q),
                    actual=dt,
                    scale=years,
                    raw_mas=1000.0 * (q.q / q.norm).median(),
                    equivalent=1000.0 * (q.q / q.norm).median() / years,
                    corrected=1000.0 * (q.clean / q.norm).median() / years,
                )
            )
    return pd.DataFrame(records)


def wavelength_checks(d):
    """Same-region broad-band color offsets, so small time shifts can be put in context."""
    radius = np.hypot(d.x, d.y)
    angle = np.degrees(np.arctan2(d.x, d.y)) % 360
    radial = (d.x * d.u + d.y * d.v) / radius
    d = d.assign(sector=(angle // 30.0).astype(int) * 30, era=np.where(d.i < 3, 2018, 2026))
    d = d[(radius > 900) & (radial > 0.70) & (angle < 90)]
    rows = []
    for key, h in [("all", d), ("corr", d[d.rho > 0.80]), ("slit", d[d.z > 0.8])]:
        for (sector, era), q in h.groupby(["sector", "era"]):
            g = q.groupby(["field", "E", "N"], as_index=False)[["q", "slit", "reverse", "rho"]].median()
            rows.append(
                dict(
                    test=key,
                    sector=sector,
                    era=era,
                    n=len(g),
                    shift=g.q.median(),
                    abs_shift=g.q.abs().median(),
                    pos=(g.q > 0).sum(),
                    rho=g.rho.median(),
                    reverse=g.reverse.median(),
                    slit=g.slit.median(),
                )
            )
    return pd.DataFrame(rows)
