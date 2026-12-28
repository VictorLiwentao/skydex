# GCT0010 in 90 additional ZTF exposures from 2026

Wentao Li (@VictorLiwentao), with AI assistance from GPT-6.3 Astra (OpenAI). The original detached trans-Neptunian candidate was reported by Gioele Cerati at https://skydex.org/gct0010. This analysis tests its predicted track. Its physical size and status as a dwarf planet remain unmeasured.

## What changed

[The earlier Skydex follow-up](https://skydex.org/gct0010#followup-gct0010-ztf-2025-2026) found a strong 2025 signal. Its 2026 result depended on image processing. We excluded all 375 earlier ZTF exposure identifiers, including 34 in 2026. There are 90 additional exposure midpoints on 43 UTC dates from 9 January to 20 October 2026. Forty-four exposures fall on 18 dates absent from the original analysis. The two reductions of each exposure share photons. All observations here are from one instrument at Palomar.

| Data and selection | Dates | Positive | Score | Strongest absolute control | Controls at least as strong |
|---|---:|---:|---:|---:|---:|
| A, g science | 37 | 25 | 4.26 | 3.02 | 0 |
| A, r science, unused dates | 15 | 14 | 4.44 | 3.94 | 0 |
| B, g science | 15 | 13 | 4.30 | 3.49 | 0 |
| B, r science | 18 | 17 | 5.62 | 3.59 | 0 |
| B, i science | 4 | 3 | 1.85 | 3.40 | 19 |
| B, r difference | 18 | 17 | 4.47 | 7.73 | 57 |
| Exploratory A + B, all science | 43 | 38 | 6.18 | 3.41 | 0 |
| Exploratory A + B, all difference | 43 | 39 | 5.70 | 6.40 | 4 |
| Exploratory A + B, unused dates, science | 18 | 17 | 5.18 | 3.57 | 0 |
| Exploratory A + B, unused dates, difference | 18 | 17 | 4.69 | 4.01 | 0 |

A was defined before the new scores. We defined B after inspecting A, with one of the A images still outstanding. We recovered that image later. B contains 38 different exposures. Seventeen of 18 B r dates overlap A. The remaining date appears in the older published sample. Seven B r dates are absent from that older sample. This is evidence from additional exposures, with a smaller set of genuinely new dates. Weather, stellar backgrounds and reference images may still be correlated. The logs in protocol.txt and second.txt record the intended cuts. The old filter name in the protocol refers to the implementation now in stat19.py. The available metadata are incomplete because some IRSA queries failed. The table covers the downloaded sample.

The per-band test required at least eight dates, at least 70% positive responses, a score above 5 and a score greater than the absolute value for every spatial control. Neither primary A sample passed. Only the B r science sample passed among the individual science bands. Stage B i has five images over four dates. Use pooled.csv with method “by date” for the declared aggregation. The corresponding *-summary.csv files are per exposure.

Pooling A and B is an additional analysis undertaken after the separate tests. The combined science result exceeds 5 and every control in all 43 leave-one-date-out trials, with a minimum score of 5.71. On the 18 previously unused dates it beats every control under all 18 omissions, but exceeds 5 in only 12. All 15 new July–October dates are positive. The pooled full difference reduction fails the comparison with controls. The combination supports a source along the 2026 path. It cannot establish an individual astrometric position, last detection date, revised orbit or independent second-camera recovery. We report no discovery, calibrated false-alarm probability or measurement of diameter.

## Methods and provenance

We froze the orbit fitted to eight DECam positions from [Federico M. Giorgi's NSC0202 entry](https://doi.org/10.5281/zenodo.25157200) and two December 2024 Gaia-calibrated DECam positions. The ten-position state is decam.json. The eight-position comparison is nsc.json. [Prior data and fit](https://github.com/macrogrants/skydex/tree/e300f74ddaae650a480c8ac8fb73723a2d802564/findings/followups/gct0010/code/gct0010-ztf-2025-2026). No ZTF image determined the predicted position, aperture or motion. We used positions for I41 with observer parallax and light time. Field centers, image IDs, exposure midpoints and seeing cuts are in planA.csv and stageB.csv. We checked positions against the FITS headers. The scoring position stays fixed even when the brightest pixel lies elsewhere.

On each science frame subtract the sky median, divide by 1.4826 times the median absolute deviation, clip at ±5 and subtract the broad Gaussian smoothing from the narrower one. The width ratio is three, with the narrow Gaussian set by seeing. In the difference image smooth at the seeing scale and mask bad pixels. Compare the same position on each filtered exposure with 436 tracks displaced on a 4.5 arcsec square grid out to 45 arcsec per axis, excluding radii at or below 6 arcsec. Normalize with the median and scaled median absolute deviation across controls. Clip at ±3.5, average within UTC date and sum divided by the square root of the number of usable dates. Require 80% coverage. The response files have the target first, then 436 offsets, four timing errors (−24, −5.76, +5.76 and +24 hours), then the eight-position orbit. The controls and date omissions are correlated. Treat all scores as empirical summaries, never Gaussian sigmas. The tests across several bands and reductions also preclude interpreting a rank as a discovery probability.

S and D denote science and difference products for A. BS and BD denote B. ABS and ABD are pooled. B's own fresh flag excludes A dates too. For pooled comparisons, the new-date selection is always relative to used.csv. The replay computes dated matrices from the per-exposure responses in a temporary directory. See robustness.csv for leave-one-date-out comparisons. The animation alternates filtered, registered g and r science stacks. It compares filters. Both stacks span multiple dates from one telescope.

The alternative flux diagnostic in flux.csv uses approximate Gaussian and Moffat point-spread functions. Two controls are stronger in the Gaussian r measurement. The tentative brightness near r = 23 is useful only for planning. The benchmark.txt table checks the older sample separately. Do not use these measurements as a precision color.

## Reproduce the published comparisons

Run the following from this folder, using Python 3.12 with NumPy and pandas. The command in the finding runs the same offline test from the repository root. The script leaves the supplied files unchanged.

    python -B replay.py

The replay verifies exposure IDs against used.csv, pairs science and difference products, checks receipt uniqueness and regenerates the per-band and per-date scores and leave-one-date-out tests. The input tables follow exposure order in each matching *-used.csv file. If a ztf folder is present the replay checks available cutout hashes. To regenerate both visuals from display.csv, install Matplotlib and Pillow with WebP support and run python overview.py. The three blocks in display.csv are 65 by 65 samples of the g, r and previously unused date stacks at 0.4 arcsec spacing.

## Rebuild the measurements from images

Work in a separate, writable copy of this directory. Install SciPy, Astropy, pyerfa, jplephem, requests, Matplotlib and Pillow. Download [JPL DE440s](https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp) as de440s.bsp. The engine uses a C++17 compiler. All exposure requests are in receipts.jsonl. The URLs retrieve 180 public cutouts at Caltech/IPAC IRSA. fetch.py checks the delivered uncompressed FITS hashes. A changed file or unavailable endpoint can prevent reconstruction.

    g++ -O3 -std=c++17 -shared -fPIC engine.cpp -o engine.so
    python init.py
    python fetch.py
    python verify_frame.py
    python recompute.py
    python replay.py
    python overview.py
    python flux.py

The frozen plan files determine membership. survey.py and broad.py document the original metadata search. Rerunning those searches today may yield different coverage. The inputs to init.py encode the two earlier fits. The prior Skydex package linked above documents the DECam measurements, calibration and fits. verify_frame.py compares science-image timestamps and bandpasses with the plan and regenerates the predicted positions. recompute.py rebuilds the four response matrices from FITS pixels. After reconstruction overview.py checks the three archived display arrays against the new image stacks. flux.py writes the independent extraction method to new-flux.csv for comparison with flux.csv. The measured flux uses the same underlying observations.

Data credits include the Zwicky Transient Facility and its partner institutions, NASA/IPAC Infrared Science Archive, DECam, NOIRLab, ESA Gaia and DPAC, the Minor Planet Center and JPL. The 2026 association remains provisional.
