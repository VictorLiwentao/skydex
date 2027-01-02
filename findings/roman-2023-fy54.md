---
id: roman-2023-fy54
name: Roman images challenge 2023 FY54’s proposed 11:3 resonance with Neptune
short_description: Six images could extend this trans-Neptunian object’s observed arc from 353 to 1,313 days.
claim: Six Roman detections on 24 October 2026 are a candidate recovery of 2023 FY54, separate from SH-R1020-012. If the link holds, the barycentric
  semimajor axis is 63.93 au and the principal 11:3 resonant angle circulates in all 52 joint orbit tests.
claim_type: recovery
kind: trans-Neptunian object
status: candidate
uat:
- Trans-Neptunian objects
- Astrometry
moving: true
discoverer: Wentao Li (@VictorLiwentao), Samir Mohammad (@eidolon3), Mithil Salunkhe (@mithils3)
github:
- VictorLiwentao
- eidolon3
- mithils3
discovered_date: '2026-12-29'
viewer: solar-orbit
identifiers:
- 2023 FY54
- K23F54Y
coords:
  ra_deg: 156.7422070183
  dec_deg: 9.6523360096
  epoch_mjd: 61337.5378310532
images:
  cutouts:
  - src: findings/assets/roman-2023-fy54/f062.webp
    label: Roman F062 · 24 Oct 2026 · 12:06:32 UTC
    crosshair:
    - 0.75649
    - 0.40222
  - src: findings/assets/roman-2023-fy54/f106.webp
    label: Roman F106 · 24 Oct 2026 · 12:30:30 UTC
    crosshair:
    - 0.65424
    - 0.4412
  - src: findings/assets/roman-2023-fy54/f129.webp
    label: Roman F129 · 24 Oct 2026 · 12:54:28 UTC
    crosshair:
    - 0.55203
    - 0.48016
  - src: findings/assets/roman-2023-fy54/f158.webp
    label: Roman F158 · 24 Oct 2026 · 13:18:45 UTC
    crosshair:
    - 0.44853
    - 0.51962
  - src: findings/assets/roman-2023-fy54/f184.webp
    label: Roman F184 · 24 Oct 2026 · 13:42:36 UTC
    crosshair:
    - 0.34684
    - 0.55839
  - src: findings/assets/roman-2023-fy54/f087.webp
    label: Roman F087 · 24 Oct 2026 · 14:07:15 UTC
    crosshair:
    - 0.24186
    - 0.59841
  fov_arcsec: 6.2
  scale_label: 6.2″ field
viewer_data:
  el:
    a: 64.4363676771
    e: 0.43360162677
    i: 4.69644667598
    node: 154.83568463246
    peri: 254.65109360702
    M0: 53.68106024263
    n: 0.00190549361
    epoch: 2461200.5
  obs_jd:
  - 2460024.73799
  - 2460024.93473
  - 2460080.47864
  - 2460083.48344
  - 2460376.73577
  - 2460377.72684
  - 2461338.004542419
  - 2461338.02118809
  - 2461338.037831053
  - 2461338.054690833
  - 2461338.071261528
  - 2461338.088374271
summary_rows:
- label: Roman visit
  value: 24 October 2026
- label: Distance from Sun
  value: 58.75 au
- label: Observed arc
  value: 353 to 1,313 days
- label: Barycentric orbit
  value: a = 63.93 ± 0.09 au (formal)
credit:
  observed_by: Maunakea and Las Campanas Observatory (MPS 2157312). NASA Nancy Grace Roman Space Telescope, WFI, program 1020, CAR-168 Backgrounds,
    investigator Thomas Barclay, STScI.
  measured_by: Wentao Li, Samir Mohammad and Mithil Salunkhe using public WFI images and catalogs. Aleks Keda posed the identification question.
    P. M. Cao, Anna Cao and Alex Cao supplied published exposure timings.
  found_by: Wentao Li, Samir Mohammad and Mithil Salunkhe, with AI assistance from GPT-6.3 Astra (OpenAI).
data:
  survey: Roman WFI and MPC
  release: Public MAST Roman program 1020 detector reads, calibrated exposures and source catalogs. MPC optical astrometry for 2023 FY54 through
    March 2024.
  usage_rules: Public archival data. Derived measurements and small cutouts are included with source credits.
known_check:
  date: '2026-12-29'
  sources:
  - MPC observations, MPCORB, isolated tracklets and JPL SBDB for 2023 FY54 (K23F54Y)
  - IMCCE SkyBoT and SsODNet, JPL Horizons and MAST Roman public footprints
  - Aleks Keda and follow-ups at https://skydex.org/roman-1020-kbo-candidates
  - Hrishikesh Waikar, Roman 1020 catalog at https://doi.org/10.5281/zenodo.25168952
  - Federico M. Giorgi, Table S5 at https://doi.org/10.5281/zenodo.25157200
  - Skydex reports and ADES tables including Gioele Cerati’s tracks, arXiv, OpenAlex and Zenodo
  result: FY54 is a known body first reported from Maunakea in 2023. Only its nominal MPCORB orbit met both the 600″ and 0.5″/h cuts. The proximity
    checker flags Keda’s batch and an unrelated K2 stellar transit report. The closest Keda position is 420″ away, and SH-R1020-012 cannot fit
    the earlier observations. We found no prior identification of this WFI17 track in the cited catalogs. Unpublished and unindexed work may exist.
    We claim no priority.
reported_to: not yet
reproduce:
  command: python verify.py
  data_inputs: Run from the attached directory. The offline replay uses public detector measurements and source positions. See the two README
    files for the orbit fit, integrations and full archive reconstruction.
  files:
  - path: findings/code/roman-2023-fy54/README.md
    label: Methods, data sources, caveats and reproduction
  - path: findings/code/roman-2023-fy54/observations.csv
    label: All twelve astrometric measurements and observer vectors
  - path: findings/code/roman-2023-fy54/verify.py
    label: Refit the Roman detector data and verify the reported comparisons
  - path: findings/code/roman-2023-fy54/dynamical/README.md
    label: Dynamics, integrations and uncertainty tests
  - path: findings/code/roman-2023-fy54/dynamical/check.py
    label: Independent orbit fit, profile and resonance integration
  - path: findings/code/roman-2023-fy54/dynamical/angles.csv
    label: Measured angular ranges over 100,000 and 10 million years
  - path: findings/code/roman-2023-fy54/dynamical/sensitivity.csv
    label: Shared errors, timing, filters and omitted nights
  - path: findings/code/roman-2023-fy54/dynamical/profile.csv
    label: Independent fixed-axis likelihood tests
  - path: findings/code/roman-2023-fy54/dynamical/points.csv
    label: Measured positions including the alternative SH-R1020-012
  - path: findings/code/roman-2023-fy54/dynamical/ephemeris.csv
    label: Planetary positions for the offline fit
  - path: findings/code/roman-2023-fy54/dynamical/bodies.csv
    label: Mass parameters and initial states
  - path: findings/code/roman-2023-fy54/dynamical/states.csv
    label: Starting states for integrations
  - path: findings/code/roman-2023-fy54/dynamical/refits.csv
    label: Independent reconstructed orbit states
  - path: findings/code/roman-2023-fy54/dynamics/best-assignments.csv
    label: All fifteen competing Roman tracks and the new association
  - path: findings/code/roman-2023-fy54/dynamics/forecasts.csv
    label: Geocentric predictions and formal error axes
  - path: findings/code/roman-2023-fy54/dynamics/profile.csv
    label: Nonlinear bounds for 20 February 2027
  - path: findings/code/roman-2023-fy54/dynamics/checks.csv
    label: Header vectors, read timing, raw centroids and filter holdouts
  - path: findings/code/roman-2023-fy54/dynamics/elements.csv
    label: Heliocentric and barycentric elements at JD 2461200.5
  - path: findings/code/roman-2023-fy54/predictions/frozen.csv
    label: Advance positions from the pilot pair and prior observations
  - path: findings/code/roman-2023-fy54/predictions/observed.csv
    label: Nearest three catalog entries for every predicted position
  - path: findings/code/roman-2023-fy54/pixel/increment-motion.csv
    label: Motion during each individual Roman exposure
  - path: findings/code/roman-2023-fy54/pixel/forced.csv
    label: Calibrated and raw fluxes with alternative extractions
  - path: findings/code/roman-2023-fy54/pixel/translation-tests.csv
    label: Shifted, stationary and reversed catalog controls
  - path: findings/code/roman-2023-fy54/pixel/increment-cores.csv
    label: Sky-subtracted first and second increment pixels
  - path: findings/code/roman-2023-fy54/pixel/increment-stars.csv
    label: Point-source controls on the same detector
  - path: findings/code/roman-2023-fy54/pixel/increment-adds.csv
    label: Forward, stationary and reversed injection measurements
  - path: findings/code/roman-2023-fy54/pixel/optics.csv
    label: Local spline coefficients for independent detector fits
  - path: findings/code/roman-2023-fy54/pixel/profiles.csv
    label: Flux profile data and masks on native pixels
  - path: findings/code/roman-2023-fy54/pixel/coordinates.csv
    label: Pixel directions, scale, PSF and local plate checks
  - path: findings/code/roman-2023-fy54/pixel/field-positions.csv
    label: Detector catalog offsets for replaying the translations
  - path: findings/code/roman-2023-fy54/frames/sequence.csv
    label: Frame centers, sky scales, display parameters and crosshairs
  - path: findings/code/roman-2023-fy54/stamps/plates.csv
    label: Astrometric transforms used for the cutouts
  - path: findings/code/roman-2023-fy54/display.py
    label: Redraw the six registered Roman frames offline
  - path: findings/code/roman-2023-fy54/corridor.csv
    label: Bound and unbound solutions along the ground orbit grid
  - path: findings/code/roman-2023-fy54/gm.csv
    label: Mass parameters and reference states in au and days
  - path: findings/code/roman-2023-fy54/omega/frozen.csv
    label: Ten predicted VST positions on 16 February 2020
  - path: findings/code/roman-2023-fy54/omega/tests.csv
    label: VST photometry, fixed positions and translated trials
  - path: findings/code/roman-2023-fy54/receipts/catalogues.csv
    label: MAST catalog products and retrieval order
  - path: findings/code/roman-2023-fy54/receipts/WFI.csv
    label: MAST byte ranges and product digests
  - path: findings/code/roman-2023-fy54/receipts/PSF.csv
    label: CRDS profiles and digests
  - path: findings/code/roman-2023-fy54/reviews/known-corrected.csv
    label: Nearby MPCORB directions and velocity mismatches
  - path: findings/code/roman-2023-fy54/tables/inputs.txt
    label: Observations, MPC and JPL inputs and public Roman track lists
  - path: findings/code/roman-2023-fy54/tables/pilot.txt
    label: Initial notes, partial training catalog and timing of tests
  - path: findings/code/roman-2023-fy54/tables/residuals.txt
    label: All assignment fits, control, residuals and covariance matrices
  - path: findings/code/roman-2023-fy54/tables/tests.txt
    label: Artificial sources, apertures, field stars and fixed positions
  - path: findings/code/roman-2023-fy54/tables/catalogs.txt
    label: Sky and velocity comparisons, including other public astrometry
  - path: findings/code/roman-2023-fy54/tables/other-nights.txt
    label: VST, DECam, service queries and comparison metadata
  - path: findings/code/roman-2023-fy54/expand.py
    label: Verify and expand grouped text tables
  - path: findings/code/roman-2023-fy54/acquisition.py
    label: Download the exact public catalog and PSF selection
  - path: findings/code/roman-2023-fy54/alternatives.py
    label: Test competing assignments and the known control
  - path: findings/code/roman-2023-fy54/archivevisits.py
    label: Predict positions for archive searches
  - path: findings/code/roman-2023-fy54/associations.py
    label: Cross-check public Skydex ADES tables
  - path: findings/code/roman-2023-fy54/corridor.py
    label: Fit the family of ground-only trajectories
  - path: findings/code/roman-2023-fy54/cover.py
    label: Acquire MAST WFI catalogs and estimate footprints
  - path: findings/code/roman-2023-fy54/elements.py
    label: Convert fitted states to osculating elements
  - path: findings/code/roman-2023-fy54/endpoint.py
    label: Extract the first and last detector reads
  - path: findings/code/roman-2023-fy54/fit.py
    label: Variational equations, light time and station positions
  - path: findings/code/roman-2023-fy54/groundsearch.py
    label: Archive retrieval with receipts
  - path: findings/code/roman-2023-fy54/imgfile.py
    label: Read compressed Roman detector strips
  - path: findings/code/roman-2023-fy54/joint.py
    label: Fit the twelve positions and project future errors
  - path: findings/code/roman-2023-fy54/jump.py
    label: Decode per-read detector flags
  - path: findings/code/roman-2023-fy54/match_ext.py
    label: Check MPCORB, isolated tracklets and other TNO lists
  - path: findings/code/roman-2023-fy54/miniatures.py
    label: Build portable detector samples for offline replay
  - path: findings/code/roman-2023-fy54/omega_ast.py
    label: Calibrate VST against Gaia
  - path: findings/code/roman-2023-fy54/omega_cache.py
    label: Estimate field PSFs and WCS corrections for VST
  - path: findings/code/roman-2023-fy54/omega_measure.py
    label: Measure VST flux and trial ranks
  - path: findings/code/roman-2023-fy54/omega_source.py
    label: Retrieve ESO OmegaCAM CCDs
  - path: findings/code/roman-2023-fy54/omega_zp.py
    label: Calibrate OmegaCAM photometry against PS1
  - path: findings/code/roman-2023-fy54/orbit_profile.py
    label: Optimize the nonlinear forecast intervals
  - path: findings/code/roman-2023-fy54/pixel_controls.py
    label: Check detector persistence, sky backgrounds and completeness
  - path: findings/code/roman-2023-fy54/pixels.py
    label: Extract WFI detector images and masks
  - path: findings/code/roman-2023-fy54/predict.py
    label: Predict without the three validation exposures
  - path: findings/code/roman-2023-fy54/psf_library.py
    label: Retrieve and check reference WFI effective PSFs
  - path: findings/code/roman-2023-fy54/qualitybits.py
    label: Decode Roman quality masks
  - path: findings/code/roman-2023-fy54/ratecheck.py
    label: Compare angular rates with the bound orbital grid
  - path: findings/code/roman-2023-fy54/rawmotion_fetch.py
    label: Extract the three portions of each ramp
  - path: findings/code/roman-2023-fy54/rawstamp.py
    label: Decode the compressed uncalibrated detector blocks
  - path: findings/code/roman-2023-fy54/strip.py
    label: Cluster moving positions along the search strip
  - path: findings/code/roman-2023-fy54/timing.py
    label: Change the observer vectors, times and position estimators
  - path: findings/code/roman-2023-fy54/track.py
    label: Interpolate the public Horizons vectors
  - path: findings/code/roman-2023-fy54/translations.py
    label: Repeat displaced-track, fixed-sky and reversed-rate controls
  - path: findings/code/roman-2023-fy54/wfi_geometry.py
    label: Test the detector footprints at the predicted sky positions
  - path: findings/code/roman-2023-fy54/wfi_target.py
    label: Fit trailed PSFs and measure raw and calibrated positions
  - path: findings/code/roman-2023-fy54/wfi_visits.py
    label: Search MAST for other Roman coverage
  - path: findings/code/roman-2023-fy54/within_exposure.py
    label: Estimate the direction and size of motion inside a single exposure
  - path: findings/code/roman-2023-fy54/stamps/f062.csv
    label: Native Roman F062 detector cutout
  - path: findings/code/roman-2023-fy54/stamps/f106.csv
    label: Native Roman F106 detector cutout
  - path: findings/code/roman-2023-fy54/stamps/f129.csv
    label: Native Roman F129 detector cutout
  - path: findings/code/roman-2023-fy54/stamps/f158.csv
    label: Native Roman F158 detector cutout
  - path: findings/code/roman-2023-fy54/stamps/f184.csv
    label: Native Roman F184 detector cutout
  - path: findings/code/roman-2023-fy54/stamps/f087.csv
    label: Native Roman F087 detector cutout
---

## Plain-language summary

A point of light crossing six Roman telescope images may be 2023 FY54, a small body beyond Neptune last reported in March 2024. If so, its orbit is too short for the proposed rhythm of three trips around the Sun for every eleven Neptune makes.

## Introduction

The [six earlier measurements](https://minorplanetcenter.net/db_search/show_object?object_id=2023+FY54) admit very different orbits, including one that exhibits Neptune’s 11:3 resonance. [Aleks Keda](https://skydex.org/roman-1020-kbo-candidates) asked whether a track called SH-R1020-012 might be FY54. Fitting those ten positions leaves a 297″ root mean square error on the ground observations, so we searched elsewhere in the same field.

## Methods

We varied the unknown radial velocity, refit the ground data and searched along the predicted band in Roman’s 24 October 2026 visit. A pair of detections on detector WFI17 let us predict three unseen exposures, which all contained a source within 0.015″ of the forecast. No six-filter track appeared in 196,117 sky translations or 2,859 trials anchored on other F106 sources.

## Results

The point even moves during each exposure. After correction against field stars, early and late reads differ by 0.70 pixel along the track and −0.01 across it, compared with 0.64 pixel predicted. None of 256 stationary-source injection trials produced as large a mean shift. All six detections and all six earlier positions fit a barycentric semimajor axis of **63.93 ± 0.09 au** under independent errors, with formal uncertainty rising to 0.19 au under a conservative shared-error model. The orbit viewer uses the corresponding heliocentric value of 64.44 au.

## Discussion

In integrations about 10 million years forward and backward, the principal 11:3 resonant angle oscillates over less than 160° for the nominal ground-only orbit but circulates in all 52 joint solutions tested. The association still depends on a single Roman night and the March 2023 pair. Neither VST nor DECam yielded a convincing earlier detection. A new observation near 20 February 2027 could test the identification. At that date the Roman positions narrow the formal search interval along the major axis from 334″ to 0.66″.
