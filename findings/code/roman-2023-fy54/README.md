# A candidate recovery of 2023 FY54 in Roman program 1020

We found a separate sequence on detector WFI17 when we tried to answer [Aleks Keda’s question about SH-R1020-012](https://skydex.org/roman-1020-kbo-candidates). The six astrometric measurements in this report cover one night. If the body is 2023 FY54, its earlier optical arc and this night together distinguish two very different orbits. [The second orbit analysis](dynamical/README.md) explains the test of the principal eccentricity-type 11:3 resonance with Neptune.

The Minor Planet Center credits the initial reported observation to Maunakea. This is a proposed identification of an already designated body. We have neither submitted positions to the MPC nor established priority for the identification. A separate observing night remains the most useful test.

## Reproduce the main checks without a telescope archive

Download this directory including all subdirectories. Work in a clean copy, from the directory that contains this README. The first command reads the supplied pixels and fits the two parts of each ramp. The next two commands generate the display frames and rerun the catalog controls. The final command fits two alternative sets of astrometry with an independent orbit program and a compact planetary ephemeris.

```bash
python -m pip install numpy pandas scipy astropy pillow pyarrow requests
python verify.py
python display.py newly_rendered
python translations.py offline
(cd dynamical && python check.py)
```

The numerical replay uses Python 3.12. To repeat the integrations and profile calculations, follow [dynamical/README.md](dynamical/README.md). In particular, `python check.py --profile` from that directory repeats the comparisons at fixed semimajor axes. The two orbit calculations share the measured directions. Agreement is a numerical check only.

* `observations.csv` is the complete orbit input. The first six rows are MPC OBS80 records, followed by six Roman PSF catalog positions. RA and declination are degrees in ICRS. UTC and t are reception MJDs in UTC and TDB respectively. The observer columns ox, oy and oz are barycentric ICRS coordinates in au. Site 289 is used as an internal label for Roman. The observer vectors set the geometry. The catalog mAB values are estimates from PSF fluxes. A stationary PSF can underestimate moving-source flux. Empty Roman-only columns on ground rows are intentional.
* `predictions/frozen.csv` contains seven advance model positions. `predictions/observed.csv` records the three nearest catalog entries per exposure including distant misses. Only the nearest entry within 0.12″ enters the joint orbit. F213 fails this test by a wide margin. The seventh, fainter signal in forced photometry never enters the nominal orbit.
* `pixel/` contains detector measurements, optical profile coefficients and the paired increments of detector signal. `stamps/` contains six calibrated 137 × 137 cutouts at native sampling with their astrometric transforms. The sky coordinates in `pixel/field-positions.csv` are offsets in microarcseconds about the frozen F129 position, rounded for storage. The code column runs from zero in F213 through six in F087 in observation order. This precision does not describe the measurement errors.
* The small related text tables are grouped under `tables/`. Each header gives a path, byte count and SHA256 digest. `python expand.py`, also called by the numerical and display scripts, checks them and writes them in place without replacing existing files. Inputs are in `inputs.txt`, early search decisions in `pilot.txt`, orbit residuals in `residuals.txt`, and controls in `tests.txt`, `catalogs.txt` and `other-nights.txt`. The forecast digest refers to the original working versions of two programs whose paths were subsequently made portable. The offline checks verify the saved forecasts, training fit and selection note directly. The log is an internal record of order, with no claim of external preregistration.

## How the point was found

The [MPC record](https://minorplanetcenter.net/db_search/show_object?object_id=2023+FY54) lists two detections on 21 March 2023 at Maunakea and four from Las Campanas between May 2023 and March 2024. All six appear in MPS 2157312. The observations give an excellent sky-plane direction, but several plausible line-of-sight velocities. We constrained the heliocentric radial component at MJD 61200 TDB in steps of 0.2 km/s and refit the remaining five coordinates. The bound solutions project along a narrow band about a thousand arcseconds long at the Roman epoch. The nominal ground fit alone misses the recovered source by about 53″. Its major-axis uncertainty is about 173″ under the standard weights.

1. We selected positive-flux Roman catalog entries with finite PSF coordinates and positive flux uncertainties in a broad strip from −300″ to +915″ east of the reference near RA 156.72933°, declination +9.65675°, within 8″ in declination of the curve. The first search covered F213, F062, F106 and F129 where the detector centerline intersected the search. Nearby rows were included so groups straddling the boundary were retained. Coverage and limiting depth vary along the strip. This was a targeted search, with no survey completeness claim.
2. We subtracted the predicted motion across the field and grouped positions with a 0.15″ radius. We chose an isolated pointlike F106 and F129 pair in the partial catalogs at a separation in time of 0.399 h, just below the preferred 0.4 h. As the other early catalogs arrived, F062 also matched. It was already seen before validation. Only F106 and F129 plus the six MPC points determined the predictions. The pair was selected after examining many early groups.
3. The rule was at least two detections within 0.12″ in the three remaining filters without a comparable source fixed on the sky. F158, F184 and F087 all match within 0.015″. The acquisition order appears in `receipts/catalogues.csv`. The three are separate exposures from one visit on one detector. They validate the extrapolation of the track over hours. By themselves they cannot establish its identity over years.
4. In the complete early sample, two forward groups spanned three filters. Only this one was both isolated and pointlike. None of 16 displaced strips had an isolated, pointlike three-filter group with position RMS ≤10 mas and minimum catalog S/N ≥7. The tightened quality cuts are diagnostic, set after inspecting the target. At 0.12″, a second test of the measured track across the same detector gave two pilot-pair matches at 196,117 common translations and four at 2,859 real F106 detections. None passed even the two-of-three validation test. A fixed-sky search finds 45 six-filter coincidences in the translation grid, as expected for stars and galaxies. Controls overlap, and selection in the original search was more complex. These counts are neither independent trials nor a false-association probability for a real foreground mover.

## What is in the detector pixels

The observations come from [MAST Roman WFI](https://mast.stsci.edu/search/roman_wfi/), program 1020, CAR-168 Backgrounds, investigator Thomas Barclay, NASA and STScI. On 24 October 2026 only the second dither on WFI17 contains the target according to detector footprints. We queried a series of overlapping cones along the predicted May to December sky path, padded by 3′ for spacecraft parallax. The search returned 1,022 distinct products, all from this visit. Seven of the 462 rows with detector names cover the direction. The nearest miss is 8.27″ outside its footprint. This check is limited to the available metadata and public release.

A sixth-order polynomial from field PSF sky positions to detector coordinates maps the frozen positions onto native pixels. We withheld one row in five and found below 0.0001 pixel 99th-percentile interpolation error in each filter. That measures self-consistency of the transform within a catalog, not absolute astrometric accuracy. The displays are 6.2″ squares, north up and east left. We subtracted the median, smoothed by a Gaussian of σ = 0.7 native pixel, estimated a robust noise scale, resampled and applied a shared asinh stretch. The color scale shows brightness in the named filter. The crosshairs show predictions.

We interpolated the public [Roman CRDS](https://roman-crds.stsci.edu/) effective point-spread function at the detector position. The primary calibrated fit uses unflagged samples within 4.1 native pixels, a local sky plane and an integration along the forecast motion. A three-pass fit estimates source shot variance assuming 1.7 electrons per DN. Nearby sky scatter provides the noise floor. We tested the read weights, spectrum, mask, background, extraction radius, circular aperture and total raw count change. The six astrometric detections have S/N 7.87–13.86 in calibrated pixels and 5.38–13.49 using the first and final raw reads. These ratios depend on the assumed noise model. Artificial sources added near the track recover median incremental flux ratios 1.00–1.01 with 252–256 of 256 above a fitted S/N of five in each of the six bands. We did not inject objects into the upstream catalog pipeline.

No detector jump is flagged in the fitted cores. Earlier illumination at the same detector coordinates has absolute aperture S/N below 2.1. At the other six sky positions in each of seven filters the maximum absolute fitted S/N is 2.57 in 42 checks. These displacements include neighboring points only 0.68″ apart. In F213 the catalog’s closest object is an extended source 2.86″ away. The advance position has forced S/N 4.26 in the calibrated product and 3.68 using raw endpoints. We exclude it from both primary tests.

### Motion during individual exposures

For each filter there are 97 reads grouped into 15 stored averages. Let A and B be the first and last, and C the mean of the two central groups covering reads 37–60. We fit separate stationary PSFs plus tilted backgrounds to C − A and B − C, with translation free in both detector directions up to ±1.5 pixel. The middle reads appear in both differences. Each effective time comes from the weighted center of the 96 consecutive charge intervals, including how often that interval contributes to C. This puts the centroids 148.64 s apart. No fitted target reaches a positional bound.

Subtracting the median displacement of 14–30 neighboring point sources per filter yields an average shift 0.6978 pixel along the track, −0.0104 pixel across it. The mean calculated from the predicted speed and the read response is 0.6412 pixel. All six shifts have the predicted sign. Position differences use detector coordinates with projections parallel and perpendicular to the predicted detector velocity. The F213 measurement is tabulated separately. The table of optical profiles contains local cubic spline coefficients, including the support needed for the allowed shifts.

We painted stationary, forward and reversed sources into the paired increments at the same 256 off-source locations per filter. The injections use Poisson counts in 96 time bins with the actual group averages, 0.04 pixel placement jitter and representative brightnesses in each band. A trial averages one position per band. None of the stationary or reversed trials achieved the observed mean along the track. Eighty forward trials did. The trial numbers are diagnostics. Real field noise is present, but the injection and recovery PSFs share a model and the same physical exposures also generated the catalog.

## Identity and dynamics

* Our test started from [Keda’s Roman track list](https://github.com/macrogrants/skydex/tree/main/findings/code/roman-1020-kbo-candidates), particularly his unresolved question about SH-R1020-012. We used exposure timings from [P. M. Cao, Anna Cao and Alex Cao](https://skydex.org/roman-1020-kbo-candidates/followups/second-epoch-search) and verified them against the WFI metadata. For every Keda track 006–020 in this field and for the new track we tried five initial radial velocities. The new track alone passes the 0.35″ ground and 0.06″ Roman per-coordinate RMS cuts with a maximum ground separation below 1″ and e < 1. The SH-R1020-012 solution has 209.86″ per ground coordinate, about 297″ radial RMS, even allowing a hyperbola. Its WFI07 detection at the same exposure time as our WFI17 F062 measurement is spatially separate. This result addresses identity only.
* The control (131696) 2001 XT254 links to Keda’s SH-R1020-006 with 139 optical and 14 Roman measurements, 0.180″ and 0.017″ RMS per coordinate. The 561 Keda detections on 24–25 October and 285 entries in [Hrishikesh Waikar’s program 1020 catalog](https://doi.org/10.5281/zenodo.25168951) all lie at least 419″ from our track at their individual times. Waikar had already discussed the uncertainty of FY54. At the Roman epoch the new track moves +1.587″/h east and −0.603″/h north. Its velocity is within 0.003″/h of a point on the bound ground-only grid. The comparison is descriptive. A closer analog among unrelated objects outside these two lists is possible.
* The six prior positions are public [MPC](https://data.minorplanetcenter.net/api/get-obs) measurements. We used the MPC station parallax factors, [JPL DE440s](https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp), terrestrial orientation from Astropy and 30-minute [Horizons](https://ssd.jpl.nasa.gov/horizons/) barycentric ICRF vectors for Roman (−211). MPC code 289 identifies the spacecraft. At the Roman epoch the WFI definitive vectors differ from the Horizons positions by 116.3 km, at most 0.0028″ at this distance. In separate refits we used these header vectors, shifted the time by one read (3.16247 s) either way, or replaced the PSF catalog centroids by the calibrated or raw pixel fits. The largest change in heliocentric semimajor axis was below 0.00053 au.

We integrated the Sun and eight planetary systems as Newtonian perturbers and iterated one-way light time. Our initial epoch is MJD 61200 TDB. At this epoch the fitted barycentric semimajor axis is 63.9270 au and the heliocentric one used in the viewer is 64.4364 au. The difference reflects the Sun’s motion about the Solar System barycenter. These are osculating elements, distinct from the 58.75 au instantaneous heliocentric distance during the Roman observations. In the second fit the barycentric axis at MJD 60400 TDB is 63.9270 au, e = 0.43145, q = 36.345 au and i = 4.703°. The orbital period implied by this solution is about 511 years.

The standard model adopts independent 0.21″ and 0.025″ errors per coordinate for ground and Roman positions. The fit gives χ² = 3.34 for 18 degrees of freedom. We do not scale formal errors downward. With the ground positions and F129 alone, the largest separation at the other five Roman catalog positions is 0.0153″. This is a consistency test using already selected detections. The nominal ground-only orbit and the joint orbit are both compatible with the old data. The fixed-axis fits and the sensitivity to shared errors and the March 2023 night are quantified in the [dynamical supplement](dynamical/README.md).

**Where to look next.** At 00:00 UTC on 20 February 2027, the nominal geocentric astrometric direction is RA 156.275560°, declination +9.852086°. The standard projected uncertainty is 0.331″ × 0.015″, position angle 111.5° east of north. For each solution separately, we optimized a displacement along its forecast major axis at Δχ² = 1, reoptimizing the remaining state components. The full projected width of the interval shrinks from 333.53″ before Roman to 0.662″ with Roman. With 0.35″ ground and 0.05″ Roman random errors plus 0.15″ ground night, 0.10″ ground station and 0.10″ Roman common errors, the corresponding **bound-orbit** widths are 587.67″ and 1.356″. These are formal model comparisons. Use a topocentric prediction for an actual telescope. The forecast table includes other dates.

## Search for aliases and earlier nights

The following checks used public material on 29 December 2026. They reduce confusion with cataloged tracks without eliminating an unrelated, uncataloged TNO. Coverage of previous searches, unpublished submissions and unindexed reports is incomplete.

* IMCCE [SkyBoT](https://ssp.imcce.fr/webservices/skybot/) labeled FY54 resonant at 11:3 and [SsODNet](https://ssp.imcce.fr/webservices/ssodnet/api/ssocard/2023_FY54) labeled it SDO. The two labels are neither independent orbit measurements nor a secure classification. We explicitly tested the former interpretation. The [JPL Small-Body Database](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html#/?sstr=2023%20FY54) and MPC records used only the six older positions. Searches on the designation and variants K23F54Y, 2023FY54 and s223932 included the Skydex archive, arXiv, OpenAlex and Zenodo. The public prior Roman work listed above is the basis for this search.
* We propagated all 1,604,127 readable [MPCORB](https://minorplanetcenter.net/iau/MPCORB/MPCORB.DAT.gz) nominal orbits to the F129 time using two-body motion, one-way light time and the Roman observer. We retained objects within 600″, widened to 2° for aphelia over 12 au, and applied a planetary propagation check to nearby entries at the common element epoch. Only FY54 was within 600″ and 0.5″/h of the new source. The nominal corrected offset is 51.92″ and the rate differs by 0.010″/h. High-uncertainty catalog orbits can fall outside the tested region.
* We searched the [MPC isolated tracklet file](https://minorplanetcenter.net/iau/ITF/itf.txt.gz) and [Federico M. Giorgi’s Table S5](https://doi.org/10.5281/zenodo.25157200), CC BY 4.0. The comparison uses a geocentric ephemeris, loose orbit covariance and 1″ added in quadrature. Of 8,926,785 ITF rows, 56,025 were outside the 1990–2026 optical screen by date or type. The RA cut covered 05h through 11h and one preselected row did not parse. The smallest normalized displacement is 25.75. None of the 30,267 Giorgi positions fall near the prediction. Results for that comparison are a derived subset with residuals. A separate check of 14,679 observations in 779 Skydex PSV files, including Gioele Cerati’s track lists, found nothing within the larger of 180″ and ten projected major-axis errors. The nearest was 9,417″ away.
* We sought earlier imaging without using it to adjust the nominal orbit. Ten 60 s VST OmegaCAM r exposures on 16 February 2020, ESO 0104.B-0081(A), give 477 ± 162 nJy at the prediction. Eleven of 524 translated positions score at least as high. Optimizing gives S/N 4.91, but 71 controls reach that level and a stationary fit gives 4.74. These raw CCD tests use Gaia DR3 stars, an empirical PSF and PS1 DR2 photometry, without a full flat-field reduction. The DECam i-band nightly fixed-position scores are 2.34 on 5 February 2018, 2.77 on 14 February 2020 and 0.25 on 3 February 2021. A supplementary z-band night on 5 March 2017 gives 1.20. No earlier night met the recovery requirements. Those results are retained for transparency. The DECam tables give the independent measurements and controls only. The VST analysis can be rerun from raw pixels.

## Optional archive reconstruction

Use a separate clean copy. Regenerating upstream tables can overwrite the saved analysis or change insignificant digits when ephemerides or numerical libraries differ. The frozen references are in the distributed copy. Start with the offline packages above plus `jplephem` and the system library `liblz4.so.1`. These commands use one process. Expect hundreds of MB of transfers and temporary data. Archive access is only needed to regenerate the large source tables, detector reads or extra-night tests. Honor service errors and rate limits. The scripts stop on repeated failures.

1. Run `python expand.py` first. Put DE440s at `external/de440s.bsp` or set the DE440 environment variable. The two small Horizons vector tables, observation records and observatory factors expand under `origin/`. The query parameters are in `origin/requests.json`. The exact source products and byte ranges for the Roman data and the optical reference profiles appear under `receipts/`.
2. The following commands rebuild the velocity scan, search only the early catalogs, and regenerate the pair prediction. The pair indices in `predict.py` refer to the partial sample `pilot-early.csv` supplied with the report. The complete early sample has a different row order. `acquisition.py late` then downloads the final three catalog products. Future pipeline changes can affect selection and sky coordinates.

```bash
python corridor.py
python acquisition.py pilot
python strip.py
python predict.py
python acquisition.py late
python predict.py open
python translations.py lanes detector
python joint.py
python elements.py
python orbit_profile.py
python alternatives.py
```

3. To reproduce only the detector work from the supplied forecasts, `python acquisition.py target` fetches the seven required source catalogs. The detector downloads use verified HTTP byte ranges and check the ASDF block layout. The photometric reconstruction uses the profiles in the indicated CRDS mapping. The final VST and Roman searches below are optional. The imaging steps require local sky products and no DE kernel, except for the orbit checks in `timing.py`.

```bash
python acquisition.py psf
python pixels.py head sci dq jump prior
python endpoint.py
python rawmotion_fetch.py
python wfi_target.py
python pixel_controls.py controls stars inject
python within_exposure.py measure inject
python miniatures.py
python timing.py
python display.py newly_rendered
```

4. To repeat the catalog comparisons, store the MPCORB and ITF downloads, Giorgi’s [CSV](https://zenodo.org/records/25157200/files/Table_S5_linked_detections.csv?download=1) and Waikar’s [ZIP](https://zenodo.org/records/25168952/files/roman-1020-moving-bodies-v1.0.zip?download=1) as shown below, or use the environment variables in `match_ext.py`. The MPC files are updated routinely. A local Skydex checkout at `external/skydex` or the SKYDEX path supplies the PSV files. The exact table names and hashes are in `reviews/astrometry-list.csv` and the acquisition receipts.

| File | SHA256 in the comparison |
| --- | --- |
| external/MPCORB.DAT.gz | 97617ddcdbe342f560455222ef79e6be95d72acd2af8636c873cd00dab175e43 |
| external/itf.gz | 59a594625b7d99d0c06bea74bc04c1d1d63b536bef3cec1fa90402edf03e1692 |
| external/Table_S5_linked_detections.csv | 1bf9fbdf41860dc02349d71c9038bda9ea13cc8faf66d40878d4507e0ee7f3cd |
| reviews/roman-1020-moving-bodies-v1.0.zip | cdd6db3d0ef6a86920d73ea968a178f15419476ff4fef67696976d50843cea2e |

```bash
python match_ext.py roman mpc itf
python ratecheck.py
python associations.py
python wfi_visits.py
python wfi_geometry.py
```

5. The VST check uses the frozen sky and detector directions in `omega/frozen.csv`. The source files are public from ESO. Coordinates near RA 150.89°, declination +11.38° were calibrated against the supplied subsets of VizieR I/355/gaiadr3 and MAST Pan-STARRS DR2 mean photometry. The raw images include both a static alternative and control positions. The extraction reports translated-track ranks and the fixed and optimized scores. Use a system with POSIX file locks for this step.

```bash
python omega_source.py
python omega_cache.py
python omega_zp.py
python omega_measure.py
```

The attribution for all Skydex data remains with the authors of the linked entries. Waikar and Giorgi’s catalogs are used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The WFI images are real public detector measurements. Models and simulated sources enter only the fitting and sensitivity tests. The supplementary DECam data come from the NOIRLab Astro Data Archive, with program and archive filenames in `decam/metadata.csv`. The calculations use NumPy, SciPy, Astropy, pandas, JPL ephemerides, REBOUND and WHFast.
