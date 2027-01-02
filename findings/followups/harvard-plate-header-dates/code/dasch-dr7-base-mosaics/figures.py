"""Show three 16-fold DASCH scans in time order on two fields, summarize nine comparisons."""

import argparse
import hashlib
import warnings
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning
from matplotlib.font_manager import FontProperties, findfont
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates
from verify import HERE, timestamp, verify

DIR = HERE.parents[1] / "assets" / HERE.name
dark, fg, muted, mint, gold, rule = (
    "#0b131d",
    "#f5f8f9",
    "#aabecd",
    "#77e4c8",
    "#ffbf73",
    "#2b4050",
)


def txt(d, x, y, s, size, col=fg, bold=0, mono=0, right=0):
    prop = FontProperties(
        family="DejaVu Sans Mono" if mono else "DejaVu Sans",
        weight="bold" if bold else "normal",
    )
    d.text(
        (x, y),
        s,
        font=ImageFont.truetype(findfont(prop), size),
        fill=col,
        anchor="rm" if right else "lm",
    )


def save(frames, stem):
    DIR.mkdir(exist_ok=True, parents=True)
    file = DIR / (stem + ".webp")
    w, h = frames[0].size
    for r in [1.0, 0.9, 0.8, 0.7, 0.6, 0.55, 0.5]:
        a = [
            f.resize((round(w * r), round(h * r)), Image.Resampling.LANCZOS)
            for f in frames
        ]
        for q in [88, 78, 68, 60] if len(a) > 1 else [93, 84]:
            a[0].save(
                file,
                format="WEBP",
                save_all=len(a) > 1,
                append_images=a[1:],
                duration=2150,
                loop=0,
                quality=q,
                method=5,
            )
            if file.stat().st_size < 149 * 1024:
                print(file.name, len(a), a[0].size, file.stat().st_size)
                return
    raise ValueError("WebP exceeds the target size")


def frame(path, r):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == r["dasch_sha256"]
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=FITSFixedWarning)
        data, h = fits.getdata(path, 1, header=True)
        wcs = WCS(h)
    ref = WCS(naxis=2)
    ref.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    # MF07381 followed the field change to the Large Magellanic Cloud.
    field_change = r["plate"] == "mf07381"
    ref.wcs.crval = [82.8, -69.0] if field_change else [76.4, 15.0]
    ref.wcs.cdelt = [-0.0082, -0.0082]
    ref.wcs.crpix = [420.5, 392.5]
    y, x = np.indices((784, 840))
    p, q = wcs.all_world2pix(*ref.all_pix2world(x, y, 0), 0)
    assert (
        min(
            p.min(),
            q.min(),
            data.shape[1] - 1.0 - p.max(),
            data.shape[0] - 1.0 - q.max(),
        )
        > 0
    )
    im = map_coordinates(data.astype(float), [q, p], order=1)
    im -= gaussian_filter(im, 9)
    lo, hi = np.percentile(im, [54.0, 99.975])
    a = np.arcsinh(7 * np.clip((im - lo) / (hi - lo), 0, 1)) / np.arcsinh(7)
    f = Image.fromarray(np.uint8(a[:, :, None] * [240, 236, 229] + [7, 13, 20]))
    d = ImageDraw.Draw(f)
    t = timestamp(r["logbook_midpoint"])
    c = gold if r["role"] == "discrepancy" else mint
    d.rounded_rectangle((21, 20, 493, 124), radius=10, fill=dark)
    txt(d, 42, 51, r["plate"].upper(), 30, fg, 1, 1)
    txt(d, 217, 51, "FITS year  " + h["DATE-OBS"][:4], 29, c, 1)
    txt(d, 42, 94, t.strftime("Logbook   %d %b %Y    %H:%M UTC"), 24, muted)
    if field_change:
        d.rounded_rectangle((21, 690, 435, 755), radius=10, fill=dark)
        txt(d, 41, 723, "Large Magellanic Cloud", 29, fg, 1)
    return f


def chart(rows):
    f = Image.new("RGB", (1080, 900), dark)
    d = ImageDraw.Draw(f)
    txt(d, 46, 56, "One scan, two records of its date", 43, fg, 1)
    txt(d, 48, 114, "Harvard and GAVO serve the same nine FITS files.", 29, muted)
    cols = [47, 286, 563, 1034]
    for i, s in enumerate(["PLATE", "DR7 LOGBOOK", "FITS HEADER", "OFFSET"]):
        txt(d, cols[i], 188, s, 23, muted, 1, right=i == 3)
    d.line((46, 216, 1034, 216), rule, 2)
    for j, r in enumerate(rows):
        y = 250 + 60 * j + (32 if j >= 7 else 0)
        if j == 7:
            d.line((46, y - 50, 1034, y - 50), rule, 2)
        n = int(r["rounded_days"])
        txt(d, cols[0], y, r["plate"].upper(), 29, fg, 1, 1)
        txt(d, cols[1], y, r["logbook_midpoint"][:10], 29, mint, 0, 1)
        txt(d, cols[2], y, r["date_obs"][:10], 29, gold if n else mint, 0, 1)
        txt(
            d,
            cols[3],
            y,
            (f"{n:+,d} d".replace("-", "−") if n else "0 d"),
            29,
            gold if n else mint,
            1,
            1,
            1,
        )
    d.line((46, 800, 1034, 800), rule, 2)
    txt(d, 48, 840, "Offset = header minus logbook, rounded to days.", 26, muted)
    txt(
        d,
        48,
        875,
        "The last two plates are controls. Both agree to the tenth of a second.",
        24,
        muted,
    )
    return f


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("dr7-plates"))
    parser.add_argument("--table-only", action="store_true")
    args = parser.parse_args()
    rows = verify()
    save([chart(rows)], "comparison")
    if not args.table_only:
        ids = {r["plate"]: r for r in rows}
        frames = [
            frame(args.cache / (k + ".fits"), ids[k])
            for k in ("mf07379", "mf07380", "mf07381")
        ]
        save(frames, "three-plates")


if __name__ == "__main__":
    main()
