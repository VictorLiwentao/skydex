"""The law for the core tick of red giants, its rivals and the fitting routine.

Each input is a dict of arrays: R radius (Suns), M mass (Suns), D large frequency
separation (microhertz), L luminosity (Suns), z [Fe/H], y period spacing (seconds).
"""

import numpy as np
from scipy.optimize import minimize

WIDTH, FLOOR = 0.007, 0.01  # core width and outlier floor of the robust score, as in the search

FORMS = {
    "a + b/R": (lambda q, p: p[0] + p[1] / q["R"], [49, 162]),
    "a + b/R + c z": (lambda q, p: p[0] + p[1] / q["R"] + p[2] * q["z"], [49, 163, 1.8]),
    "A R^b": (lambda q, p: p[0] * (q["R"] / 6) ** p[1], [76.3, -0.375]),
    "A Dnu^b": (lambda q, p: p[0] * (q["D"] / 10) ** p[1], [76.7, 0.26]),
    "cubic in Dnu": (lambda q, p: p[0] + p[1] * (q["D"] - 12) + p[2] * (q["D"] - 12) ** 2 + p[3] * (q["D"] - 12) ** 3, [80, 1.8, 0.01, 0.01]),
    "A Dnu^b M^c": (lambda q, p: p[0] * (q["D"] / 10) ** p[1] * q["M"] ** p[2], [77.5, 0.255, -0.087]),
    "A Dnu^b M^c exp(d z)": (lambda q, p: p[0] * (q["D"] / 10) ** p[1] * q["M"] ** p[2] * np.exp(p[3] * q["z"]), [77.5, 0.255, -0.1, 0.02]),
    "A g^b": (lambda q, p: p[0] * (q["M"] / (q["R"] / 6) ** 2) ** p[1], [76, 0.18]),
    "A L^b": (lambda q, p: p[0] * (q["L"] / 20) ** p[1], [76, -0.17]),
    "A R^b M^c": (lambda q, p: p[0] * (q["R"] / 6) ** p[1] * q["M"] ** p[2], [76.3, -0.385, 0.045]),
}


def tick(radius, feh=None):
    """Period spacing in seconds from the radius in Suns, with [Fe/H] if given."""
    if feh is None:
        return 49.0682 + 162.3558 / np.asarray(radius)
    return 49.0216 + 163.4755 / np.asarray(radius) + 1.7681 * np.asarray(feh)


def score(model, y):
    return -np.sum(np.log(np.exp(-0.5 * ((model - y) / 80 / WIDTH) ** 2) + FLOOR))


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
    """Median, robust scatter and rms of the error in percent; rms leaves out misses above 5%."""
    e = np.asarray(y / model - 1)
    k = abs(e) < 0.05
    return dict(n=len(e), outliers=int((~k).sum()), median=round(float(100 * np.median(e)), 2), scatter=round(float(100 * mad(e)), 2), rms=round(float(100 * np.sqrt(np.mean(e[k] ** 2))), 2))
