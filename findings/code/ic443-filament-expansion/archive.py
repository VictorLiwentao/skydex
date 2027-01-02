"""Rebuild the working cutouts from public FITS products, outside the report tree."""

import argparse
import csv
import hashlib
import json
import time
from pathlib import Path
from urllib.parse import urlsplit
import numpy as np
import requests
from astropy.io import fits
from astropy.wcs import WCS
from common import HERE, FIELDS


def digest(path):
    d = hashlib.sha256()
    with path.open("rb") as stream:
        for b in iter(lambda: stream.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


def canonical_dss(path):
    """DSS regenerates request timestamps. Check pixels and WCS keywords directly."""
    a, h = fits.getdata(path, header=True)
    keys = ("CNPIX", "PLT", "AMDX", "AMDY", "PPO", "XPIX", "YPIX", "NAXIS", "CRPIX", "CRVAL")
    attrs = {k: h[k] for k in h if k.startswith(keys) or k in ("PLATEID", "DATE-OBS", "FILTER")}
    d = hashlib.sha256(json.dumps(attrs, sort_keys=True).encode())
    d.update(a.astype(">i2").tobytes())
    return d.hexdigest()


def canonical_gaia(path):
    with path.open(newline="") as f:
        q = csv.reader(f)
        header = next(q)
        rows = sorted(q)
    return hashlib.sha256(json.dumps([header, rows], separators=(",", ":")).encode()).hexdigest()


def fingerprint(path, kind):
    if kind == "stack":
        pixels, h = fits.getdata(path, header=True)
        wcs = {key: h[key] for key in h if key.startswith(("CTYPE", "CRPIX", "CRVAL", "CDELT", "NAXIS"))}
        d = hashlib.sha256(json.dumps(wcs, sort_keys=True).encode())
        d.update(pixels.astype(">f4").tobytes())
        return d.hexdigest()
    if kind == "plate":
        return canonical_dss(path)
    if kind == "gaia":
        return canonical_gaia(path)
    return digest(path)


def crop_fingerprint(path):
    if path.suffix == ".npz":
        a = np.load(path)["mask"]
        return hashlib.sha256(a.astype(">u2").tobytes()).hexdigest()
    a, h = fits.getdata(path, header=True)
    d = hashlib.sha256(a.astype(">f4").tobytes())
    attrs = {
        k: h[k]
        for k in h
        if k.startswith(("CRPIX", "CRVAL", "PV1_", "PV2_", "CD1_", "CD2_"))
        or k in ("OBSJD", "MAGZP", "PROGRMID", "AIRMASS", "SEEING", "FILTER")
    }
    d.update(json.dumps(attrs, sort_keys=True).encode())
    return d.hexdigest()


def table(f):
    with (HERE / f).open(newline="") as stream:
        return list(csv.DictReader(stream))


def required(record):
    for field in (["west"] if record["quad"] == "3" else ["ne", "north", "east"]):
        ext = "fits" if record["kind"] == "science" else "npz"
        yield field, f"{field}_{record['band']}{record['date']}.{ext}"


def validate(paths, checks):
    for path in paths:
        if crop_fingerprint(path) != checks[path.name]:
            raise ValueError("Crop differs from the frozen detector sample: " + path.name)


def cut(cache, path, record, checks):
    a, h = fits.getdata(path, header=True)
    for tag, name in required(record):
        dest = cache / name
        if record["kind"] == "science":
            assert h["PROGRMID"] == 1
            w = WCS(h)
            x, y = map(lambda t: round(float(t)), w.all_world2pix(*FIELDS[tag], 0))
            box = (max(0, x - 390), max(0, y - 390), min(a.shape[1], x + 391), min(a.shape[0], y + 391))
            x0, y0, x1, y1 = box
            new = h.copy()
            new["CRPIX1"] -= x0
            new["CRPIX2"] -= y0
            fits.writeto(dest, a[y0:y1, x0:x1], header=new, overwrite=True)
            dest.with_suffix(".rect").write_text(json.dumps(box))
        else:
            x0, y0, x1, y1 = json.loads(dest.with_suffix(".rect").read_text())
            np.savez_compressed(dest, mask=a[y0:y1, x0:x1].astype("u2"))
        validate([dest], checks)


def transfer(record, cache, checks, keep_raw):
    kind = record["kind"]
    ccd = kind in ("science", "mask")
    path = cache / record["file"]
    if ccd:
        products = [cache / name for _, name in required(record)]
        boxes = all(p.with_suffix(".rect").exists() for p in products)
        if all(p.exists() for p in products) and (kind == "mask" or boxes):
            validate(products, checks)
            return
    created = not path.exists()
    if created:
        url = record["url"]
        parsed = urlsplit(url)
        if parsed.scheme != "https" or parsed.hostname not in (
            "archive.stsci.edu",
            "gea.esac.esa.int",
            "irsa.ipac.caltech.edu",
            "alasky.cds.unistra.fr",
        ):
            raise ValueError("Expected a public archive URL")
        temp = path.with_suffix(".partial")
        print("Fetching", record["file"], flush=True)
        with requests.get(url, timeout=(30, 300), stream=True) as response:
            response.raise_for_status()
            with temp.open("wb") as stream:
                for piece in response.iter_content(chunk_size=1 << 20):
                    stream.write(piece)
        if fingerprint(temp, kind) != record["content_sha256"]:
            raise ValueError("Archive product changed: " + str(temp))
        temp.replace(path)
        time.sleep(3.0)
    elif fingerprint(path, kind) != record["content_sha256"]:
        raise ValueError("Cached file changed: " + str(path))
    if ccd:
        cut(cache, path, record, checks)
        if created and not keep_raw:
            path.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument(
        "--keep-raw", action="store_true", help="Preserve complete downloaded ZTF quadrants."
    )
    parser.add_argument("--group", choices=["plates", "r", "g", "colors", "all"], default="all")
    args = parser.parse_args()
    cache = args.cache.resolve()
    if cache == HERE or HERE in cache.parents:
        raise ValueError("Choose a separate working directory")
    cache.mkdir(parents=True, exist_ok=True)
    checks = {r["file"]: r["sha256"] for r in table("cutouts.csv")}
    for r in table("sources.csv"):
        if args.group not in ("all", r["group"]) and r["kind"] != "gaia":
            continue
        transfer(r, cache, checks, args.keep_raw)


if __name__ == "__main__":
    main()
