"""Public Chandra data. East and north tangent plane, with angular quantities in arcsec."""

from pathlib import Path
import numpy as np, pandas as pd
from functools import lru_cache
from astropy.time import Time

BASE = Path(__file__).resolve().parent


def read(name):
    return pd.read_csv(BASE / (name + ".csv"), float_precision="round_trip")


obs = [19892, 19899, 8221, 6677, 6679]
old = [126]
early = [6678, 6680, 8447]
late = [18028, 18029, 19893, 19894, 19897, 19898, 19908]
hold = [old[0], early[0], late[0], early[1], late[1], early[2]] + late[2:]
obs1 = [6677, 6679, 8221]
obs2 = [19892, 19899]
RADS = np.deg2rad(1 / 3600)


@lru_cache(None)
def header(j):
    row = read("observations").set_index("obsid").loc[j]
    return row.to_dict()


def nvector(ra, dec):
    a, d = np.deg2rad(ra), np.deg2rad(dec)
    return (
        np.stack((np.cos(a) * np.cos(d), np.sin(a) * np.cos(d), np.sin(d)), axis=-1),
        np.stack((-np.sin(a), np.cos(a), np.zeros_like(a)), axis=-1),
        np.stack((-np.cos(a) * np.sin(d), -np.sin(a) * np.sin(d), np.cos(d)), axis=-1),
    )


def immp(m):
    return np.einsum("...j,...j->...", m, m)


def dot(m, n):
    return np.einsum("...j,...j->...", m, n)


cent = (171.148542, -59.265661)
psr = (171.1625, -59.2719444444)
ejecta = ((11 + 24 / 60 + 34.4 / 3600) * 15, -(59 + 15 / 60 + 51 / 3600))
N, P, Q = nvector(*cent)
F = np.stack([P, Q, N], axis=-1)


def project(ra, dec):
    n = nvector(ra, dec)[0] @ F
    return n[..., :2] / n[..., 2:] / RADS


def unproj(W):
    n = N + W[..., 0:1] * (P * RADS) + W[..., 1:2] * (Q * RADS)
    return np.stack(
        [
            np.rad2deg(np.arctan2(n[..., 1], n[..., 0])) % 360,
            np.rad2deg(np.arcsin(n[..., 2] / np.sqrt(immp(n)))),
        ],
        axis=-1,
    )


@lru_cache(None)
def epoch(j):
    h = header(j)
    t = Time(h["DATE-OBS"])
    return t.jyear + 0.5 * h["EXPOSURE"] / 31557600.0


def keep(q):
    return (q.id == "P") | (
        (q.ncore > 6) & (np.hypot(q.E, q.N) < 2000) & (q.se < 550) & (q.sn < 550) & (q.off < 10)
    )


allI = obs1 + early + obs2 + late
groups = {
    "published": obs,
    "holdout": early + late,
    "allACISI": allI,
    "oldbase": old + obs2 + late,
    "oldonly": old + early + obs1,
    "all": old + allI,
}


def solve(
    u,
    ids,
    subset="g",
    target="P",
    exclude=(),
    rot=False,
    sys=70.0,
    psys=12.0,
    robust=True,
    legacy=False,
):
    z = u[u.obs.isin(ids) & (~u.id.isin(exclude)) & keep(u)].copy()
    if subset == "g":
        z = z[(z.id == target) | (z.source_id > 0)]
    if subset == "l":
        z = z[(z.id == target) | z.id.str.startswith("L")]
    if subset == "blind":
        z = z[(z.id == target) | z.blind]
    if subset == "new":
        z = z[(z.id == target) | z.id.str.startswith("B")]
    if subset == "s":
        z = z[(z.id == target) | ((z.ruwe < 1.4) & z.ruwe.notna())]
    if subset == "L3":
        z = z[(z.id == target) | ~z.id.isin(["L1", "L2"])]
    if target != "P":
        z = z[z.id != "P"]
    # Keep only usable stars detected at two or more epochs and exposures with usable references.
    for _ in range(4):
        enough = z.groupby("obs").id.transform("count") >= (4 if rot else 3)
        repeat = z.groupby("id").obs.transform("count") >= 2
        z = z[enough & repeat]
    if target not in z.id.values:
        return None
    z = z.reset_index(drop=True)
    refs = np.unique(z.id)
    js = np.unique(z.obs)
    lens = len(refs)
    nobs = len(js)
    nr = 2 + int(rot)
    if lens < 3 or nobs < 2:
        return None
    day = np.where(z.id.to_numpy() == target, z.epoch.to_numpy() - 2012.0, 0.0)
    if np.ptp(day[day != 0]) < 2:
        return None
    npar = 2 * lens + nr * (nobs - 1) + 2
    design = np.zeros((len(z), 2, npar))
    for i, q in enumerate(z.itertuples()):
        l = 2 * np.searchsorted(refs, q.id)
        design[i, :, l : l + 2] = np.eye(2)
        j = np.searchsorted(js, q.obs)
        if j:
            k = 2 * lens + nr * (j - 1)
            design[i, :, k : k + 2] = np.eye(2)
            if rot:
                design[i, :, k + 2] = [-q.n0 / 300, q.e0 / 300]
        design[i, :, -2:] = day[i] * np.eye(2)
    errs = np.where(z.id == "P", psys, sys)
    if legacy:
        errs = np.where(z.id == "P", psys, 15.0)
    C = np.zeros((len(z), 2, 2))
    C[:, 0, 0] = z.se**2 + errs**2
    C[:, 1, 1] = z.sn**2 + errs**2
    C[:, 0, 1] = C[:, 1, 0] = z.covEN
    obsvec = z[["E", "N"]].to_numpy()
    W = np.linalg.inv(C)
    DT = np.swapaxes(design, 1, 2)
    fac = np.ones(len(z))
    for i in range(7 if robust else 1):
        H = DT @ (W * fac[:, None, None])
        try:
            K = np.linalg.inv((H @ design).sum(axis=0))
        except np.linalg.LinAlgError:
            return None
        sol = K @ (H @ obsvec[:, :, None]).sum(axis=0).ravel()
        res = obsvec - (design @ sol)
        q = dot(res, (W @ res[:, :, None]).squeeze(-1))
        fac = np.minimum(1.0, 2.5 / np.sqrt(np.maximum(q, 1e-12)))
    mu = sol[-2:]
    chi = q.sum()
    dof = 2 * len(z) - npar
    scale = max(1.0, (q * fac).sum() / dof)
    cov = scale * K[-2:, -2:]
    # Absolute localization using median of stellar residual intercepts.
    stat = sol[: 2 * lens].reshape(-1, 2)
    cen = stat[refs == target][0] - np.median(stat[refs != target], axis=0)
    anchor = z[z.id == target][["e0", "n0"]].mean().to_numpy()
    pos = anchor + (cen + mu * (2017.5 - 2012)) / 1000
    ra, de = unproj(pos)
    return dict(
        target=target,
        subset=subset,
        rot=bool(rot),
        sys=sys,
        psys=psys,
        robust=robust,
        nref=lens - 1,
        nobs=nobs,
        num=len(z),
        pmra=mu[0],
        pmdec=mu[1],
        se=np.sqrt(cov[0, 0]),
        sn=np.sqrt(cov[1, 1]),
        cen=cov[0, 1],
        pa=np.rad2deg(np.arctan2(mu[0], mu[1])) % 360,
        chi=chi,
        dof=dof,
        inflate=scale,
        max_resid=np.sqrt(q.max()),
        down=np.sum(fac < 0.99999),
        ra17=ra,
        dec17=de,
    )


def sensitivity(u):
    result = []
    for group, ids in groups.items():
        for subset in ["g", "l", "s", "blind", "L3", "new"]:
            for rot in [False, True]:
                v = solve(u, ids, subset=subset, rot=rot)
                if v is not None:
                    result.append(dict(group=group, **v))
    return pd.DataFrame(result)


def crosscheck(u):
    rows = []
    for jj in ["published", "holdout", "allACISI"]:
        ids = groups[jj]
        for ref in u.id.unique():
            if ref == "P":
                continue
            for target in ["P", ref]:
                v = solve(u, ids, target=target, exclude=[ref] if target == "P" else [])
                if v is not None:
                    rows.append(
                        dict(
                            group=jj,
                            omit=ref,
                            action="leave-star" if target == "P" else "null-star",
                            **v
                        )
                    )
        for j in ids:
            v = solve(u, [k for k in ids if k != j])
            if v is not None:
                rows.append(dict(group=jj, omit=str(j), action="leave-epoch", **v))
    return pd.DataFrame(rows)


def register(z, ids=allI, rot=False, sys=70.0, exclude=()):
    z = z[(z.id != "P") & z.obs.isin(ids) & ~z.id.isin(exclude) & keep(z)].copy()
    z = z[z.groupby("id").obs.transform("count") >= 2].reset_index(drop=True)
    refs = np.unique(z.id)
    js = np.unique(z.obs)
    lens = len(refs)
    nobs = len(js)
    nr = 2 + int(rot)
    npar = 2 * lens + nr * (nobs - 1)
    design = np.zeros((len(z), 2, npar))
    for i, q in enumerate(z.itertuples()):
        l = 2 * np.searchsorted(refs, q.id)
        design[i, :, l : l + 2] = np.eye(2)
        j = np.searchsorted(js, q.obs)
        if j:
            k = 2 * lens + nr * (j - 1)
            design[i, :, k : k + 2] = np.eye(2)
            if rot:
                design[i, :, k + 2] = [-q.n0 / 300, q.e0 / 300]
    C = np.zeros((len(z), 2, 2))
    C[:, 0, 0] = z.se**2 + sys**2
    C[:, 1, 1] = z.sn**2 + sys**2
    C[:, 0, 1] = C[:, 1, 0] = z.covEN
    obsvec = z[["E", "N"]].to_numpy()
    W = np.linalg.inv(C)
    DT = np.swapaxes(design, 1, 2)
    fac = np.ones(len(z))
    for i in range(7):
        H = DT @ (W * fac[:, None, None])
        K = np.linalg.inv((H @ design).sum(axis=0))
        sol = K @ (H @ obsvec[:, :, None]).sum(axis=0).ravel()
        res = obsvec - (design @ sol)
        q = dot(res, (W @ res[:, :, None]).squeeze(-1))
        fac = np.minimum(1.0, 2.5 / np.sqrt(np.maximum(q, 1e-12)))
    stat = sol[: 2 * lens].reshape(-1, 2)
    shift = np.vstack([np.zeros(nr), sol[2 * lens :].reshape(-1, nr)])
    shift[:, :2] += np.median(stat, axis=0)
    cols = ["x", "y", "spin"] if rot else ["x", "y"]
    table = pd.DataFrame(shift / 1e3, columns=cols, index=js)
    table["dt"] = [epoch(j) for j in js]
    table["exp"] = [float(header(j)["EXPOSURE"]) for j in js]
    table["roll"] = [float(header(j)["ROLL_NOM"]) for j in js]
    cov = np.zeros((nr * nobs, nr * nobs))
    cov[nr:, nr:] = K[2 * lens :, 2 * lens :] / 1e6
    return table, cov


def diffcov(tbl, cov, first, last):
    z = np.where(
        tbl.index.isin(first), -tbl.exp / tbl.exp[tbl.index.isin(first)].sum(), 0
    ) + np.where(tbl.index.isin(last), tbl.exp / tbl.exp[tbl.index.isin(last)].sum(), 0)
    n = len(cov) // len(tbl)
    A = np.kron(z, np.eye(n))
    return A @ cov @ A.T
