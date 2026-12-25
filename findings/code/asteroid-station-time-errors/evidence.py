"""Step 6: decide for which periods the evidence repeats.

"off"             at least 8 asteroids (4 effective), offset above 0.25 s and above 5 standard errors, and two
                  separate halves of the asteroids agree
"speed-dependent" passes the same tests, but fits a constant shift on the sky better than a constant time error,
                  so it is not called a time error
"good"            at least 8 asteroids, and within 0.15 s of zero even with two standard errors added
"measured"        at least 8 asteroids and a standard error below 0.25 s
"weak"            everything else; these stations are not named
"""
import argparse
import json

import numpy as np
import pandas as pd

from common import DATA
from joint_model import FREEDOM, Solved

EXTRA_ERROR = 1.15              # the halves scatter 10 to 15% more than their formal errors
ZERO_ERROR = 0.015              # s


def fit_line(design, y, variance):
    """Student t regression: coefficients and deviance."""
    weight = 1 / variance
    for _ in range(30):
        beta = np.linalg.solve(design.T @ (design * weight[:, None]), design.T @ (weight * y))
        left = y - design @ beta
        weight = (FREEDOM + 1) / (FREEDOM + left**2 / variance) / variance
    return beta, (FREEDOM + 1) * np.log1p(left**2 / variance / FREEDOM).sum()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--nights", default="nights")
    parser.add_argument("--solution", default="solution")
    options = parser.parse_args()
    folder = DATA / options.solution
    solved = Solved(options.nights, options.solution, "periods.csv")
    periods, nights, group = solved.periods, solved.nights, solved.group

    # two halves: every asteroid belongs to one of them
    names = pd.Series(pd.unique(nights.des))
    half = nights.des.map(dict(zip(names, pd.util.hash_pandas_object(names, index=False) % 2))).to_numpy()
    for i, name in enumerate("AB"):
        use = half == i
        result, count = solved.again(use), solved.asteroids(use)
        periods[f"offset_{name}"], periods[f"error_{name}"] = result["offset"], result["error"]
        periods[f"asteroids_{name}"] = count
        periods.loc[count == 0, [f"offset_{name}", f"error_{name}"]] = np.nan

    # does the error grow with speed like a time error, or is it a constant shift on the sky?
    ok = (group >= 0) & np.isfinite(nights.measured)
    for i, g in nights[ok].groupby(group[ok]):
        y, variance = g.measured.to_numpy(), (g.measured_variance + g.scatter**2).to_numpy()
        _, time_error = fit_line(np.ones((len(g), 1)), y, variance)
        shift, sky_shift = fit_line(1 / g.speed.to_numpy()[:, None], y, variance)
        periods.loc[i, "deviance_shift_minus_time"] = sky_shift - time_error
        periods.loc[i, "sky_shift_arcsec"] = -shift[0]
        weight = 1 / variance * (FREEDOM + 1) / (FREEDOM + (y - periods.offset_s[i]) ** 2 / variance)
        by_asteroid = pd.Series(weight, index=g.des).groupby(level=0).sum()
        periods.loc[i, "effective_asteroids"] = by_asteroid.sum() ** 2 / (by_asteroid**2).sum()

    p = periods
    p["total_error_s"] = np.hypot(EXTRA_ERROR * p.error_s, ZERO_ERROR)
    p["halves_pull"] = (p.offset_A - p.offset_B) / np.hypot(p.error_A, p.error_B)
    halves = ((p.asteroids_A >= 3) & (p.asteroids_B >= 3) & (np.sign(p.offset_A) == np.sign(p.offset_B))
              & (p.offset_A.abs() > 2 * p.error_A) & (p.offset_B.abs() > 2 * p.error_B) & (p.halves_pull.abs() < 3.5))
    size = p.offset_s.abs()
    repeats = halves & (p.asteroids >= 8) & (p.effective_asteroids >= 4) & (size > 0.25) & (size > 5 * p.total_error_s)
    enough = p.asteroids >= 8
    p["status"] = np.select(
        [repeats & (p.deviance_shift_minus_time >= -4), repeats, enough & (size + 2 * p.total_error_s < 0.15),
         enough & (p.total_error_s < 0.25)], ["off", "speed-dependent", "good", "measured"], "weak")
    codes = json.loads((DATA / "raw/stations.json").read_text())
    p["name"] = [(codes.get(s, {}).get("name_utf8") or codes.get(s, {}).get("name") or "").strip() for s in p.station]
    p.to_csv(folder / "evidence.csv", index=False)
    print(p.status.value_counts().to_dict(), "| stations off at some time:", p[p.status == "off"].station.nunique())


if __name__ == "__main__":
    main()
