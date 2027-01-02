---
id: red-giant-core-notes-radius-law
name: "The Notes of a Red Giant's Core Follow Its Radius"
short_description: "The even step between the core's notes is 49 seconds plus 162 seconds divided by the star's radius in Suns"
claim: "PySR finds that in red giants burning hydrogen in a shell, the period spacing of the core's dipole gravity modes is ΔΠ₁ = 49.1 s + 162.4 s / (R/R☉). The formula was found in 495 Kepler stars, where the search picked the radius out of eight quantities. With frozen constants it predicts 515 other stars with a median error of −0.03% and a scatter of 0.96%, against 1.49% for the published cubic in the large frequency separation, which has four constants. With radii from Gaia instead of starquakes the scatter is 1.25% against 1.44%, a gain that is not significant. An iron term lowers 0.96% to 0.76%. That core and envelope change together in light red giants was known; the formula in radius is new. It holds for masses below about 1.5 Suns and radii of 4 to 8 Suns. A frozen test on larger giants failed: 30 of 149 lie more than 5% low, as stellar models do after the red giant bump."
claim_type: new discovery
kind: astrophysical-scaling-law
uat:
  - Red giant stars
  - Asteroseismology
  - Stellar cores
  - Scaling relations
moving: false
hunt: symbolic-regression-laws
discoverer: "Wentao Li (@VictorLiwentao), Samir Mohammad (@eidolon3), Mithil Salunkhe (@mithils3)"
discovered_date: "2026-12-29"
viewer: figure
equation:
  latex: '\Delta\Pi_1 = 49.07\ \mathrm{s} + \frac{162.4\ \mathrm{s}}{R/R_\odot}'
  params: '49.07 ± 0.25 s, 162.4 ± 1.3 s · ΔΠ₁ = asymptotic period spacing of dipole gravity modes, R = radius of the star · hydrogen-shell-burning giants, mass below about 1.5 Suns, R 4–8 Suns · with iron: 49.02 s + 163.5 s/R + 1.77 s × [Fe/H]'
  baseline: 'Scatter on 515 stars not used in the fit: this law 0.96%, cubic in Δν (Deheuvels et al. 2022 form, refitted on the same 495 stars) 1.49%, power of Δν 1.45%'
images:
  figure: "findings/assets/red-giant-core-notes-radius-law/core_notes.svg"
  figure_caption: "Animated: a red giant swells from 4 to 8 Suns while the notes of its core move closer together. The core is drawn far too large; real cores are about 0.03 Suns wide. Right: the 515 stars kept aside and the law."
  figures:
    - src: "findings/assets/red-giant-core-notes-radius-law/law_and_misses.webp"
      caption: "Left: stars not used in the search, the law, and two stellar models with solar iron. Right: measured minus predicted. A quarter of the larger giants above 8 Suns lie 5 to 15% low. Nine of the 12 blue points more than 5% high are stars of 1.5 to 1.6 Suns."
    - src: "findings/assets/red-giant-core-notes-radius-law/search_and_iron.webp"
      caption: "Left: misfit against formula length in the PySR search. Right: the error of the law without iron in the 515 stars, against their iron."
summary_rows:
  - label: the law
    value: "90 s at 4 Suns, 69 s at 8 Suns"
    dim: "Two constants. The mass of the star adds almost nothing: exponent 0.025 ± 0.005"
  - label: stars kept aside
    value: "515: median −0.03%, scatter 0.96%"
    dim: "Passed. The gain over the cubic is 0.52 points (95% range 0.32 to 0.70)"
  - label: radii from Gaia
    value: "428: median +0.06%, scatter 1.25%"
    dim: "Passed, but the gain over the cubic is only 0.22 points (−0.02 to 0.45)"
  - label: iron
    value: "scatter 0.96% to 0.76%"
    dim: "Passed. More iron gives a wider spacing"
  - label: larger giants
    value: "149: median −1.23%, scatter 2.15%"
    dim: "Failed, the limits were 1% and 2.0%"
  - label: stellar models
    value: "MIST, 4 to 8 Suns: median +0.5%, scatter 1.9%"
    dim: "Not part of the plan. The models give a somewhat steeper formula"
reproduce:
  command: "python3 findings/code/red-giant-core-notes-radius-law/reproduce_core.py"
  files:
    - path: findings/code/red-giant-core-notes-radius-law/core_law.py
      label: The law, its rivals and the fit
    - path: findings/code/red-giant-core-notes-radius-law/reproduce_core.py
      label: Fits, tests and controls (seconds)
    - path: findings/code/red-giant-core-notes-radius-law/results_core.json
      label: Its output
    - path: findings/code/red-giant-core-notes-radius-law/test_outcomes_core.csv
      label: Every frozen test with its result, failures included
    - path: findings/code/red-giant-core-notes-radius-law/frozen_constants.json
      label: Constants fixed before the tests
    - path: findings/code/red-giant-core-notes-radius-law/stars.csv
      label: The 495 search stars and the 515 test stars
    - path: findings/code/red-giant-core-notes-radius-law/larger_giants.csv
      label: The 149 larger giants
    - path: findings/code/red-giant-core-notes-radius-law/extra_gaia.csv
      label: 435 further stars with radii from Gaia's luminosity
    - path: findings/code/red-giant-core-notes-radius-law/model_points.csv
      label: Period spacing and radius along the MIST models
    - path: findings/code/red-giant-core-notes-radius-law/preregistration_core.md
      label: The plan, and what had been seen before it
    - path: findings/code/red-giant-core-notes-radius-law/select_core.py
      label: From the public tables to these files
    - path: findings/code/red-giant-core-notes-radius-law/pysr_search_core.py
      label: The PySR search
    - path: findings/code/red-giant-core-notes-radius-law/pysr_front_core.csv
      label: Misfit against formula length
    - path: findings/code/red-giant-core-notes-radius-law/make_motion_core.py
      label: Animation
    - path: findings/code/red-giant-core-notes-radius-law/make_figures_core.py
      label: Figures
  data_inputs: "Li et al. (2024), period spacings of 2,495 Kepler red giants (zenodo.org/records/13207485, CC BY 4.0); APOKASC-3, radii, masses, iron and Gaia radii (VizieR J/ApJS/276/69); Vrard et al. (2016), period spacings of larger giants (VizieR J/A+A/588/A87); MIST v1.2 stellar models"
credit:
  observed_by: "NASA Kepler; ESA Gaia; SDSS APOGEE"
  measured_by: "Period spacings: Li et al. (2024), Vrard et al. (2016). Radii, masses and iron: Pinsonneault et al. (2025, APOKASC-3). Models: Choi et al. (2016), Dotter (2016). Fits and tests: Wentao Li, Samir Mohammad, Mithil Salunkhe, with Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li, Samir Mohammad, Mithil Salunkhe, with Claude Opus 5.6 (Anthropic)"
data:
  survey: "Kepler, Gaia, SDSS APOGEE"
  release: "Kepler; Gaia DR3 as used in APOKASC-3; SDSS DR17"
  usage_rules: "All inputs are public. The attached tables hold the columns used."
known_check:
  date: "2026-12-29"
  sources:
    - "Entries of this hunt on Skydex; web searches for period spacing against radius in red giants"
    - "Mosser et al. (2012, arXiv:1203.0689); Vrard et al. (2016, arXiv:1602.04940); Deheuvels et al. (2022, arXiv:2108.11848); Farnir et al. (2021, arXiv:2107.08021); Lagarde et al. (2016, arXiv:1512.03656); for the eclipsing pairs arXiv:2210.05410 and arXiv:2609.17737 and Zhang et al. (2020, 2022)"
  result: "The sequence of period spacing against large frequency separation, its shift with mass and its origin in the degenerate core are published, with formulas in the frequency separation. Farnir et al. (2021) note that the radius of such stars depends mostly on the mass of the core, and Lagarde et al. (2016) show with models that the spacing gives the luminosity of more evolved giants to 10 to 20%. No formula for the period spacing in terms of the radius was found."
reported_to: "not yet"
---

## Plain-language summary

Waves inside a red giant ring its core like a bell. The core's notes are evenly spaced, and we can hear them from outside. We found that the step between the notes depends on one thing: how wide the star is. A giant 4 times as wide as the Sun has steps of 90 seconds, one 8 times as wide has steps of 69. So the size of the outside tells the state of the deep inside.

## Introduction

After a star like the Sun runs out of hydrogen in its centre, a dense helium core grows inside a swelling envelope. The period spacing ΔΠ₁ of the core's gravity waves shrinks as the core grows. Mosser et al. (2012) and Vrard et al. (2016) found that light giants follow one sequence of ΔΠ₁ against the frequency separation Δν, a number set by the mean density of the star. The published formula is a cubic in Δν, and the sequence shifts a little with mass.

## Methods

We took period spacings from Li et al. (2024), good to about 0.02 seconds, and radii, masses and iron from APOKASC-3. The 495 stars with even catalogue numbers were used for the search and the 515 with odd numbers were kept aside. PySR was offered radius, mass, Δν, the frequency of maximum power, temperature, luminosity, gravity and iron. An earlier search without the radius had returned mixes of Δν and mass that stand in for it.

Constants, rivals and pass limits were written down before the second half was used. Every rival was fitted on the same 495 stars.

## Results

| scatter (stars off by more than 5%) | constants | 515 stars kept aside | 428 with Gaia radii | 149 larger giants |
|---|---:|---:|---:|---:|
| **49.1 + 162.4 / R** | 2 | **0.96% (15)** | **1.25% (14)** | **2.15% (34)** |
| **the same, with iron** | 3 | **0.76% (15)** | **1.07% (12)** | **1.74% (36)** |
| Power of R | 2 | 0.97% (16) | 1.25% (15) | 1.91% (30) |
| Power of Δν | 2 | 1.45% (11) | 1.44% (9) | 2.44% (21) |
| Cubic in Δν, the published form | 4 | 1.49% (11) | 1.44% (9) | 2.61% (22) |
| Powers of Δν and mass | 3 | 0.92% (14) | 0.88% (12) | 1.63% (26) |
| Powers of Δν and mass, with iron | 4 | 0.74% (15) | 0.75% (12) | 1.69% (26) |
| Power of luminosity | 2 | 1.86% (24) | 1.92% (22) | 3.02% (34) |
| Power of gravity | 2 | 2.28% (28) | 2.55% (28) | 3.17% (24) |

Fitted on the second half alone, the constants are 49.2 and 161.7; with Gaia radii, 49.4 and 160.6. Swapping radii among stars of nearly equal Δν raises the scatter from 0.96% to 2.14%.

After the tests we added 435 stars without APOKASC-3 values, with radii from Gaia's luminosity: median +0.46%, scatter 1.63%.

## Discussion

**Why radius?** In light red giants the core supports itself by electron pressure, and its mass sets both its own density and the output of the shell around it, which sets the width of the star. The link was known. The formula shows how tight it is. It also explains the mass shift of the older sequence: the best mix of Δν and mass, Δν^0.254 M^−0.099, is close to a pure power of radius. That mix does as well as our law or slightly better, with one more input and one more constant.

**The test on larger giants failed.** Of 149 stars, 30 lie more than 5% low and 4 more than 5% high. Stellar models offer a reason, which we looked up only afterwards. When the burning shell reaches the layer once mixed by the envelope, the star shrinks briefly. This is the red giant bump. After it, the models give spacings several percent lower. The low stars become common at 80 to 90% of the radius where the models put the bump. The law should be used only below it, up to about 7 to 8 Suns depending on mass.

**Other limits.** Between 1.5 and 1.6 Suns, 9 of 22 stars miss by more than 5%, because heavier cores are not yet dense enough. Below [Fe/H] = −0.5 the law without iron is about 2% too high. With Gaia radii, the gain over the cubic is not significant. The planned test on giants in eclipsing pairs could not be run, because none is in the two catalogues. Three have a spacing in single papers: 85 s against 87 predicted, 69 against 69 (from a model fit), and 112 ± 4 against 71 for KIC 8430105, which we cannot explain.
