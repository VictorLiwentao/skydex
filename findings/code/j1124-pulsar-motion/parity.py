"""Independent WCSLIB parity check. No use of our manual event-to-tangent projection."""

from pathlib import Path
import warnings
import numpy as np, pandas as pd
from astropy.wcs import WCS, FITSFixedWarning
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy import units as u
from registration import header, read


def check(j):
    # Form a minimal event header using only the WCS values in observations.csv.
    h = fits.Header()
    for k, v in header(j).items():
        if k.startswith(("TCRPX", "TCRVL", "TCTYP", "TCDLT")):
            h[k] = v
    h["TTYPE11"] = "x"
    h["TTYPE12"] = "y"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        w = WCS(h, keysel=["pixel"], colsel=[11, 12])
    # Long et al. 2022 Table 5 reports an image displacement, Δx,Δy = −168,−120 mas.
    # Convert image distances to signed ACIS sky-bin counts using only the plate scale magnitude.
    start = np.array([171.1625, -59.2719444444])
    pix = w.all_world2pix(start[None, :], 1)[0]
    image_step = np.array([-168.0, -120.0]) / (np.abs(w.wcs.cdelt) * 3600000.0)
    pts = np.stack([pix, pix + [1.0, 0.0], pix + [0.0, 1.0], pix + image_step])
    sol = w.all_pix2world(pts, 1)
    c = SkyCoord(ra=sol[:, 0] * u.deg, dec=sol[:, 1] * u.deg, frame="icrs")
    d = c[0].spherical_offsets_to(c[1:])
    dx, dy = d[0].to_value("mas"), d[1].to_value("mas")
    pa = c[0].position_angle(c[-1]).deg
    assert np.max(abs(start - sol[0])) < 1e-8
    assert dx[0] < -491 and dy[1] > 491 and abs(dx[1]) < 1 and abs(dy[0]) < 1
    assert abs(dx[2] - 168) < 0.2 and abs(dy[2] + 120) < 0.2 and 125 < pa < 126.5
    return dict(
        obsid=j,
        cdelt_x=w.wcs.cdelt[0],
        cdelt_y=w.wcs.cdelt[1],
        pxE=dx[0],
        pxN=dy[0],
        pyE=dx[1],
        pyN=dy[1],
        east_mas=dx[2],
        north_mas=dy[2],
        pa=pa,
    )


def table5():
    # Long et al. ApJ 932, 117 (2022), Table 5. Six pairs share five exposures.
    v = read("long_pairs")
    pa = np.degrees(np.arctan2(-v.dx_mas, v.dy_mas)) % 360
    reversed_pa = np.degrees(np.arctan2(v.dx_mas, v.dy_mas)) % 360
    assert np.max(np.abs(pa - v.pa_deg)) < 0.5
    v["east_positive_angle"] = pa
    v["x_as_east_angle"] = reversed_pa
    return v


def signed():
    table = pd.DataFrame([check(int(j)) for j in read("observations").obsid])
    actual = read("parity").set_index("obsid")
    nominal = table.set_index("obsid").loc[actual.index]
    np.testing.assert_allclose(nominal.to_numpy(), actual.to_numpy(), rtol=1e-8, atol=1e-5)
    return table


if __name__ == "__main__":
    print(table5().round(3).to_string(index=False))
    print(
        signed()[["obsid", "pxE", "pyN", "east_mas", "north_mas", "pa"]]
        .round(5)
        .to_string(index=False)
    )
