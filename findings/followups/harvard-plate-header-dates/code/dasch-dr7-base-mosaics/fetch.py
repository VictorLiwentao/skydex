"""Read public Harvard DASCH DR7 package metadata and binned base images. Signed links are not stored."""

import argparse
import hashlib
import io
import json
import subprocess
import time
from pathlib import Path
from urllib.parse import urlparse

from astropy.io import fits
from verify import timestamp, verify

API = "https://api.starglass.cfa.harvard.edu/public"
GAVO = "https://dc.g-vo.org/dasch/q/getprod/qp/fits-16/"


def get(url, params=None):
    parts = urlparse(url)
    if (
        parts.scheme != "https"
        or not (
            parts.hostname in ("api.starglass.cfa.harvard.edu", "dc.g-vo.org")
            or parts.hostname.endswith(".amazonaws.com")
        )
        or any(c in url for c in '\r\n"\\')
    ):
        raise ValueError("Unexpected URL")
    args = [
        "curl",
        "-q",
        "--silent",
        "--max-time",
        "64",
        "--connect-timeout",
        "15",
        "--max-filesize",
        "18000000",
        "--proto",
        "=https",
        "--location",
        "--max-redirs",
        "2",
        "--write-out",
        "%{http_code}",
        "--config",
        "-",
    ]
    if params is not None:
        args.extend(
            [
                "-H",
                "Content-Type: application/json",
                "-d",
                json.dumps(params, separators=(",", ":")),
            ]
        )
    v = subprocess.run(
        args,
        input=('url = "' + url + '"\n').encode(),
        capture_output=True,
        timeout=72,
        check=False,
    )
    code = v.stdout[-3:]
    if code == b"429":
        raise SystemExit("429, stop here and retry later")
    if code != b"200" or v.returncode:
        raise OSError(
            "HTTP " + code.decode(errors="ignore") + " curl " + str(v.returncode)
        )
    return v.stdout[:-3]


def remote(r, cache):
    name = r["plate"]
    packet = json.loads(
        get(API + "/dasch/dr7/mosaic_package", {"plate_id": name, "binning": 16})
    )
    exposures = packet["metadata"]["astrometry"]["exposures"]
    assert len(exposures) == 1
    e = exposures[0]
    assert e["number"] == 0 and e["dateSource"] == "Logbook"
    assert timestamp(e["midpointDate"]) == timestamp(r["logbook_midpoint"])
    assert float(e["durMin"]) == float(r["duration_min"])
    assert float(e["dateAccDays"]) == float(r["date_uncertainty_days"])
    time.sleep(3.0)
    info = json.loads(get(API + "/plates/p/" + name + "/mosaic?bin_factor=16"))
    base = get(info["presigned_link"])
    assert len(base) == int(r["bytes"])
    assert hashlib.sha256(base).hexdigest() == r["dasch_sha256"]
    # Disable transparent decompression to inspect the actual first binary-table extension.
    with fits.open(io.BytesIO(base), disable_image_compression=True) as hdul:
        h = hdul[1].header
        assert h["XTENSION"] == "BINTABLE" and h["ZIMAGE"]
        assert timestamp(h["DATE-OBS"]) == timestamp(r["date_obs"])
    time.sleep(3.0)
    twin = get(GAVO + name)
    assert hashlib.sha256(twin).hexdigest() == r["gavo_sha256"]
    assert twin == base
    cache.mkdir(exist_ok=True, parents=True)
    (cache / (name + ".fits")).write_bytes(base)
    print(name, "verified from both archives, Logbook", e["midpointDate"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("dr7-plates"))
    parser.add_argument("--plate", help="Optional single plate ID, e.g. mc27709")
    args = parser.parse_args()
    rows = verify()
    if args.plate:
        rows = [r for r in rows if r["plate"] == args.plate.lower()]
        if not rows:
            parser.error("Plate must be one of the nine listed in comparison.csv")
    for row in rows:
        for attempt in range(4):
            try:
                remote(row, args.cache)
                break
            except (OSError, subprocess.TimeoutExpired) as error:
                if attempt == 3:
                    raise
                print(
                    "Archive request failed",
                    row["plate"],
                    type(error).__name__,
                    flush=True,
                )
                time.sleep(20 * 2**attempt)
        time.sleep(5.0)


if __name__ == "__main__":
    main()
