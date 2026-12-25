---
id: wide-binaries-extra-gravity-line-of-sight
name: Extra gravity in 36 wide star pairs, tested by direction
short_description: The reported 60% gravity boost in wide binaries shows up along our line of sight, not across the sky
claim: >-
  The strongest recent case for modified gravity in wide binaries (36 pairs, gravity 1.6 times Newton) comes from motion
  along the line of sight (2.45 times Newton) and not from motion across the sky (1.12 ± 0.15). One of its two
  leading pairs has a hidden companion found by others in Gaia DR4. The other rests on a starlight correction that
  APOGEE velocities show at only 0.21 ± 0.15 of the assumed size. With both dealt with, the pairs give
  1.20 ± 0.13 times Newton, which cannot tell Newton from standard MOND (1.18). A fresh set of 134 pairs cannot either.
claim_type: reanalysis
kind: wide binaries, tests of gravity
uat:
  - Wide binary stars
  - Modified Newtonian dynamics
  - Radial velocity
  - Astrometry
moving: false
discoverer: "Wentao Li (@VictorLiwentao)"
discovered_date: "2026-12-24"
viewer: figure
images:
  cutout: null
  survey: auto
  fov_arcsec: 240
  figure: findings/assets/wide-binaries-extra-gravity-line-of-sight/three_directions.webp
  figure_caption: >-
    Relative velocities of the 36 pairs, in units of their circular speed. The circle is the fastest speed Newton's
    gravity can hold. Seen as on the sky, all pairs stay inside; turned to the line of sight, two break out clearly.
coords:
  ra_deg: 158.0468
  dec_deg: 5.2490
  epoch_mjd: null
identifiers:
  - TYC 259-236-1
  - TYC 259-906-1
  - Gaia DR4 3861880665230888960
  - Gaia DR4 3858878375716469120
  - HD 189739
  - HD 189760
summary_rows:
  - label: across the sky
    value: 1.12 × Newton
    dim: "0.98 to 1.28; the 36 pairs with Gaia DR4 motions"
  - label: line of sight
    value: 2.45 × Newton
    dim: "1.93 to 3.15; same pairs, published velocities"
  - label: difference
    value: 2.5 sigma
    dim: "below the 3 sigma set in advance"
  - label: planned verdict
    value: undecided
    dim: "1.39 ± 0.20 × Newton after dropping 5 pairs with companion signs in DR4"
  - label: after both corrections
    value: 1.20 × Newton
    dim: "1.06 to 1.35; found after seeing the data"
  - label: 134 fresh pairs
    value: 1.00 × Newton
    dim: "± 0.17; MOND strength 0.2 ± 0.8 (0 Newton, 1 MOND)"
viewer_data: {}
reproduce:
  command: python3 findings/code/wide-binaries-extra-gravity-line-of-sight/analyze.py
  files:
    - path: findings/code/wide-binaries-extra-gravity-line-of-sight/analyze.py
      label: All numbers of this entry; add --variants for the planned variants
    - path: findings/code/wide-binaries-extra-gravity-line-of-sight/simulate.py
      label: Simulated Newtonian and MOND copies of the 36 pairs, with and without hidden companions
    - path: findings/code/wide-binaries-extra-gravity-line-of-sight/engine.py
      label: Orbit integral
    - path: findings/code/wide-binaries-extra-gravity-line-of-sight/mixture.py
      label: Fit of the fresh pairs with room for contaminated ones, and the MOND curve
    - path: findings/code/wide-binaries-extra-gravity-line-of-sight/select_fresh_pairs.py
      label: Selection cuts of the fresh sample (needs the Gaia DR4 catalogue)
    - path: findings/code/wide-binaries-extra-gravity-line-of-sight/pairs36.csv
      label: Published and Gaia DR4 velocities of the 75 pairs, the 36 marked
    - path: findings/code/wide-binaries-extra-gravity-line-of-sight/fresh_pairs.csv
      label: 134 fresh pairs at low acceleration and 381 control pairs
    - path: findings/code/wide-binaries-extra-gravity-line-of-sight/shift_pairs.csv
      label: 253 APOGEE pairs used to measure the starlight shift
    - path: findings/code/wide-binaries-extra-gravity-line-of-sight/PLAN.md
      label: Plan fixed before the new velocities were looked at
    - path: findings/code/wide-binaries-extra-gravity-line-of-sight/DEVIATIONS.txt
      label: Every departure from the plan
  repo: null
  data_inputs: >-
    Chae et al. 2026 data (Zenodo 22803893); Gaia DR4 gaia_source, nss_acceleration_astro and dr3_neighbourhood;
    SDSS APOGEE DR17 and DR19 velocities
credit:
  observed_by: "ESA Gaia (DPAC), SDSS APOGEE, and the observers of the published velocities (LCO, HARPS, MAROON-X)"
  measured_by: "Wentao Li, with Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li, with Claude Opus 5.6 (Anthropic). The 36-pair sample, its velocities and the original claim are by Chae et al. The hidden companion of HD 189760 was reported by Bayraktar and by Dufoing."
data:
  survey: Gaia, SDSS APOGEE
  release: Gaia DR4 (December 2026), SDSS DR17 and DR19
  usage_rules: Public data. Cite Gaia, SDSS and Chae et al. 2026 when reusing.
known_check:
  date: "2026-12-24"
  sources:
    - "Chae et al. 2026, ApJ 1013, 133 (arXiv:2601.21728): the claim"
    - "Saad & Ting, arXiv:2603.11015 (no boost in the same data) and the reply by Chae, Park & Yoon, arXiv:2610.40388"
    - "Pasquini et al., arXiv:2610.28220: 64 pairs with precise velocities, no anomaly"
    - "Gaia DR4 population tests on Zenodo, December 2026: 25219861, 25390378, 25572641, 24962685, 24696304, 24885330, 24904469, 24798823, 24848141"
    - "HD 189760 companion: Zenodo 25466850, 25572511 (Bayraktar), 25527777 (Dufoing, who also checked the other pairs for acceleration)"
    - "Skydex: gaia-mond-wide-binaries, gaia-dr4-12table-wide-binary-mond-test, gaia-dr4-epoch-astrometry-rv-wide-binary-mond-verdict, gaia-dr4-wide-binary-angular-harmonics-holdout (large samples, sky motions; the first three favour Newton)"
  result: "The debate and the HD 189760 companion are known. We found no earlier test of these 36 pairs direction by direction, and no earlier check of the starlight correction in APOGEE data."
reported_to: "not yet"
---

## Plain-language summary
Some astronomers think gravity gets stronger than Newton's law when it is very weak, and widely separated star pairs are a good place to look. The strongest recent case, 36 pairs with gravity 60% too strong, turns out to rest on motion toward and away from us, while the motion across the sky shows no clear excess.

## Introduction
Chae et al. (2026) measured gravity from the full 3D motion of 36 wide pairs and ruled out Newton; other teams find no anomaly. A real change in gravity must act equally in every direction, so splitting the motion by direction tests the claim without choosing a theory.

## Methods
We rebuilt the published measurement (1.56 times Newton; published 1.60), replaced the sky motions with Gaia DR4, and fitted sky and line of sight separately. The plan, including a fresh sample chosen by the same kind of cuts, was fixed before any new velocity was seen, and simulated skies with and without MOND gave back the right answer. The published correction for how starlight shifts at a star's surface (gravity and gas motion) was then tested on 253 pairs with APOGEE velocities; this last step was not in the plan.

## Results

![Gravity from sky and line-of-sight motion](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/assets/wide-binaries-extra-gravity-line-of-sight/chart.webp)

| Gravity compared with Newton | all directions | sky only | line of sight only |
|---|---|---|---|
| 36 pairs, as published | 1.56 (1.39 to 1.78) | 1.14 | 2.45 |
| 36 pairs, Gaia DR4 sky motions | 1.58 (1.41 to 1.79) | 1.12 | 2.45 |
| 31 pairs without companion signs (planned main result) | 1.39 (1.20 to 1.59) | 1.07 | 2.33 |
| Without HD 189739, starlight shift as measured | 1.20 (1.06 to 1.35) | 1.12 | 1.45 |
| 134 fresh pairs | 1.00 (0.85 to 1.19) | 0.96 | 0.78 |

Sky and line of sight differ by 2.5 sigma, a gap none of 250 simulated clean Newtonian sets reached; with hidden companions in 5 to 20% of pairs it is reached in 3 to 7% of sets. The starlight shift appears in APOGEE pairs at 0.21 ± 0.15 of the assumed size, while the same shift added by hand is recovered in full. For TYC 259-236-1 and TYC 259-906-1 that correction had supplied 0.29 of the 0.66 km/s; without the excess part, the pair is within one error bar of the Newtonian speed limit.

## Discussion
By the rules we fixed in advance the verdict is undecided, for the 36 pairs and for the fresh ones: neither set can separate Newton from the 18% average boost of standard MOND (QUMOND). The direct fit of the fresh pairs disfavours the 60% boost at 2.7 sigma, but only at about 2 sigma when measured against the closer control pairs, which come out slightly low. Gaia DR4's own line-of-sight velocities agree with the published ones within much larger errors, so the published velocities themselves are not in doubt; the correction applied to them is. The starlight test was made after seeing the results, and the correction was calibrated for optical light while APOGEE observes in the infrared, which may explain the mismatch. Velocities of TYC 259-236-1 and TYC 259-906-1 from a second, optical instrument to 0.05 km/s, with the shift measured line by line, would settle that pair. AI-assisted analysis, not peer reviewed; the authors of the original study have not been contacted.
