# Near-pristine star candidates in DESI DR1

`python3 measure.py` downloads the 26 spectra from the public DESI DR1 bucket (a few seconds), measures the calcium K line of each star and prints the metallicity limits next to the values in `stars.csv`. It needs numpy, pandas, scipy, astropy, fsspec and aiohttp.

| File | What it is |
|---|---|
| `stars.csv` | The 26 stars: ids, positions, temperature, velocity, calcium K strength, limits, carbon, and the reference if the star was already published |
| `measure.py` | Fetches the spectra, measures the line, turns it into a limit |
| `calcium_curves.csv` | Calcium K strength that the model spectra give for each temperature, gravity and [Fe/H], measured with the same function |
| `model_spectra.jl` | How the model spectra were computed (Korg.jl, 1D MARCS atmospheres, LTE, [alpha/Fe] = +0.4) |

## How the 26 were chosen

1. From the DESI DR1 Milky Way Survey catalogue: stars with blue signal-to-noise above 5 and a pipeline [Fe/H] below -2.5 (RVS) or -2.7 (SP). That gives 64,687 spectra, all downloaded.
2. A model fit to each spectrum between 3820 and 5400 A, with temperature, gravity, [Fe/H] and [C/H] free. Gaia and Legacy Survey colours and Gaia parallaxes remove white dwarfs and hot subdwarfs. 882 stars remained for a finer fit.
3. The calcium K line on its own. A star is kept if its strength plus 3 sigma is still below the model for [Fe/H] = -3.5 (log g = 4.3), the temperature is above 5250 K and the blue signal-to-noise is above 9.

## Columns that need a word

- `teff_K` comes from the full fit, with a prior of 150 K around the Gaia colour temperature.
- `feh_best` is empty where the line is too weak for a two-sided value.
- `feh_upper_97p5` and `feh_upper_3sigma` include noise, a 120 K temperature error and any gravity between subgiant and dwarf. They assume [Ca/Fe] = +0.4, the usual value in the halo. For [Ca/H], add 0.4.
- The curves stop at 5500 K. For the two cooler stars this makes the limits looser, not tighter.
- `carbon_over_h` is given only where the CH band is detected.

## Checks

- Repeat fits of J1502+3505 with the dark-time and bright-time spectra separately, with the temperature shifted by up to 300 K, and with calcium masked all stay below [Fe/H] = -4.2.
- 300 simulated spectra per case with the noise of J1502+3505: a star with [Fe/H] = -4.0 never looks as extreme, one with -4.5 does in 2 of 300, one with -5.0 in 73 of 300. For J0028-0151: 0 of 300 at -3.5, 7 of 300 at -4.0, 95 of 300 at -4.5.
- The animation uses 65 DESI spectra of stars near 6250 K, ordered by metallicity. Neighbouring stars are averaged up to [Fe/H] = -2.9 and cross-faded below that. The brightness scale saturates at 97.5% of the continuum. A few stars with cosmic-ray hits or strong carbon were left out of it.
