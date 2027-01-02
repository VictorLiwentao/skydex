"""Re-fit 2023 FY54 and test specific Neptune resonance angles using supplied tables."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent


def table(name):
    return pd.read_csv(HERE / (name + ".csv"), float_precision="round_trip")


EPOCH = 60400.0
START = 61200.0
F = ["X", "Y", "Z", "VX", "VY", "VZ"]
YEAR = 365.25
ARC = 180 * 3600 / np.pi
LIGHT = 173.14463267
bodies = table("bodies")
gm = bodies.GM.to_numpy()
mu = gm.sum()
raw = table("ephemeris").to_numpy()
mass_paths = CubicSpline(
    raw[:, 0], raw[:, 1:].reshape(-1, 9, 3), axis=0, extrapolate=False
)


def length(x):
    return np.linalg.norm(x, axis=-1)


def unit(x):
    return x / length(x)[..., None]


def dot(x, y):
    return (x * y).sum(axis=-1)


def triad(q):
    a, d = np.deg2rad(q[["ra", "dec"]].to_numpy().T)
    x = np.column_stack([np.cos(a) * np.cos(d), np.sin(a) * np.cos(d), np.sin(d)])
    y = np.column_stack([-np.sin(a), np.cos(a), 0 * a])
    return x, y, np.cross(x, y)


def system(t, z):
    # Derivatives of the absolute state and its 6-by-6 transition matrix.
    u = mass_paths(t) - z[:3]
    r2 = dot(u, u)
    K = gm / r2**1.5
    a = K @ u
    G = (u.T * (3 * K / r2)) @ u - np.eye(3) * K.sum()
    D = z[6:].reshape(6, 6)
    return np.concatenate([z[3:6], a, D[3:].ravel(), (G @ D[:3]).ravel()])


def trajectory(z):
    y = np.r_[z, np.eye(6).ravel()]

    def branch(end):
        f = solve_ivp(
            system,
            (EPOCH, end),
            y,
            method="DOP853",
            rtol=2e-12,
            atol=2e-14,
            max_step=40,
            dense_output=True,
        )
        assert f.success
        return f.sol

    return branch(60015.0), branch(61348.0)


def residuals(q, z):
    t = q.tdb.to_numpy()
    observer = q[["ox", "oy", "oz"]].to_numpy()
    x, e, n = triad(q)
    sols = trajectory(z)

    def at(u):
        a = np.empty((len(u), 42))
        for mask, f in zip([u <= EPOCH, u > EPOCH], sols):
            if mask.any():
                a[mask] = f(u[mask]).T
        return a

    emit = t
    for _ in range(6):
        data = at(emit)
        delta = data[:, :3] - observer
        emit = t - length(delta) / LIGHT
    h = unit(delta)
    residual = (x - h) * ARC
    # Retard the variational derivative as well as the point prediction.
    A = data[:, 6:].reshape(-1, 6, 6)[:, :3]
    v = data[:, 3:6]
    ds = np.einsum("ni,nij->nj", h, A) / (LIGHT + dot(h, v))[:, None]
    A = A - v[:, :, None] * ds[:, None, :]
    B = (A - h[:, :, None] * np.einsum("ni,nij->nj", h, A)[:, None, :]) / length(delta)[
        :, None, None
    ]
    basis = np.stack([e, n], axis=1)
    r = np.einsum("nij,nj->ni", basis, residual)
    return r, -ARC * basis @ B


def constrained(z0, A):
    """Exactly fixed instantaneous semimajor axis at the fit epoch."""
    v = unit(z0[3:])
    e = unit(np.cross(v, np.eye(3)[np.argmin(abs(v))]))
    B = np.column_stack([e, np.cross(v, e)])

    def transform(w):
        r = z0[:3] + w[:3]
        speed = np.sqrt(mu * (2 / length(r) - 1 / A))
        b = v + B @ w[3:]
        h = unit(b)
        W = np.zeros((6, 5))
        W[:3, :3] = np.eye(3)
        W[3:, :3] = -h[:, None] * (mu * r / (speed * length(r) ** 3))
        W[3:, 3:] = speed * (np.eye(3) - np.outer(h, h)) @ B / length(b)
        return np.r_[r, speed * h], W

    return transform


def profile():
    q = table("points")
    a = q[q.source == "ground"]
    b = q[q.source != "alternative"]
    tests = table("profile")
    std = (0.21, 0.025, 0.0, 0.0)
    for label, d, noise in [
        ("optical", a, std),
        ("joint", b, std),
        ("conservative", b, (0.25, 0.05, 0.31, 0.08)),
        ("without60024", b[b.day != 60024], std),
        ("loose", b, (0.75, 0.025, 0.0, 0.04)),
    ]:
        z, _, _ = fit(d, seed(d, 45.0), noise)
        for A in (63.9270337, 71.5):
            x, _, _, cost = fit(d, z, noise, A)
            row = tests[(tests.label == label) & (np.abs(tests.A - A) < 1e-7)].iloc[0]
            print(
                f"{label:15s} fixed a {A:.4f}, chi squared {cost:.4f}, delta {cost - row.chi0:.4f}"
            )
            assert abs(semimajor(x) - A) < 1.0e-5
            assert abs(cost - row.chi) < 0.01 + 0.00005 * cost


def fit(q, x0, noise, A=None):
    g = (q.source == "ground").to_numpy()
    a, b, c, d = noise
    v = np.where(g, c, d)
    k = q.groupby(["site", "day"]).ngroup().to_numpy()
    S = np.diag(np.where(g, a, b) ** 2) + (k[:, None] == k) * v[:, None] * v[None, :]
    L = np.linalg.cholesky(S)
    cache = {}

    def fun(x):
        if "x" not in cache or not np.array_equal(x, cache["x"]):
            r, J = residuals(q, x)
            cache.update(
                x=x.copy(),
                r=r,
                v=np.linalg.solve(L, r).ravel(),
                J=np.linalg.solve(L, J.reshape(len(q), -1)).reshape(-1, 6),
            )
        return cache

    if A is not None:
        transform = constrained(x0, A)
        best = least_squares(
            lambda w: fun(transform(w)[0])["v"],
            np.zeros(5),
            jac=lambda w: fun(transform(w)[0])["J"] @ transform(w)[1],
            x_scale="jac",
            ftol=1e-11,
            xtol=2e-13,
            gtol=1e-10,
            max_nfev=250,
        )
        if not best.success:
            raise ValueError(best.message)
        x = transform(best.x)[0]
        return x, fun(x)["r"], best.jac, best.cost * 2
    sol = least_squares(
        lambda x: fun(x)["v"],
        x0,
        jac=lambda x: fun(x)["J"],
        x_scale="jac",
        ftol=1e-11,
        xtol=2e-13,
        gtol=1e-10,
    )
    if not sol.success:
        raise ValueError(sol.message)
    return sol.x, fun(sol.x)["r"], sol.jac


def seed(q, rho):
    u = triad(q)[0]
    p = q[["ox", "oy", "oz"]].to_numpy() + rho * u
    t = q.tdb.to_numpy()
    w = (p[-1] - p[0]) / (t[-1] - t[0])
    mid = 0.5 * (p[0] + p[-1])
    f = -mu * mid / length(mid) ** 3
    v = w - 0.5 * f * (t[-1] - t[0])
    delta = EPOCH - t[0] + rho / LIGHT
    return np.r_[p[0] + v * delta + 0.5 * f * delta**2, v + f * delta]


def semimajor(z):
    return 1 / (2 / length(z[:3]) - dot(z[3:], z[3:]) / mu)


def check_fit(exhaustive=False):
    q = table("points")
    ground = q[q.source == "ground"]
    joint = q[q.source != "alternative"]
    alt = q[q.source != "joint"]
    state = table("refits").set_index("label")
    dyn = table("states").set_index("name")
    default = (0.21, 0.025, 0, 0)
    cases = [
        ("ground", ground, default),
        ("joint", joint, default),
        ("alternative", alt, default),
        ("correlated", joint, (0.14, 0.012, 0.18, 0.03)),
        ("conservative", joint, (0.25, 0.05, 0.31, 0.08)),
        ("sharp", joint, (0.12, 0.012, 0.05, 0.008)),
    ]
    if exhaustive:
        cases.extend(
            [
                ("without" + str(k), joint[joint.day != k], default)
                for k in np.unique(ground.day)
            ]
        )
        cases.extend(
            [
                ("no" + k, joint[joint.band != k], default)
                for k in joint[joint.source == "joint"].band
            ]
        )
        for k in (1, 2, 3):
            u = joint[joint.source == "joint"]
            cases.extend(
                [
                    ("first" + str(k), joint.drop(u.iloc[k:].index), default),
                    ("last" + str(k), joint.drop(u.iloc[:-k].index), default),
                ]
            )
    for label, d, noise in cases:
        distances = (
            (37.0, 45.0, 55.0, 70.0, 90.0)
            if exhaustive and label in ("joint", "ground", "alternative")
            else (45.0,)
        )
        for rho in distances:
            z, err, _ = fit(d, seed(d, rho), noise)
            da = semimajor(z) - semimajor(state.loc[label, F].to_numpy())
            if label != "alternative":
                # Check published state agreement at an independent dynamical epoch.
                testkey = "standard" if label == "joint" else label
                p = trajectory(z)[1](START)[:6]
                dp = length(p[:3] - dyn.loc[testkey, F[:3]].to_numpy())
                if dp > 0.00005:
                    raise RuntimeError((label, dp))
            G = (d.source == "ground").to_numpy()

            def rms(mask, err=err):
                return (
                    np.sqrt((err[mask] ** 2).sum() / sum(mask))
                    if mask.any()
                    else np.nan
                )

            print(
                f"{label:14s} seed {rho:.0f} au, a {semimajor(z):10.5f}, sky RMS {rms(G):8.5f}, {rms(~G):7.5f}, delta-a {da:.2g}"
            )
            assert abs(da) < 0.002


def simulation(rows, dt):
    import rebound

    s = rebound.Simulation()
    s.G = 1.0
    p = bodies[["x", "y", "z", "vx", "vy", "vz"]].to_numpy()
    # Merge the Sun and inner planets. Rotate ICRF into the ecliptic of J2000.
    vec = np.vstack(
        [np.average(p[:5], axis=0, weights=gm[:5]), p[5:], rows[F].to_numpy()]
    )
    eps = np.deg2rad(84381.448 / 3600.0)
    c, sn = np.cos(eps), np.sin(eps)
    R = np.array([[1.0, 0.0, 0.0], [0.0, c, -sn], [0.0, sn, c]])
    mass = np.r_[gm[:5].sum(), gm[5:], np.zeros(len(rows))]
    body = np.column_stack([vec[:, :3] @ R, vec[:, 3:] @ R])
    for m, (x, y, z, vx, vy, vz) in zip(mass, body):
        s.add(m=m, x=x, y=y, z=z, vx=vx, vy=vy, vz=vz)
    s.N_active = 5
    s.testparticle_type = 0
    s.move_to_com()
    s.integrator = "whfast"
    s.dt = dt * YEAR
    s.ri_whfast.safe_mode = 0
    s.ri_whfast.keep_unsynchronized = 1
    return s


def elements(z):
    # Barycentric mean longitude, longitude of perihelion and ascending node.
    r, v = z[..., :3], z[..., 3:]
    h = np.cross(r, v)
    n = np.stack([-h[..., 1], h[..., 0], np.zeros_like(h[..., 0])], axis=-1)
    node = np.arctan2(n[..., 1], n[..., 0])
    ex = unit(n)
    ey = np.cross(unit(h), ex)
    ev = np.cross(v, h) / mu - unit(r)
    a = 1 / (2 / length(r) - dot(v, v) / mu)
    ecc = length(ev)
    varpi = node + np.arctan2(dot(ev, ey), dot(ev, ex))
    E = np.arctan2(dot(r, v) / np.sqrt(mu * a), 1 - length(r) / a)
    lam = varpi + E - ecc * np.sin(E)
    return lam, varpi, node, a, ecc


def integrate(rows, dt, duration, cadence, chunk):
    s = simulation(rows, dt)
    steps = round(cadence / abs(dt))
    n = round(chunk / (steps * abs(dt)))
    blocks = round(duration / chunk)
    e0 = s.energy()
    keys = [(11, 3, m) for m in (0, 2, 4, 6, 8)] + [
        (3, 1, 0),
        (3, 1, 2),
        (31, 10, 0),
        (3, 2, 0),
    ]
    latest = {}
    ranges = {}
    d = rows[["name"]].copy()
    d["min_distance"] = np.inf
    d["max_dE"] = 0.0
    d["a_min"] = np.inf
    d["a_max"] = -np.inf
    for block in range(blocks):
        z = np.zeros((n + 1, s.N, 6))
        for i in range(n + 1):
            if i:
                s.steps(steps)
                s.synchronize()
            s.serialize_particle_data(xyzvxvyvz=z[i])
        d["years"] = s.t / YEAR
        d["max_dE"] = np.maximum(d.max_dE, abs(s.energy() / e0 - 1))
        d["min_distance"] = np.minimum(
            d.min_distance, length(z[:, 5:, :3] - z[:, 4:5, :3]).min(0)
        )
        l, p, node, a, _ = elements(z[:, 4:])
        d["a_min"] = np.minimum(d.a_min, a[:, 1:].min(0))
        d["a_max"] = np.maximum(d.a_max, a[:, 1:].max(0))
        for j, k, h in keys:
            label = f"c{j}_{k}_{h}"
            arg = j * l[:, 1:] - k * l[:, :1] - (j - k - h) * p[:, 1:] - h * node[:, 1:]
            y = np.rad2deg(np.unwrap(arg, axis=0))
            y = y - y[:1] + latest.get(label, 0.0)
            latest[label] = y[-1]
            lo, hi = ranges.get(label, (0.0, 0.0))
            ranges[label] = np.minimum(lo, y.min(0)), np.maximum(hi, y.max(0))
            d[label] = ranges[label][1] - ranges[label][0]
            d[label + "_local"] = np.minimum(
                d.get(label + "_local", np.inf), np.ptp(y, axis=0)
            )
    return d


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--more-fits",
        action="store_true",
        help="Repeat radius, night and filter tests.",
    )
    parser.add_argument(
        "--simulation", choices=["none", "short", "long", "all"], default="none"
    )
    parser.add_argument(
        "--out", type=Path, help="Optional directory for newly measured tables."
    )
    parser.add_argument(
        "--profile",
        action="store_true",
        help="Test two fixed semimajor axes with five weight and data selections.",
    )
    args = parser.parse_args()
    check_fit(args.more_fits)
    if args.profile:
        profile()
    if args.simulation == "none":
        return
    states = table("states")
    jobs = []
    if args.simulation in ("short", "all"):
        jobs += [
            ("dense", 0.25, 100000.0, 10.0, 100000.0),
            ("dense_back", -0.33, 100000.0, 10.0, 100000.0),
        ]
    if args.simulation in ("long", "all"):
        jobs += [
            ("forward", 0.4, 1.0e7, 48.0, 250000.0),
            ("back", -0.25, 1.0e7, 50.0, 250000.0),
        ]
    for run, dt, duration, cadence, chunk in jobs:
        d = integrate(states, dt, duration, cadence, chunk)
        mark = d.name.str.match(r"^(?:standard|correlated|conservative|sharp)(?:_|$)")
        group = d[mark]
        assert len(group) == 52
        print(
            run,
            "years",
            round(d.years.iloc[0]),
            "max sampled energy drift",
            d.max_dE.max(),
        )
        print(
            d[d.name.isin(["ground", "standard", "2003 LG7", "Pluto"])][
                ["name", "c11_3_0", "c3_1_0", "c3_2_0", "min_distance"]
            ]
            .round(3)
            .to_string(index=False)
        )
        print("11:3 minimum total range in turns", group.c11_3_0.min() / 360.0)
        print("3:1 minimum total range in turns", group.c3_1_0.min() / 360.0)
        assert group.c11_3_0.min() > 300 * 360.0
        if duration < 1e6:
            assert d.loc[d.name == "ground", "c11_3_0"].iat[0] < 360.0
        if args.out:
            args.out.mkdir(exist_ok=True, parents=True)
            d.to_csv(args.out / (run + ".csv"), index=False)


if __name__ == "__main__":
    main()
