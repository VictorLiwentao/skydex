---
id: j1124-pulsar-motion
name: A sign error in the ATNF catalog reverses the eastward motion of pulsar J1124−5916
short_description: Correcting the sign shifts the inferred site of the supernova by 67 arcseconds over 2,000 years.
claim: The negative east component in ATNF 2.9.0 and Bravo et al. Table 1 conflicts with all six position angles in Long et al. Table 5. A separate fit to 15 Chandra ACIS-I observations gives an eastward proper motion of +8.0 ± 3.1 mas per year, with additional nebular and instrumental uncertainty.
claim_type: audit
kind: pulsar-astrometry-audit
uat:
- Pulsars
- Supernova remnants
- Proper motions
- Pulsar wind nebulae
moving: false
discoverer: Wentao Li (@VictorLiwentao), Samir Mohammad (@eidolon3), Mithil Salunkhe (@mithils3)
github:
- VictorLiwentao
- eidolon3
- mithils3
discovered_date: '2026-12-29'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/j1124-pulsar-motion/broad.webp
    label: Chandra ACIS-I • 2006 and 2016 • three broad X-ray bands
  - src: findings/assets/j1124-pulsar-motion/lines.webp
    label: Chandra ACIS-I • same observations • narrow X-ray bands
  fov_arcsec: 684
coords:
  ra_deg: 171.16325
  dec_deg: -59.272091
  epoch_mjd: 57936.375
identifiers:
- PSR J1124-5916
- G292.0+1.8
- CXOU J112439.1-591620
summary_rows:
- label: Published position angle
  value: 126° ± 17° east of north
- label: Angle from ATNF components
  value: 235° east of north
- label: Eastward shift in Long et al.
  value: +168 milliarcseconds in about ten years
- label: Chandra remeasurement
  value: 15 exposures, 14 Gaia DR4 references
reproduce:
  command: python3 -B findings/code/j1124-pulsar-motion/verify.py
  data_inputs: Public Chandra events, Gaia DR4 and DR3, ATNF 2.9.0 and published optical knot measurements. The README gives links and full reconstruction steps.
  files:
  - path: findings/code/j1124-pulsar-motion/README.md
    label: Methods, published values, controls, source credit and limitations
  - path: findings/code/j1124-pulsar-motion/verify.py
    label: Offline audit of positions, motion, optical expansion and Gaia field
  - path: findings/code/j1124-pulsar-motion/parity.py
    label: Independent WCSLIB check and six published position angles
  - path: findings/code/j1124-pulsar-motion/rebuild.py
    label: Optional download, event reduction and Chandra image generation
  - path: findings/code/j1124-pulsar-motion/check_sources.py
    label: Optional archive, knot table and reference selection checks
  - path: findings/code/j1124-pulsar-motion/registration.py
    label: East and north projection with joint frame registration
  - path: findings/code/j1124-pulsar-motion/perturb.py
    label: Propagate reference proper motion errors through the fit
  - path: findings/code/j1124-pulsar-motion/optical.py
    label: Optical expansion fit, knot bootstrap and sector tests
  - path: findings/code/j1124-pulsar-motion/field.py
    label: Stellar extrapolations and rotated positions
  - path: findings/code/j1124-pulsar-motion/long_pairs.csv
    label: Long et al. Table 5 shifts and angles for six exposure pairs
  - path: findings/code/j1124-pulsar-motion/observations.csv
    label: Event URLs, hashes, WCS headers and exposure groups
  - path: findings/code/j1124-pulsar-motion/parity.csv
    label: Local basis and signed sky shifts by Chandra observation
  - path: findings/code/j1124-pulsar-motion/centroids.csv
    label: Extracted event centroids with coordinate covariance
  - path: findings/code/j1124-pulsar-motion/anchors.csv
    label: DR4 astrometric references and pulsar starting position
  - path: findings/code/j1124-pulsar-motion/long_stars.csv
    label: Original reference coordinates from Long et al. Table 3
  - path: findings/code/j1124-pulsar-motion/solutions.csv
    label: Frame solutions for each exposure and reference set
  - path: findings/code/j1124-pulsar-motion/deletions.csv
    label: Withheld stars and exposures, including null tests
  - path: findings/code/j1124-pulsar-motion/controls.csv
    label: Gaia star velocities recovered without a motion prior in registration
  - path: findings/code/j1124-pulsar-motion/frame_errors.csv
    label: Proper motion sensitivity to each reference star
  - path: findings/code/j1124-pulsar-motion/boresight.csv
    label: Reference-only shifts for the two X-ray images
  - path: findings/code/j1124-pulsar-motion/variants.csv
    label: Energy bands, centroid widths, split events and assumed errors
  - path: findings/code/j1124-pulsar-motion/core_nebula.csv
    label: Centroids for a compact core plus extended nebula
  - path: findings/code/j1124-pulsar-motion/alternative.csv
    label: Motion estimates over alternative core models
  - path: findings/code/j1124-pulsar-motion/components.csv
    label: Per-exposure fit diagnostics for the alternative models
  - path: findings/code/j1124-pulsar-motion/knots.csv
    label: The 67 optical filaments in Winkler et al. Table 2
  - path: findings/code/j1124-pulsar-motion/expansion.csv
    label: Coasting fits and predictions from Chandra or Fermi locations
  - path: findings/code/j1124-pulsar-motion/sectors.csv
    label: Fits after removing spatial sectors of optical filaments
  - path: findings/code/j1124-pulsar-motion/stars.csv
    label: Bright DR4 field sample including missing motions
  - path: findings/code/j1124-pulsar-motion/faint.csv
    label: Additional field entries for crowding and completeness checks
  - path: findings/code/j1124-pulsar-motion/dr3.csv
    label: DR3 counterparts to eight published cases and the illustration
  - path: findings/code/j1124-pulsar-motion/comparisons.csv
    label: Origin offsets, alternate centers and radial velocity tests
  - path: findings/code/j1124-pulsar-motion/ages.csv
    label: Effect of time and adopted pulsar location on the illustration
  - path: findings/code/j1124-pulsar-motion/crowding.csv
    label: Nearest projected stars and 360 rotated placements
  - path: findings/code/j1124-pulsar-motion/apertures.csv
    label: Sign dependence of five fixed search apertures
  - path: findings/code/j1124-pulsar-motion/tracks.csv
    label: East coordinates and optical birth position shown in the plot
  - path: findings/code/j1124-pulsar-motion/sources.csv
    label: Dated reference URLs and checksums
  - path: findings/code/j1124-pulsar-motion/gaia_queries.csv
    label: Public Gaia query dates, response sizes, counts and hashes
  - path: findings/code/j1124-pulsar-motion/field11.adql
    label: Gaia DR4 half-degree reference field
  - path: findings/code/j1124-pulsar-motion/chandrarefs.adql
    label: Fainter reference-star neighborhoods
  - path: findings/code/j1124-pulsar-motion/g292thin.adql
    label: Full Gaia DR4 cone covering the optical center
  - path: findings/code/j1124-pulsar-motion/jdr3.adql
    label: DR3 query for comparison stars
credit:
  observed_by: NASA Chandra and Fermi LAT, ESA Gaia and DPAC, and the CTIO optical teams of Winkler et al.
  measured_by: Wentao Li, Samir Mohammad and Mithil Salunkhe, using measurements by Long et al., Winkler et al. and Ray et al.
  found_by: Wentao Li, Samir Mohammad and Mithil Salunkhe, with AI assistance from GPT-6.3 Astra (OpenAI).
data:
  survey: Chandra ACIS, Gaia, Fermi LAT and CTIO optical imaging
  release: Public level-2 Chandra observations from 2000, 2006 and 2016, Gaia DR4 and DR3, ATNF 2.9.0.
  usage_rules: Original cutouts from public Chandra Data Archive events via NASA HEASARC. Derived tables and catalogue excerpts are attributed in the README.
known_check:
  date: '2026-12-29'
  sources:
  - Long et al. 2022, ApJ 932, 117, Table 5 and ATNF reference lppg22
  - Winkler et al. 2009, ApJ 692, 1489 and Ray et al. 2011, Table 7
  - Kochanek 2022, MNRAS, doi 10.1093/mnras/stac2616
  - ATNF Pulsar Catalogue 2.9.0, definitions and change history
  - Bravo et al. 2026, arXiv 2612.39520v1, Table 1
  - Yavuz 2026, Phygas pulsar input, Zenodo 23379278
  - Skydex, arXiv, OpenAlex, Crossref and Zenodo
  result: Long et al. measured southeast motion. Winkler et al. predicted that direction and Kochanek gave positive motion in right ascension. We audit conflicting tabulated signs. Coverage is incomplete and we claim no priority or companion discovery.
reported_to: not yet
viewer_data:
  plot:
    made_from: {"file": "findings/code/j1124-pulsar-motion/tracks.csv", "x": "lookback", "y": ["knots"], "line": ["ATNF", "Long", "ACIS"], "err": "scatter"}
    mode: "scatter"
    x_label: "Time before 2017.5 (kyr)"
    y_label: "East of current pulsar (arcsec)"
    series:
      - label: "Optical origin"
        style: points
        points:
          [[3.004, -36.58, 1.67]]
      - label: "ATNF 2.9.0"
        style: line
        points:
          [[0, 0], [3.5, 59.5]]
      - label: "Long et al. on sky"
        style: line
        points:
          [[0, 0], [3.5, -58.8]]
      - label: "15 Chandra exposures"
        style: line
        points:
          [[0, 0], [3.5, -27.86]]
---

## Plain-language summary

A star exploded in the Milky Way and left behind a spinning neutron star, PSR J1124−5916. Tracing its catalog motion backward places the explosion east of the pulsar, across the remnant from the center inferred from glowing gas.

## Introduction

[Long et al.](https://doi.org/10.3847/1538-4357/ac704b) measured motion toward the southeast through supernova remnant G292.0+1.8. [Kochanek](https://doi.org/10.1093/mnras/stac2616) reported a positive right ascension component, but [ATNF 2.9.0](https://www.atnf.csiro.au/research/pulsar/psrcat/), the [Phygas pulsar input](https://doi.org/10.5281/zenodo.23379278) and [Bravo et al. Table 1](https://arxiv.org/abs/2612.39520v1) list negative values.

## Methods

We converted the published image shifts into sky coordinates using the Chandra event headers and independently checked each of the six published position angles. We then registered 15 Chandra observations against 14 Gaia DR4 stars and repeated the fit with individual observations and reference stars removed. We also refit the expansion of [67 optical filaments](https://doi.org/10.1088/0004-637X/692/2/1489) and compared their inferred origin with a [Fermi timing position](https://arxiv.org/abs/1011.2468).

## Results

Chandra image X increases westward, so the published −168 milliarcsecond shift corresponds to +168 milliarcseconds east. This convention reproduces all six angles within 0.49°. Assuming the pulsar and filaments have coasted since the same explosion, the optical and Fermi positions predict +11.8 milliarcseconds per year east.

| Chandra sample | East (mas/yr) | North (mas/yr) |
|---|---:|---:|
| Five original exposures, refitted | +11.6 ± 5.0 | −4.6 ± 4.5 |
| Ten additional exposures | +5.3 ± 4.5 | −10.0 ± 4.2 |
| All fifteen | +8.0 ± 3.1 | −8.0 ± 2.8 |

## Discussion

At a fixed 2,000 years, changing only the sign of 16.8 mas/yr shifts the projected origin by 67.2 arcseconds and increases the separation from Gaia DR4 5339170881903707136 from 2.4 to 69.6 arcseconds. We chose this example after inspecting the field and claim no companion or change to published population conclusions. The errors above are formal and the ten additional exposures alone give weak eastward evidence. Nebular light affects the speed estimate, which a later Chandra epoch at matched pointing and roll could test.
