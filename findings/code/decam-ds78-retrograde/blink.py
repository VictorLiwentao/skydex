"""Render two phases from measured sky pixels. The same transfer function is used for both."""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import numpy as np, pandas as pd
from scipy.ndimage import gaussian_filter
import io

root = Path(__file__).resolve().parent
arc = "ds78" in root.name
assets = root.parents[1] / "assets" / root.name
m = pd.read_csv(root / "photometry.csv")
stamps = pd.read_csv(root / "stamps.csv").set_index("file")
static = pd.read_csv(root / "sky.csv")


def normalize(tile):
    x = gaussian_filter(tile, 1.12)
    median = np.nanmedian(x)
    return (x - median) / (1.4826 * np.nanmedian(abs(x - median)))


def display(x):
    a = np.arcsinh(np.nan_to_num(x) / 2)
    bins = np.arcsinh(np.array([-3.6, -1, 0, 1.8, 3.6, 6, 12, 20]) / 2)
    palette = np.array(
        [
            [3, 10, 22],
            [10, 20, 39],
            [18, 33, 57],
            [44, 76, 114],
            [94, 148, 176],
            [173, 210, 220],
            [255, 241, 202],
            [255, 253, 240],
        ]
    )
    rgb = np.dstack([np.interp(a, bins, c) for c in palette.T])
    return Image.fromarray(rgb.astype("uint8")).resize(
        (310, 310), Image.Resampling.BICUBIC
    )


def font(s, bold=True):
    return ImageFont.truetype("DejaVuSans" + ("-Bold" if bold else "") + ".ttf", s)


def draw(phase):
    base = Image.new("RGB", (1000, 518), "#080f20")
    pen = ImageDraw.Draw(base)
    light = "#f2f4f9"
    blue = "#82d7e8"
    gold = "#ffcd77"
    grey = "#afc1d5"
    name = "2026 DS78" if arc else "RL00jqX"
    pen.text((25, 19), name, font=font(34), fill=light)
    pen.text(
        (974, 22),
        "DECam   /   On the path" if phase else "Pan-STARRS   /   Earlier sky",
        anchor="ra",
        font=font(26),
        fill=gold if phase else blue,
    )
    rows = m[m.use].iloc[:3] if arc else m[m.use].iloc[-3:]
    for j, r in enumerate(rows.itertuples()):
        x0 = 25 + 320 * j
        y0 = 102
        if phase:
            img = normalize(stamps.loc[r.file].values.astype(float).reshape(51, 51))
        else:
            planes = [
                normalize(v.reshape(51, 51))
                for v in static[static.file == r.file].iloc[:, 2:].values.astype(float)
            ]
            img = normalize(np.median(planes, axis=0))
        base.paste(display(img), (x0, y0))
        pen.text(
            (x0 + 6, 68),
            pd.Timestamp(r.date).strftime("%d %b %Y"),
            fill=grey,
            font=font(21),
        )
        pen.text(
            (x0 + 294, 68),
            (
                r.band + " band"
                if phase
                else "".join(sorted(static[static.file == r.file]["filter"]))
            ),
            anchor="ra",
            fill=grey,
            font=font(19, False),
        )
        cx, cy = x0 + 155, y0 + 155
        for a in range(0, 360, 90):
            pen.arc(
                [cx - 33, cy - 33, cx + 33, cy + 33], a + 16, a + 74, fill=gold, width=3
            )
        pen.text(
            (x0 + 155, 425),
            f"{r.s:.1f}   local scatter" if phase else "Same sky position",
            font=font(20),
            fill=gold if phase else blue,
            anchor="ma",
        )
    pen.line((25, 466, 975, 466), fill="#243755", width=2)
    pen.text(
        (25, 479),
        "Dates refer to DECam    /    North up, east left",
        fill=grey,
        font=font(18, False),
    )
    pen.line((854, 492, 901, 492), fill=light, width=3)
    pen.text((917, 478), "2″", font=font(21), fill=light)
    return base


if __name__ == "__main__":
    a, b = draw(True), draw(False)
    for quality in [87, 80, 72, 63, 52, 42]:
        p = assets / "sequence.webp"
        a.save(
            p,
            save_all=True,
            append_images=[b],
            duration=[1750, 1250],
            loop=0,
            quality=quality,
            method=6,
        )
        if p.stat().st_size < 148500:
            break
    print("blink", p.stat().st_size)
