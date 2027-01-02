"""Offline reconstruction and sanity checks. Run directly, optionally with --tables /new/output/directory."""

import argparse
import numpy as np, pandas as pd
from registration import (
    Path,
    read,
    BASE,
    allI,
    groups,
    solve,
    sensitivity,
    crosscheck,
    register,
    keep,
)
from field import summarize_signs, field, LITERATURE, ILLUSTRATION
from optical import estimate, gnom, sectors
from parity import signed, table5
from perturb import sensitivity as response


def snapshot(name, data, tables, cols=None):
    if tables:
        data.to_csv(tables / (name + ".csv"), index=False, float_format="%.12g")
    if (BASE / (name + ".csv")).exists():
        s = read(name)
        assert len(data) == len(s), (name, len(data), len(s))
        cols = cols or list(s.select_dtypes(include=np.number).columns)
        np.testing.assert_allclose(
            data[cols].values.astype(float), s[cols].values.astype(float), atol=1e-6, rtol=1e-6
        )
        for key in ["source_id", "obs", "id", "test", "group", "target", "method", "motion"]:
            if key in data:
                np.testing.assert_array_equal(data[key].values, s[key].values)


def controls(u):
    # Let each Gaia source move in turn with no stellar proper-motion prior in the fit.
    # Selection and the centroid apertures remain those of the fixed reference list.
    rows = []
    g = read("anchors").set_index("id")
    f = keep(u)
    for ref in g.index.drop("P"):
        v = u.copy()
        sel = v.id == ref
        for coord, zero in [("E", "e0"), ("N", "n0")]:
            v.loc[sel, coord] += 1000 * (v.loc[sel, zero] - v.loc[sel, zero].mean())
        # Restrict to measurements that pass in both representations.
        v = v[f & keep(v)]
        r = solve(v, allI, target=ref)
        if r is None:
            continue
        x = g.loc[ref]
        residual = np.array([r["pmra"] - x.pmra, r["pmdec"] - x.pmdec])
        cov = np.array([[r["se"] ** 2, r["cen"]], [r["cen"], r["sn"] ** 2]])
        rows.append(
            dict(
                id=ref,
                source_id=int(g.loc[ref, "source_id"]),
                gaia_E=x.pmra,
                gaia_N=x.pmdec,
                est_E=r["pmra"],
                est_N=r["pmdec"],
                sx=r["se"],
                sy=r["sn"],
                chi2=residual @ np.linalg.solve(cov, residual),
            )
        )
    return pd.DataFrame(rows)


def chart(p, opt):
    # Eastward displacement from the same J2017.5 pulsar position in arcsec. Positive lookback time reverses the sign of the motion.
    q = opt.iloc[0]
    tstar = q.t + 0.0175
    t = np.unique(np.r_[np.arange(0, 3.51, 0.25), tstar])
    from_center = q.e0 - gnom(p["ra17"], p["dec17"])[0]
    return pd.DataFrame(
        dict(
            lookback=t,
            knots=np.where(t == tstar, from_center, np.nan),
            scatter=np.where(t == tstar, q.sig_e0, np.nan),
            ATNF=17 * t,
            Long=-16.8 * t,
            ACIS=-p["pmra"] * t,
        )
    )


def run(tables=None):
    if tables:
        tables.mkdir(parents=True, exist_ok=True)
    direct = table5()
    print(
        "Largest residual against six published position angles (degrees)",
        np.max(np.abs(direct.east_positive_angle - direct.pa_deg)),
    )
    w = signed()
    print("WCS parity for 16 event headers, east/north in mas and position angle in degrees")
    print(w[["east_mas", "north_mas", "pa"]].agg(["min", "max"]).round(4))
    # Independent trigonometry. PA is measured eastward from north.
    sky = np.array([168.0, -120.0])
    angle = np.degrees(np.arctan2(*sky)) % 360
    assert abs(angle - 126) < 1
    print(
        "Table 5 east-positive angle",
        round(angle, 3),
        "west-positive number treated as east:",
        round(np.degrees(np.arctan2(-168.0, -120.0)) % 360, 3),
    )
    u = read("centroids")
    p = solve(u, allI)
    q = sensitivity(u)
    c = crosscheck(u)
    snapshot("solutions", q, tables)
    snapshot("deletions", c, tables)
    jac, sig, frame = response(u)
    snapshot("frame_errors", jac, tables)
    np.testing.assert_allclose(frame, np.eye(2), atol=1e-6)
    print("Reference PM uncertainty per axis in mas/yr", sig.round(3))
    r, _ = register(u)
    snapshot("boresight", r.reset_index(names="obsid"), tables)
    controls_table = controls(u)
    snapshot("controls", controls_table, tables)
    print("High-motion reference sources with no proper-motion constraint in registration")
    print(
        controls_table.query("gaia_E < -20")[["id", "gaia_E", "est_E", "sx", "chi2"]]
        .round(2)
        .to_string(index=False)
    )
    print("Astrometry in mas/yr")
    print(
        q.query('subset=="g" and rot==False')[
            ["group", "nobs", "nref", "pmra", "se", "pmdec", "sn", "pa"]
        ]
        .round(3)
        .to_string(index=False)
    )
    print(
        c.query('group=="allACISI"')
        .groupby("action")[["pmra", "pmdec"]]
        .agg(["min", "max"])
        .round(3)
    )
    # Independent centroid model replacement. Same event lists and same registration.
    y = read("core_nebula")
    u2 = u.copy()
    assert (y.obs.values == u2.loc[u2.id == "P", "obs"].values).all()
    cols = ["E", "N", "se", "sn", "covEN"]
    u2.loc[u2.id == "P", cols] = y[cols].values
    p2 = solve(u2, allI)
    expected = (
        read("alternative").query('group=="allACISI" and not rot and test=="psf0.22"').iloc[0]
    )
    for k in ("pmra", "pmdec", "se", "sn"):
        np.testing.assert_allclose(p2[k], expected[k], atol=1e-6)
    print("Core plus nebula model", np.round([p2[k] for k in ("pmra", "se", "pmdec", "sn")], 2))
    opt = estimate(p["ra17"], p["dec17"])
    snapshot("expansion", opt, tables)
    print("Optical expansion and pulsar prediction")
    print(
        opt[
            [
                "method",
                "t",
                "sig_t",
                "mu_E",
                "sig_E",
                "mu_N",
                "sig_N",
                "fermi_E",
                "fermi_N",
                "chi2_per_dof",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )
    delete = sectors(p["ra17"], p["dec17"])
    snapshot("sectors", delete, tables)
    print("Optical exclusions, expected east motion by removed sector width")
    print(delete.groupby("span").mu_E.agg(["min", "max"]).round(2))
    affected = summarize_signs(read("stars"), p)
    snapshot("apertures", affected, tables)
    print(affected.query("G_limit==18.3").to_string(index=False))
    a, b, d = field(p, opt)
    assert sorted(b.source_id.to_list()) == sorted(LITERATURE + [ILLUSTRATION])
    snapshot("crowding", a, tables)
    snapshot("comparisons", b, tables)
    snapshot("ages", d, tables)
    snapshot("tracks", chart(p, opt), tables)
    print("Gaia DR4 field screen")
    print(
        a[["limit", "returned", "with_pm", "min_sep", "angles_closer"]]
        .round(3)
        .to_string(index=False)
    )
    print(
        "Nearest Kochanek Table 3 star to the inferred optical origin, arcsec",
        round(b[b.source_id.isin(LITERATURE)].offset.min(), 3),
    )
    print(
        "Post-selected illustration at a fixed 2 kyr, negative and positive sign, then optical test in arcsec"
    )
    print(
        b.loc[
            b.source_id == ILLUSTRATION,
            ["source_id", "negative_2kyr", "positive_2kyr", "offset", "stress_min"],
        ]
        .round(3)
        .to_string(index=False)
    )
    print(
        "Source positions are angular extrapolations. Neither a companion nor a corrected catalogue release is asserted."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--tables", type=Path, help="Write the regenerated tables to this directory"
    )
    args = parser.parse_args()
    run(args.tables)
