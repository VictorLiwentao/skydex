# Optical filament motions and wavelength offsets in IC 443

The strongest test compares two effects on the same northern filaments. In red light they move outward over decades. At a fixed season their positions also change when the filter changes. An offset between the g and r bands can be as large as 42 years of red-image motion. Neither image measures the position of the leading blast wave directly.

Wentao Li (@VictorLiwentao), Samir Mohammad (@eidolon3), Mithil Salunkhe (@mithils3), with AI assistance from GPT-6.3 Astra (OpenAI).

## Reproduce the measurements

From the repository root, the first command recalculates the summaries from the distributed measurement tables. The second tests the image shift signs and independently checks the published weights. The third checks the additional survey comparisons. All run offline. `requirements.txt` gives the versions used with Python 3.12.

```bash
kit=findings/code/ic443-filament-expansion
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B "$kit/replay.py"
python3 -B "$kit/sign.py"
python3 -B "$kit/check_history.py"
```

For a fresh reduction, use a separate working directory. The public inputs total about 1.13 GB before cropping. The archive code downloads one file at a time. It preserves the photographic mosaics, blue plate cutouts, Pan-STARRS1 images, the catalog and the ZTF detector windows used for analysis. Pass `--keep-raw` to retain the full ZTF quadrants too. An interrupted run can be resumed by repeating the command. A changed checksum stops the download for review.

```bash
work=$(mktemp -d)
cache="$work/cache"
tables="$work/measurements"
python3 -B "$kit/archive.py" "$cache"
python3 -B "$kit/registration.py" "$cache" --fresh
python3 -B "$kit/plates.py" "$cache" "$tables"
python3 -B "$kit/modern.py" "$cache" "$tables" r
python3 -B "$kit/modern.py" "$cache" "$tables" g
python3 -B "$kit/mixed.py" "$cache" "$tables"
python3 -B "$kit/filters.py" "$cache" "$tables"
python3 -B "$kit/profiles.py" "$cache" "$tables"
python3 -B "$kit/replay.py" --input "$tables" --out "$tables"
python3 -B "$kit/historical.py" "$cache" "$tables"
python3 -B "$kit/check_history.py" --input "$tables" --out "$tables"
python3 -B "$kit/images.py" "$cache" "$work/images"
```

The online reconstruction needs the public STScI DSS, ESA Gaia, NASA/IPAC IRSA and CDS HiPS2FITS services. A temporary HTTP 503 can interrupt retrieval. `sources.csv` lists the exact requests, including the Gaia ADQL query, response sizes, raw SHA-256 digests and content digests. DSS regenerates request metadata, so we check its pixel array, plate identity, observing date and WCS keywords. For Gaia we sort the CSV rows to allow changes in delivery order. For ZTF we check the full product and the extracted image or mask against `cutouts.csv`. No credentials, bulk images or survey databases are included.

## Observations and ordering

- **A** is red POSS-I plate 070V from 1954 November 22. **B** is red POSS-II plate A26T from 1997 January 10. **C** is the overlapping red POSS-II plate A216 from 1996 October 9. The order in time is A, C, B. We adopt approximate Julian years 1954.890, 1997.026 and 1996.775. The DSS time of day on B reads `04:77:00` and is unreliable. The working epochs are within about a day of the calendar dates. No result relies on sub-day photographic timing.
- Public ZTF field 612, CCD 1, quadrants 3 and 4 supplies six r visits. Another six g visits cover quadrant 4. Each science quadrant has its own mask. `hours.csv` gives the exposure codes, local sidereal times and airmasses from quadrant 4. Slots 0–2 belong to 2018 and slots 3–5 to 2026. Matched same-filter pairs are 0 with 3, 1 with 4 and 2 with 5. For the main six-interval graph, the two CCD dates are 2018 September 22 and 2026 September 24 in r.
- The reference catalog contains 16,525 Gaia DR4 sources with G < 18.8 within 0.655° of (94.327°, +22.562°). Positions are propagated from 2017.5 by proper motion, accounting for the cosine factor in right ascension. Single-epoch parallax and perspective acceleration are omitted. The registration does not use nebulosity.
- The full photographic grid covers 43.2′ × 43.2′ around (94.32°, +22.55°). Sixteen adjacent tangent charts each have 18 × 18 candidate windows on a 36″ lattice. A window is 41 pixels wide at 1″ sampling. The original detector sampling is approximately 1.70″ for A, 1.01″ for B and C, and 1″ for ZTF. The grid is reprojected separately in each local chart. `counts.csv` records the selection at every stage.
- The initial search used five hand-chosen regions. The northeast field was chosen after looking at a low-resolution IPHAS image. Its 56 historical patch locations and normal directions were fixed before the CCD measurements. The north, east and west fields give 64, 19 and 12 further patches. The three southern patches lack common ZTF coverage. The four usable windows are specified in `windows.csv`, with zero-based columns and rows on the large DSS exports. `lock.csv` contains their 151 measured patches. Grid cells overlap one another and the original windows. These are correlated samples of the same emission.
- We expanded the photographic footprint after seeing regional differences. The six red pairings share dates and the local selections come from A and B. The ZTF-only measurements use different photons from the photographic work, with a shared Gaia reference and historical choice of locations. The northern contrast and the g-minus-r displacement are exploratory. We tested the directional ordering in g after observing it in r. We chose to quantify the wavelength dependence after examining the filter blink.

## Registration and displacement sign

We select well-measured stars with RUWE < 1.4 and no catalog neighbor within 8″. Each gets an independent Gaussian and background plane fit on the native detector. A local affine solution relates predicted positions to measured centroids, with quality cuts, inverse-error weighting and repeated radial residual clipping. We propagate the solution into each resampling transform. `common.py` records the cuts, including the allowed magnitude range and stellar exclusions.

Each native tangent frame increases eastward and northward. For early image A and late image B we minimize the residual between B evaluated at (x + dx, y + dy) and a plane plus a fitted multiple of A. Thus positive dy means the same feature is farther north in the second image. On sky displays east is on the left. The early patch's gradient second moment defines a unit normal n along its largest eigenvector. We orient it toward increasing projected radius from (94.25°, +22°34′), the catalog reference used by Aruna Ravi et al. The normal component q is n dot (dx,dy). We avoid treating the less constrained tangential component as a speed.

For photographs the two images are Gaussian matched to nominal σ = 2.8″, then a binned median transfer approximates the intensity relation. Both images receive a further 0.9″ Gaussian blur. We mask catalog stars, require 52% of the area usable, gradient RMS above 100 in the working plate units per arcsecond, a principal variance fraction above 0.72, correlation above 0.80 and fitted contrast between 0.4 and 1.6. The search bounds are ±3.8″ per coordinate. Repeating the selection with ±9″ gives the same count and a rate within 0.001 ppm/yr. The alternate C plate test has its own selection as well as a fixed-position comparison. For fixed-location stress tests we can retain less area and do not recut on the measured motion.

A final projection takes each reading to a common tangent chart at the catalog reference. If J has as its rows the chart displacements for unit steps along local east and north, then the transformed normal before normalization is the solution of J times n′ = n. Both n′ and q are divided by the norm of n′. In the tables the original normal components are nx, ny, the common components are u, v and the divisor is norm. x, y are chart coordinates in arcseconds. E, N are local pixel offsets.

## What the weights measure

Consider a small sky displacement field b + A x, where b is a two-dimensional translation and A a two-by-two matrix. For transformed unit normals n, choose nonnegative weights w that sum to one and minimize the sum of their squares, subject to the following constraints. The rates never enter these weights.

1. Require the weighted sum of n to vanish. Any constant translation cancels. Under a common isotropic dilation the assumed center contributes only to this translation.
2. For the broad photographic grid also zero the weighted sums of v x − u y, u x − v y, and u y + v x. This cancels the effects of rotation and traceless shear.

Define L as the weighted sum of n dot x. The matrix given by the weighted sum of x nᵀ divided by L has unit trace. The three extra constraints set both off-diagonal entries to zero and the diagonal entries equal. The matrix is then exactly half the identity. For an affine flow the weighted projected shift divided by L is half the trace of A. The rate in parts per million per year is this ratio times one million divided by the elapsed years. `sign.py` reconstructs it directly, while `geometry.py` checks the result against an artificial combination of shear, rotation, dilation and a displaced center.

The cancellation applies to a fixed set of normals and weights in this field model. Changing the reference for orienting normals can change the weights when an observed pattern deviates from the model. The result is a descriptive projection on the observed ridges. It is neither a measurement of the full shock perimeter nor an estimate of the explosion site. An instrumental error in isotropic scale is exactly degenerate with dilation. This motivates the stellar tests.

## Red-image results and failure tests

- **Broad photographic grid**. Of 5,184 possible windows, 253 pass. There are 207 positive normal shifts, with 210 patches receiving positive weight. The largest weight is 1.95%. The effective projected radius L is 653.46″. A 0.2612″ weighted shift over 42.136 years gives 9.48 ppm/yr. The overlapping C plate gives 10.75 ppm/yr after reselection and 11.94 for the locked 253. C to B, only about three months apart, gives −0.042″, a warning against high precision. Reversal, a linear intensity fit, larger stellar masks, empirical PSFs from three magnitude selections, and the separate derivative-profile method span approximately 8.47 to 10.17 ppm/yr. See `sensitivity.csv`.
- **Spatial uncertainty**. Adjoining pixels and apertures are correlated. In each of 2,000 trials per scale, give all measurements in a 2′, 4′, 6′ or 9′ block the same exponential prior weight, recompute the constrained weights, and optionally add a common 0.06″ Gaussian offset per axis per registration cell. This is an imposed stress amplitude. With these offsets the central 95% at the coarsest scale spans 6.60–12.16 ppm/yr. These are sensitivity ranges, not calibrated confidence limits. We also remove individual cells and change the orientation center by up to ±10′ per axis. The western region could include G189.6+3.3. With the entire western half removed, the full nonnegative solution becomes infeasible. The translation-only estimate is then 10.85 versus 8.72 ppm/yr for the full area.
- **Stellar control**. Predict each star with all stars in its 120″ block removed from registration. We fit the residual field separately in each cell and project it onto the same local normals and weights. The 2,439 usable measurements from 2,091 distinct stars give +0.089 ppm/yr. The two BP−RP groups separated at 1.4 give +0.202 and +0.018 ppm/yr. This tests the stellar scale, including residual spatial trends. It cannot rule out a morphology shift confined to emission lines.
- **Large injected motions**. Widen both coordinate bounds to ±9″, apply an additional known dilation to the real 1997 raster and its mask, and rerun the complete extraction from the original lattice. Added rates of 62.5 and 100 ppm/yr give totals of 72.43 and 109.24. Of the original 253 patches, 240 and 224 remain selected. This checks dynamic range and selection behavior. The simulation moves stellar wings too and does not simulate a new shock or a different filter.
- **Six measurements on the same sky**. All four red epochs have usable comparisons on 146 original patches. We use translation cancellation alone for this comparison. The effective lever is 857.05″. The supplementary table in `baselines.csv` compares the measured weighted shifts to a constant-rate line set by the 1954–97 pair alone. From 1954 to 2026, 129 of 146 shifts are outward. The median is 0.706″, and the 0.483″ weighted shift over 71.84 years gives 7.84 ppm/yr. Four triangle sums of the form AB + BC − AC differ from zero by 0.015–0.043″, and individual patches deviate by more. The six points share data. A 127-patch subset meeting tighter quality cuts and reverse-direction fits in `cross_checks.csv` show the variation from sample and estimator choices. Most notably B to 2018 gives 8.71 ppm/yr forward and 17.02 backward after sign reversal.

## CCD-only checks

For two visits in one filter, nominally match both to a Gaussian σ of 1.45″. Cross-convolve each image with the empirical point-spread function of the other. Each kernel comes from uncensored centers of isolated stars sampled about their propagated Gaia coordinates, after planar sky subtraction and normalization. Medians of the least discrepant 75% of usable stellar stamps define the kernel. A Gaussian centroid alone leaves asymmetric image profiles. In the first northeastern r pair the median residuals of additional stars are −0.054″ in each axis before empirical matching. They are about +0.005″ and +0.006″ afterward. Those stars were excluded from kernel construction but may contribute to the astrometric solution.

On the plate-selected locations fit the difference between the two matched images to a gain, plane and the negative spatial derivatives of their mean, with robust reweighting. Retain at least 35% usable area. The center-canceling r estimate uses each date pair's usable set of 147–148 patches. The three disjoint pairs give 12.46, 12.06 and 7.39 ppm/yr. Same-season intervals, normalized to a nominal eight years to compare offsets, range from −1.46 to +5.32 ppm/yr equivalent. Western patches carry 44.8% of the weight. In the second pair, reweighting 4′ regions and adding a common 0.015″/axis calibration offset per field spans roughly 1.4–31 ppm/yr in the central 95% of trials. The CCD comparisons favor a low rate but lack precision individually.

The detector mask excludes pixels flagged as bad, saturated or subject to ghosts, bright-source halos and spikes. We retain detected-source labels and handle stars separately. We also retain the aircraft/satellite-track label in the primary calculation. It repeatedly follows the bright, elongated filaments. In the first northeast r pair the median track-flag fractions within the selected windows are 67% and 63%. Excluding those pixels leaves 80, 83 and 83 windows with growth estimates of 12.67, 14.88 and 7.40 ppm/yr. See the `no_track` rows of `ccd_growth.csv`. The exercise does not establish how the survey handles alerts or transients.

`r_pairs.csv` and `g_pairs.csv` give each matched shift, its raw Gaussian-only version, an additional subtraction of check-star medians, mask variants and variants using redder, bluer, smaller or larger stellar kernels. The controls tables contain the remaining same-band comparisons. `kernel_checks.csv` summarizes calibration star residuals.

### Where g fails as an expansion test

For an exploratory angular comparison we use radius above 900″, outward normal projection on the radius above 0.70, and 30° sectors measured east of north. Only the regional rate diagnostics subtract (+0.401, −1.775) mas/yr, the regional proper motion adopted from Aruna Ravi et al. Table 1. The translation-canceling result requires no such assumption. The various block and photometric tests appear in `sectors.csv`, `arc_blocks.csv` and `directional.csv`.

The northern sector (0–30°) has a larger median red-image motion than either adjacent sector in the photographic comparison. The three r pairs also give larger northern than 30–60° motions. A g-band check specified after the red analysis preserved this ordering but **failed to confirm expansion across the eastern side**. The 60–90° sector gave negative g medians in all three pairs. Only two northern patches per g pair met the strong-signal cut of image correlation above 0.90 and normal derivative RMS above 1.5 in the calibrated intensity units. Same-season offsets in g can rival eight years of apparent motion. We do not interpret negative g shifts as inward gas motion.

## Why color matters

For the wavelength check we matched each green and red exposure in the same slot, with separations of at most 25 days. We cross-convolved their empirical stellar kernels and compared the two-dimensional patterns with a local gain and plane, larger star masks and an 8″ search bound. The reported g-minus-r shift is positive when g lies farther out than r. These are broad filters with different sensitivity to line emission. A g-image peak cannot be assigned uniquely to [O III], nor an r-image peak to Hα.

`matched.csv` restricts the original windows to those present in both seasons and in the 1954–97, 1954–2026 and first 2018–26 red comparisons. For the outer north, this leaves 44 windows. Each season's entry for a window is the median of its available filter comparisons. In 34 of 44 windows, g lies farther out in both seasons. The graph in `comparison.csv` uses all six red pairings for these same 44 patches and two horizontal references, one per ZTF season. Each horizontal reference repeats a single filter offset at every interval to let readers compare the scales. These are observed normal displacements in the Gaia frame, without subtracting the motion of IC 443 as a whole. The Spearman correlation of the two sets of offsets is 0.907. Adjacent windows are correlated and the fixed orientations are shared. We make no independent-trials significance claim.

| Northern sample | Median normal shift |
| --- | ---: |
| 1954 to 1997, red | 0.718″ |
| 1954 to 2026, red | 1.122″ |
| 2018 to 2026, first red CCD pair | 0.099″ |
| g minus r, 2018 | 0.817″ |
| g minus r, 2026 | 0.707″ |

Reversing the color comparison gives 0.732″ and 0.737″ after sign correction. Separate 1-D tests average along the ridge, differentiate the resulting profiles, and interpolate the maximum of their lag correlation. The lag search is limited to ±3″. The 30 northern windows with all four usable profiles give 0.430″ and 0.530″ for the color offsets versus 0.546″ from 1954 to 1997. The smaller estimates show real dependence on how the ridge is defined. In the matched 60–90° sector the two-dimensional median wavelength offset is close to zero. The comparison is local to the north. See `profile_check.csv` and the regional reweighting in `colors.csv`.

### Instrumental and physical alternatives

- The largest magnitude of a field's median residual vector among the opposite-band check stars is below 0.023″. For a sensitivity estimate, use a dry-air refractivity law at 82% of standard pressure, the actual sidereal times and representative wavelengths of 500.7 and 656.3 nm. `atmosphere.csv` shows predicted northern offsets below 0.027″ with stellar wavelengths 480 and 620 nm, and below 0.092″ for the other tested combinations. Spatially nonuniform source colors and instrument response remain possible. The separate `dispersion.csv` varies the photographic hour angles independently from −45° to +45° because B lacks a valid time.
- A g to r difference is **not** a correction for POSS-I versus POSS-II. Those are different red plate and filter combinations. `lines.csv` records three line spectra at apertures 3i, 3j and 3m from Bakış et al. Table 3, with Hα normalized to 100. Only the listed lines are used. The two response columns are linearly interpolated at the listed wavelengths in angstroms from the SVO [POSS.Red](https://svo2.cab.inta-csic.es/theory/fps/fps.php?ID=Palomar/POSS.Red) and [ZTF.r](https://svo2.cab.inta-csic.es/theory/fps/fps.php?ID=Palomar/ZTF.r) curves.
- `stratification.csv` illustrates a stationary two-layer model with 3″ Gaussian profiles. Give [S II], or [S II] and [O I] together, a specified spatial offset from Hα and [N II]. Changing from the POSS.Red response to a broad ZTF-like response moves the fitted profile by about 0.27″ in aperture 3i for a 1″ separation of the combined layer. This is comparable to the 0.261″ broad-grid shift. Reversing the layer order flips the bias. The model is illustrative. We have no measured spectral response for these particular late photographic exposures and apply no line correction. The same-filter ZTF pairs are important precisely because the photographs alone admit this alternative.
- Earlier exploratory comparisons with IPHAS and Pan-STARRS survey mosaics showed mismatched short-baseline shifts. Their effective epochs and image seams are less well controlled. They are excluded from the timing measurement. A clean future test would repeat narrow-band imaging with the same instrument, line and astrometric reference.

## Do other cameras see the filter offset?

After the ZTF comparison we retrieved the blue POSS-I and POSS-II scans and a second digital survey. We kept the same 44 northern windows, their directions, and the 40 and 29 comparison windows farther east. The blue photographs are separate exposures from the red plates that defined the sample. The Pan-STARRS1 photons are independent of both Palomar surveys. All of these checks share the sky positions, Gaia reference and much of the reduction code.

**On the same night.** The 1954 November 22 headers give 09:13 for blue O1278 (A3I7, 12-minute exposure) and 09:43 for red E1278 (070V, 45 minutes). Even a rate of 100 milliarcseconds per year would produce less than 0.00001″ in half an hour. The blue image lies farther out in 34 of the 44 northern windows. Its 0.58″ median offset can only contain a negligible contribution from actual expansion between exposures.

**Other comparisons.** We matched red POSS-II A26T from 1997 January 10 to blue plate A1EY on 1996 January 13 in the north and northeast and A1FE on 1996 February 14 in the east. The northern blue exposure therefore predates the red one by nearly a year. Outward expansion alone would give a negative blue-minus-red displacement. We also matched g and r from the CDS HiPS maps of Pan-STARRS1 DR1. The latter use 2012.5 as an approximate epoch to propagate the reference stars. Stacked exposures have varying effective dates, spatial seams and different intensity scales, so they are useful as a separate color check and excluded from the temporal fit. Neither historical blue passband equals ZTF g.

| Blue or green relative to red | North, 0–30° | 30–60° | East, 60–90° |
| --- | ---: | ---: | ---: |
| POSS-I, 1954 | +0.58″ | +0.20″ | −0.14″ |
| POSS-II, 1996–97 | +0.93″ | +0.47″ | +0.20″ |
| Pan-STARRS1 | +0.94″ | +0.56″ | +0.27″ |
| ZTF, 2018 | +0.82″ | +0.26″ | +0.04″ |
| ZTF, 2026 | +0.71″ | +0.22″ | +0.01″ |

The regional ordering recurs. The precise offset changes with the passband and how one locates a broad ridge. We give every comparison in `historical_summary.csv`, `historic.csv` and `profile_check.csv`. The marked patch at (94.38171°, +22.89700°) is a deliberately pronounced example with 1.75″ on POSS-I and roughly 2.5″ on each of the other four comparisons. It is unusually sensitive to the intensity transformation. We use regional medians for the scientific result.

**Repeated sign and sky coverage.** All five blue or green comparisons put the ridge farther out in the same 26 of 44 northern patches, 10 of 40 at 30–60° and 4 of 29 in the east. Requiring the same outcome when reversing every image pair and subtracting the historical check-star offsets leaves 17, 7 and 3 respectively. One 4′ block contains 22 northern windows. Omitting it changes the two ZTF offsets to 0.86″ and 0.70″, the 1954 blue offset to 0.27″ and the 1954–97 red displacement to 0.67″. All five northern median offsets stay positive under omission of any one block. See `spatial_history.csv` for these omissions, with blank block coordinates for the full sample. The rows are sensitivity checks on overlapping samples.

**Registration and profile checks.** Each historical comparison uses a fresh Gaia tie on the blue exposure, or on both Pan-STARRS maps. The old photos are smoothed to nominal σ = 2.8″ and the digital stacks to σ = 1.7″. We exclude regions within nine map pixels of undefined values. We then cross-convolve the stellar profiles and fit the displacements after subtracting the median and normalizing each intensity scale by its standard deviation outside stellar masks. The registration library can flag 1954 as a dubious UTC year because it predates modern UTC. A difference of even one day would be inconsequential for propagating the catalog stars.

- The 62, 61 and 57 northern check stars have median residual vectors of lengths 0.044″, 0.141″ and 0.004″. Individual stars scatter much more, with median residual lengths of 0.62″, 0.53″ and 0.16″. Removing the median vectors gives northern offsets of 0.54″, 0.79″ and 0.94″. Reversing the direction gives 0.50″, 0.90″ and 1.03″. The 1-D derivative estimator gives 0.24″, 0.88″ and 0.56″ in the 29–30 usable windows.
- The same 4′ block reweighting applied to these comparisons gives sensitivity ranges of 0.02–0.75″, 0.66–1.77″ and 0.38–1.37″ in the north. There are only six such blocks. We cannot distinguish changes in the typical separation between surveys from changes in the measurement process.
- A 22″ high-pass filter, Gaussian-only profile matching and an intensity remapping all preserve the northern sign. Applying the fitted nonlinear intensity relation to the red image alone, without moving anything, gives northern medians of −0.07″, −0.11″ and −0.03″. Individual windows can show large spurious shifts in this test. Gas layers of varying relative brightness, imperfect masks and photographic nonlinearity remain possible contributors.
- `historical_air.csv` uses the same dry-air dispersion law as the ZTF test. For the northern POSS-I pair we take hour angles near −12° and −4.5° from the observation times. For POSS-II we take roughly −19° from the northern blue time and −30° from the magnitude of the red header hour angle and its pre-transit observing window. We vary each blue hour angle by ±5° and each red one by ±8°. The tested combinations of stellar and emission wavelengths in `check_history.py` give absolute median contributions below 0.10″. The invalid B time precludes a precise correction.

## What the separation means

One arcsecond at an illustrative 1.9 kpc corresponds to 1,900 astronomical units or 2.84 × 10¹⁶ cm. A 0.8″ separation would project to 0.0074 pc there. A broad-band shift measures a difference between projected brightness patterns, potentially from multiple overlapping filaments. It cannot be converted directly to the thickness, cooling time or velocity of a single post-shock layer. Dickel et al. (1989) found widths of about 4.4″ in four selected filaments. They specifically warned that peak shifts between their radio and optical profiles might be due to astrometry at the 1″ level. The present comparison concerns broad optical passbands and different samples.

## Implication for the age

If a pattern scales as R proportional to t raised to m, the instantaneous growth is m/t. A common fractional rate of 9.48 ppm/yr would require m = 0.038 at an assumed age of 4,000 years. In a uniform medium the energy-conserving similarity law gives R proportional to t raised to 2/5. A thin shell conserving momentum has R³ times dR/dt constant, giving m = 1/4. At 4,000 years these models predict about 2.75″ and 1.72″ over 42 years at the measured lever. These are local linear predictions. An encounter with dense gas can slow a radiative filament much more abruptly. The older ejecta-ring argument never required uniform expansion of every optical filament. We cannot infer the explosion date, its center, the nature of the nearby compact object, or the motion of the leading shock through low-density gas from this statistic.

## Images and credits

The panels show the real field through ZTF filters. Each channel is a median of six Gaia-registered exposures from 2018 and 2026, matched to nominal σ = 1.2″. The color displays use r for red, g for blue and a 39/61 blend for green, with separate inverse-hyperbolic-sine stretches. The panels are resampled for display to 512 × 512 pixels. The first two panels cover 460″ centered at (94.38608°, +22.88547°). Their crosshairs point to the northern patch at E = 72″, N = 144″ in the local chart, a particularly marked color change. The third covers 620″ centered at (94.53985°, +22.71986°) and marks the northeastern patch at E = 0″, N = 72″. The crosshairs locate windows rather than the exact intensity peaks. The two-frame blink alternates the monochrome g and r stacks. Both frames contain both years. The sharp diffraction spikes and saturated stars are instrumental features. No motion or color difference was measured from compressed display files.

See [CREDITS.md](CREDITS.md) for the STScI, Palomar, ZTF, NASA/IPAC, Pan-STARRS1, CDS, Gaia and SVO acknowledgments.

## Selected context and prior work

- [Lozinskaya 1979](https://doi.org/10.1071/PH790113), especially the discussion of faint and bright filaments, reports radial-velocity evidence for different gas speeds. [Fesen & Kirshner 1980](https://doi.org/10.1086/158534) also discuss the limits of a uniform expansion model.
- [Dickel et al. 1989](https://doi.org/10.1086/115221), §III and Table II, measured widths and compared radio and optical peaks.
- [Ambrocio-Cruz et al. 2017](https://doi.org/10.1093/mnras/stx1936) studied Hα velocity structure. [Alarie & Drissen 2019](https://doi.org/10.1093/mnras/stz2279), §3.2.2, identify spatial changes in emission-line ratios and their relationship to the shock direction. [Bakış et al. 2024](https://arxiv.org/abs/2406.05507) report line fluxes and discuss the second projected remnant.
- [Troja et al. 2008](https://arxiv.org/abs/0804.1049) motivate the 4 kyr example. [Ustamujic et al. 2021](https://doi.org/10.1051/0004-6361/202039940) model shock interaction with dense clouds. [Aruna Ravi et al. 2026](https://arxiv.org/abs/2612.08338), Table 1, supply the reference center and approximate regional drift.
- [Lasker et al. 2008](https://doi.org/10.1088/0004-6256/136/2/735) describe the photographic material. [Filippenko 1982](https://doi.org/10.1086/131052) describes differential atmospheric refraction.
- Searches of Skydex, arXiv, INSPIRE, Crossref and OpenAlex included IC 443, IC443, G189.1+3.0, optical filaments, proper motion, expansion and plate comparisons. One OpenAlex title query yielded 228 records. Additional identifier variants hit rate limits. Older works can lack abstracts and indexing. We found prior radial-velocity and shock-layer studies. We make no priority claim for an optical proper-motion measurement.
