# The neutron star of HESS J1731-347 on the move: code and tables

```
python3 reproduce.py          # motion, past path, O star and third image, a few seconds (numpy, scipy)
python3 pictures.py OUT_DIR   # all pictures of the entry (also matplotlib, Pillow)
```

| File | What it is |
|---|---|
| `reproduce.py` | Every number of the entry that follows from the tables; writes `results.json` |
| `field_sources.csv` | The 20 X-ray sources around the star: photons in each image and shift from 2008 to 2021 |
| `motion_tests.csv` | The motion again with other choices, and from a second program (mas/yr, counting errors) |
| `ostar_lines.csv` | Line strengths (equivalent widths in ångström, negative means emission) of the neighbour and five known O stars |
| `spectrum.csv` | The spectrum of the neighbour (MUSE) and three known O stars (FEROS), divided by the continuum |
| `motion_photons.csv` | Photons near the neutron star in both images, lined up on the field sources, relative to the 2008 place |
| `sky_*.webp` | Small maps behind the picture: Spitzer 24 and 8 micron, Chandra. North up, east left, 6 arcmin wide (`sky_wide_24um`: 34 arcmin) |
| `style.py`, `pictures.py` | Drawing |

The step from the archive images to `field_sources.csv` is described below but its code is not included.

## How the motion was measured

- Chandra images 9139 (28 April 2008) and 22423 (7 April 2021), ACIS-I, 0.5 to 7 keV, reduced again with current calibration. No other archive image shows the star sharply: two more miss it, and in two of 2020 it lies 11.5 arcmin off the axis.
- Each source is fitted in each image with the shape of a point source at its place on the camera. The common shift of the field sources is the pointing error, and what the neutron star does beyond it is its motion. Each source is allowed a 10% chance of being a wrong match.
- `reproduce.py` treats every position as a simple bell curve and gives (-14.2, +19.8) mas/yr. The full measurement uses the real likelihood of every position and also lines both images up on Gaia stars. That gives the adopted (-17.6, +19.8). The two agree within the counting error.
- 276 simulated pairs of images give a frame error of 0.06 arcsec per direction, as assumed, and no bias.

## What was seen first, and what was not planned

- The first measurement was made with the direction and size open, and no motion was expected or predicted. It came from the second program in `motion_tests.csv`. The main measurement was then written from scratch by a separate AI agent that was not told the first result.
- Both use the same photons. Agreement tests the software, not the sky, so the errors are not averaged down.
- The systematic error of 4 mas/yr per direction was chosen after seeing how much the tests in `motion_tests.csv` scatter.
- The weakest test is the second program with photons below 3 keV only: 11 mas/yr instead of 24, and no significant motion by itself. It has 13 field sources instead of 27. The main program gives (-10.7, +16.8), 20 mas/yr, there, and (-26.8, +26.2) above 3 keV.
- Seven of the 20 field sources carry about 77% of the weight. Without the best one the result is 3.6 sigma, without the best three 2.7, without the best five 1.3. The 13 others alone give (+0.6, +12.4) with an error of 10.5: compatible with the result and with no motion.
- A later check paired every photon of 2008 with every photon of 2021 around each field source, with no model of the blur. It gives (-17.6, +19.4) with errors of 4.8. The seven best field sources, each treated as if it were the neutron star, do not move (0.1 to 1.1 sigma).
- The neutron star's image is stretched by 0.5 by 0.8 arcsec in both years, along the direction from north-east to south-west. The motion is across the stretch. The second image was taken with the same pointing and roll, with the star on nearly the same pixels, so this blur is nearly the same in both. Photon pile-up in the camera is not modelled; a rough estimate gives less than 0.3 mas/yr.
- Two faint field sources far from the axis disagree with the others by more than 4 sigma. Leaving them out does not change the result.
- The chance of an unrelated O star was computed after the star was known to be there. Allowing a factor of 10 for that gives about 0.3%. The four counts in `reproduce.py` differ because catalogues of O stars miss reddened ones, and this one is missing too.

## The O star

- MUSE cube of programme 0104.C-0181 (February and March 2020). Its coordinates are off by 2.7 arcsec, checked with 11 other Gaia stars.
- Type from the ratios of He I to He II, set against 16 known O stars: O6.8 ± 0.3 formally. We quote O6.5 to O7, and O6 to O7.5 as the full range. The spectrum starts at 4750 Å, so the classical blue lines are missing, and no model atmosphere was fitted.
- Gaia DR4 parallax 0.344 ± 0.017 mas (orbit solution). With the published offset for its colour and brightness it becomes 0.399, or 2.50 (+0.14, -0.12) kiloparsecs.
- A post-AGB star of this temperature and brightness would have to be at 0.36 to 0.80 kiloparsecs.
