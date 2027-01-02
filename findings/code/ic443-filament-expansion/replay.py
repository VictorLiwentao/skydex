"""Recompute all angular-growth diagnostics from the distributed measurement tables."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from common import HERE, DT, YEARS, design, write_csv
from geometry import solve, synthetic, stress
from diagnostics import colors, arc_blocks, camera_sensitivity, cross_comparison, triangles
from refraction import diagnostic
import stripes
from diagnostics import directional_checks, wavelength_checks

YEARS_AC = YEARS["C"] - YEARS["A"]
DRIFT = np.array([0.401, -1.775])


def read(folder, key):
    return pd.read_csv(folder / (key + ".csv"))


def add_record(records, label, d, years=DT, column="q", full=True, origin=(0.0, 0.0)):
    d = d[d[column].notna()]
    z = solve(d, years, column, full, origin)
    if z is None:
        records.append(dict(test=label, n=len(d), full=full))
        return
    records.append(
        dict(
            test=label,
            n=len(d),
            full=full,
            positive=(d[column] > 0.0).sum(),
            support=(z["w"] > 0.0).sum(),
            max_weight=z["w"].max(),
            neff=z["effective"],
            lever=z["lever"],
            shift=z["q"],
            years=years,
            ppm=z["ppm"],
        )
    )
    return z


def photographic(folder, tables, draws):
    g = read(folder, "primary")
    r = []
    main = add_record(r, "A to B", g)
    synthetic(g, main)
    add_record(r, "A to B, translation only", g, full=False)
    add_record(r, "A to C, reselected", read(folder, "alternate"), YEARS_AC)
    add_record(r, "A to C, same ridges", g, YEARS_AC, "ac")
    # The 93-day control is put on the same 42-year scale. It is not an annual rate.
    add_record(r, "C to B, 42-year scale", g, DT, "cb")
    for key in ("reverse", "linear", "mask15", "psf", "bright", "faint"):
        add_record(r, key, g, DT, key)
    add_record(r, "slit", g[g["corr"] > 0.91], DT, "slit")
    for key in ("wide", "plus62", "plus100"):
        q = read(folder, key)
        add_record(r, key, q)
        matched = q.merge(g[["field", "E", "N"]], on=["field", "E", "N"])
        add_record(r, key + " common", matched)
    radius = np.hypot(g.x, g.y)
    radial = (g.x * g.u + g.y * g.v) / radius
    for label, q in [
        ("no west", g[g.x > 0]),
        ("no NW", g[~((g.x < 0) & (g.y > 0))]),
        ("no north", g[g.y < 700]),
        ("no south", g[g.y > -800]),
        ("outer", g[radius > 1000]),
        ("radial", g[radial > 0.6]),
        ("high gradient", g[g.grad > 150]),
        ("high correlation", g[g.rho > 0.95]),
    ]:
        add_record(r, label, q)
        add_record(r, label + " translation only", q, full=False)
    for tag in sorted(g.field.unique()):
        add_record(r, "omit " + tag, g[g.field != tag])
    for east in [-600, -300, 0, 300, 600]:
        for north in [-600, -300, 0, 300, 600]:
            add_record(r, f"orientation {east} {north}", g, origin=(east, north))
    tables["sensitivity"] = pd.DataFrame(r)
    tables["stratification"] = colors(HERE, main["q"], main["lever"])
    weights = g[["field", "E", "N", "x", "y", "u", "v", "norm", "q"]].copy()
    weights["weight"] = main["w"]
    weights["contribution_ppm"] = main["local"] * g.q.to_numpy() / main["lever"] / DT * 1.0e6
    tables["weights"] = weights
    rows = []
    for size in (120.0, 240.0, 360.0, 540.0):
        draws_used = stress(g, DT, size, draws)
        for i, name in enumerate(["position blocks", "blocks + 0.06 arcsec"]):
            lo, med, hi = np.quantile(draws_used[:, i], [0.025, 0.50, 0.975])
            rows.append(
                dict(test=name, block_arcsec=size, used=len(draws_used), low=lo, median=med, high=hi)
            )
    tables["resampling"] = pd.DataFrame(rows)
    p = main["ppm"] * 1.0e-6
    print(
        f"Photographic {len(g)} ridges, {main['q']:.5f} arcsec / {main['lever']:.3f} arcsec in {DT:.3f} yr = {main['ppm']:.4f} ppm/yr."
    )
    print(f"At 4 kyr, the local index implied by this pattern would be {4000*p:.4f}.")
    for m in (0.25, 0.4):
        print(
            f"At 4 kyr and m={m}, instantaneous growth {m/4000.*1.e6:g} ppm/yr gives {main['lever']*DT*m/4000.:.3f} arcsec."
        )
    return g, main


def star_test(folder, g, main, tables):
    stars = read(folder, "stars")
    records = []
    for label, q in [
        ("all", stars),
        ("blue", stars[stars.color < 1.4]),
        ("red", stars[stars.color >= 1.4]),
        ("bright", stars[stars.G < 15.7]),
        ("faint", stars[stars.G >= 15.7]),
        ("G<14.5", stars[stars.G < 14.5]),
        ("G>=16.5", stars[stars.G >= 16.5]),
    ]:
        shift = np.zeros(len(g))
        for field, p in g.groupby("field"):
            t = q[q.field == field]
            X = design(t.E.to_numpy(), t.N.to_numpy())
            Y = t[["dE", "dN"]].to_numpy()
            coef = np.linalg.lstsq(X, Y, rcond=None)[0]
            prediction = design(p.E.to_numpy(), p.N.to_numpy()) @ coef
            shift[p.index] = np.sum(prediction * p[["nx", "ny"]].to_numpy(), axis=1)
        rate = main["local"] @ shift / DT / main["lever"] * 1.0e6
        records.append(
            dict(
                test=label,
                n=len(q),
                unique_stars=q.source_id.nunique(),
                mean_E=q.dE.mean(),
                mean_N=q.dN.mean(),
                sd_E=q.dE.std(),
                sd_N=q.dN.std(),
                equivalent_ppm=rate,
            )
        )
    tables["astrometry"] = pd.DataFrame(records)
    print(
        f"Gaia check {len(stars)} measurements, {stars.source_id.nunique()} stars, projected {records[0]['equivalent_ppm']:+.3f} ppm/yr."
    )


def joined(folder, key):
    lock = read(folder, "lock")
    columns = ["E", "N", "field", "x", "y", "u", "v", "nx", "ny", "norm"]
    return read(folder, key).merge(lock[columns], on=["E", "N", "field"], validate="many_to_one")


def ccd_checks(folder, tables):
    z = joined(folder, "r_pairs")
    control = joined(folder, "r_controls")
    green = pd.concat([joined(folder, "g_pairs"), joined(folder, "g_controls")], ignore_index=True)
    tables["directional"] = directional_checks(pd.concat([z, control], ignore_index=True), green)
    tables["wavelength"] = wavelength_checks(joined(folder, "filters"))
    records = []
    for (i, j), d in pd.concat([z, control], ignore_index=True).groupby(["i", "j"]):
        actual = float(d.dt.median())
        matched = j - i == 3
        scale = 8.0 if actual < 1.0 else actual
        for name in (
            ["q", "clean", "raw", "mask15", "red", "blue", "r5", "r10", "no_track"]
            if matched
            else ["q", "clean"]
        ):
            p = d[d[name].notna()]
            a = solve(p, scale, column=name, full=False)
            records.append(
                dict(
                    i=i,
                    j=j,
                    matched=matched,
                    scenario=name,
                    dt=actual,
                    years_used=scale,
                    n=len(p),
                    median_arcsec=p[name].median(),
                    positive=(p[name] > 0).sum(),
                    lever=a["lever"] if a else np.nan,
                    shift=a["q"] if a else np.nan,
                    ppm=a["ppm"] if a else np.nan,
                )
            )
    q = pd.DataFrame(records)
    tables["ccd_growth"] = q
    tables["ccd_spatial"] = camera_sensitivity(z)
    tables["dispersion"] = diagnostic(read(folder, "primary"), z, read(HERE, "hours"))
    tables["cross_checks"] = cross_comparison(joined(folder, "mixed"))
    tables["closure"] = triangles(read(folder, "lock"), read(folder, "mixed"), z)
    rates = q[q.matched & (q.scenario == "q")].ppm
    print("Matched ZTF r pairs, ppm/yr", rates.round(3).tolist())
    q0 = q[(q.dt < 1.0) & (q.scenario == "q")].ppm
    print("Same-season pairs scaled to 8 yr, ppm equivalents", q0.round(3).tolist())
    print(
        "Track flags, median fractions in NE in the first r pair",
        z[(z.field == "ne") & (z.i == 0)][["track1", "track2"]].median().round(3).tolist(),
    )
    closure = tables["closure"]
    h = closure[(closure["set"] == "all") & closure.years.notna()].copy().sort_values("years")
    rate = h.loc[h.edge == "AB", "weighted"].iloc[0] / DT
    h["predicted"] = h.years * rate
    tables["baselines"] = h[["edge", "years", "weighted", "predicted"]].reset_index(drop=True)
    print("Shared footprint, all six intervals")
    print(tables["baselines"].round(4).to_string(index=False))
    parts = []
    for band in ("r", "g"):
        if not (folder / f"{band}_starcheck.csv").exists():
            continue
        s = read(folder, band + "_starcheck")
        for (tag, i), d in s.groupby(["field", "i"]):
            parts.append(
                dict(
                    band=band,
                    field=tag,
                    pair=i,
                    n=len(d),
                    **d[["dE", "dN", "dE_raw", "dN_raw"]].median().to_dict(),
                )
            )
    tables["kernel_checks"] = pd.DataFrame(parts)


def rates(d, column="q", drift=DRIFT):
    """Signed normal rates relative to the adopted regional drift, in mas/yr."""
    p = d[d[column].notna()].copy()
    p["mu"] = 1000.0 * p[column] / p.norm / p.dt - p.u * drift[0] - p.v * drift[1]
    p["angle"] = np.degrees(np.arctan2(p.x, p.y)) % 360.0
    p["radius"] = np.hypot(p.x, p.y)
    p["radial"] = (p.x * p.u + p.y * p.v) / p.radius
    return p


def sectors(folder, tables):
    surveys = {
        "AB": read(folder, "primary").assign(dt=DT, i=0),
        "AC": read(folder, "alternate").assign(dt=YEARS_AC, i=0),
    }
    for band in ["r", "g"]:
        if (folder / f"{band}_pairs.csv").exists():
            surveys[band] = joined(folder, band + "_pairs")
    rows = []
    points = []
    for name, s in surveys.items():
        cases = [
            ("default", "q", DRIFT, 900.0, 0.70),
            ("no drift", "q", [0.0, 0.0], 900.0, 0.70),
            ("outer", "q", DRIFT, 1050.0, 0.7),
            ("radial", "q", DRIFT, 900.0, 0.85),
        ]
        if name in ["r", "g"]:
            cases.extend(
                [
                    (key, key, DRIFT, 900.0, 0.7)
                    for key in ["raw", "clean", "mask15", "red", "blue", "r5", "r10", "no_track"]
                ]
            )
            cases.append(("strong", "q", DRIFT, 900.0, 0.70))
        if name == "AB":
            cases.extend([(key, key, DRIFT, 900.0, 0.7) for key in ["psf", "mask15", "slit", "reverse"]])
        for key, column, drift, r, cut in cases:
            h = rates(s, column, drift)
            h = h[(h.radius > r) & (h.radial > cut)]
            if key == "strong":
                h = h[(h.rho > 0.90) & (h.grad > 1.5)]
            if key == "slit":
                h = h[h["corr"] > 0.91]
            for (pair, sector), q in h.groupby(["i", np.floor(h.angle / 30.0).astype(int)]):
                rows.append(
                    dict(
                        survey=name,
                        test=key,
                        pair=pair,
                        sector_deg=30 * sector,
                        n=len(q),
                        mu=q.mu.median(),
                        positive=(q.mu > 0).sum(),
                    )
                )
            if key != "default":
                continue
            # Collapse repeated CCD pairs within each patch before drawing a median.
            h = h.groupby(["field", "E", "N"], as_index=False).agg(
                mu=("mu", "median"), angle=("angle", "first"), x=("x", "first"), y=("y", "first")
            )
            for sector, q in h[h.angle < 90].groupby(np.floor(h.angle / 15.0).astype(int)):
                points.append(dict(survey=name, angle=15 * sector + 7.5, mu=q.mu.median(), n=len(q)))
    tables["sectors"] = pd.DataFrame(rows)
    tables["arc_blocks"] = arc_blocks({k: rates(v) for k, v in surveys.items()})
    q = pd.DataFrame(points)
    tables["arc"] = (
        q.pivot(index="angle", columns="survey", values="mu").rename_axis(columns=None).reset_index()
    )
    tables["arc_n"] = (
        q.pivot(index="angle", columns="survey", values="n").rename_axis(columns=None).reset_index()
    )
    print("Median normal pattern motions, mas/yr")
    print(tables["arc"].round(2).to_string(index=False))


def analyze(folder, draws=2000):
    tables = {}
    g, main = photographic(folder, tables, draws)
    star_test(folder, g, main, tables)
    ccd_checks(folder, tables)
    sectors(folder, tables)
    tables.update(stripes.inspect(folder, HERE))
    return tables


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, default=HERE)
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    products = analyze(args.input)
    for name, d in products.items():
        if args.out:
            args.out.mkdir(exist_ok=True, parents=True)
            write_csv(d, args.out / (name + ".csv"))
        else:
            check = read(HERE, name)
            pd.testing.assert_frame_equal(
                check, d, check_dtype=False, check_exact=False, atol=1.0e-6, rtol=1.0e-7
            )
    print("Wrote diagnostics." if args.out else "All published diagnostics reproduced.")
