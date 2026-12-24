"""Make the square radio catalog comparison from survey tables and optical FITS.

Run reproduce.py first. From this directory, run python3 cover.py
with Python 3.12, NumPy, SciPy, matplotlib, astropy, Pillow and requests.
The output is shared-positions.webp in the working directory.
"""

import csv
import hashlib
import json
import sys
from decimal import Decimal
from pathlib import Path

import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np
import requests
from astropy.io import fits
from astropy.wcs import WCS
from matplotlib.patches import Arc
from PIL import Image
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).resolve().parent
# AGC, field name, FASHI ID, plot width (pixels), Legacy Surveys DR10 URL and expected digest.
FIELDS = [
    (
        1466,
        "NGC 772",
        20260014441,
        916,
        "https://www.legacysurvey.org/viewer/fits-cutout?ra=29.83167&dec=19.00778&pixscale=0.33&layer=ls-dr10&size=1024&bands=grz",
        "048e9f4f0d4c88a978015d7244c2c3dfb850175421fc973b9801e7ad40d3ab6d",
    ),
    (
        7772,
        "NGC 4565",
        20260116838,
        860,
        "https://www.legacysurvey.org/viewer/fits-cutout?ra=189.08751&dec=25.98694&pixscale=1.1&layer=ls-dr10&size=1024&bands=grz",
        "1e0ee6983f0946e7f1e487b3cc0d1c53ee26bdc421d9c780198176778633ff19",
    ),
    (
        8853,
        "NGC 5364",
        20260132282,
        940,
        "https://www.legacysurvey.org/viewer/fits-cutout?ra=209.05000&dec=5.01444&pixscale=0.395&layer=ls-dr10&size=1024&bands=grz",
        "7c0e4edfb3ea0af8060ff7cc70dea05e46228bef690f49163f789c89fd06f01f",
    ),
]

INK = "#f5f8ff"
CYAN = "#55fff0"
GOLD = "#ffb751"
NIGHT = "#060c18"


def check_catalogs(folder):
    """Resolve the positions independently in both catalogs, at the original decimal precision."""
    hashes = json.loads((HERE / "inputs.json").read_text())

    def read(name, key, ids):
        path = folder / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == hashes[name]
        with path.open() as f:
            return {int(r[key]): r for r in csv.DictReader(f) if int(r[key]) in ids}

    alf = read("alfalfa.csv", "AGCNr", {x[0] for x in FIELDS})
    fas = read("fashi2.csv", "fashi_id", {x[2] for x in FIELDS})
    with (HERE / "exact.csv").open() as f:
        pairs = {(int(t["FASHI_DR2"]), int(t["AGC"])) for t in csv.DictReader(f)}
    assert len(pairs) == 9127
    verified = []
    for agc, name, fid, width, url, digest in FIELDS:
        assert (fid, agc) in pairs
        f, a = fas[fid], alf[agc]
        pos1 = (Decimal(f["ra"]), Decimal(f["dec"]))
        pos2 = (Decimal(a["RAdeg_HI"]), Decimal(a["DECdeg_HI"]))
        assert pos1 == pos2
        assert a["Name"].replace(".", "").strip() == name.replace("NGC ", "N")
        verified.append((name, agc, width, url, digest, pos1, pos2))
    return verified


def optical(path, url, digest):
    if not path.exists():
        r = requests.get(url, timeout=90)
        r.raise_for_status()
        assert hashlib.sha256(r.content).hexdigest() == digest, (
            "Check for revised cutout"
        )
        path.write_bytes(r.content)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    image, header = fits.getdata(path, header=True)
    assert image.shape == (3, 1024, 1024) and header["BANDS"] == "grz"
    w = WCS(header, naxis=2)
    # North up, east left. Sky subtraction, mild smoothing and an asinh stretch.
    assert w.pixel_scale_matrix[0, 0] < 0 and w.pixel_scale_matrix[1, 1] > 0
    assert max(abs(w.pixel_scale_matrix[0, 1]), abs(w.pixel_scale_matrix[1, 0])) < 1e-10
    bands = [
        gaussian_filter(np.nan_to_num(b - np.nanmedian(b)) * k, 0.33)
        for b, k in zip(image, [2.17, 1.13, 0.64])
    ]
    g, r, z = bands
    rgb = np.stack([z, 0.76 * r + 0.12 * (z + g), g], axis=-1)
    lum = np.maximum(0.0001, rgb.mean(axis=-1, keepdims=True))
    rgb = rgb * np.arcsinh(17 * lum) / lum / np.arcsinh(17 * 2.35)
    return w, np.clip(rgb + [0.023, 0.033, 0.055], 0, 1)


def draw(folder, idx, row):
    name, agc, width, url, digest, p, q = row
    w, rgb = optical(folder / f"{agc}.fits", url, digest)
    # Keep the optical image and the markers in the same WCS. The data
    # margins are chosen to leave room for the coordinate labels below.
    left = (1023 - width) / 2
    bottom = 511.5 - width * 0.565
    px, py = w.all_world2pix([[float(t[0]), float(t[1])] for t in (p, q)], 0).T
    xx = (px - left) / width
    yy = (py - bottom) / width
    assert np.allclose(xx, xx[0]) and np.allclose(yy, yy[0])
    scale = abs(w.pixel_scale_matrix[0, 0]) * 3600
    bar = 60 / (scale * width)
    fig = plt.figure(figsize=(9, 9), dpi=112, facecolor=NIGHT)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(rgb, origin="lower", interpolation="bilinear")
    ax.set_xlim(left, left + width)
    ax.set_ylim(bottom, bottom + width)
    ax.axis("off")
    # Shade the text margins, keeping the sky unchanged around the source.
    top = fig.add_axes([0, 0, 1, 1])
    top.set(xlim=(0, 1), ylim=(0, 1))
    top.axis("off")
    t = np.linspace(0, 1, 900)
    margin = np.zeros((900, 1, 4))
    margin[..., :3] = [0.015, 0.029, 0.064]
    margin[:, 0, 3] = np.interp(
        t, [0, 0.155, 0.2, 0.33, 0.83, 1], [0.995, 0.97, 0.81, 0, 0, 0.77]
    )
    top.imshow(margin, extent=[0, 1, 0, 1], origin="lower", aspect="auto")

    def label(
        x, y, s, size, col=INK, weight="normal", align="left", family="DejaVu Sans"
    ):
        top.text(
            x,
            y,
            s,
            c=col,
            ha=align,
            va="center",
            fontsize=size,
            fontweight=weight,
            fontfamily=family,
        )

    label(0.049, 0.935, name, 32, INK, "bold")
    label(0.051, 0.882, "Legacy Surveys DR10   /   g r z", 13, "#d3dee9")
    for j in range(len(FIELDS)):
        x = 0.795 + j * 0.055
        top.plot(
            [x, x + 0.041],
            [0.94, 0.94],
            lw=3.1,
            color=INK if idx == j else "#63707e",
            solid_capstyle="round",
        )
    label(0.949, 0.885, "N ↑   E ←", 14, INK, align="right")
    rim = [pe.Stroke(linewidth=6, foreground="#031122", alpha=0.86), pe.Normal()]
    for i, (color, cat, u, v, pos) in enumerate(
        [(CYAN, "FASHI DR2", xx[0], yy[0], p), (GOLD, "ALFALFA", xx[1], yy[1], q)]
    ):
        start = 90 if i == 0 else -90
        top.add_patch(
            Arc(
                (u, v),
                0.059,
                0.059,
                theta1=start + 6,
                theta2=start + 174,
                lw=3.1,
                color=color,
                path_effects=rim,
            )
        )
        sign = -1 if i == 0 else 1
        top.plot(
            [u + sign * 0.021, u + sign * 0.041],
            [v, v],
            c=color,
            lw=2.7,
            path_effects=rim,
        )
        line = 0.121 - 0.071 * i
        top.scatter([0.061], [line], s=106, c=color)
        label(0.09, line, cat, 17.8, color, "bold")
        for coord, val in zip([0.592, 0.94], [f"{pos[0]:.5f}°", f"{pos[1]:+.5f}°"]):
            label(coord, line, val, 18, INK, "normal", "right", "DejaVu Sans Mono")
    top.plot([0.94 - bar, 0.94], [0.255] * 2, lw=2.4, c=INK)
    label(0.94 - bar / 2, 0.279, "1′", 14, INK, align="center")
    for x, s in zip([0.052, 0.592, 0.94], ["RADIO CATALOG", "RA", "DEC"]):
        label(x, 0.196, s, 12.3, "#bccfe0", "bold", "left" if x < 0.1 else "right")
    top.plot([0.052, 0.94], [0.166, 0.166], lw=1, c="#b2bdd7", alpha=0.5)
    fig.canvas.draw()
    frame = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy())
    plt.close(fig)
    return frame


def main():
    table = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "input"
    folder = Path(sys.argv[2]) if len(sys.argv) > 2 else table
    rows = check_catalogs(table)
    frames = [draw(folder, i, row) for i, row in enumerate(rows)]
    dest = Path("shared-positions.webp")
    for quality in [87, 86, 84, 82, 80, 78, 76, 74, 70, 66, 62, 58, 54]:
        frames[0].save(
            dest,
            "WEBP",
            save_all=True,
            append_images=frames[1:],
            duration=3600,
            loop=0,
            quality=quality,
            method=5,
        )
        print(quality, dest.stat().st_size)
        if dest.stat().st_size < 149000:
            break
    else:
        raise ValueError("Check the Skydex size limit")


if __name__ == "__main__":
    main()
