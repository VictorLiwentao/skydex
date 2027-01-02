---
id: ic443-filament-expansion
name: A filter change can mimic decades of motion in the Jellyfish Nebula
short_description: Two plates taken 30 minutes apart in 1954 show the effect in supernova remnant IC 443.
claim: Across 44 patches on the northern rim of IC 443, the median outward offset of ZTF g relative to r is 0.82″ in 2018 and 0.71″ in 2026, comparable to 0.72″ of red-image motion from 1954 to 1997. POSS-I shows a 0.58″ blue-minus-red offset in the same patches on one night in 1954.
claim_type: analysis
kind: supernova-remnant
uat:
- Supernova remnants
- Proper motions
- Interstellar medium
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
  - src: findings/assets/ic443-filament-expansion/north.webp
    label: ZTF g and r • north • 7.7′
    crosshair:
    - 0.53152
    - 0.40978
  - src: findings/assets/ic443-filament-expansion/bands.webp
    label: ZTF g then r • both years in each frame • 7.7′
    crosshair:
    - 0.53152
    - 0.40978
  - src: findings/assets/ic443-filament-expansion/ne.webp
    label: ZTF g and r • northeast • 10.3′
    crosshair:
    - 0.49919
    - 0.38306
coords:
  ra_deg: 94.25
  dec_deg: 22.56666667
identifiers:
- IC 443
- G189.1+3.0
- Jellyfish Nebula
summary_rows:
- label: North in red, 1954 to 1997
  value: 0.72 arcsec outward
- label: North in red, 1954 to 2026
  value: 1.12 arcsec outward
- label: North in g relative to r
  value: 0.82 arcsec in 2018 and 0.71 in 2026
- label: East in g relative to r
  value: 0.04 arcsec in 2018 and 0.01 in 2026
reproduce:
  command: python3 -B findings/code/ic443-filament-expansion/replay.py && python3 -B findings/code/ic443-filament-expansion/sign.py && python3 -B findings/code/ic443-filament-expansion/check_history.py
  data_inputs: Public POSS-I and POSS-II blue and red plates from the Digitized Sky Survey, Pan-STARRS1 DR1 via CDS, Gaia DR4, ZTF field 612 science images and masks from IRSA, SVO filter curves and published line fluxes. See README.md for retrieval and reconstruction.
  files:
  - path: findings/code/ic443-filament-expansion/README.md
    label: Methods, limitations, independent checks and full reconstruction
  - path: findings/code/ic443-filament-expansion/CREDITS.md
    label: Survey acknowledgments, public data policy and archive links
  - path: findings/code/ic443-filament-expansion/replay.py
    label: Recalculate the expansion, filter offsets, controls and sensitivity ranges
  - path: findings/code/ic443-filament-expansion/sign.py
    label: Independent sign, coordinate and affine cancellation checks
  - path: findings/code/ic443-filament-expansion/requirements.txt
    label: Python package versions
  - path: findings/code/ic443-filament-expansion/comparison.csv
    label: Median shifts in the same 44 northern patches for the graph
  - path: findings/code/ic443-filament-expansion/matched.csv
    label: Individual red-epoch and color shifts by sector
  - path: findings/code/ic443-filament-expansion/colors.csv
    label: Regional reweighting of the matched samples
  - path: findings/code/ic443-filament-expansion/profile_check.csv
    label: Independent one-dimensional offsets and rank checks
  - path: findings/code/ic443-filament-expansion/baselines.csv
    label: Translation-canceling comparison over 146 patches
  - path: findings/code/ic443-filament-expansion/closure.csv
    label: Six time intervals and four triangle checks
  - path: findings/code/ic443-filament-expansion/sensitivity.csv
    label: Methods, masks, orientations and selections on the photographic grid
  - path: findings/code/ic443-filament-expansion/resampling.csv
    label: Spatial reweighting and a shared calibration perturbation
  - path: findings/code/ic443-filament-expansion/astrometry.csv
    label: Stellar calibration checks by magnitude and color
  - path: findings/code/ic443-filament-expansion/ccd_growth.csv
    label: Same-filter ZTF expansion estimates and same-season controls
  - path: findings/code/ic443-filament-expansion/ccd_spatial.csv
    label: Spatial uncertainty and the western field’s leverage
  - path: findings/code/ic443-filament-expansion/kernel_checks.csv
    label: Stellar residuals before and after point-spread matching
  - path: findings/code/ic443-filament-expansion/atmosphere.csv
    label: Wavelength shifts expected from atmospheric refraction
  - path: findings/code/ic443-filament-expansion/dispersion.csv
    label: Refraction sensitivity for historical plates and same-filter tests
  - path: findings/code/ic443-filament-expansion/stratification.csv
    label: Simulated offsets from two stationary gas layers
  - path: findings/code/ic443-filament-expansion/cross_checks.csv
    label: Cross-instrument fits in both directions
  - path: findings/code/ic443-filament-expansion/arc.csv
    label: Rates by 15-degree sector
  - path: findings/code/ic443-filament-expansion/arc_n.csv
    label: Number of patches in each 15-degree sector
  - path: findings/code/ic443-filament-expansion/sectors.csv
    label: Directions, masks and model variants in 30-degree sectors
  - path: findings/code/ic443-filament-expansion/arc_blocks.csv
    label: Regional checks for differences in motion
  - path: findings/code/ic443-filament-expansion/directional.csv
    label: Temporal shifts in g and r by sector
  - path: findings/code/ic443-filament-expansion/wavelength.csv
    label: Season and sector checks on the g minus r offset
  - path: findings/code/ic443-filament-expansion/sources.csv
    label: Archive URLs, dates, filters, sizes and product checksums
  - path: findings/code/ic443-filament-expansion/cutouts.csv
    label: Science and quality mask checksums for all working cutouts
  - path: findings/code/ic443-filament-expansion/hours.csv
    label: ZTF times and airmasses
  - path: findings/code/ic443-filament-expansion/windows.csv
    label: Original Palomar image windows
  - path: findings/code/ic443-filament-expansion/lines.csv
    label: Published emission-line fluxes and filter transmissions
  - path: findings/code/ic443-filament-expansion/archive.py
    label: Retrieve and verify public survey products
  - path: findings/code/ic443-filament-expansion/common.py
    label: Reference stars, detector projection and affine registration
  - path: findings/code/ic443-filament-expansion/registration.py
    label: Propagate Gaia stars and fit their native pixel positions
  - path: findings/code/ic443-filament-expansion/motion.py
    label: Select filaments and measure normal displacements
  - path: findings/code/ic443-filament-expansion/geometry.py
    label: Solve for nonnegative weights that cancel nuisance motions
  - path: findings/code/ic443-filament-expansion/psf.py
    label: Construct and apply empirical stellar kernels
  - path: findings/code/ic443-filament-expansion/plates.py
    label: Historical plate reduction and expansion injections
  - path: findings/code/ic443-filament-expansion/modern.py
    label: ZTF same-filter displacements and calibration tests
  - path: findings/code/ic443-filament-expansion/mixed.py
    label: Match photographic and digital epochs
  - path: findings/code/ic443-filament-expansion/filters.py
    label: Measure within-season filter offsets
  - path: findings/code/ic443-filament-expansion/profiles.py
    label: Estimate shifts from one-dimensional profiles
  - path: findings/code/ic443-filament-expansion/stripes.py
    label: Compare time shifts and color offsets at matched positions
  - path: findings/code/ic443-filament-expansion/diagnostics.py
    label: Closure, spatial and two-layer sensitivity calculations
  - path: findings/code/ic443-filament-expansion/refraction.py
    label: Estimate differential refraction for observed and trial geometries
  - path: findings/code/ic443-filament-expansion/images.py
    label: Rebuild both color cutouts and the filter blink from ZTF
  - path: findings/code/ic443-filament-expansion/counts.csv
    label: All grid selection counts
  - path: findings/code/ic443-filament-expansion/primary.csv
    label: Displacements and variants for the 253 photographic patches
  - path: findings/code/ic443-filament-expansion/weights.csv
    label: Individual weights and contributions to the expansion estimate
  - path: findings/code/ic443-filament-expansion/stars.csv
    label: Held-out star residuals from the 1954 and 1997 plates
  - path: findings/code/ic443-filament-expansion/alternate.csv
    label: Reselection with the overlapping 1996 plate
  - path: findings/code/ic443-filament-expansion/wide.csv
    label: Wider search range without added expansion
  - path: findings/code/ic443-filament-expansion/plus62.csv
    label: Added expansion of 62.5 parts per million per year
  - path: findings/code/ic443-filament-expansion/plus100.csv
    label: Added expansion of 100 parts per million per year
  - path: findings/code/ic443-filament-expansion/lock.csv
    label: Positions and directions fixed before the digital measurements
  - path: findings/code/ic443-filament-expansion/mixed.csv
    label: Historical to modern image shifts by patch
  - path: findings/code/ic443-filament-expansion/filters.csv
    label: All within-season g minus r shifts and control stars
  - path: findings/code/ic443-filament-expansion/profiles.csv
    label: Independent historical and modern profile checks
  - path: findings/code/ic443-filament-expansion/r_pairs.csv
    label: Three disjoint r exposure pairs and alternate reductions
  - path: findings/code/ic443-filament-expansion/r_controls.csv
    label: Other r comparisons including the same-season controls
  - path: findings/code/ic443-filament-expansion/r_starcheck.csv
    label: Check stars in the same-filter r comparisons
  - path: findings/code/ic443-filament-expansion/g_pairs.csv
    label: Three disjoint g exposure pairs and alternate reductions
  - path: findings/code/ic443-filament-expansion/g_controls.csv
    label: Other g comparisons including the same-season controls
  - path: findings/code/ic443-filament-expansion/g_starcheck.csv
    label: Check stars in the same-filter g comparisons
  - path: findings/code/ic443-filament-expansion/historical.py
    label: Extract the Palomar and Pan-STARRS1 filter comparisons
  - path: findings/code/ic443-filament-expansion/check_history.py
    label: Reproduce the historical filter checks without downloads
  - path: findings/code/ic443-filament-expansion/historic.csv
    label: Historical shifts and image-matching alternatives
  - path: findings/code/ic443-filament-expansion/historic_stars.csv
    label: Stellar residuals in the historical filter comparisons
  - path: findings/code/ic443-filament-expansion/historical_summary.csv
    label: By-sector historical and independent camera tests
  - path: findings/code/ic443-filament-expansion/historical_controls.csv
    label: Check-star residuals by color and field
  - path: findings/code/ic443-filament-expansion/historical_air.csv
    label: Atmospheric refraction tests for the northern plates
  - path: findings/code/ic443-filament-expansion/spatial_history.csv
    label: Joint signs and offsets after leaving each sky region out
credit:
  observed_by: Palomar POSS-I and POSS-II teams, STScI Digitized Sky Survey, ZTF collaboration and IPAC, Pan-STARRS1 and CDS, ESA Gaia and DPAC
  measured_by: Wentao Li, Samir Mohammad and Mithil Salunkhe, using published line measurements by Bakış et al.
  found_by: Wentao Li, Samir Mohammad and Mithil Salunkhe, with AI assistance from GPT-6.3 Astra (OpenAI).
data:
  survey: Palomar Observatory Sky Survey, Zwicky Transient Facility, Pan-STARRS1 and Gaia
  release: DSS POSS-I and POSS-II, public ZTF-I and ZTF-III exposures from 2018 and 2026, Pan-STARRS1 DR1 and Gaia DR4
  usage_rules: Derived plate measurements and retrieval code. The display images use public ZTF data only. See CREDITS.md for DSS noncommercial image terms and survey acknowledgments.
known_check:
  date: '2026-12-29'
  sources:
  - Lozinskaya 1979, doi 10.1071/PH790113
  - Fesen and Kirshner 1980, doi 10.1086/158534
  - Dickel et al. 1989, doi 10.1086/115221, section III
  - Ambrocio-Cruz et al. 2017, doi 10.1093/mnras/stx1936
  - Alarie and Drissen 2019, doi 10.1093/mnras/stz2279, section 3.2.2
  - Bakış et al. 2024, arXiv 2406.05507, Table 3
  - Aruna Ravi et al. 2026, arXiv 2612.08338, Table 1
  - Skydex, arXiv, INSPIRE, Crossref and OpenAlex
  result: Spectroscopy has long established that gas velocities and line ratios vary among IC 443 filaments. We compare broad-band positional offsets with decades of apparent motion in the optical shell. This measurement is distinct from the trajectory of the nearby X-ray source. Older plate work may be incompletely indexed and we make no priority claim.
reported_to: not yet
viewer_data:
  plot:
    made_from: {"file": "findings/code/ic443-filament-expansion/comparison.csv", "x": "years", "y": ["red"], "line": ["green18", "green26"]}
    mode: "scatter"
    x_label: "Time between red images (years)"
    y_label: "Median outward shift (arcsec)"
    series:
      - label: "Red images"
        style: points
        points:
          [[8.01, 0.0989], [21.7, 0.4309], [29.7, 0.5028], [42.14, 0.7179], [63.83, 1.0741], [71.84, 1.1223]]
      - label: "2018 g minus r"
        style: line
        points:
          [[8.01, 0.8166], [71.84, 0.8166]]
      - label: "2026 g minus r"
        style: line
        points:
          [[8.01, 0.7066], [71.84, 0.7066]]
---

## Plain-language summary

The Jellyfish Nebula, IC 443, is the expanding remnant of a star that exploded in Gemini. On its northern rim, switching from a red filter to a green one changes the apparent position of bright filaments about as much as watching them in red for 42 years.

## Introduction

[Alarie and Drissen](https://doi.org/10.1093/mnras/stz2279) mapped how different layers of gas glow in different colors as they cool behind the shock. How much expansion could a change of filter imitate?

## Methods

We aligned Palomar photographic plates, Zwicky Transient Facility (ZTF) images and Pan-STARRS1 survey mosaics using Gaia DR4 stars. We matched the shapes of stellar images and measured shifts perpendicular to the filaments.

The graph shows median shifts in the same 44 northern patches for all six pairings of four red images from 1954, 1997, 2018 and 2026. Its horizontal lines show the median offsets between ZTF’s g and r filters in each season, with exposures at most 25 days apart.

## Results

In red, the northern filaments shifted outward by 0.72 arcsec from 1954 to 1997 and 1.12 arcsec from 1954 to 2026. In g they appeared farther out than in r by 0.82 arcsec in 2018 and 0.71 arcsec in 2026. The corresponding ZTF offsets on the eastern rim were just 0.04 and 0.01 arcsec.

Two Palomar plates taken 30 minutes apart on November 22, 1954, already show the northern rim 0.58 arcsec farther out in blue than in red. Including the later Palomar plates and Pan-STARRS1, all five filter comparisons show outward offsets in the same 26 of 44 northern patches and just 4 of 29 eastern patches.

## Discussion

The blink switches filters with both years in each frame. We chose this test after viewing the images. The northern patches overlap, but the median offsets stay positive when we omit any one of six sky regions. Measuring one-dimensional profiles gives smaller northern ZTF offsets of 0.4–0.5 arcsec.

Over a wider sample of 253 patches, the red plates suggest expansion of about 9.5 parts per million per year. Their red filters also differ, and ZTF g alone failed to confirm eastward expansion. Repeated images in a single narrow emission line could separate motion from changes in which layer glows brightest.
