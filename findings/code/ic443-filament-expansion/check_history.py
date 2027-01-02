"""Verify the earlier filter comparisons and the size of possible calibration effects."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from common import HERE, write_csv
from diagnostics import weighted_medians
from refraction import displacement


def metadata():
    """Reference-center hour-angle estimates from dates or the B plate header."""
    return [
        ("POSS-I", -12.0, -4.5, (372.7, 410.2, 434.0, 486.1), (392.0, 425.0, 460.0)),
        ("POSS-II", -19.0, -30.0, (372.7, 434.0, 486.1, 500.7), (425.0, 455.0, 490.0)),
    ]


def dispersion(d):
    """Explore line and reference-star colors, with independent hour-angle variation."""
    results = []
    for label, blue_angle, red_angle, lines, star_colors in metadata():
        for line in lines:
            samples = []
            for color in star_colors:
                for b in (blue_angle - 5.0, blue_angle, blue_angle + 5.0):
                    u = displacement(d, b, line, color)
                    for r in (red_angle - 8.0, red_angle, red_angle + 8.0):
                        for red_color in (620.0, 650.0, 680.0):
                            v = u - displacement(d, r, 656.3, red_color)
                            projections = d.u.to_numpy() * v[:, 0] + d.v.to_numpy() * v[:, 1]
                            samples.append(np.median(projections))
            results.append(dict(survey=label, blue_nm=line, minimum=min(samples), maximum=max(samples)))
    return pd.DataFrame(results)


def spatial_checks(matched, measurements):
    """Recompute all five color medians and both red baselines after omitting one sky block."""
    idx = ["field", "E", "N"]
    merged = matched.copy()
    forward = ["color18", "color26"]
    alternatives = ["back18", "back26"]
    for label, key in [("POSS-I", "first"), ("POSS-II", "second"), ("PS1", "pan")]:
        g = measurements[measurements.survey == label]
        names = {"q": key, "reverse": key + "_reverse", "corrected": key + "_corrected"}
        merged = merged.merge(g[idx + list(names)].rename(columns=names), on=idx, validate="one_to_one")
        forward.append(key)
        alternatives.extend([key + "_reverse", key + "_corrected"])
    rows = []
    for sector, h in merged.groupby("sector"):
        grid = np.floor(h[["x", "y"]].to_numpy() / 240.0).astype(int)
        for col, row in [(None, None), *np.unique(grid, axis=0)]:
            d = h if col is None else h[(grid[:, 0] != col) | (grid[:, 1] != row)]
            primary = d[forward].dropna()
            strict = d[forward + alternatives].dropna()
            rows.append(
                dict(
                    sector=sector,
                    omit_x=col,
                    omit_y=row,
                    n=len(primary),
                    n_strict=len(strict),
                    all_positive=(primary > 0.0).all(axis=1).sum(),
                    strict_positive=(strict > 0.0).all(axis=1).sum(),
                    **d[forward + ["A_B", "A_26"]].median().to_dict()
                )
            )
    return pd.DataFrame(rows)


def describe(folder):
    def read(name):
        return pd.read_csv(folder / (name + ".csv"))

    matched = read("matched")
    d = read("historic").merge(matched, on=["field", "E", "N"], validate="many_to_one")
    rng = np.random.default_rng(1278)
    rows = []
    for (survey, sector), h in d.groupby(["survey", "sector"]):
        h = h.dropna(subset=["q"])
        _, j = np.unique(
            np.floor(h[["x", "y"]].to_numpy() / 240.0).astype(int), axis=0, return_inverse=True
        )
        mass = rng.exponential(size=(2000, j.max() + 1))[:, j]
        offsets = weighted_medians(np.broadcast_to(h.q.to_numpy(), mass.shape), mass)
        rows.append(
            dict(
                survey=survey,
                sector=sector,
                patches=len(h),
                blocks=j.max() + 1,
                positive=(h.q > 0.0).sum(),
                median=h.q.median(),
                low=np.quantile(offsets, 0.025),
                high=np.quantile(offsets, 0.975),
                corrected=h.corrected.median(),
                reverse=h.reverse.median(),
                slit=h.slit.median(),
                n_slit=h.slit.count(),
                gaussian=h.gaussian.median(),
                highpass=h.highpass.median(),
                remap=h.remap.median(),
                intensity=h.intensity.median(),
                rho=h.rho.median(),
                rank18=h.q.corr(h.color18, method="spearman"),
                rank26=h.q.corr(h.color26, method="spearman"),
            )
        )
    summary = pd.DataFrame(rows)
    calibration = read("historic_stars")
    residuals = []
    for (survey, field), h in calibration.groupby(["survey", "field"]):
        for label, z in [("all", h), ("blue", h[h.color < 1.4]), ("red", h[h.color >= 1.4])]:
            residuals.append(
                dict(
                    survey=survey,
                    field=field,
                    color=label,
                    n=len(z),
                    east=z.dE.median(),
                    north=z.dN.median(),
                    median_radius=np.hypot(z.dE, z.dN).median(),
                )
            )
    print("Blue relative to red, arcsec")
    print(
        summary[
            [
                "survey",
                "sector",
                "patches",
                "positive",
                "median",
                "corrected",
                "slit",
                "intensity",
                "rank18",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )
    # 1 arcsec at 1 kpc subtends 1,000 AU.
    print("Projected scale per arcsecond at 1.9 kpc, cm", 1.9e3 * 1.495978707e13)
    return dict(
        spatial_history=spatial_checks(matched, read("historic")),
        historical_summary=summary,
        historical_controls=pd.DataFrame(residuals),
        historical_air=dispersion(matched[matched.sector == 0]),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE)
    parser.add_argument("--out", type=Path)
    opts = parser.parse_args()
    for name, table in describe(opts.input).items():
        if opts.out:
            write_csv(table, opts.out / (name + ".csv"))
        else:
            stored = pd.read_csv(HERE / (name + ".csv"))
            pd.testing.assert_frame_equal(
                stored, table, check_dtype=False, check_exact=False, atol=1.0e-6, rtol=1.0e-7
            )
