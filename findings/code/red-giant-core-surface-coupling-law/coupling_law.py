"""The law for the coupling factor of mixed modes in red giants, its rivals and the fitting routine.

Each input is a dict of arrays: P period spacing (seconds), D large frequency separation
(microhertz), M mass (Suns), m metal content [M/H], y coupling factor q.
"""

import numpy as np
from scipy.optimize import minimize

WIDTH, FLOOR = 0.035, 0.01  # relative core width and outlier floor of the robust score, as in the search
LAW = "A P^b 10^(c m)"

FORMS = {
    LAW: (lambda q, p: p[0] * (q["P"] / 80) ** p[1] * 10.0 ** (p[2] * q["m"]), [0.14, 1.5, -0.146]),
    "A P^b": (lambda q, p: p[0] * (q["P"] / 80) ** p[1], [0.14, 1.4]),
    "a + b P (Mosser 2017 form)": (lambda q, p: p[0] + p[1] * q["P"] / 80, [0, 0.14]),
    "line in Dnu": (lambda q, p: p[0] + p[1] * q["D"] / 12, [0.09, 0.05]),
    "line in Dnu, and m": (lambda q, p: p[0] + p[1] * q["D"] / 12 + p[2] * q["m"], [0.09, 0.05, -0.04]),
    "A M^b Dnu^c (Mosser 2017 form)": (lambda q, p: p[0] * q["M"] ** p[1] * (q["D"] / 12) ** p[2], [0.14, -0.37, 0.34]),
    "A Dnu^b 10^(c m)": (lambda q, p: p[0] * (q["D"] / 12) ** p[1] * 10.0 ** (p[2] * q["m"]), [0.14, 0.37, -0.14]),
    "A Dnu^b M^c 10^(d m)": (lambda q, p: p[0] * (q["D"] / 12) ** p[1] * q["M"] ** p[2] * 10.0 ** (p[3] * q["m"]), [0.145, 0.36, -0.21, -0.13]),
    "A P^b M^c 10^(d m)": (lambda q, p: p[0] * (q["P"] / 80) ** p[1] * q["M"] ** p[2] * 10.0 ** (p[3] * q["m"]), [0.14, 1.4, -0.12, -0.14]),
}


def coupling(spacing, metal=0.0):
    """Coupling factor from the period spacing in seconds and [M/H], with the frozen constants."""
    return 0.13931 * (np.asarray(spacing) / 80) ** 1.49349 * 10.0 ** (-0.14829 * np.asarray(metal))


def published(spacing):
    """Mosser et al. (2017), equation 17, with its own constants."""
    return -0.0034 + np.asarray(spacing) / 597


def score(model, y):
    return -np.sum(np.log(np.exp(-0.5 * ((model - y) / y / WIDTH) ** 2) + FLOOR))


def fit(q, form, start):
    x = np.array(start, float)
    scale = np.maximum(abs(x), 0.02)
    for _ in range(3):
        r = minimize(lambda u: score(form(q, u * scale), q["y"]), x / scale, method="Nelder-Mead", options=dict(maxiter=6000, maxfev=6000, xatol=1e-7, fatol=1e-6, adaptive=True))
        x = r.x * scale
    return x, r.fun


def mad(v):
    v = np.asarray(v)
    return 1.4826 * np.median(np.abs(v - np.median(v)))


def stats(y, model):
    """Median, robust scatter and rms of the error in percent; rms leaves out misses above 15%."""
    e = np.asarray(y / model - 1)
    k = abs(e) < 0.15
    return dict(n=len(e), outliers=int((~k).sum()), median=round(float(100 * np.median(e)), 2), scatter=round(float(100 * mad(e)), 2), rms=round(float(100 * np.sqrt(np.mean(e[k] ** 2))), 2))
