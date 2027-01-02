"""Project filament-normal displacements onto the isotropic part of sky motion."""

import numpy as np
from scipy.optimize import linprog


def constraints(x, n, full=True):
    e, b = x.T / 1000.0
    u, v = n.T
    terms = [np.ones(len(n)), u, v]
    if full:
        # Rotation, diagonal shear and off-diagonal shear, respectively.
        terms.extend([v * e - u * b, u * e - v * b, u * b + v * e])
    return np.column_stack(terms)


def positive(M, prior=None):
    """Minimize sum(w²/prior) with M.T w = (1,0,...) and w >= 0.

    The stationarity conditions reduce to w=prior*max(0, M lambda).
    Iterate on positive support and verify both primal and dual conditions.
    """
    target = np.r_[1.0, np.zeros(M.shape[1] - 1)]
    if prior is None:
        prior = np.ones(len(M))
    active = np.ones(len(M), bool)
    for _ in range(40):
        normal = M.T @ ((prior * active)[:, None] * M)
        if np.linalg.cond(normal) > 1.0e10:
            break
        z = M @ np.linalg.solve(normal, target)
        if np.array_equal(active, z > 0):
            w = prior * np.maximum(0.0, z)
            np.testing.assert_allclose(w @ M, target, atol=1.0e-9, rtol=0.0)
            return w
        active = z > 0
    return None


def possible(M):
    a = np.r_[1.0, np.zeros(M.shape[1] - 1)]
    return linprog(np.zeros(len(M)), A_eq=M.T, b_eq=a, bounds=(0, None)).success


def vectors(d, origin=(0.0, 0.0)):
    x = d[["x", "y"]].to_numpy()
    n = d[["u", "v"]].to_numpy()
    flip = np.where(np.sum((x - np.asarray(origin)) * n, axis=1) > 0.0, 1.0, -1.0)
    return x, n * flip[:, None], flip


def solve(d, years, column="q", full=True, origin=(0.0, 0.0), prior=None):
    x, n, flip = vectors(d, origin)
    m = constraints(x, n, full)
    w = positive(m, prior)
    if w is None:
        if possible(m):
            raise ArithmeticError("Positive projection did not converge")
        return None
    lever = np.sum(w * np.sum(x * n, axis=1))
    if lever <= 0.0:
        raise ArithmeticError("Vanishing angular lever")
    transform = x.T @ (w[:, None] * n) / lever
    if full:
        np.testing.assert_allclose(transform, np.eye(2) / 2.0, rtol=0, atol=1.0e-9)
    local = w * flip / d.norm.to_numpy()
    q = local @ d[column].to_numpy()
    return dict(
        w=w,
        local=local,
        transform=transform,
        q=q,
        lever=lever,
        ppm=1.0e6 * q / (lever * years),
        effective=1.0 / (w @ w),
    )


def synthetic(d, z):
    """Independent numerical sign, shear and center check on the observed footprint."""
    x = d[["x", "y"]].to_numpy()
    n = d[["u", "v"]].to_numpy()
    A = np.array([[0.0011, -0.0015], [0.0030, -0.0003]])
    y = (x - [780.0, -820.0]) @ A.T + np.array([1.0, -2.0])
    q_local = np.sum(n * y, axis=1) * d.norm.to_numpy()
    np.testing.assert_allclose(
        z["local"] @ q_local / z["lever"], np.trace(A) / 2.0, rtol=0.0, atol=1.0e-10
    )
    growth = 0.0004
    for sign in [1.0, -1.0]:
        q = np.sum(n * x, axis=1) * sign * growth * d.norm.to_numpy()
        np.testing.assert_allclose(z["local"] @ q / z["lever"], sign * growth, rtol=0.0, atol=1.0e-10)


def stress(d, years, width, draws=2000):
    """Spatial reweighting plus a common two-axis offset within each calibration cell."""
    rng = np.random.default_rng(77654 + int(width))
    x, n, flip = vectors(d)
    m = constraints(x, n)
    radii = np.sum(n * x, axis=1)
    readings = d.q.to_numpy() * flip / d.norm.to_numpy()
    _, block = np.unique(np.floor(x / width).astype(int), axis=0, return_inverse=True)
    _, cell = np.unique(d.field.to_numpy(), return_inverse=True)
    draws_used = []
    for _ in range(draws):
        w = positive(m, rng.exponential(size=block.max() + 1)[block])
        if w is None:
            continue
        offset = rng.normal(0.0, 0.06, size=(cell.max() + 1, 2))[cell]
        noise = np.sum(n * offset, axis=1)
        factor = 1.0e6 / ((w @ radii) * years)
        draws_used.append([(w @ readings) * factor, (w @ (readings + noise)) * factor])
    return np.asarray(draws_used)
