---
id: hd-7977-missed-the-solar-system
name: HD 7977 did not graze the Solar System
short_description: "The star said to have brushed past the Sun 2.5 million years ago missed by 2.7 parsecs. A hidden companion fooled Gaia"
claim: "HD 7977 passed the Sun at 2.7 parsecs (95% range 2.3 to 3.2) almost 3 million years ago, not at the published 0.01 to 0.6 parsecs. Gaia DR4's own images show its red dwarf companion in motion, on an orbit of about 41 years, and the star's swing around it had cancelled nearly all of its drift across the sky while Gaia was watching."
claim_type: independent test of a published result
kind: stellar-flyby
uat:
- Close encounters
- Oort Cloud
- Astrometric binary stars
- Long period comets
moving: false
discoverer: "Wentao Li (@VictorLiwentao), Samir Mohammad, Mithil Salunkhe"
discovered_date: '2026-12-25'
viewer: figure
images:
  cutouts:
  - src: findings/assets/hd-7977-missed-the-solar-system/companion-2015.webp
    label: "2015 · Gaia, star removed (centre)"
    crosshair: [0.776, 0.683]
  - src: findings/assets/hd-7977-missed-the-solar-system/companion-2016.webp
    label: "2016 · Gaia, star removed (centre)"
    crosshair: [0.776, 0.683]
  - src: findings/assets/hd-7977-missed-the-solar-system/companion-2017.webp
    label: "2017 · Gaia, star removed (centre)"
    crosshair: [0.776, 0.683]
  - src: findings/assets/hd-7977-missed-the-solar-system/companion-2018.webp
    label: "2018 · Gaia, star removed (centre)"
    crosshair: [0.776, 0.683]
  - src: findings/assets/hd-7977-missed-the-solar-system/companion-2019.webp
    label: "2019 · Gaia, star removed (centre)"
    crosshair: [0.776, 0.683]
  fov_arcsec: 0.66
  figure: findings/assets/hd-7977-missed-the-solar-system/flyby.webp
  figure_caption: "The flyby as published (orange) and as measured here (blue, with its 95% range). The Sun sits inside its cloud of comets. Left: the companion in Gaia's images, year by year. The crosshair stays at its 2015 place."
coords:
  ra_deg: 20.131652
  dec_deg: 61.882522
  epoch_mjd: null
identifiers:
- HD 7977
- Gaia DR4 510911618569239040
- TYC 4034-1077-1
- BD+61 250
- TIC 444593991
summary_rows:
- label: closest pass
  value: "2.7 parsecs"
  dim: "95% range 2.3 to 3.2 (8.7 light-years)"
- label: when
  value: "2.6 to 3.0 million years ago"
- label: true motion of the pair
  value: "2.5 ± 0.2 mas/yr"
  dim: "Gaia DR3 listed 0.14"
- label: companion
  value: "0.43 ± 0.04 Suns"
  dim: "80 times fainter, 234 mas away in 2017"
- label: orbit
  value: "41 ± 1.5 years"
  dim: "13.6 au, eccentricity 0.43 ± 0.06"
viewer_data: {}
reproduce:
  command: python3 findings/code/hd-7977-missed-the-solar-system/reproduce.py
  files:
  - path: findings/code/hd-7977-missed-the-solar-system/README.md
    label: What each file is, and the choices that matter
  - path: findings/code/hd-7977-missed-the-solar-system/reproduce.py
    label: Orbit, true motion, closest pass and all tests, from the tables below
  - path: findings/code/hd-7977-missed-the-solar-system/image_model.py
    label: Finds the companion in Gaia's images, and plants false ones as a test
  - path: findings/code/hd-7977-missed-the-solar-system/fetch.py
    label: Downloads the raw Gaia files
  - path: findings/code/hd-7977-missed-the-solar-system/results.json
    label: Every number the fit prints
  - path: findings/code/hd-7977-missed-the-solar-system/gaia_positions.csv
    label: Gaia's position of the star at 114 visits
  - path: findings/code/hd-7977-missed-the-solar-system/image_likelihood_a.csv
    label: What the images say about a companion at 109 visits, first table
  - path: findings/code/hd-7977-missed-the-solar-system/image_likelihood_b.csv
    label: The same, second table
  - path: findings/code/hd-7977-missed-the-solar-system/companion_track.csv
    label: Companion position in eight time bins
  - path: findings/code/hd-7977-missed-the-solar-system/orbit_samples.csv
    label: 1,500 orbits drawn from the fit
  - path: findings/code/hd-7977-missed-the-solar-system/planted_companions.csv
    label: 393 planted companions, true and recovered
  - path: findings/code/hd-7977-missed-the-solar-system/real_pairs.csv
    label: Eleven known pairs measured the same way
  - path: findings/code/hd-7977-missed-the-solar-system/reference_stars.csv
    label: The 131 single stars used for calibration
  repo: null
  data_inputs: Gaia DR4 epoch images and epoch astrometry from the ESA archive (fetch.py), and the line-spread library of Marquart (2026), doi:10.5281/zenodo.25374000.
credit:
  observed_by: ESA Gaia, and Tycho-2 for the 1991 position
  measured_by: "Gaia DPAC. Orbit and flyby by Wentao Li, Samir Mohammad, Mithil Salunkhe, with Claude Opus 5.6 (Anthropic). The companion was first listed by Marquart (2026)."
  found_by: "Wentao Li, Samir Mohammad, Mithil Salunkhe, with Claude Opus 5.6 (Anthropic)"
data:
  survey: Gaia
  release: Gaia DR4
  usage_rules: Public archive data. Acknowledgement for ESA/Gaia/DPAC.
known_check:
  date: '2026-12-25'
  sources:
  - arXiv search for HD 7977 (8 papers), and full texts of the ones cited here
  - OpenAlex full-text search for HD 7977 and its Gaia number, December 2026
  - Zenodo and general web searches
  - Skydex, all entries of 2026-12-25, searched by name, Gaia number and topic
  result: "No published work corrects the flyby for the companion. Closest are Taylor (2026) and Vats (Zenodo 24885340), who trace back the motion listed in Gaia DR4 and get 0.62 and 0.55 to 0.63 parsecs, and Marquart (2026), whose catalogue of 353,837 close pairs lists the companion and its rough motion but not the flyby."
reported_to: not yet
---

## Plain-language summary

HD 7977 is known as the star that may have grazed the Solar System 2.5 million years ago, close enough to send comets our way and to change Earth's orbit. It did not. The star has a faint companion, its swing around that companion hid its sideways motion from Gaia, and with the swing taken out the star passed almost 9 light-years away.

## Introduction

Traced back from Gaia DR3, HD 7977 came within 0.01 parsecs of the Sun ([Dybczyński et al. 2024](https://arxiv.org/abs/2312.11124)) or 0.06 ([Bailer-Jones 2022](https://arxiv.org/abs/2207.06258)). It became a suspect in changes of Earth's orbit ([Kaib & Raymond 2024](https://arxiv.org/abs/2402.08734), disputed by [Zeebe & Hernandez 2025](https://arxiv.org/abs/2506.10158)), in comet impacts at the start of the ice ages ([Cao et al. 2025](https://arxiv.org/abs/2511.11814)) and in a comet shower that would still be going on ([Kaib & Raymond 2026](https://arxiv.org/abs/2606.25069)). Two of these teams noted that an unseen companion would make the distances unreliable. Gaia DR4 lists a motion that gives 0.62 parsecs ([Taylor 2026](https://doi.org/10.3847/2515-5172/aeccdb)), and a new catalogue of close pairs shows a faint companion ([Marquart 2026](https://arxiv.org/abs/2612.32202)). What decides the flyby is the motion of the pair as a whole, and nobody had measured it.

## Methods

We followed the companion through Gaia's own images at 109 visits between 2014 and 2020. It is 80 times fainter than the star and only 0.23 arcseconds away, so we first learned the exact shape of a star in these images from 131 single stars in the same field. We then fitted one orbit to the companion's track, to Gaia's positions of the star and to its 1991 position from Tycho-2, removed the star's swing, and traced the pair and the Sun back through the Galaxy. As a test we planted 393 companions like this one in the single stars, and they came back without bias.

## Results

![The star, its companion and the straight path of the pair on the sky from 1990 to 2034, computed from the fitted orbit.](findings/assets/hd-7977-missed-the-solar-system/swing.webp)

![Left: the companion's distance west of the star in eight time bins, with the fitted orbit and its 95% range. The dashed line is the motion a companion of this mass would need for a close pass. Right: where the star passed relative to the Sun.](findings/assets/hd-7977-missed-the-solar-system/evidence.webp)

| | Gaia DR3 as listed | Gaia DR4 as listed | This work |
|---|---:|---:|---:|
| Motion across the sky (mas/yr) | 0.14 | 0.47 | 2.5 ± 0.2 |
| Closest pass (parsecs) | 0.01 to 0.06 | 0.62 | 2.7 (2.3 to 3.2) |

- **The argument in short.** Seen from the star, the companion moves west at 6.4 ± 0.3 mas/yr. It holds 29% of the mass, so the star itself swings east at about 1.8. Gaia DR4 lists the star's light drifting west at 0.4, so the pair as a whole moves west at more than 2 mas/yr. Each mas/yr means about one parsec at the closest pass.
- **The two belong together.** Gaia's positions show the star being pulled towards the companion's place, within 3 degrees.
- **Why Gaia was fooled.** While Gaia gathered the DR3 data, the star's swing almost exactly cancelled the drift of the pair. The star seemed to stand still on the sky, as if it were flying straight away from the Sun.
- **A graze does not fit.** Holding the pair at the slow DR3 motion makes the fit far worse (-2 ln L rises by 626). Even without the images, the star's positions from Gaia and 1991 put the pass beyond 0.85 parsecs with 97.5% confidence.
- **No single ingredient carries the result.** Dropping the 1991 position, the companion's assumed mass or either half of the images gives 2.3 to 2.7 parsecs. Three models of the Galaxy agree to 0.02. A higher published velocity of the star (29.9 instead of 26.8 km/s) gives 2.4.
- **Check of the tracing.** Fed with the DR3 motion, our calculation returns the published pass: 0.010 parsecs, 2.47 million years ago.

## Discussion

A pass at 2.7 parsecs is ordinary: about 140 stars come that close every million years, at the rate of [Bailer-Jones et al. (2018)](https://arxiv.org/abs/1805.07581). HD 7977's tug on the comet cloud was roughly a thousand times weaker than in the proposed pass, so the comet orbits that seemed to need this star need another explanation.

Gaia's data cover only 5.5 of the orbit's 41 years. The companion pulls on Gaia's positions 16% more strongly than its brightness in the images predicts. We cannot explain that and left the factor free. Images and positions also prefer slightly different orbits, by about 2 sigma. Older catalogues lean our way (Tycho-2 lists 3.5 ± 2.0 mas/yr west), but photographic plates since 1903 scatter too much to decide. One adaptive-optics image would: in early 2027 the companion should be 187 ± 5 mas from the star at position angle 248 ± 1 degrees, and closing in.
