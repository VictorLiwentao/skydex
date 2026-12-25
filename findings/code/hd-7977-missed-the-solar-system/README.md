# HD 7977 missed the Solar System: code and tables

Everything needed to repeat the result. The first step needs no download.

```
python3 reproduce.py            # orbit, true motion, closest pass and all tests, about 1 minute (numpy, scipy)
python3 fetch.py DATA           # raw Gaia DR4 files, about 500 MB
python3 image_model.py DATA           # from Gaia's images to the input tables, about 3 minutes (also numba, astropy)
python3 image_model.py DATA --plant   # plants 393 companions into single stars and recovers them, about 10 minutes
```

| File | What it is |
|---|---|
| `reproduce.py` | Orbit fit, trace back through the Galaxy, tests with one ingredient changed |
| `image_model.py` | Finds the companion in Gaia's images; learns the image shape from 131 single stars |
| `fetch.py` | Downloads the raw files from the ESA archive |
| `results.json` | Every number `reproduce.py` prints |
| `gaia_positions.csv` | Gaia's position of the star along the scan at 114 visits, and how far a companion at a given offset would drag it, per unit flux ratio |
| `image_likelihood_a.csv`, `image_likelihood_b.csv` | What the images say at 109 visits: the log-likelihood gain of a companion with flux ratio f at along-scan offset w is f b(w) - f² a(w) / 2. Columns are offsets in mas |
| `companion_track.csv` | Position of the companion in eight time bins, images only, next to the fitted orbit |
| `orbit_samples.csv` | 1,500 draws from the orbit fit |
| `planted_companions.csv` | The 393 planted companions: true and recovered position, motion and flux ratio |
| `real_pairs.csv` | Eleven known pairs in the same field measured the same way, with the largest motion their gravity allows |
| `reference_stars.csv` | The 131 single stars used for calibration |

## Choices that matter

- **Sign and size of the correction.** The light of the pair sits on the bright star, which circles the common centre of mass. So the true motion of the pair is the motion of the light plus (B - β) times the companion's motion relative to the star, where B is the companion's share of the mass (0.29) and β its share of the light (0.012).
- **Errors of the images.** Resampling the visits gives errors 1.7 times larger than the formal ones, so all image errors are multiplied by 1.7.
- **Masses.** Star 1.06 ± 0.05 Suns. Companion 0.44 ± 0.05 Suns from its brightness (M_G = 9.3, an M2 dwarf). Without this prior the orbit alone gives 0.42 (0.35 to 0.52).
- **Orbit priors.** Flat in the logarithm of the orbit size and in eccentricity, random orientation, flat in the true motion.
- **1991 position.** The Tycho-2 position enters with an error of 10 mas. Leaving it out changes nothing.
- **Velocity.** Gaia DR3 gives 26.76 km/s, with an error raised to 0.40 because Gaia found it unsteady. Errmann et al. (2020) give 29.93. The orbit adds up to 1.7 km/s in either direction, because the sky motion cannot tell which half of the orbit is nearer to us.
- **Colour of the companion.** Taken as BP-RP = 2.3, which the images prefer. Anything from the star's own 0.76 to 3.0 changes the companion's motion by less than 0.3 mas/yr.
- **Pull on Gaia's positions.** The companion drags Gaia's single-star position more strongly than its brightness in the images predicts, by a factor 1.16. We do not know why. The factor is left free in the fit.

## Sources

- Gaia DR4 epoch images and epoch astrometry, ESA archive.
- Line-spread library: Marquart (2026), arXiv:2612.32202, doi:10.5281/zenodo.25374000. The same paper lists the companion of HD 7977 in its table of close pairs.
- Tycho-2: Høg et al. (2000).
- Galaxy models: Irrgang et al. (2013), García-Sánchez et al. (2001), Bovy (2015).
