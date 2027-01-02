# A bright giant with almost no iron, and 20 more candidates

- `measure.py` (MIT licence, needs numpy) measures the two strongest calcium lines in `spectra.csv` and prints their widths.
- `spectra.csv`: Gaia DR4 averaged fine spectra, divided by their continuum: the new star and four known giants (published [Fe/H]: HE 0048-6408 -3.8, CD-38 245 -4.0, BPS CS 30324-0063 -4.05, TYC 8011-346-1 -3.15).
- `candidates.csv`: all 21 stars. `metals_from_calcium` is [M/H] on a scale set with known stars; against published iron it scatters by 0.25, and it runs 0.1 to 0.2 too low on average. `calcium_lines_width_A` is the summed width of the calcium lines in our template fit (not the same sum as in `measure.py`). `carbon_index` comes from the low-resolution spectrum; above about 0.15 may mean extra carbon. `temperature_K` comes from the colour, corrected for dust.
