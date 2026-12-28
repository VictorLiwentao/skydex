---
id: gct0394-decam-2014-occultation
parent: gct-archive-407-tnos
title: Two nights in 2014 may extend GCT0394’s observation arc and refine a 2027 occultation forecast
kind: follow-up
author: Wentao Li (@VictorLiwentao)
date: '2026-12-28'
summary: Seven DECam images may extend the observation arc of trans-Neptunian object GCT0394 from 6.19 to 11.20 years. The longer fit moves a possible occultation of a magnitude 9.36 star on 14 June 2027 about five minutes later.
evidence:
- label: Candidate precovery
  value: 8 and 9 May 2014, five usable centroids in seven i-band exposures
- label: Conditional orbit fit
  value: 31 positions over 4,091.78 days, χ² = 72.34 for 56 degrees of freedom
- label: Predicted star
  value: Gaia DR3 4064105283421045760, G = 9.36
- label: Formal uncertainty across the shadow path
  value: 1,093 km with the published positions, 701 km with the two earlier nights
images:
  cutout: findings/followups/gct-archive-407-tnos/assets/gct0394-decam-2014-occultation/blink.webp
  cutout_label: The same 100″ field on 8 and 9 May 2014. Orange ticks mark the candidate in DECam i-band difference images. North is up and east is left. Other bright residuals remain after subtraction.
  crosshair: false
  fov_arcsec: 100.2
  figure: findings/followups/gct-archive-407-tnos/assets/gct0394-decam-2014-occultation/test.webp
  figure_caption: Possible path of the 14 June 2027 shadow. Dashed curves mark one formal cross-track standard deviation for the longer fit. They show uncertainty in the centerline. The shadow itself would be much narrower.
  figures:
  - src: findings/followups/gct-archive-407-tnos/assets/gct0394-decam-2014-occultation/orbit.webp
    caption: Both 2014 differences and the formal sky-plane uncertainty for the two fits. The target moves 69.2″ in 18.98 hours.
reproduce:
  command: python3 -B findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/replay.py
  data_inputs: Published astrometry, control grids, forecast variants and archive identifiers. See the README for the image reduction, JPL DE440s orbit fit and occultation search.
  files:
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/2014i-ast.csv
    label: All seven fits, with quality flags and Gaia corrections
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/README.md
    label: Methods, limitations, sources and reconstruction instructions
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/forecast-tests.csv
    label: Two bright stars and six orbit variants
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/from_images.py
    label: Rebuild the DECam differences and Gaia-calibrated positions
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/gct.csv
    label: Published baseline and fit residuals
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/geometry.py
    label: Earth intersection and error-floor tests
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/initial.json
    label: State and covariance using only the published arc
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/late.csv
    label: 31 fitted positions including both early nights
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/omit.csv
    label: One omitted night per trial
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/passages.csv
    label: Stellar astrometry for the two bright alignments
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/replay.py
    label: Offline numerical checks
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/screening-list.csv
    label: Exploratory list of nighttime alignments
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/2014i-controls.csv
    label: 2014i-controls.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/2014i.csv
    label: 2014i.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/2015VR-ast.csv
    label: 2015VR-ast.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/2015VR-controls.csv
    label: 2015VR-controls.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/2015VR.csv
    label: 2015VR.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/DE440.csv
    label: DE440.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/alternate-controls.csv
    label: alternate-controls.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/alternate.csv
    label: alternate.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/analysis.py
    label: analysis.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/astro4064105283421045760.tsv
    label: astro4064105283421045760.tsv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/astro4064855700115805696.tsv
    label: astro4064855700115805696.tsv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/cfa.jsonl
    label: cfa.jsonl
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/chip-manifest.jsonl
    label: chip-manifest.jsonl
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/cross.csv
    label: cross.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/detect.py
    label: detect.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/displace.csv
    label: displace.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/drold0.csv
    label: drold0.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/dyn0.25-1000000.csv
    label: dyn0.25-1000000.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/dyn0.25-10000000.csv
    label: dyn0.25-10000000.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/dyn0.25-10000000angles.csv
    label: dyn0.25-10000000angles.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/dyn0.25-1000000angles.csv
    label: dyn0.25-1000000angles.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/dyn0.5-1000000.csv
    label: dyn0.5-1000000.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/dyn0.5-10000000.csv
    label: dyn0.5-10000000.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/dyn0.5-10000000angles.csv
    label: dyn0.5-10000000angles.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/dyn0.5-1000000angles.csv
    label: dyn0.5-1000000angles.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/dynamics.py
    label: dynamics.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/early-scan.csv
    label: early-scan.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/encounters.py
    label: encounters.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/engine.cpp
    label: engine.cpp
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/figures.py
    label: figures.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/flex.py
    label: flex.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/fullscan.py
    label: fullscan.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/gaia_cfa.py
    label: gaia_cfa.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/geom.py
    label: geom.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/gm.csv
    label: gm.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/image.cpp
    label: image.cpp
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/independent.py
    label: independent.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/initial.py
    label: initial.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/integration.csv
    label: integration.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/jackknife.py
    label: jackknife.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/obscodes.txt
    label: obscodes.txt
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/our2025.csv
    label: our2025.csv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/protocol.txt
    label: protocol.txt
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/references.jsonl
    label: references.jsonl
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/refit.py
    label: refit.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/screen.py
    label: screen.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/sensitivity.py
    label: sensitivity.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/shortlist.py
    label: shortlist.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/sky.py
    label: sky.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/solar.py
    label: solar.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/sources.jsonl
    label: sources.jsonl
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/tmass4064105283421045760.tsv
    label: tmass4064105283421045760.tsv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/tmass4064855700115805696.tsv
    label: tmass4064855700115805696.tsv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/track.py
    label: track.py
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/trajectory.cpp
    label: trajectory.cpp
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/tyc4064105283421045760.tsv
    label: tyc4064105283421045760.tsv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/tyc4064855700115805696.tsv
    label: tyc4064855700115805696.tsv
  - path: findings/followups/gct-archive-407-tnos/code/gct0394-decam-2014-occultation/uncertainty.csv
    label: uncertainty.csv
---

## A bright star behind a distant object

On **14 June 2027**, the trans-Neptunian object GCT0394 could briefly hide a bright star. Both the published positions and the proposed longer arc put the nominal shadow on Earth. Adding the two early nights shifts the predicted time of closest approach to Earth’s center by **4 minutes 41 seconds** and moves the nominal path north over the South Pacific.

| Orbit input | Closest approach, UTC | Formal timing error | Formal cross-track error |
| --- | --- | --- | --- |
| Published positions | 10:16:32 | 236 s | 1,093 km |
| Add two nights in 2014 | 10:21:13 | 72 s | 701 km |
| Increase the assumed position errors | 10:21:01 | 107 s | 1,021 km |

These are geocentric predictions. The formal errors exclude stellar covariance and other systematics. Even 701 km is several times the estimated diameter of 120–208 km. New astrometry is essential before choosing observing sites.

## How we tested the earlier images

Gioele Cerati [reported GCT0394](https://arxiv.org/abs/2611.14330) on 21 nights from May 2019 to July 2025. A search of DECam field N52 recovered the object, and matching the published positions established its identity. We used only Cerati’s 29 positions to predict its location in seven 70-second Blanco DECam images from the DANCe survey (2014A-0035, Bouy, NOIRLab).

All seven differences were positive at the predicted positions. Among 616 displaced tracks, one matched or exceeded the absolute central score and none reached the matched-filter score. Changing the reference images gave zero exceedances in both tests. The two nights share reference images, and the controls are correlated.

## How much depends on those nights?

We excluded two fits near the search boundary, calibrated five centroids with Gaia DR3 and used one mean per night. A 2015 check lacked a usable second night and contributed no positions. All 23 fits omitting one night at a time retained a nominal Earth intersection. A separate numerical integrator agreed to within 0.01 seconds under the same physical assumptions.

The 2014 association remains a candidate precovery. No measurements have been submitted to the Minor Planet Center. This forecast makes no claim to priority.

Wentao Li (@VictorLiwentao), with AI assistance from GPT-6.3 Astra (OpenAI).
