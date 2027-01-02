"""Check the image and sky conventions with known translations and tabulated weights."""

import numpy as np
import pandas as pd
from common import HERE, X, Y, FIELDS, plane
from motion import measure


def check():
    w = plane(*FIELDS["ne"])
    a, b = w.all_pix2world([0.0, 1.0], [0.0, 1.0], 0)
    assert a[1] > a[0] and b[1] > b[0]

    def ridge(dx, dy):
        x, y = X - dx, Y - dy
        return 3200.0 + 7900.0 * np.exp(-0.5 * (x / 2.85) ** 2) * (1.0 + 0.2 * np.cos(y / 3.7))

    for dx, dy in [(0.8, -0.3), (-0.8, 0.3), (0.0, 0.0)]:
        d, _ = measure(
            ridge(0.0, 0.0),
            ridge(dx, dy),
            np.ones_like(X, dtype=bool),
            w,
            lock=pd.DataFrame({"E": [0], "N": [0]}),
            xfer=False,
        )
        r = d.iloc[0]
        np.testing.assert_allclose([r.dE, r.dN], [dx, dy], atol=0.002, rtol=0.0)
        print(f"Test offsets ({dx:+.3f}, {dy:+.3f}) recovered ({r.dE:+.3f}, {r.dN:+.3f})")
    d = pd.read_csv(HERE / "weights.csv")
    n = d[["u", "v"]].to_numpy()
    x = d[["x", "y"]].to_numpy()
    w = d.weight.to_numpy()
    assert (w >= 0.0).all()
    np.testing.assert_allclose(w.sum(), 1.0, atol=1.0e-10, rtol=0.0)
    np.testing.assert_allclose(w @ n, [0.0, 0.0], atol=1.0e-10, rtol=0.0)
    tensor = x.T @ (w[:, None] * n)
    np.testing.assert_allclose(tensor / np.trace(tensor), 0.5 * np.eye(2), atol=1.0e-10, rtol=0.0)
    growth = 1.0e6 * (w @ (d.q / d.norm).to_numpy()) / (42.136 * np.trace(tensor))
    print(f"Growth from weights alone {growth:.5f} ppm/yr")
    np.testing.assert_allclose(growth, d.contribution_ppm.sum(), rtol=1.0e-8)


if __name__ == "__main__":
    check()
