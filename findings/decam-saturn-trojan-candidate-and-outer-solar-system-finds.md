---
id: decam-saturn-trojan-candidate-and-outer-solar-system-finds
name: "Saturn Trojan candidate OS01, with 14 other distant objects and 325 Jupiter Trojan candidates"
batch_count: 340
short_description: "A small body that seems to share Saturn's orbit, trailing behind the planet"
claim: "OS01, found in the public OrbitSift-D25 catalogue of Dark Energy Camera detections, is a candidate Trojan of Saturn on the trailing (L5) side: 25 detections on 14 nights over 74 days give a = 9.525 ± 0.001 au, and 61 of 61 orbits drawn from the fit stay behind Saturn for 5,700 years in both directions. The same search gave 14 more objects beyond about 5 au and 325 Jupiter Trojan candidates that we could not match to a known or reported object."
claim_type: candidate
kind: Saturn Trojan
uat:
  - Trojan asteroids
  - Centaur group
  - Trans-Neptunian objects
moving: true
discoverer: "Wentao Li (@VictorLiwentao), Samir Mohammad (@eidolon3), Mithil Salunkhe (@mithils3)"
discovered_date: "2027-01-02"
viewer: figure
images:
  cutouts:
    - src: "findings/assets/decam-saturn-trojan-candidate-and-outer-solar-system-finds/sky1.webp"
      label: "DECam · 2025-04-22 05:18 UT"
      crosshair: [0.441, 0.50]
    - src: "findings/assets/decam-saturn-trojan-candidate-and-outer-solar-system-finds/sky2.webp"
      label: "DECam · 2025-04-22 05:29 UT"
      crosshair: [0.630, 0.47]
    - src: "findings/assets/decam-saturn-trojan-candidate-and-outer-solar-system-finds/sky3.webp"
      label: "DECam · 2025-05-04 04:36 UT"
      crosshair: [0.441, 0.50]
    - src: "findings/assets/decam-saturn-trojan-candidate-and-outer-solar-system-finds/sky4.webp"
      label: "DECam · 2025-05-04 04:40 UT"
      crosshair: [0.495, 0.495]
    - src: "findings/assets/decam-saturn-trojan-candidate-and-outer-solar-system-finds/sky5.webp"
      label: "DECam · 2025-04-17 06:07 UT"
      crosshair: [0.441, 0.50]
    - src: "findings/assets/decam-saturn-trojan-candidate-and-outer-solar-system-finds/sky6.webp"
      label: "DECam · 2025-04-17 06:24 UT"
      crosshair: [0.708, 0.446]
  fov_arcsec: 13
  figure: "findings/assets/decam-saturn-trojan-candidate-and-outer-solar-system-finds/path.webp"
  figure_caption: "Simulated path of OS01 in a frame that turns with Saturn, from 1,200 years ago to 2,400 years ahead. Swings in distance are drawn 3 times larger."
coords:
  ra_deg: 211.916571
  dec_deg: -3.219581
  epoch_mjd: 60799.18249
identifiers: ["OS01"]
summary_rows:
  - label: Observed
    value: "14 nights, 25 detections"
    dim: "2025-04-17 to 2025-06-30, magnitude about 22.9"
  - label: Orbit
    value: "a = 9.525 ± 0.001 au"
    dim: "e = 0.101, i = 20.7°, 8.66 au from the Sun"
  - label: Shares Saturn's orbit
    value: "61 of 61 test orbits"
    dim: "5,700 years back and ahead; 0 of 61 with Saturn's pull removed"
  - label: Also found
    value: "14 distant objects"
    dim: "5.4 to 36.7 au from the Sun"
  - label: Jupiter Trojan candidates
    value: "325"
    dim: "not in the MPC orbit catalogue"
reproduce:
  command: "python3 findings/code/decam-saturn-trojan-candidate-and-outer-solar-system-finds/check_trojan.py"
  files:
    - path: findings/code/decam-saturn-trojan-candidate-and-outer-solar-system-finds/check_trojan.py
      label: "Trojan test for OS01, with a control that removes Saturn's pull (--massless)"
    - path: findings/code/decam-saturn-trojan-candidate-and-outer-solar-system-finds/saturn_trojan_state.json
      label: "Starting positions: OS01, 60 orbits drawn from its errors, the Sun and giant planets"
    - path: findings/code/decam-saturn-trojan-candidate-and-outer-solar-system-finds/objects.csv
      label: "Orbits of the 15 distant objects"
    - path: findings/code/decam-saturn-trojan-candidate-and-outer-solar-system-finds/detections.csv
      label: "Their detections"
    - path: findings/code/decam-saturn-trojan-candidate-and-outer-solar-system-finds/jupiter_trojans.csv
      label: "Orbits of the 325 Jupiter Trojan candidates"
    - path: findings/code/decam-saturn-trojan-candidate-and-outer-solar-system-finds/jupiter_trojan_detections.csv
      label: "Their detections"
  repo: null
  data_inputs: "OrbitSift-D25, https://doi.org/10.5281/zenodo.25800843"
credit:
  observed_by: "The Dark Energy Camera on the Blanco telescope at CTIO (NSF NOIRLab) and the many teams whose public exposures are used"
  measured_by: "Gioele Cerati (OrbitSift-D25 catalogue). Orbits by Wentao Li, with AI assistance from Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li, Samir Mohammad and Mithil Salunkhe, with AI assistance from Claude Opus 5.6 (Anthropic)"
data:
  survey: "DECam public archive"
  release: "OrbitSift-D25 (Zenodo 10.5281/zenodo.25800843)"
  usage_rules: "CC BY 4.0. Its Gaia-based column, which is CC BY-NC, was not used."
known_check:
  date: "2027-01-02"
  sources:
    - "Minor Planet Center orbit catalogue, distant-object list and unidentified observations"
    - "Distant-object lists of Cerati, Huang et al. and Giorgi"
    - "All Skydex pages, and the data files of those about the Solar System"
  result: "No match for the 15 distant objects. OS15 has two older unidentified sightings within its position error, which we could not confirm or exclude. Of 327 Jupiter Trojans missing from the orbit catalogue, two were already on Skydex and are left out: OrbitSift31-ID41, and D005 of sky-hunt-itf-links-2026-12. About 60 of the remaining 325 have possible unidentified sightings by others."
reported_to: "not yet"
---

## Plain-language summary

We found a faint body that seems to travel around the Sun on Saturn's own orbit, trailing behind the planet. Jupiter has thousands of such companions, called Trojans, but the only confirmed one of Saturn that we know of is [2019 UO14](https://arxiv.org/abs/2409.19725), which is on the other side, ahead of the planet.

## Introduction

Jupiter's pull clears most objects from Saturn's Trojan zones, so any survivor shows how long a captured body can last there. We searched OrbitSift-D25, a new public catalogue of 1.8 billion single-night detections by the Dark Energy Camera, for slow-moving objects.

## Methods

We linked detections across nights, fitted an orbit under the pull of the Sun and planets, and kept objects that the orbit then recovered in further exposures. The same search on a scrambled sky, which holds no real objects, gave no link with an evidence score above 22.1, while every distant object here scores at least 26.9. We also looked at the camera images for all 15 distant objects, and each is visible and moves. We did not inspect images of the Jupiter Trojan candidates.

## Results

OS01 has the same average distance from the Sun as Saturn. Over 5,700 years back and ahead its angle from Saturn swings between about 27° and 173° behind the planet in all 61 orbits we tested, with one full swing taking about 1,200 years. None of the 61 stays there when Saturn's pull is removed.

| Object | Nights | Seen | Distance (au) | a (au) | e | i (°) |
|---|---:|---|---:|---:|---:|---:|
| OS01 | 14 | 2025 | 8.7 | 9.52 | 0.10 | 20.7 |
| OS02 | 31 | 2021 to 2024 | 14.7 | 63.25 | 0.77 | 26.3 |
| OS03 | 13 | 2026 | 36.2 | 150.2 | 0.77 | 27.1 |
| OS04 | 11 | 2026 | 32.6 | 43.1 | 0.28 | 11.6 |
| OS05 | 9 | 2022 | 21.4 | 21.6 | 0.12 | 18.3 |
| OS06 | 7 | 2020 to 2021 | 31.6 | 67.4 | 0.54 | 41.5 |
| OS07 | 9 | 2026 | 17.5 | 19.3 | 0.32 | 27.6 |
| OS08 | 7 | 2023 | 15.4 | 20.9 | 0.28 | 26.2 |
| OS09 | 8 | 2023 to 2024 | 31.4 | 36.48 | 0.15 | 12.5 |
| OS10 | 8 | 2024 | 18.4 | 40.2 | 0.63 | 10.8 |
| OS11 | 7 | 2022 | 13.6 | 24.08 | 0.46 | 9.0 |
| OS12 | 6 | 2026 | 36.6 | 59.1 | 0.44 | 17.7 |
| OS13 | 14 | 2025 | 6.3 | 10.32 | 0.39 | 13.2 |
| OS14 | 10 | 2026 | 5.4 | 9.44 | 0.47 | 8.5 |
| OS15 | 8 | 2023 | 6.1 | 6.13 | 0.14 | 20.0 |

OS02 is a Centaur followed for three years. OS03 is on a long orbit, with a = 150 ± 8 au, and never comes closer than about 35 au to the Sun.

## Discussion

The main limit is the 74-day arc of OS01, all from one season, so we call it a candidate. Recovering it in another year would settle whether it is a Trojan. OS12 is the weakest of the 15, with eight detections, and may not survive follow-up. A Jupiter Trojan that others saw only in another year could have escaped our comparison, because many of these orbits are too loose to run across years.
