---
id: red-giant-core-surface-coupling-law
name: "How Strongly a Red Giant's Core Talks to Its Surface"
short_description: "Two numbers give the coupling between core and surface: the step between the core's notes and the star's metal"
claim: "PySR finds that in red giants burning hydrogen in a shell, the coupling factor of mixed modes is q = 0.139 (ΔΠ₁/80 s)^1.49 · 10^(−0.148 [M/H]). The formula was found in 495 Kepler stars, where the search picked the period spacing ΔΠ₁ and the metal content out of eight quantities. With frozen constants it predicts 515 other stars with a median error of −0.05% and a scatter of 3.5%, against 8.5% for the published line in ΔΠ₁ refitted on the same stars. It also holds, with a 3% offset, for 199 stars measured by another team. All five frozen tests passed. That q falls along the giant branch and is higher at low metal was known; the formula that joins both is new. A four-constant formula in the frequency separation, mass and metal does as well. Two stars with less than 1/250 of the Sun's metal miss by 19%."
claim_type: new discovery
kind: astrophysical-scaling-law
uat:
  - Red giant stars
  - Asteroseismology
  - Stellar interiors
  - Scaling relations
moving: false
hunt: symbolic-regression-laws
discoverer: "Wentao Li (@VictorLiwentao), Samir Mohammad (@eidolon3), Mithil Salunkhe (@mithils3)"
discovered_date: "2026-12-29"
viewer: figure
equation:
  latex: 'q = 0.139\left(\frac{\Delta\Pi_1}{80\ \mathrm{s}}\right)^{1.49} 10^{-0.148\,[\mathrm{M/H}]}'
  params: '0.1393 ± 0.0002, 1.49 ± 0.04, −0.148 ± 0.004 · q = coupling factor of dipole mixed modes, ΔΠ₁ = their asymptotic period spacing, [M/H] = metal content relative to the Sun · hydrogen-shell-burning giants, mass below 1.6 Suns, ΔΠ₁ 68–90 s, [M/H] about −1.3 to +0.5'
  baseline: 'Scatter on 515 stars not used in the fit: this law 3.5%, line in ΔΠ₁ (Mosser et al. 2017 form, refitted on the same 495 stars) 8.5%, powers of mass and Δν (after their second form) 8.1%, line in Δν with metal 5.0%'
images:
  figure: "findings/assets/red-giant-core-surface-coupling-law/core_talks.svg"
  figure_caption: "Animated. Left: a sketch of two giants whose core and surface trade their swing; the exchange is quicker where the coupling is stronger. Right: the 515 stars kept aside. When the law's metal term is taken out, they fall onto one curve."
  figures:
    - src: "findings/assets/red-giant-core-surface-coupling-law/coupling_tests.webp"
      caption: "Left: stars not used in the search, in three groups of metal content, and the law for the middle of each group. Right: measured coupling against the law for all test samples but the larger giants."
    - src: "findings/assets/red-giant-core-surface-coupling-law/search_and_mass.webp"
      caption: "Left: misfit against formula length in the PySR search. Right: what the law misses in the 515 stars, against their mass."
summary_rows:
  - label: the law
    value: "q = 0.14 at 80 s and solar metal"
    dim: "10 s more spacing: 19% stronger. A tenth of the metal: 41% stronger"
  - label: stars kept aside
    value: "515: median −0.05%, scatter 3.5%"
    dim: "Passed. The typical measurement error is 1.8%, so some scatter is real"
  - label: second team
    value: "199: median +3.4%, scatter 9.3%"
    dim: "Passed. Their measurements are rougher, and 3% higher on stars both teams measured"
  - label: very metal-poor stars
    value: "6: typical miss 8%"
    dim: "Passed, but the two poorest miss by +19% and −19%, and we knew their q beforehand"
  - label: larger giants
    value: "229: median −2.0%"
    dim: "Passed. This older catalogue is too rough to test more than the average and the sign of the metal term"
  - label: mass
    value: "exponent −0.14 ± 0.015"
    dim: "Passed the limit of 0.2, but a small effect is there: stars of 1.5 Suns lie 5% low"
reproduce:
  command: "python3 findings/code/red-giant-core-surface-coupling-law/reproduce_coupling.py"
  files:
    - path: findings/code/red-giant-core-surface-coupling-law/coupling_law.py
      label: The law, its rivals and the fit
    - path: findings/code/red-giant-core-surface-coupling-law/reproduce_coupling.py
      label: Fits, tests and controls (seconds)
    - path: findings/code/red-giant-core-surface-coupling-law/results_coupling.json
      label: Its output
    - path: findings/code/red-giant-core-surface-coupling-law/test_outcomes_coupling.csv
      label: Every frozen test with its result
    - path: findings/code/red-giant-core-surface-coupling-law/frozen_constants.json
      label: Constants fixed before the tests
    - path: findings/code/red-giant-core-surface-coupling-law/coupling_stars.csv
      label: The 495 search stars and the 515 test stars
    - path: findings/code/red-giant-core-surface-coupling-law/second_team.csv
      label: The 199 stars of the second team
    - path: findings/code/red-giant-core-surface-coupling-law/metal_poor.csv
      label: The six very metal-poor stars
    - path: findings/code/red-giant-core-surface-coupling-law/larger_giants.csv
      label: The 229 larger giants
    - path: findings/code/red-giant-core-surface-coupling-law/extra_stars.csv
      label: 694 further stars with iron from other surveys
    - path: findings/code/red-giant-core-surface-coupling-law/preregistration_coupling.md
      label: The plan, and what had been seen before it
    - path: findings/code/red-giant-core-surface-coupling-law/select_coupling.py
      label: From the public tables to these files
    - path: findings/code/red-giant-core-surface-coupling-law/pysr_search_coupling.py
      label: The PySR search
    - path: findings/code/red-giant-core-surface-coupling-law/pysr_front_coupling.csv
      label: Misfit against formula length
    - path: findings/code/red-giant-core-surface-coupling-law/make_motion_coupling.py
      label: Animation
    - path: findings/code/red-giant-core-surface-coupling-law/make_figures_coupling.py
      label: Figures
  data_inputs: "Li et al. (2024), mixed-mode parameters of Kepler red giants (zenodo.org/records/13207485, CC BY 4.0); APOKASC-3, masses, iron and alpha elements (VizieR J/ApJS/276/69); Kuszlewicz et al. (2023, VizieR J/ApJ/954/152 and their Table 2); Mosser et al. (2017, VizieR J/A+A/600/A1)"
credit:
  observed_by: "NASA Kepler; SDSS APOGEE"
  measured_by: "Coupling factors and period spacings: Li et al. (2024), Kuszlewicz et al. (2023), Mosser et al. (2017). Masses and metal content: Pinsonneault et al. (2025, APOKASC-3). Fits and tests: Wentao Li, Samir Mohammad, Mithil Salunkhe, with Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li, Samir Mohammad, Mithil Salunkhe, with Claude Opus 5.6 (Anthropic)"
data:
  survey: "Kepler, SDSS APOGEE"
  release: "Kepler; SDSS DR17"
  usage_rules: "All inputs are public. The attached tables hold the columns used."
known_check:
  date: "2026-12-29"
  sources:
    - "Entries of this hunt on Skydex; web searches for the coupling factor of mixed modes against metal content, mass and period spacing"
    - "Mosser et al. (2017, arXiv:1612.08453); Pinçon et al. (2020, arXiv:1912.06008); Farnir et al. (2021, arXiv:2107.08021); Kuszlewicz et al. (2023, arXiv:2307.06482); Li et al. (2024, arXiv:2405.12116)"
  result: "Mosser et al. (2017) give q = −0.0034 + ΔΠ₁/597 as a rough guide, and a power of the frequency separation with a factor for each mass; neither has metal in it. Kuszlewicz et al. (2023) found that metal-poor giants have a higher q, and fit straight lines in groups without a general formula. Li et al. (2024) confirm the trend. No formula with both period spacing and metal was found."
reported_to: "not yet"
---

## Plain-language summary

A red giant has two parts that can ring: a tiny dense core and a huge puffy envelope. A layer between them lets some of the ringing leak through. We found a short formula for how strong that link is. It needs two things: the step between the core's notes, and how much metal the star has. Stars with less metal have a stronger link. As the star grows, the link gets weaker.

## Introduction

Waves deep in a red giant are of a different kind from those near its surface. Both meet in mixed modes, and the coupling factor q says how much passes from one side to the other. Mosser et al. (2017) measured q in thousands of giants and gave rough formulas. Kuszlewicz et al. (2023) discovered that metal-poor giants have a higher q. We asked whether one formula covers both effects.

## Methods

We used q and the period spacing ΔΠ₁ from Li et al. (2024), and mass and metal content from APOKASC-3. The 495 stars with even catalogue numbers were used for the search and the 515 with odd numbers were kept aside. PySR was offered ΔΠ₁, radius, mass, frequency separation Δν, frequency of maximum power, temperature, gravity and metal. The metal content [M/H] combines iron and the lighter alpha elements; it did better than iron alone.

Constants, rivals and pass limits were written down before the test data were opened. We had seen the q of the two most metal-poor stars before that. Every rival was fitted on the same 495 stars.

## Results

| scatter (stars off by more than 15%) | constants | 515 stars kept aside | 199 stars, second team |
|---|---:|---:|---:|
| **This law** | 3 | **3.5% (6)** | **9.3% (38)** |
| Power of ΔΠ₁, no metal | 2 | 9.0% (28) | 13.0% (51) |
| Line in ΔΠ₁, published form | 2 | 8.5% (29) | 13.5% (55) |
| Powers of mass and Δν, after the published form | 3 | 8.1% (21) | 12.3% (51) |
| Line in Δν | 2 | 9.2% (34) | 13.2% (51) |
| Line in Δν, with metal | 3 | 5.0% (8) | 9.8% (37) |
| Power of Δν, with metal | 3 | 4.7% (8) | 9.8% (38) |
| Powers of Δν and mass, with metal | 4 | 3.7% (8) | 9.7% (39) |
| This law with a mass term | 4 | 3.2% (7) | 9.2% (39) |

Fitted on the second team's stars alone, the metal exponent is −0.125 ± 0.011 and the power of ΔΠ₁ is 1.3 ± 0.2. Swapping the metal content among stars of nearly equal ΔΠ₁ raises the scatter from 3.5% to 9.9%.

After the tests we added 694 stars whose iron comes from other surveys: median −2.5%, scatter 5.2%, against 8.3% without the metal term.

## Discussion

**What it says.** The coupling was known to depend on Δν, mass and metal. With ΔΠ₁ in place of Δν, most of the mass effect goes away and two inputs are enough. ΔΠ₁ is set by the dense core, so the link seems to follow the state of the core and the metal in the layers above it. Pinçon et al. (2020) explain the fall of q along the giant branch by the barrier between the two regions moving outward and thickening. We have no derivation of the exponents. The power of 1.49 ± 0.04 is compatible with 3/2.

**Limits.** The four-constant formula in Δν, mass and metal is equally good within the errors, so the gain over it is one constant and one input. A small mass effect remains. The law is not for very metal-poor stars: at [M/H] = −2.7 it gives 0.38 where 0.31 ± 0.01 was measured. The two catalogues that passed the test share most of their light curves with the first one, since all come from Kepler. Giants of the red clump, which burn helium, do not follow the law. Above 1.6 Suns it gives values about 11% too high in the 40 stars we have.

**Use.** Anyone fitting mixed modes can take the formula as a starting value for q. Stars that miss it by much, 6 of 515 here, may be worth a closer look.
