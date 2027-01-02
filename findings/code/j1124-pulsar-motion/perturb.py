"""Small additive errors in the Gaia reference proper motions.
Leave each X-ray centroid fixed and perturb only its predicted reference position. The
first-order Jacobian is estimated by symmetric differences. Selection remains unchanged.
"""

import numpy as np, pandas as pd
from registration import read, solve, allI, keep


def sensitivity(u):
    g = read("anchors")
    g = g[g.id != "P"]
    rows = []
    total = np.zeros((2, 2))
    coherent = np.zeros((2, 2))
    for star in g.itertuples():
        J = np.zeros((2, 2))
        for k, col in enumerate(("E", "N")):
            steps = []
            for delta in [-0.05, 0.05]:
                v = u.copy()
                mask = v.id == star.id
                v.loc[mask, col] -= delta * (v.loc[mask, "epoch"] - 2017.5)
                assert np.all(keep(v) == keep(u))
                fit = solve(v, allI)
                steps.append(np.array([fit["pmra"], fit["pmdec"]]))
            J[:, k] = (steps[1] - steps[0]) / 0.10
        R = star.pmra_pmdec_corr
        C = np.diag([star.pmra_error, star.pmdec_error])
        C = C @ np.array([[1, R], [R, 1]]) @ C
        # Work in local east/north. Change of tangent axes over this field is below a percent.
        impact = J @ C @ J.T
        total += impact
        coherent += J
        rows.append(
            dict(
                id=star.id,
                dE_dE=J[0, 0],
                dN_dE=J[1, 0],
                dE_dN=J[0, 1],
                dN_dN=J[1, 1],
                sx=np.sqrt(impact[0, 0]),
                sy=np.sqrt(impact[1, 1]),
            )
        )
    return pd.DataFrame(rows), np.sqrt(np.diag(total)), coherent


if __name__ == "__main__":
    d, s, j = sensitivity(read("centroids"))
    print(d.round(4).to_string(index=False))
    print("Added 1-sigma error in mas/yr", s)
    print("Response for a coherent frame shift", j)
