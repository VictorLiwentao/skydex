"""All pictures of the entry. Needs numpy, scipy, matplotlib, Pillow.

usage: python3 pictures.py OUT_DIR      (after reproduce.py; reads the tables and maps next to it)
"""
import csv, io, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from style import font, heat, save_webp, mpl, fig_to_image, BG, INK, DIM, RULE, BLUE, ORANGE, AQUA, GREY

here = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]
PM, ERR, TURN = np.array([-17.6, 19.8]), np.array([6.4, 6.2]), np.array([-0.3, -1.8]); OPM = np.array([1.651, -3.267]); O = np.array([17.4, -16.0])   # mas/yr, arcsec


def cutouts():
    P = np.loadtxt(f'{here}/motion_photons.csv', delimiter=',', skiprows=1); HALF, N = 2.2, 512; s = N / (2 * HALF); c = N / 2
    x, y = c - PM[0] * 12.944 / 1000 * s, c - PM[1] * 12.944 / 1000 * s; r = 7
    for year in (2008, 2021):
        p = P[P[:, 0] == year, 1:]; e = np.linspace(-HALF, HALF, N + 1); h, _, _ = np.histogram2d(p[:, 1], p[:, 0], bins=[e, e]); im = gaussian_filter(h, 0.13 * s)[::-1, ::-1]
        pic = Image.fromarray(heat(np.arcsinh(im / im.max() * 9) / np.arcsinh(9))); d = ImageDraw.Draw(pic, 'RGBA'); line = (243, 242, 238, 150); dark = (12, 8, 20, 255)
        for a in ([(c, 60), (c, c - 14)], [(c, c + 14), (c, N - 60)], [(16, c), (c - 14, c)], [(c + 14, c), (N - 16, c)]): d.line(a, fill=line, width=1)
        if year == 2008: d.ellipse([c - r, c - r, c + r, c + r], outline=dark, width=3)
        else: u = 1 - r / np.hypot(x - c, y - c); d.line([c, c, c + u * (x - c), c + u * (y - c)], fill=dark, width=3); d.ellipse([x - r, y - r, x + r, y + r], outline=dark, width=3)
        d.rectangle([0, 0, N, 58], fill=(8, 6, 14, 165)); d.text((16, 10), f'{year}', font=font(19, 'SemiBold'), fill=INK); d.text((16, 35), 'Chandra, lined up on the sources around it; cross: 2008 position', font=font(13), fill=DIM)
        d.rectangle([0, N - 46, N, N], fill=(8, 6, 14, 165)); y0 = N - 18; d.line([16, y0, 16 + s, y0], fill=INK, width=2); d.text((16, y0 - 20), '1"', font=font(13), fill=INK)
        d.text((N - 16, y0 + 4), 'stretched by the telescope, the same way in both' if year == 2008 else f'moved {np.hypot(*PM) * 12.944 / 1000:.2f} ± 0.08 arcsec to the north-west', font=font(13), fill=INK, anchor='rs')
        save_webp(pic, f'{out}/chandra-{year}.webp')


ramp = lambda v, stops: np.stack([np.interp(v, np.linspace(0, 1, len(stops)), [c[k] / 255 for c in stops]) for k in range(3)], -1)
WARM = [(5, 4, 12), (58, 18, 34), (140, 44, 28), (206, 92, 28), (238, 140, 44), (250, 178, 82)]


def path():
    """left: the whole remnant in the infrared with its X-ray outline; right: the middle, with the way back over 5,000 years"""
    g = lambda n: np.asarray(Image.open(f'{here}/{n}.webp').convert('L'), float) / 255; img = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8))
    warm, cool = ramp(g('sky_24um'), WARM), ramp(g('sky_8um'), [(0, 0, 0), (8, 26, 34), (30, 84, 96), (120, 186, 190), (240, 252, 250)]); xray = ramp(g('sky_xray'), [(0, 0, 0), (6, 26, 92), (24, 84, 220), (110, 186, 255), (255, 255, 255)])
    W, H, Q, T = 1160, 660, 570, 76; full = Image.new('RGB', (W, H), BG); XL, XR = 0, W - Q
    full.paste(img(0.85 * ramp(g('sky_wide_24um'), WARM)).resize((Q, Q), Image.LANCZOS), (XL, T)); full.paste(img(1 - (1 - 0.8 * warm) * (1 - 0.5 * cool) * (1 - xray)).resize((Q, Q), Image.LANCZOS), (XR, T))
    sl, sr = Q / (34 * 60), Q / 360; own = PM - TURN; AA = 3
    def frame(t):
        """t: years ago shown"""
        im = full.resize((W * AA, H * AA), Image.BICUBIC); d = ImageDraw.Draw(im, 'RGBA'); k = AA
        def dot(x, y, r, fill, line=(12, 8, 20, 255)): d.ellipse([(x - r - 1.5) * k, (y - r - 1.5) * k, (x + r + 1.5) * k, (y + r + 1.5) * k], fill=line); d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=fill)
        for x0, s, wide in ((XL, sl, 1), (XR, sr, 0)):
            c = np.array([x0 + Q / 2, T + Q / 2]); pos = lambda q: (c[0] - q[0] * s, c[1] - q[1] * s); at = lambda a: -own * a / 1000
            if wide:
                r = 855 * s
                for a in range(0, 360, 4): d.arc([(c[0] - r) * k, (c[1] - r) * k, (c[0] + r) * k, (c[1] + r) * k], a, a + 2.2, fill=(120, 190, 255, 255), width=2 * k)
                b = 180 * s; d.rectangle([(c[0] - b) * k, (c[1] - b) * k, (c[0] + b) * k, (c[1] + b) * k], outline=(243, 242, 238, 170), width=k)
            a, b = pos(at(5000)), pos((0, 0)); w = 1.6 if wide else 2.4
            d.line([a[0] * k, a[1] * k, b[0] * k, b[1] * k], fill=(255, 255, 255, 110), width=int(w * k))
            if not wide:
                e = ERR * t / 1000 * s; q = pos(at(t)); 
                if t: d.ellipse([(q[0] - e[0]) * k, (q[1] - e[1]) * k, (q[0] + e[0]) * k, (q[1] + e[1]) * k], fill=(255, 255, 255, 45), outline=(255, 255, 255, 190), width=int(1.2 * k))
                for m in range(1000, 5001, 1000): x, y = pos(at(m)); dot(x, y, 2.2, (255, 255, 255, 230))
                x, y = pos(O - (OPM - TURN) * t / 1000); dot(x, y, 4.5, (255, 190, 90, 255))
            x, y = pos(at(t)); dot(x, y, 3 if wide else 5, (140, 205, 255, 255))
        im = im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im, 'RGBA')
        d.text((8, 10), 'today' if t == 0 else f'{t:,} years ago', font=font(24, 'SemiBold'), fill=INK); d.text((8, 46), 'The remnant in the infrared. Dashed: the edge of its X-ray shell', font=font(15), fill=DIM); d.text((XR, 46), 'The middle, enlarged. Circle: where the neutron star was, 1 sigma', font=font(15), fill=DIM)
        d.text((XL + 14, T + Q - 14), "10' = 24 light-years", font=font(14), fill=INK, anchor='ls'); d.line([XL + 14, T + Q - 36, XL + 14 + 600 * sl, T + Q - 36], fill=INK, width=2)
        d.text((XR + 14, T + Q - 14), "1' = 2.4 light-years", font=font(14), fill=INK, anchor='ls'); d.line([XR + 14, T + Q - 36, XR + 14 + 60 * sr, T + Q - 36], fill=INK, width=2)
        cx, cy = XR + Q / 2, T + Q / 2; d.text((cx + 12, cy - 22), 'neutron star today', font=font(15, 'SemiBold'), fill=INK, stroke_width=2, stroke_fill=(12, 8, 20)); d.text((cx - 44, cy + 8), 'O star', font=font(15, 'SemiBold'), fill=(255, 200, 110), anchor='rs', stroke_width=2, stroke_fill=(12, 8, 20))
        q = -own * 5; d.text((cx - q[0] * sr - 16, cy - q[1] * sr + 8), '5,000 years ago', font=font(14), fill=INK, anchor='rs', stroke_width=2, stroke_fill=(12, 8, 20)); return im
    fr = [frame(0)] + [frame(t) for t in range(5000, -1, -500)]; dur = [2600, 900] + [330] * 9 + [1400]
    for q in (88, 84, 80, 72, 64, 56, 48, 40, 32):
        b = io.BytesIO(); fr[0].save(b, 'WEBP', save_all=True, append_images=fr[1:], duration=dur, loop=0, quality=q, method=6, minimize_size=True)
        if b.tell() <= 149_000: break
    open(f'{out}/path.webp', 'wb').write(b.getvalue()); print('path.webp', q, b.tell())


def evidence():
    plt = mpl(); from matplotlib.patches import Ellipse; F = list(csv.DictReader(open(f'{here}/field_sources.csv'))); v = lambda k: np.array([float(r[k]) for r in F])
    x, y, ex, ey = v('shift_east_arcsec') + 0.370, v('shift_north_arcsec') + 0.425, v('error_east'), v('error_north'); fig, (a, b) = plt.subplots(1, 2, figsize=(12, 6.1))
    w = np.clip(0.11 / np.hypot(ex, ey) * 1.4, .42, 1)
    for q in range(len(x)): a.errorbar(x[q], y[q], xerr=ex[q], yerr=ey[q], fmt='o', ms=5, color=GREY, alpha=w[q], lw=1.3, mec=BG, mew=.8)
    a.axhline(0, color=RULE, lw=1, zorder=0); a.axvline(0, color=RULE, lw=1, zorder=0); s = PM * 12.944 / 1000; es = ERR * 12.944 / 1000
    a.errorbar(*s, xerr=es[0], yerr=es[1], fmt='o', ms=10, color=BLUE, lw=2.4, mec=BG, zorder=5); a.annotate('neutron star', s, xytext=(14, 12), textcoords='offset points', color=INK, fontsize=14, fontweight='semibold'); a.text(.03, .97, 'grey: the sources around it\nblue: from the full measurement', transform=a.transAxes, va='top', color=DIM, fontsize=13)
    a.set_xlim(1.05, -1.05); a.set_ylim(-1.05, 1.05); a.set_aspect('equal'); a.set_xlabel('moved east (arcsec)  ·  west to the right'); a.set_ylabel('moved north (arcsec)'); a.set_title('Shift between 2008 and 2021', loc='left', color=INK, fontsize=15)
    for k in (2, 1): b.add_patch(Ellipse(PM, 2 * k * ERR[0], 2 * k * ERR[1], fc=BLUE, alpha=.22, ec='none'))
    b.plot(*PM, 'o', ms=10, color=BLUE, mec=BG); b.annotate('measured, with its\n1 and 2 sigma ranges', (PM[0], 33.2), color=INK, fontsize=13, ha='center')
    t = np.linspace(2400, 9000, 200); n = -O[:, None] / t * 1000 + OPM[:, None]; b.plot(*n, color=ORANGE, lw=3, solid_capstyle='round')
    for q, off in ((2400, (0, 11)), (9000, (12, -16))): p = -O / q * 1000 + OPM; b.plot(*p, 'o', ms=6, color=ORANGE, mec=BG); b.annotate(f'{q:,} years ago', p, xytext=off, textcoords='offset points', color=ORANGE, fontsize=12, ha='left')
    b.annotate('needed if it left the O star', (-5, -8), color=ORANGE, fontsize=13, ha='center')
    b.plot(*TURN, '+', ms=11, color=DIM, mew=1.6); b.annotate('at rest among\nits neighbours', TURN, xytext=(-14, -4), textcoords='offset points', color=DIM, fontsize=12, ha='right') 
    b.set_xlim(20, -32); b.set_ylim(-12, 40); b.set_aspect('equal'); b.set_xlabel('motion east (mas per year)  ·  west to the right'); b.set_ylabel('motion north (mas per year)'); b.set_title('Did it come from the O star?', loc='left', color=INK, fontsize=15)
    fig.tight_layout(w_pad=3); save_webp(fig_to_image(fig), f'{out}/evidence.webp')


def spectrum():
    plt = mpl(); D = np.genfromtxt(f'{here}/spectrum.csv', delimiter=',', skip_header=1); lam = D[:, 0]; fig, ax = plt.subplots(1, 2, figsize=(12, 5.4), sharey=True); names = ['neighbour (MUSE)', 'HD 94963, O7 II', 'HD 169582, O6 Ia', 'HD 156738, O6.5 III']
    for a, (l0, l1), marks in ((ax[0], (5380, 5725), ((5411.5, 'He II'), (5592.3, 'O III'), (5695.9, 'C III'))), (ax[1], (5747, 5885), ((5801.3, 'C IV'), (5812, 'C IV'), (5875.6, 'He I')))):
        for w, m in marks: a.plot([w, w], [.1, 1.15], color='#4a4636', lw=1, zorder=0); a.text(w, 1.17, m, ha='center' if w not in (5801.3, 5812) else ('right' if w < 5805 else 'left'), color=INK, fontsize=13)
        for j, (n, c) in enumerate(zip(names, (INK, BLUE, ORANGE, AQUA))):
            s = (lam > l0) & (lam < l1); v = lam[s] * (1 + 35 / 299792.458) if j == 0 else lam[s]; f = D[s, j + 1]; f = f / np.median(f) if j == 3 else f; a.plot(v, f - 0.2 * j, color=c, lw=2 if j == 0 else 1.6)
            if a is ax[0]: a.text(5432, 1.03 - .2 * j + (.01 if j else .02), n, color=c, fontsize=13)
        a.set_xlim(l0, l1); a.set_xlabel('wavelength (ångström)')
    ax[1].text(5780.5, 1.17, 'dust', color=DIM, fontsize=13, ha='center'); ax[1].plot([5780.5] * 2, [.1, 1.15], color=RULE, lw=1, ls=':', zorder=0)
    ax[0].set_ylim(.1, 1.24); ax[0].set_yticks([.2, .4, .6, .8, 1]); ax[0].set_ylabel('brightness (comparison stars shifted down)'); fig.tight_layout(w_pad=2); save_webp(fig_to_image(fig), f'{out}/o-star-spectrum.webp')


for f in (cutouts, path, evidence, spectrum):
    if len(sys.argv) < 3 or f.__name__ in sys.argv[2:]: f()
