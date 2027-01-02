"""Make north-up, east-left cutouts from the actual public ZTF science images."""

import argparse
from pathlib import Path
import numpy as np
from PIL import Image
from common import DATES, FIELDS, plane
from registration import GREEN_DATES
from modern import registered


def stretch(z, scale):
    # Nonlinear display only. No data are measured from these images.
    x = np.maximum(z - np.quantile(z, 0.08), 0.0)
    return np.clip(np.arcsinh(x / scale) / np.arcsinh(np.quantile(x, 0.988) / scale), 0.0, 1.0)


def photo(x):
    pixels = Image.fromarray(np.uint8(255 * x[::-1, ::-1, :]))
    return pixels.resize((512, 512), Image.Resampling.LANCZOS)


def stack(cache, tag, box):
    channels = []
    for band, dates, s in [("r", DATES, 30.0), ("g", GREEN_DATES, 6.0)]:
        values = []
        for day in dates:
            t = registered(cache, band + day, tag, sigma=1.20)
            values.append(t["image"][box])
        channels.append(stretch(np.median(values, axis=0), s))
    return channels


def make(cache, out):
    out.mkdir(parents=True, exist_ok=True)
    for tag, box in [("north", np.s_[211:671, 195:655]), ("ne", np.s_[28:648, 28:648])]:
        y, x = box
        e = 0.5 * (x.start + x.stop - 1) - 338
        n = 0.5 * (y.start + y.stop - 1) - 338
        print(tag, "center", plane(*FIELDS[tag]).all_pix2world(e, n, 0), flush=True)
        r, g = stack(cache, tag, box)
        color = photo(np.dstack([r, 0.39 * r + 0.61 * g, g]))
        color.save(out / f"{tag}.webp", quality=90, method=6)
        if tag == "north":
            # A wavelength comparison. The frames are not different dates.
            frames = [photo(np.dstack([a, a, a])) for a in (g, r)]
            frames[0].save(
                out / "bands.webp",
                save_all=True,
                append_images=frames[1:],
                duration=[1450, 1450],
                loop=0,
                quality=83,
                method=6,
            )
    for name in ("north", "ne", "bands"):
        f = out / f"{name}.webp"
        print(f.name, f.stat().st_size)
        assert f.stat().st_size <= 150000


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    make(args.cache, args.out)
