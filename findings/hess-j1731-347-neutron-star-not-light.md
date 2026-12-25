---
id: hess-j1731-347-neutron-star-not-light
name: The lightest neutron star may be an ordinary one
short_description: "The neutron star said to weigh only 0.77 Suns may have looked light for two reasons. Correct both and it weighs 1.4"
claim: "The published mass of 0.77 Suns for the neutron star in HESS J1731-347 is not robust. It rests on a dust sheet that the star's own X-ray images rule out at the strength assumed, and on soft light that only one camera sees. A second analysis, with dust matched to the images and no light below 1 keV, gives 1.42 Suns (68% range 1.14 to 1.60) at the same distance of 2.5 kiloparsecs."
claim_type: independent test of a published result
kind: compact-object
uat:
- Neutron stars
- Compact objects
- Supernova remnants
- Interstellar dust
moving: false
discoverer: "Wentao Li (@VictorLiwentao)"
discovered_date: '2026-12-25'
viewer: figure
images:
  cutouts:
  - src: findings/assets/hess-j1731-347-neutron-star-not-light/glow1_observed.webp
    label: "Chandra 2008 + 2021 · the real glow"
    crosshair: null
  - src: findings/assets/hess-j1731-347-neutron-star-not-light/glow2_paper.webp
    label: "Simulated · dust as in the 2022 paper"
    crosshair: null
  - src: findings/assets/hess-j1731-347-neutron-star-not-light/glow3_even.webp
    label: "Simulated · same dust, spread evenly"
    crosshair: null
  crosshair: false
  fov_arcsec: 144
  scale_label: '30" (1.2 light-years at 2.5 kpc)'
  figure: findings/assets/hess-j1731-347-neutron-star-not-light/why.webp
  figure_caption: "Move the dust, drop the soft light only one camera sees, and the lightest neutron star becomes ordinary: 1.4 Suns, if it is 2.5 kiloparsecs away."
coords:
  ra_deg: 263.01421
  dec_deg: -34.75461
  epoch_mjd: null
identifiers:
- XMMU J173203.3-344518
- HESS J1731-347
- G353.6-0.7
summary_rows:
- label: mass
  value: "1.42 Suns"
  dim: "68% range 1.14 to 1.60, 95% range 0.84 to 1.74, at 2.5 kpc"
- label: published in 2022
  value: "0.77 Suns"
  dim: "68% range 0.60 to 0.97"
- label: radius
  value: "10.2 km"
  dim: "68% range 8.6 to 11.8"
- label: glow of scattered light
  value: "1,117 ± 41 photons"
  dim: "the 2022 dust predicts 3,581, evenly spread dust 1,129"
- label: if 1.8 kpc away
  value: "1.07 Suns"
  dim: "68% range 0.87 to 1.21; radius only 7.9 km"
viewer_data: {}
reproduce:
  command: python3 findings/code/hess-j1731-347-neutron-star-not-light/reproduce.py
  files:
  - path: findings/code/hess-j1731-347-neutron-star-not-light/README.md
    label: What each file is, and the choices that matter
  - path: findings/code/hess-j1731-347-neutron-star-not-light/reproduce.py
    label: Glow test, masses and telescope comparison, from the tables
  - path: findings/code/hess-j1731-347-neutron-star-not-light/reproduce_output.txt
    label: Everything it prints
  - path: findings/code/hess-j1731-347-neutron-star-not-light/PLAN.md
    label: The plan written before any mass was fitted
  - path: findings/code/hess-j1731-347-neutron-star-not-light/DEVIATIONS.md
    label: What was done differently, why, and what speaks against us
  - path: findings/code/hess-j1731-347-neutron-star-not-light/DECISION.md
    label: The second analysis, method fixed beforehand
  - path: findings/code/hess-j1731-347-neutron-star-not-light/fit_mass.py
    label: The second analysis (needs the archive data and XSPEC)
  - path: findings/code/hess-j1731-347-neutron-star-not-light/fit_xspec.py
    label: The 2022 recipe and the new dust in XSPEC
  - path: findings/code/hess-j1731-347-neutron-star-not-light/extract_xmm.sh
    label: How the spectra were taken from the public data
  - path: findings/code/hess-j1731-347-neutron-star-not-light/fit_rivals.py
    label: Rival models
  - path: findings/code/hess-j1731-347-neutron-star-not-light/rivals.csv
    label: How well the rivals fit
  - path: findings/code/hess-j1731-347-neutron-star-not-light/tables/masses.csv
    label: All masses
  - path: findings/code/hess-j1731-347-neutron-star-not-light/tables/telescope_bands.csv
    label: Soft light in each telescope
  repo: null
  data_inputs: "XMM-Newton 0405680201, 0694030101, 0722090101, 0722190201; Chandra 9139, 11234, 22423, 22968, 23146; Suzaku 401099010; Swift 00037740001, 00037740002, 00037740003, 00043473001, 00043474001. All public."
credit:
  observed_by: "ESA XMM-Newton, NASA Chandra, JAXA/NASA Suzaku, NASA Swift, ESA Gaia (distance)"
  measured_by: "Wentao Li, with Claude Opus 5.6 (Anthropic). The first mass is by Doroshenko et al. (2022)."
  found_by: "Wentao Li, with Claude Opus 5.6 (Anthropic)"
data:
  survey: XMM-Newton
  release: XMM-Newton Science Archive, Chandra Data Archive, HEASARC
  usage_rules: "Public archive data. The 2022 mass and radius samples in one picture are from Zenodo 8232233 (CC BY 4.0)."
known_check:
  date: '2026-12-25'
  sources:
  - OpenAlex, the 472 works listed as citing the 2022 paper, by title and abstract, and the arXiv full text of 356 of them
  - The works citing the paper on the star's dust glow, and those citing Alford & Halpern (2023)
  - arXiv and general web searches
  - Skydex, all entries, searched by name
  result: "Nobody has published that the place of the dust, or the disagreement between the cameras, lowers this mass. Closest is Alford & Halpern (2023), who note that the effect of the dust depends on where it is, and who blame the low mass on the distance and on the uniform carbon atmosphere. Landstorfer et al. (2022) had already found that the glow does not tell a thin sheet from evenly spread dust; what is new is the test of its strength and what that does to the mass."
reported_to: not yet
---

## Plain-language summary

In 2022 a neutron star was weighed at only 0.77 Suns, lighter than standard supernova theory allows, and well over a hundred papers have since used it to discuss exotic matter. We weighed it again with the same data and found two likely reasons why it looked light. With both corrected it comes out at about 1.4 Suns, like most neutron stars, if it is 2.5 kiloparsecs (8,000 light-years) away. If it is much closer, the answer is less clear.

## Introduction

The mass of the neutron star in the supernova remnant HESS J1731-347 comes from the colours of its X-ray light and its distance, assuming a surface of pure carbon ([Doroshenko et al. 2022](https://doi.org/10.1038/s41550-022-01800-1)). Supernova theory makes nothing below about 1.17 Suns ([Suwa et al. 2018](https://arxiv.org/abs/1808.02328)), so 0.77 would be something new. On the way to us, dust scatters part of the soft X-rays into a faint glow around the star. How much light one thinks is lost that way changes the mass.

## Methods

We repeated the 2022 analysis on the same three XMM-Newton observations and got a similar answer, 0.71 Suns (68% range 0.56 to 0.89). Then we tested two of its assumptions one at a time. The 2022 paper put all the dust in one sheet at 88% of the way to the star, so we compared the glow this predicts with the real glow in Chandra and XMM-Newton images. We also asked whether the cameras agree on the soft light.

Last came a second analysis by a separate AI agent, which was given the dust layout but not our masses. It wrote down its method before fitting any mass: light from 1 to 5 keV in every camera, a circle of 20 arcseconds around the star instead of 50, and calibration errors included.

## Results

![Each correction alone, then both, then the second analysis. The blue and orange rows hold counting errors only.](findings/assets/hess-j1731-347-neutron-star-not-light/steps.webp)

![Four instruments against one model, which was fitted to the MOS cameras. Bars are counting errors.](findings/assets/hess-j1731-347-neutron-star-not-light/telescopes.webp)

- **The dust.** Between 11 and 56 arcseconds from the star Chandra sees 1,117 ± 41 photons of glow. The 2022 sheet predicts 3,581, the same dust spread evenly along the way 1,129. Dust laid out to fit the images raises the mass from 0.71 to 1.07 Suns; other layouts that fit give 0.93 to 1.20.
- **The soft light.** Around 1 keV XMM-Newton's pn camera records 1.37 ± 0.05 times what the model expects and its MOS cameras 0.90 ± 0.05. Chandra, Suzaku and Swift together give 0.93 (+0.09, -0.08). Leaving out pn light below 1.2 keV raises the mass from 0.71 to 1.25 Suns.
- **Both.** Together they give 1.40 Suns (1.25 to 1.51, counting errors only), or 1.30 with another dust layout. The second analysis gives 1.42 (1.14 to 1.60) and a radius of 10.2 km (8.6 to 11.8). The chance of a mass below 1 Sun is 8%. A second carbon atmosphere model gives 1.34 (0.99 to 1.49).

![Mass and size in the 2022 paper (samples: Zenodo 8232233, CC BY 4.0) and in the second analysis.](findings/assets/hess-j1731-347-neutron-star-not-light/mass_radius.webp)

## Discussion

A light star is no longer needed, but it is not ruled out: our 95% range reaches down to 0.84 Suns. These points could still change the answer.

- **Distance.** We used 2.5 kiloparsecs, as in 2022, from a star next to it on the sky; Gaia DR4 confirms that star's distance. A new study puts the remnant at 1.8 ([Liu et al. 2026](https://arxiv.org/abs/2607.01886)), and the glow itself leans that way too, by about 2 sigma. There the fit gives 1.07 Suns and a radius of only 7.9 km, too small for an ordinary neutron star, so the simple carbon surface itself would be in doubt.
- **The surface.** With the first atmosphere model a star of 1.4 Suns and 12 km fits nearly as well as the best fit. With the second it fits clearly worse, unless it is about 3 kiloparsecs away. Two blackbodies, or a normal star with a hot spot, fit as well as carbon.
- **The 2014 observation.** It was left out in 2022 and in our main number. Added to the second analysis it lowers the mass to 1.15 (0.81 to 1.54), and we do not know why. Above 1.2 keV it agrees with the rest.
- **The camera.** We chose the 1.2 keV cut after seeing the cameras disagree, and we do not know the cause. In 19 similar sources pn also reads high, by 11 ± 4%; in the same test this star reads 25 ± 7% high.
- **The dust.** [Landstorfer et al. (2022)](https://doi.org/10.1051/0004-6361/202142334) already found that the glow cannot tell a thin sheet from evenly spread dust. The images rule out the 2022 sheet at its full strength. One that scatters a third as much is disfavoured, not excluded.

We read the 2022 paper as a preprint, because the journal page could not be opened. A deep Chandra spectrum would settle the soft light, and a firm distance would settle the mass.
