"""Counts the entry's numbers again from stars-77.csv. Needs only numpy. MIT licence.
Turns each star's place, distance and motion into its sense of rotation about the centre of the Galaxy."""
import csv, os
import numpy as np
R0, Z0, VC = 8.178, 0.0208, 233.0            # Sun to centre [kpc], Sun above plane [kpc], circular speed [km/s]
SUN = np.array([11.1, VC + 12.24, 7.25])     # motion of the Sun [km/s]: inwards, with the rotation, upwards
K = 4.740470463                              # km/s for 1 mas/yr at 1 kpc
def unit(lon, lat): return np.array([np.cos(lat)*np.cos(lon), np.cos(lat)*np.sin(lon), np.sin(lat)])
G = unit(np.radians(266.4051), np.radians(-28.936175))      # direction of the Galactic centre
P = unit(np.radians(192.85948), np.radians(27.12825))       # direction of the Galactic north pole
P = P - G*(P@G); P /= np.linalg.norm(P)
M = np.array([G, np.cross(P, G), P])                        # rows: to the centre, along the rotation, up
def motion(ra, dec, d, pmra, pmdec, rv):
    a, b = np.radians(ra), np.radians(dec)
    r = unit(a, b); east = np.array([-np.sin(a), np.cos(a), 0]); north = np.array([-np.sin(b)*np.cos(a), -np.sin(b)*np.sin(a), np.cos(b)])
    x = M@(d*r) + np.array([-R0, 0, Z0])
    v = M@(rv*r + K*d*(pmra*east + pmdec*north)) + SUN
    return x, v, -(x[0]*v[1] - x[1]*v[0])                   # last: turning about the centre, positive = with the disk
here = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(here, "stars-77.csv"))))
rng = np.random.default_rng(1)
for g in ("2024 paper", "2026 paper", "new here"):
    n = slow = fwd = sure_f = sure_b = 0
    for s in (s for s in rows if s["group"] == g):
        f = lambda k: float(s[k])
        x, v, L = motion(f("ra_deg"), f("dec_deg"), f("distance_kpc"), f("pmra"), f("pmdec"), f("velocity_km_s"))
        assert abs(L - f("Lz_kpc_km_s")) < 40 + 0.05*abs(L), (s["star"], L, s["Lz_kpc_km_s"])
        n += 1; slow += v[1] - VC < 0; fwd += L > 0
        sure_f += f("chance_forward") > .975; sure_b += f("chance_forward") < .025
    print(f"{g}: {n} stars, {slow} slower than the Sun's circle (V < 0), {fwd} go forwards, {n-fwd} backwards; sure: {sure_f} forwards, {sure_b} backwards")
# the 2024 paper's own Table 8 (V counted from the Sun's circle, 220 km/s there), same formula, both conventions for U
for name, x, y, U, V in (("HE 1310-0536", -3.88, -4.60, -137.98, -263.95), ("HE 2319-5228", -5.97, -1.25, 57.12, -190.84), ("HE 2340-6036", -6.10, -1.92, 124.93, -281.53)):
    print(name, "from the paper's own table:", round(-(x*(V + 220) - y*U)), "or, with U counted outwards,", round(-(x*(V + 220) + y*U)))
