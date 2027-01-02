"""Estimate uncentered PSFs from nearby stars, then cross-convolve two images."""

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.signal import fftconvolve


def kernel(st, image, r0=7, mag=(12.7, 16.3), minsep=12.0, valid=None):
    h = r0 + 3
    u, v = np.mgrid[-h : h + 1, -h : h + 1].astype(float)
    r = np.hypot(u, v)
    sel = (
        (st.E.abs() < 318)
        & (st.N.abs() < 318)
        & (st.ruwe < 1.35)
        & (st.nearest > minsep)
        & (st.pmra_error < 0.3)
        & st.phot_g_mean_mag.between(*mag)
    )
    cat = st[sel]
    x = cat.E.to_numpy()[:, None, None] + 338.0 + v
    y = cat.N.to_numpy()[:, None, None] + 338.0 + u
    # Preserve offsets relative to Gaia, including asymmetry and any common shift.
    S = map_coordinates(image, [y, x], order=3)
    if valid is not None:
        ok = map_coordinates(valid.astype(float), [y, x], order=0)
        usable = ok[:, r < 3].mean(axis=1) > 0.92
        S = S[usable]
        cat = cat.loc[usable]
    background = (r > r0 - 0.5) & (r < h + 0.5)
    basis = np.stack([np.ones_like(v), v, u], axis=-1)
    coeff = S[:, background] @ np.linalg.pinv(basis[background]).T
    S -= np.moveaxis(basis @ coeff.T, -1, 0)
    flux = S[:, r < 4.25].sum(axis=1)
    S /= flux[:, None, None]
    central = np.median(S, axis=0)
    loss = np.sqrt(np.sum((S[:, r < 5] - central[r < 5]) ** 2, axis=1))
    keep = (loss < np.percentile(loss, 75.0)) & (flux > 0)
    if keep.sum() < 3:
        raise ValueError("Too few isolated stars")
    k = np.median(S[keep], axis=0) * np.clip((h - r) / 2.0, 0.0, 1.0)
    return k / k.sum(), set(cat.loc[keep].source_id)


def apply(a, b, ka, kb):
    return fftconvolve(a, kb, mode="same"), fftconvolve(b, ka, mode="same")
