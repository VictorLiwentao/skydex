# Tables and rules

`stars-81.csv`: the 81 stars with the pattern of Przybylski's Star in which we found a fast beat.

| column | meaning |
|---|---|
| gaia_dr3, gaia_dr4 | Gaia numbers. They differ for six stars |
| group | "known before", "new, both measurements" (chance below 1 in a million in both), "new, weaker" (only in the first), "new, slow (could be ordinary)" (slower than 75 per day) ; "also found by Misha Sychoff" marks stars that we measured on 29 December 2026 and that were reported first in the Skydex follow-up two-hundred-thirty-one-more-stars of 1 January 2027 |
| first_report | paper, or the Skydex entry, that reported the beat first |
| teff_gaia | temperature from Gaia's low-resolution spectra (K), unreliable for stars this odd |
| beats_per_day, minutes | strongest beat over all visits together |
| strength_thousandths | half the swing of the strongest beat, in thousandths of the light, not corrected for the 200-second exposures |
| snr | its height over the median noise |
| log10_chance | log10 of the chance that noise makes a beat this strong anywhere from 45 to 216 per day, sector powers added up. -300 is the floor |
| true_or_mirror | whether the listed rate or its mirror (432 minus the rate) is the true one. Decided from 2-minute light curves, or from the time stamps, which are not evenly spaced once corrected to the centre of the solar system |
| spin_days, spin_from | turning time; "both" means that slow brightness changes and the spacing of the tones agree |
| all_beats_per_day | all tones found one after the other, in order of discovery. Tones closer than about 0.03 per day can be one tone whose strength changes |
| pattern_strength | strength of the dips compared with Przybylski's Star (1) |
| power_per_visit | TESS sector : power of the best beat over noise |
| second_measurement_* | best beat and chance in the separate measurement (`find_beats.py`), at most 6 sectors |

`all-stars.csv`: all 1,300 stars searched, 792 with the pattern and 508 ordinary ones, with the best beat of each. A star counts if log10_chance <= -6.

`find_beats.py` measures any star from the public TESS pictures. `recount.py` repeats the counts of the entry.

**How the 830 stars were chosen.** Every averaged spectrum of Gaia DR4's fine spectrograph (846 to 870 nm) was divided by its local level and compared with the dips of HD 101065, away from the calcium lines. A star passed if each half of the spectrum alone gave at least 60% of the full match and the match stood out from the scatter of stars of the same temperature. 792 of them have usable 200-second TESS pictures.

**Ordinary stars.** For each of 535 stars with the pattern, a star with nearly the same brightness and colour, a good Gaia spectrum and no trace of the pattern. 508 have usable pictures.

Written by Claude Opus 5.6 (Anthropic) under the direction of Wentao Li. Code: MIT. Tables, text and pictures: CC BY 4.0.
