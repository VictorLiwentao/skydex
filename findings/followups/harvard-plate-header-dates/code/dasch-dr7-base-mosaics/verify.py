"""Verify the archived comparison with the Python standard library."""

import csv
import hashlib
import re
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT_HASH = "2efee18f899c5f264b990c6ad4f9c2f160ce15820b0d3bf2a6b2ea966c1a88e0"
EXPECTED = {
    "mc10143": 10000,
    "mc27709": 20000,
    "mc29420": -200,
    "mf07380": 4000,
    "mf07391": 4000,
    "mf14169": -1000,
    "mf15203": -1000,
    "mf07379": 0,
    "mf07381": 0,
}


def timestamp(s):
    """Interpret the printed date fields as UTC, with nominal 86,400 s calendar days."""
    return datetime.fromisoformat(s.rstrip("Z")).replace(tzinfo=timezone.utc)


def compare(a, b):
    delta = timestamp(a) - timestamp(b)
    value = (
        Decimal(delta.days * 86400 + delta.seconds)
        + Decimal(delta.microseconds) / 1000000
    )
    days = round(value / 86400)
    return days, value - days * 86400


def read(path):
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def verify():
    rows = read(HERE / "comparison.csv")
    parent_path = HERE.parents[3] / "code" / "harvard-plate-header-dates" / "plates.csv"
    archive = {}
    if parent_path.exists():
        assert hashlib.sha256(parent_path.read_bytes()).hexdigest() == PARENT_HASH, (
            "Parent CSV has changed"
        )
        archive = {r["plate"]: r for r in read(parent_path)}
        assert len(archive) == 91
    assert len(rows) == len(EXPECTED) == len({r["plate"] for r in rows})
    for r in rows:
        plate = r["plate"]
        actual, remainder = compare(r["date_obs"], r["logbook_midpoint"])
        assert r["date_source"] == "Logbook"
        assert int(r["exposure_count"]) == 1 and int(r["exposure_number"]) == 0
        assert r["dasch_sha256"] == r["gavo_sha256"]
        assert re.fullmatch("[0-9a-f]{64}", r["dasch_sha256"])
        assert int(r["bytes"]) > 0 and int(r["bytes"]) % 2880 == 0
        assert actual == int(r["rounded_days"]) == EXPECTED[plate]
        assert remainder == Decimal(r["remainder_sec"])
        assert r["role"] == ("control" if actual == 0 else "discrepancy")
        if not actual:
            assert remainder == 0
        if archive:
            old = archive[plate]
            assert old["sha256"] == r["dasch_sha256"]
            assert timestamp(old["scan_time"]) == timestamp(r["date_obs"])
            assert int(old["header_days"]) == actual
            assert float(old["sec"]) == float(r["duration_min"]) * 60
        print(f"{plate.upper():8}  {actual:+7,d} d  {remainder:+6.1f} s")
    assert len({r["gavo_sha256"] for r in rows}) == len(rows)
    print(
        "Nine identical digest pairs, seven day-scale offsets and two exact controls."
    )
    print(
        "Pinned parent table also verified."
        if archive
        else "Parent table absent. Run from a full checkout to compare it."
    )
    return rows


if __name__ == "__main__":
    verify()
