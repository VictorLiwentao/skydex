"""Motion of the neutron star in HESS J1731-347, its past path, and its O-star neighbour. Needs numpy and scipy.

usage: python3 reproduce.py      (reads the tables next to it, prints everything, writes results.json)
Offsets are east, north. Motions are in milliarcseconds per year (mas/yr).
"""
import csv, json, os
import numpy as np
from scipy.stats import chi2, norm

here = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(1); n = 400_000; out = {}
YEARS = 2021.268 - 2008.324; KPC = 2.5; KMS = 4.7405 * KPC / 1000            # km/s per mas/yr is KMS * 1000
table = lambda f: list(csv.DictReader(open(f'{here}/{f}')))
sigma = lambda x, e: norm.isf(chi2.sf(((x / e) ** 2).sum(), 2) / 2)           # two directions, two-sided
pct = lambda a, k=2: [round(float(q), k) for q in np.percentile(a, [2.5, 16, 50, 84, 97.5])]


def show(key, value):
    out[key] = value; print(f'{key}: {value}')


print('--- 1. motion between the two images')
F = table('field_sources.csv'); S = np.array([[float(r['shift_east_arcsec']), float(r['shift_north_arcsec'])] for r in F]); E = np.array([[float(r['error_east']), float(r['error_north'])] for r in F])
STAR = np.array([-0.554, -0.169]); STAR_ERR = 0.012                           # raw shift of the neutron star, arcsec
g = np.arange(-1.2, 0.6, 0.02); X, Y = np.meshgrid(g, g, indexing='ij'); WRONG = 0.1       # each source may be a wrong match with 10% chance
LN = np.array([np.log((1 - WRONG) * np.exp(-0.5 * ((s[0] - X) / e[0]) ** 2 - 0.5 * ((s[1] - Y) / e[1]) ** 2) / (2 * np.pi * e.prod()) + WRONG / 36) for s, e in zip(S, E)])


def frame(which):
    """common shift of the chosen field sources, with its error"""
    p = LN[which].sum(0); p = np.exp(p - p.max()); p /= p.sum(); m = np.array([(p * X).sum(), (p * Y).sum()])
    return m, np.sqrt([(p * (X - m[0]) ** 2).sum(), (p * (Y - m[1]) ** 2).sum()])


all_ = np.arange(len(S)); F0, FE = frame(all_); motion = lambda m: (STAR - m) / YEARS * 1000
show('raw shift of the field sources (arcsec)', F0.round(3).tolist()); C = (((S - F0) / E) ** 2).sum(1)
show('field sources about it: chi2 of all 20 (38 degrees of freedom)', round(float(C.sum()), 1)); worst = np.argsort(C)[-2:]; show('two faint sources far off axis disagree; chi2 of the other 18 (34 degrees of freedom)', round(float(np.delete(C, worst).sum()), 1))
show('motion from this table', motion(F0).round(1).tolist()); show('counting error', (np.hypot(FE, STAR_ERR) / YEARS * 1000).round(1).tolist()); show('without those two sources', motion(frame(np.setdiff1d(all_, worst))[0]).round(1).tolist())
B = np.array([motion(frame(i)[0]) for i in rng.integers(0, len(S), (2000, len(S)))]); show('field sources drawn again 2,000 times: motion not to the north-west', int(((B[:, 0] >= 0) | (B[:, 1] <= 0)).sum()))
L = np.array([motion(frame(np.delete(all_, k))[0]) for k in all_]); show('leaving out one source: range east', f'{L[:, 0].min():.1f} to {L[:, 0].max():.1f}'); show('leaving out one source: range north', f'{L[:, 1].min():.1f} to {L[:, 1].max():.1f}')

print('--- 2. adopted motion (full position likelihoods of every source, field sources and Gaia)')
PM = np.array([-17.6, 19.8]); STAT = np.array([5.0, 4.8]); SYS = 4.0; ERR = np.hypot(STAT, SYS)
show('adopted east, north', PM.tolist()); show('error counting only', STAT.tolist()); show('error with systematics', ERR.round(1).tolist())
show('significance counting only', round(float(sigma(PM, STAT)), 1)); show('significance with systematics', round(float(sigma(PM, ERR)), 1))
P2 = np.array([-12.1, 20.4]); E2 = np.hypot([4.4, 4.2], SYS); show('second program, same photons: significance with systematics', round(float(sigma(P2, E2)), 1))
M = PM + rng.normal(size=(n, 2)) * ERR; show('total motion', round(float(np.hypot(*PM)), 1)); show('direction, degrees from north through east', round(float(np.degrees(np.arctan2(*PM)) % 360)))
show(f'speed across the sky at {KPC} kpc, km/s', round(float(np.hypot(*PM) * KMS * 1000)))
show('the same at 1.8 and 3.2 kpc, km/s', [round(float(np.hypot(*PM) * 4.7405 * q)) for q in (1.8, 3.2)])
for q in (3., 5., 6.): show(f'significance if the hidden error were {q:.0f} mas/yr instead of 4', round(float(sigma(PM, np.hypot(STAT, q))), 1))
TURN = np.array([-0.3, -1.8]); OWN = PM - TURN; V = M - TURN                   # what Galactic rotation alone would give here
show('speed relative to its surroundings, km/s', pct(np.hypot(*V.T) * KMS * 1000, 0))

print('--- 3. where it was; the remnant is 2,400 to 9,000 years old if its shell has not slowed down, its X-ray shell has a radius of 14.25 arcmin')
RIM = 855 / 60
for t in (2400, 5000, 9000):
    d = np.hypot(*V.T) * t / 6e4; show(f'{t} years ago: arcmin from today\'s place', pct(d)); show(f'{t} years ago: share of the shell radius', round(float(np.median(d) / RIM), 2)); show(f'{t} years ago: chance to be inside the shell', round(float((d < RIM).mean()), 5))

print('--- 4. the O star')
ns, os_ = np.array([263.01421, -34.75461]), np.array([263.020101, -34.759056]); O = (os_ - ns) * [np.cos(np.radians(ns[1])) * 3600, 3600]; OPM = np.array([1.651, -3.267]); OERR = np.array([0.022, 0.064])
show('offset from the neutron star, arcsec', O.round(1).tolist()); show('distance on the sky, arcsec', round(float(np.hypot(*O)), 1)); show('the same in light-years', round(float(np.hypot(*O) * KPC * 1000 / 206265 * 3.2616), 2))
R = M - OPM - rng.normal(size=(n, 2)) * OERR; rel = PM - OPM
show('O star relative to its surroundings, km/s', round(float(np.hypot(*(OPM - TURN)) * KMS * 1000)))
show('closest approach on the sky, years ago', pct(-(R @ O) / (R ** 2).sum(1) * 1000, 0)); show('closest approach, arcsec', pct(np.abs(O[0] * R[:, 1] - O[1] * R[:, 0]) / np.hypot(*R.T), 1))
for t in (2400, 4000, 6000, 9000):
    need = -O / t * 1000 + OPM; show(f'motion needed to have left the O star {t} years ago', need.round(1).tolist()); show(f'{t} years: the measured motion differs from that by (sigma)', round(float(sigma(PM - need, ERR)), 1))
for label, density in (('listed O stars (ALS II) within 3 degrees', 0.85), ('the same within 2 degrees', 1.35), ('stars tagged O by Gaia DR3 and as bright', 1.9), ('all tagged O by Gaia DR3, many wrongly', 12.6)):
    show(f'chance of one within 25 arcsec, {label}', float(f'{density * np.pi * (25 / 3600) ** 2:.1e}'))
P, a = 1555 / 365.25, 0.562 / 0.399; f = a ** 3 / P ** 2; show('orbit of its light, AU', round(a, 2)); show('mass function, Suns', round(f, 3))
for m1 in (25, 35, 45):
    m2 = np.linspace(1, 20, 19001); show(f'companion if dark, for an O star of {m1} Suns', round(float(m2[np.argmin(abs(m2 ** 3 / (m1 + m2) ** 2 - f))]), 1))

print('--- 5. what a third image would show, if as deep as the first two')
one = ERR * YEARS / 1000 / np.sqrt(2)                                          # error of one image, arcsec
for y in (2027.5, 2030.5):
    d = y - 2021.268; show(f'{y}: shift since 2021, arcsec', (PM * d / 1000).round(2).tolist()); show(f'{y}: its error', (ERR * d / 1000).round(2).tolist()); show(f'{y}: shift since 2008, total', round(float(np.hypot(*PM) * (y - 2008.324) / 1000), 2))
    T = np.array([2008.324, 2021.268, y]); e = one / np.sqrt(((T - T.mean()) ** 2).sum()) * 1000; show(f'{y}: error of the motion, mas/yr', e.round(1).tolist()); show(f'{y}: significance if the motion is as measured', round(float(sigma(PM, e)), 1))
json.dump(out, open(f'{here}/results.json', 'w'), indent=1)
