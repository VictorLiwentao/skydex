"""Gravity from wide star pairs, one direction at a time. Reproduces the numbers of the entry.

  python3 analyze.py             the 36 published pairs, the starlight shift, the fresh sample, the simple check
  python3 analyze.py --variants  also the planned variants of the fresh sample
  python3 simulate.py            simulated pairs (scatter, false alarms)

Gamma = log10 sqrt(G/G_Newton): 0 is Newton, 0.102 the published claim (gravity 1.6 times Newton).
MOND comparison: the QUMOND curve of Chae et al. 2026, Fig. 1 (mixture.TQ). A = 0 is Newton, A = 1 is that curve.
Velocities are in units of the circular speed. x: along the separation, y: across it, z: line of sight.
"""
import os
import sys
import numpy as np
import pandas as pd
from engine import orbits, like, summary, draw, fineL
from mixture import Ltab, const, amp, TQ

HERE = os.path.dirname(os.path.abspath(__file__))
GAM = np.round(np.arange(-.4, .5601, .04), 3)
read = lambda f: pd.read_csv(os.path.join(HERE, f))
C = read('pairs36.csv')
C36 = C[C.clean36 == 1].reset_index(drop=True)


def columns(t, tag):
    return (np.nan_to_num(t[[f'{tag}_{c}' for c in ('x', 'y', 'z', 'depth')]].values),
            t[[f'{tag}_e{c}' for c in ('x', 'y', 'z', 'depth')]].fillna(1e3).values)


def gamma(L, keep):
    s = summary(L, gam=GAM, sel=np.where(keep)[0])
    return '%6.3f -%.3f +%.3f' % (s['med'], s['med'] - s['lo'], s['hi'] - s['med'])


def published_pairs():
    orb, many = orbits(400_000, np.random.default_rng(3)), draw(4_000_000, 100)
    n = C36.pair.values
    groups = {'all 36': n > 0, 'without 59': n != 59, 'without 3 and 59': (n != 59) & (n != 3), 'no DR4 companion sign (planned A3)': C36.dr4_flag.isna().values}
    names = {'pub': 'A0 as published', 'dr4sky': 'A1 DR4 sky motions', 'dr4all': 'A2 DR4 for all velocities', 'shift': 'A4 starlight shift as measured (after the fact)'}
    print("QUMOND average for the 36, at the accelerations of the published table: 0.036")
    for tag, name in names.items():
        o, e = columns(C36, tag)
        print(name)
        for mode, lab in ((7, 'all directions'), (1, 'sky only'), (2, 'line of sight only')):
            if mode == 7:
                L = fineL(many, o, e, GAM)
            else:
                L = like([u[:120_000] for u in orb] if mode == 2 else orb, o, np.maximum(e, .02) if mode == 1 else e, mode, GAM)
            print(f'   {lab:20s}', ' | '.join(f'{k}: {gamma(L, m)}' for k, m in groups.items()))


def starlight_shift():
    """Is the published correction (gravitational redshift plus optical convective blueshift) present in APOGEE velocities? 1 yes, 0 no."""
    Y = read('shift_pairs.csv')
    y, x, s = Y.dv_kms.values, (Y.redshift + Y.convection).values, np.hypot(Y.err_kms, .45 * Y.vc_kms).values

    def fit(i, y):
        b = 0.
        for _ in range(60):
            r = (y[i] - b * x[i]) / s[i]
            w = 1 / s[i]**2 / (1 + (r / 2)**2)
            b = (w * x[i] * y[i]).sum() / (w * x[i]**2).sum()
        return b
    rng = np.random.default_rng(1)
    al = np.arange(len(y))
    boot = np.std([fit(rng.integers(len(y), size=len(y)), y) for _ in range(500)])
    b = fit(al, y)
    inj = [fit(al, x + rng.permutation(y - b * x)) for _ in range(200)]
    print(f'starlight shift in {len(y)} APOGEE pairs: {b:.2f} +- {boot:.2f} of the published size; full-size shift put in by hand comes back as {np.mean(inj):.2f} +- {np.std(inj):.2f}')


def fresh_sample(variants=False):
    F = read('fresh_pairs.csv')
    o, s, vc, low = F[['vx', 'vy', 'vz']].values, F[['ex', 'ey', 'ez']].values, F.vc_kms.values, (F.group == 'low').values

    def table(alpha=1., slope=0.):
        orb = orbits(600_000, np.random.default_rng(8), alpha, slope)
        return {k: Ltab(o, s, vc, orb, m) for k, m in (('all directions', 3), ('sky only', 1), ('line of sight only', 2))}

    def report(name, T, keep):
        print(name, int((low & keep).sum()), 'low,', int((~low & keep).sum()), 'control |', ' | '.join('%s: low %.3f +- %.3f, control %.3f +- %.3f' % (k, *const(t[low & keep])[:2], *const(t[~low & keep])[:2]) for k, t in T.items()))
    T = table()
    every = np.ones(len(F), bool)
    report('fresh pairs', T, every)
    print('   MOND strength A = %.2f +- %.2f (fit error; simulated skies scatter by 0.84)' % amp(T['all directions'], F.log_gN.values))
    if variants:
        for name, k in {'s < 20 kau': F.sep_au < 20000, 'd < 150 pc': F.distance_pc < 150, 'RUWE < 1.1': (F.ruwe_A < 1.1) & (F.ruwe_B < 1.1), 'near-equal pairs': (F.MG_B - F.MG_A).abs() < .7,
                        'APOGEE': F.velocity_source.str.startswith('AP'), 'Gaia velocities': F.velocity_source == 'G'}.items():
            report(name, T, k.values)
        for name, a in (('flat eccentricity', (0., 0.)), ('eccentricity slope 1.3', (1.3, 0.)), ('separation slope -0.6', (1., -.6))):
            report(name, table(*a), every)


def simple_check():
    """No orbit likelihood: mean square speed along the line of sight over that across the sky, against Newtonian draws."""
    u = np.stack(orbits(1_000_000, np.random.default_rng(1))[:3], 1)
    rng = np.random.default_rng(2)

    def ratio(m, e):
        return (m[:, 2]**2 - e[:, 2]**2).mean() / ((m[:, :2]**2 - e[:, :2]**2).sum(1).mean() / 2)

    def show(name, o, e):
        r = ratio(o, e)
        sim = np.array([ratio(u[rng.integers(len(u), size=len(o))] + rng.standard_normal(e.shape) * e, e) for _ in range(4000)])
        print(f'   {name:42s} n={len(o):3d} line of sight / sky {r:.2f}, Newton {np.median(sim):.2f}, chance of this or more {np.mean(sim >= r):.4f}')
    print('simple check, mean square speeds')
    n = C36.pair.values
    for tag, name, k in (('pub', 'published', n > 0), ('dr4sky', 'DR4 sky motions', n > 0), ('dr4sky', 'DR4 sky motions, without 59', n != 59), ('shift', 'shift as measured, without 59', n != 59)):
        o, e = columns(C36[k], tag)
        show(name, o[:, :3], e[:, :3])
    F = read('fresh_pairs.csv')
    o, e = F[['vx', 'vy', 'vz']].values / F.vc_kms.values[:, None], F[['ex', 'ey', 'ez']].values / F.vc_kms.values[:, None]
    fine = (np.hypot(o[:, 0], o[:, 1]) < 1.6) & (np.abs(o[:, 2]) < 1.6 + 3 * e[:, 2])
    for g in ('low', 'control'):
        k = fine & (F.group == g).values
        show('fresh pairs, ' + g, o[k], e[k])


if __name__ == '__main__':
    published_pairs()
    starlight_shift()
    fresh_sample('--variants' in sys.argv)
    simple_check()
