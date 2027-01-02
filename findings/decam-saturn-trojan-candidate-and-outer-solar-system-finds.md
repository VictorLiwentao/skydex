---
id: decam-saturn-trojan-candidate-and-outer-solar-system-finds
name: "Saturn Trojan OS01"
batch_count: 340
short_description: "A Trojan of Saturn trailing the planet, and 339 more uncatalogued Solar System candidates"
claim: "OS01, found in the public OrbitSift-D25 catalogue of Dark Energy Camera detections and then in Canada-France-Hawaii Telescope images from 2017 and 2019, is a Trojan of Saturn on the trailing (L5) side: 7.5 years of positions give a = 9.52302 ± 0.00007 au, and 61 of 61 orbits drawn from the fit stay behind Saturn for 11,000 years in both directions. The same search gave 325 Jupiter Trojan candidates, 9 objects between Jupiter and Neptune and 5 beyond Neptune, none of them in the Minor Planet Center's orbit catalogue."
claim_type: new discovery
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
  fov_arcsec: 13
  figure: "findings/assets/decam-saturn-trojan-candidate-and-outer-solar-system-finds/path.webp"
  figure_caption: "Simulated path of OS01 in a frame that turns with Saturn, from 1,200 years ago to 2,400 years ahead. Swings in distance are drawn 3 times larger."
coords:
  ra_deg: 211.916571
  dec_deg: -3.219581
  epoch_mjd: 60799.18249
identifiers: ["OS01"]
summary_rows:
  - label: Saturn Trojan
    value: "1"
    dim: "OS01, 8.7 au from the Sun, magnitude about 22.9"
  - label: Jupiter Trojan candidates
    value: "325"
    dim: "300 ahead of Jupiter, 25 behind"
  - label: Between Jupiter and Neptune
    value: "9"
    dim: "mostly Centaurs; OS02 and OS07 are followed for more than four years"
  - label: Beyond Neptune
    value: "5"
    dim: "31 to 37 au from the Sun when seen; OS03 is followed for almost seven years"
  - label: OS01 observed
    value: "18 nights, 32 detections"
    dim: "2017-12-25 to 2025-06-30"
  - label: OS01 orbit
    value: "a = 9.52302 ± 0.00007 au"
    dim: "e = 0.101, i = 20.7°"
  - label: OS01 stays behind Saturn
    value: "61 of 61 test orbits"
    dim: "11,000 years back and ahead; 0 of 61 with Saturn's pull removed"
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
    - path: findings/code/decam-saturn-trojan-candidate-and-outer-solar-system-finds/os01_older_sightings.csv
      label: "OS01 in 2017, 2019 and 2023"
    - path: findings/code/decam-saturn-trojan-candidate-and-outer-solar-system-finds/older_sightings_os02_os03_os07_os13.csv
      label: "OS02, OS03, OS07 and OS13 in other years"
    - path: findings/code/decam-saturn-trojan-candidate-and-outer-solar-system-finds/jupiter_trojans.csv
      label: "Orbits of the 325 Jupiter Trojan candidates"
    - path: findings/code/decam-saturn-trojan-candidate-and-outer-solar-system-finds/jupiter_trojan_detections.csv
      label: "Their detections"
  repo: null
  data_inputs: "OrbitSift-D25, https://doi.org/10.5281/zenodo.25800843; CFHT MegaCam images 2236823, 2365698, 2365704, 2365707, 2365708, 2366517 and 2367861 (OS01), 2423561 to 2423564 and 2424121 to 2424123 (OS03), 2870414 to 2870416, 2870547 to 2870549 and 2870718 to 2870720 (OS07), 3015767, 3015768 and 3015771 (OS13) and 3180774 to 3180776 (OS02) from the Canadian Astronomy Data Centre"
credit:
  observed_by: "The Dark Energy Camera on the Blanco telescope at CTIO (NSF NOIRLab) and MegaCam on the Canada-France-Hawaii Telescope, and the many teams whose public exposures are used"
  measured_by: "Gioele Cerati (OrbitSift-D25 catalogue). Orbits by Wentao Li, with AI assistance from Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li, Samir Mohammad and Mithil Salunkhe, with AI assistance from Claude Opus 5.6 (Anthropic)"
data:
  survey: "DECam and CFHT MegaCam public archives"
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

We found 340 uncatalogued small bodies in public images, and one of them travels on Saturn's own orbit, trailing behind the planet. Jupiter has thousands of such companions, called Trojans, but the only other one of Saturn that we know of is [2019 UO14](https://arxiv.org/abs/2409.19725), which is on the other side, ahead of the planet.

## Introduction

Jupiter's pull clears most objects out of Saturn's Trojan zones, so each one that remains helps show how long a small body can last there. We searched [OrbitSift-D25](https://doi.org/10.5281/zenodo.25800843), a new public catalogue of 1.8 billion single-night detections by the Dark Energy Camera, for anything moving slowly enough to be at Jupiter's distance or beyond.

## Methods

We linked detections across nights, fitted an orbit under the pull of the Sun and planets, and kept objects that the orbit then recovered in further exposures. The same search on a scrambled sky, which holds no real objects, gave no link with an evidence score above 22.1, while each of the 15 distant objects scores at least 26.9. We also looked at the camera images for those 15, and each object is visible and moves. We did not inspect images of the Jupiter Trojan candidates.

To test OS01 in other years, we first added together seven Dark Energy Camera images from June and July 2023 along the paths its orbit allowed. A faint signal of 5.3 sigma appeared on one of them, and searches along empty paths gave one as strong less than 1% of the time. The orbit refitted with it pointed to seven Canada-France-Hawaii Telescope images from December 2017 and January 2019.

We then looked for the other 14 distant objects in other years, both in the catalogue and in Canada-France-Hawaii images, along the line each orbit allowed. We kept a match only if one orbit fits every sighting within about half an arcsecond.

## Results

**Saturn Trojan.** OS01 is in all seven Canada-France-Hawaii images, within 2 arcseconds of the prediction, and it moves between the four frames of 5 January 2019. As a blind test we fitted the orbit without the 2017 image: OS01 was 0.2 arcseconds from the place that fit gave.

![Six images from the Canada-France-Hawaii Telescope, each with the faint object circled, from 25 December 2017 to 13 January 2019.](findings/assets/decam-saturn-trojan-candidate-and-outer-solar-system-finds/older.webp)

In all 61 orbits we tested, OS01 stays between about 11° and 161° behind Saturn for 11,000 years back and ahead, and one full swing takes about 1,000 years. None of the 61 stays there when Saturn's pull is removed. It is a temporary companion: all 61 orbits arrive on this side between about 11,000 and 14,000 years ago, and 11 of the 61 have left by 20,000 years from now.

![Map of the Solar System seen from above, showing the Saturn Trojan, two groups of Jupiter Trojan candidates, and 14 more distant objects.](findings/assets/decam-saturn-trojan-candidate-and-outer-solar-system-finds/map.webp)

**Jupiter Trojan candidates.** Of the 325, 300 are ahead of Jupiter and 25 behind. That imbalance and the clumps on the map probably reflect where and when the camera was pointed.

**Longer tracks.** Four of the other 14 turned up in other years: OS02 in 2025, OS03 in 2019, 2020, 2021 and 2023, OS07 in 2021 and 2023, and OS13 in 2024.

![Six images from the Canada-France-Hawaii Telescope with OS03, OS07, OS13 and OS02 circled, from 2019 to 2025.](findings/assets/decam-saturn-trojan-candidate-and-outer-solar-system-finds/four.webp)

**Between Jupiter and Neptune.** These nine are mostly Centaurs, icy bodies on unstable orbits. OS02 is the best measured, with 32 nights from 2021 to 2025.

| Object | Nights | Seen | Distance (au) | Closest to Sun (au) | a (au) | e | i (°) |
|---|---:|---|---:|---:|---:|---:|---:|
| OS02 | 32 | 2021 to 2025 | 14.7 | 14.4 | 63.25 | 0.77 | 26 |
| OS05 | 9 | 2022 | 21.4 | 18.9 | 21.6 | 0.12 | 18 |
| OS07 | 13 | 2021 to 2026 | 17.5 | 13.1 | 19.34 | 0.32 | 28 |
| OS08 | 7 | 2023 | 15.4 | 15.1 | 20.9 | 0.28 | 26 |
| OS10 | 8 | 2024 | 18.4 | 15.0 | 40.2 | 0.63 | 11 |
| OS11 | 7 | 2022 | 13.6 | 13.1 | 24.08 | 0.46 | 9 |
| OS13 | 18 | 2024 to 2025 | 6.3 | 6.3 | 10.319 | 0.39 | 13 |
| OS14 | 10 | 2026 | 5.4 | 5.0 | 9.44 | 0.47 | 9 |
| OS15 | 8 | 2023 | 6.1 | 5.3 | 6.13 | 0.14 | 20 |

**Beyond Neptune.** OS03 stands out for its long orbit, with a = 143.9 ± 0.1 au, which never brings it closer than 35.3 au to the Sun. Our first value, from two months of data, was 150 ± 8 au. The longer track puts it just under the 150 au often used to mark extreme objects.

| Object | Nights | Seen | Distance (au) | Closest to Sun (au) | a (au) | e | i (°) |
|---|---:|---|---:|---:|---:|---:|---:|
| OS03 | 20 | 2019 to 2026 | 36.2 | 35.3 | 143.9 | 0.75 | 27 |
| OS04 | 11 | 2026 | 32.6 | 31.2 | 43.1 | 0.28 | 12 |
| OS06 | 7 | 2020 to 2021 | 31.6 | 30.7 | 67 | 0.54 | 41 |
| OS09 | 8 | 2023 to 2024 | 31.4 | 31.0 | 36.48 | 0.15 | 12 |
| OS12 | 6 | 2026 | 36.6 | 33.3 | 59 | 0.44 | 18 |

## Discussion

OS01 is now followed over 7.5 years, so its place on Saturn's orbit no longer depends on a short arc. The 2023 signal is too faint to see in any single image, but the orbit does not need it: a fit without it gives the same place to 0.2 arcseconds. In the image of 8 January 2019 OS01 blends with a neighbour, and its position there is 0.6 arcseconds off. The other 339 objects remain candidates. We found no certain match in another year for the remaining ten distant ones. OS12 is the weakest of the 15 distant objects, with eight detections, and may not survive follow-up. OS15 and about 60 of the Jupiter Trojan candidates may match older sightings that were never identified. Many Jupiter Trojan orbits here are too loose to compare with other years, so some of those bodies could have been seen before.
