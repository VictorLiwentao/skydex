"""A visibility test for differential chromatic refraction, not a fitted correction."""

import numpy as np
import pandas as pd
from common import DT, ORIGIN
from geometry import solve


def index(wave_nm):
    # Dry-air dispersion used by Filippenko (1982), scaled to 82% standard pressure.
    s2 = (1000.0 / wave_nm) ** 2
    return 0.82e-6 * (64.328 + 29498.1 / (146.0 - s2) + 255.4 / (41.0 - s2))


def displacement(d, ha_deg, line, stellar):
    """Linearized refraction vector, projected into the common tangent plane."""
    k = 180.0 * 3600.0 / np.pi
    x = d.x.to_numpy() / k
    y = d.y.to_numpy() / k
    lat, dec, ha = np.deg2rad([33.3573, ORIGIN[1], ha_deg])
    # Zenith vector in the central east, north and sightline basis.
    e = np.cos(lat) * np.sin(ha)
    n = np.sin(lat) * np.cos(dec) - np.cos(lat) * np.sin(dec) * np.cos(ha)
    z = np.sin(lat) * np.sin(dec) + np.cos(lat) * np.cos(dec) * np.cos(ha)
    factor = k * (index(line) - index(stellar)) * (1.0 + x * x + y * y) / (z + x * e + y * n)
    return np.column_stack([factor * (e - x * z), factor * (n - y * z)])


def hour(text):
    h, m, s = map(float, text.split(":"))
    return 15.0 * (h + m / 60.0 + s / 3600.0) - ORIGIN[0]


def diagnostic(primary, red, headers):
    def project(d, projection, a, b, dt):
        diff = b - a
        q = diff[:, 0] * d.u.to_numpy() + diff[:, 1] * d.v.to_numpy()
        return (
            np.max(np.linalg.norm(diff, axis=1)),
            1.0e6 * (projection["w"] @ q) / projection["lever"] / dt,
        )

    records = []
    projection = solve(primary, DT)
    for name, la, lb in [("photographic", 650.0, 630.0), ("extreme", 700.0, 600.0)]:
        # Test both HA signs independently. This does not rely on B's invalid UT.
        values = []
        for h1 in range(-45, 46, 5):
            a = displacement(primary, h1, 656.3, la)
            for h2 in range(-45, 46, 5):
                b = displacement(primary, h2, 656.3, lb)
                values.append(project(primary, projection, a, b, DT))
        largest = np.abs(values).max(axis=0)
        records.append(
            dict(test=name, star1_nm=la, star2_nm=lb, max_arcsec=largest[0], max_abs_ppm=largest[1])
        )
    for i, z in red.groupby("i"):
        dt = z.dt.median()
        p = solve(z, dt, full=False)
        h1 = hour(headers.loc[headers.slot == i, "sidereal"].iloc[0])
        h2 = hour(headers.loc[headers.slot == i + 3, "sidereal"].iloc[0])
        a = displacement(z, h1, 656.3, 620.0)
        b = displacement(z, h2, 656.3, 620.0)
        shift, ppm = project(z, p, a, b, dt)
        records.append(
            dict(
                test=f"ZTF r {i}", star1_nm=620.0, star2_nm=620.0, max_arcsec=shift, max_abs_ppm=abs(ppm)
            )
        )
    return pd.DataFrame(records)
