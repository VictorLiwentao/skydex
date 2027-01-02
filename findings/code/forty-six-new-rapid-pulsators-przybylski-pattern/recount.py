"""Counts the numbers of the entry again from the two tables. Needs only the Python standard library."""
import csv, os
from math import comb
here = os.path.dirname(os.path.abspath(__file__))
stars = list(csv.DictReader(open(os.path.join(here, "stars-81.csv"))))
every = list(csv.DictReader(open(os.path.join(here, "all-stars.csv"))))
print("Pulsating stars by group:")
for g in sorted({s["group"] for s in stars}):
    print("  %-32s %d" % (g, sum(s["group"] == g for s in stars)))
for low, text in ((55, "faster than 55 beats per day"), (75, "faster than 75 beats per day")):
    n = {}
    for kind in ("pattern", "ordinary"):
        part = [s for s in every if s["sample"] == kind]
        hit = [s for s in part if float(s["log10_chance"]) <= -6 and float(s["best_beats_per_day"]) > low]
        n[kind] = (len(hit), len(part))
    (a, A), (b, B) = n["pattern"], n["ordinary"]
    p = sum(comb(A, k) * comb(B, a + b - k) for k in range(a, a + b + 1)) / comb(A + B, a + b)
    print("%s: %d of %d pattern stars, %d of %d ordinary stars, one-sided chance %.1e" % (text, a, A, b, B, p))
print("\nShare of pattern stars that beat (faster than 75 per day), by brightness:")
for lo, hi in ((0, 9), (9, 10), (10, 11), (11, 12), (12, 13), (13, 16)):
    part = [s for s in every if s["sample"] == "pattern" and lo < float(s["G"]) <= hi]
    hit = [s for s in part if float(s["log10_chance"]) <= -6 and float(s["best_beats_per_day"]) > 75]
    print("  G %2d to %2d: %2d of %3d" % (lo, hi, len(hit), len(part)))
best = {s["gaia_dr4"]: float(s["best_beats_per_day"]) for s in every}
def same(s):
    beats = [best[s["gaia_dr4"]], float(s["beats_per_day"])] + [float(x) for x in s["all_beats_per_day"].split()]
    return min(abs(float(s["second_measurement_beats_per_day"]) - x) for x in beats) < 0.3
print("\nThe strongest beat of the second measurement is one of the first measurement's beats in %d of %d stars" % (sum(map(same, stars)), len(stars)))
new = [s for s in stars if s["group"].startswith("new") and "slow" not in s["group"]]
m = [float(s["minutes"]) for s in new]
print("New stars faster than 75 per day: %d, from %.1f to %.1f minutes, G %.1f to %.1f" % (len(new), min(m), max(m), min(float(s["G"]) for s in new), max(float(s["G"]) for s in new)))
