---
id: neptune-16-1
name: Does Neptune keep time with 2003 SS422?
short_description: Two orbital fits keep the same 16-to-1 rhythm for ten million simulated years.
claim: In a four-giant-planet model, the 16-to-1 resonance angle of 2003 SS422 spans 328.5° for the MPC orbit and 331.6° for the JPL orbit over ±5 million years. Four other distant candidates each fail the same test in at least one fit.
claim_type: characterization
kind: trans-neptunian-dynamics
uat: [Trans-Neptunian objects, Orbital resonances, Celestial mechanics]
moving: true
discoverer: Wentao Li (@VictorLiwentao)
github: [VictorLiwentao]
discovered_date: '2026-12-25'
viewer: solar-orbit
coords: {ra_deg: 34.72680722, dec_deg: -1.38583187, epoch_mjd: 61200.0}
identifiers: ['2003 SS422', 'K03Sg2S']
summary_rows:
- label: One trip around the Sun
  value: About 16 Neptune years
  dim: Roughly 2,640 Earth years
- label: Simulated span
  value: 10 million years
  dim: Two catalog solutions tested in both directions
- label: Gap in the angle
  value: 28.4° to 31.5°
  dim: Unvisited sector around zero
viewer_data:
  el: {a: 192.8903925, e: 0.7944866, i: 16.80490, node: 151.12621, peri: 207.03086, M0: 2.48499, n: 0.00036791, epoch: 2461200.5}
  obs_jd: 2461200.5
images:
  cutout: findings/assets/neptune-16-1/angle.webp
  cutout_label: Simulation of the resonance angle within 40,000 years of 2026. The arcs show the full ten-million-year ranges. Ring radii separate the two solutions.
  crosshair: false
  figure: findings/assets/neptune-16-1/comparison.webp
  figure_caption: Five distant candidates. Starting at the center, each bar ends when the sampled angle first spans 360° or the five-million-year integration ends.
credit:
  observed_by: Observers contributing to the Minor Planet Center and JPL small-body solutions
  measured_by: Wentao Li, orbital simulations and catalog comparison
  found_by: Wentao Li (@VictorLiwentao), with AI assistance from GPT-6.3 Astra (OpenAI).
data:
  survey: Minor Planet Center and NASA JPL Solar System Dynamics
  release: MPCORB and JPL ELEMENTS retrieved in December 2026, JPL DE440s
  usage_rules: Public catalog elements and derived simulations. Sources and software credits in README.
known_check:
  date: '2026-12-25'
  sources: [MPCORB, JPL ELEMENTS, Skydex, GitHub PRs, arXiv]
  result: The body is known. The exact designation search returned no matching Skydex study or arXiv metadata record. This misses papers listing the object only in tables. OpenAlex, Zenodo and live orbital services were unavailable during checks. No priority claim.
reported_to: not yet
reproduce:
  command: python3 -B findings/code/neptune-16-1/replay.py
  data_inputs: Included tables for the quick check with Python, pandas and NumPy. REBOUND 4.5.0 for the full integration.
  files:
    - path: findings/code/neptune-16-1/DE440.csv
      label: DE440.csv
    - path: findings/code/neptune-16-1/README.md
      label: README.md
    - path: findings/code/neptune-16-1/angle.csv
      label: angle.csv
    - path: findings/code/neptune-16-1/elements.csv
      label: elements.csv
    - path: findings/code/neptune-16-1/export_tables.py
      label: export_tables.py
    - path: findings/code/neptune-16-1/figures.py
      label: figures.py
    - path: findings/code/neptune-16-1/grid_0.5.csv
      label: grid_0.5.csv
    - path: findings/code/neptune-16-1/nominal_0.25.csv
      label: nominal_0.25.csv
    - path: findings/code/neptune-16-1/nominal_0.5.csv
      label: nominal_0.5.csv
    - path: findings/code/neptune-16-1/pointings.csv
      label: pointings.csv
    - path: findings/code/neptune-16-1/replay.py
      label: replay.py
    - path: findings/code/neptune-16-1/run_all.sh
      label: run_all.sh
    - path: findings/code/neptune-16-1/sample.py
      label: sample.py
    - path: findings/code/neptune-16-1/screen.csv
      label: screen.csv
    - path: findings/code/neptune-16-1/test_orbits.py
      label: test_orbits.py
---

## Plain-language summary

Neptune circles the Sun about sixteen times while 2003 SS422 goes around once. In simulations using two catalog orbits, the timing rocks back and forth for ten million years without slipping a full cycle.

## Introduction

A period ratio near a whole number can happen by chance. A stronger test tracks whether the angle that describes the timing stays within part of a circle.

## Methods

I screened 127 catalog orbits near whole-number ratios and examined five that passed a short test above fourteen Neptune years. I used [REBOUND](https://rebound.readthedocs.io/) to follow the four giant planets and each candidate for five million years in both directions from 2026. I repeated shorter runs with smaller steps and varied the starting orbit of 2003 SS422.

## Results

For 2003 SS422 the angle ranged from 16.4° to 344.9° with the Minor Planet Center orbit and from 13.7° to 345.2° with the JPL orbit. All eleven additional starting points along the line through the two fits stayed bounded for two million years each way. In contrast, changing the orbit's size by three astronomical units in either direction broke the pattern.

## Discussion

The two fits share observations, and the extra starting points sample only selected directions of uncertainty. The calculations support a candidate 16-to-1 resonance for this known object. New positions and a full sample of orbits consistent with the measurements could test how often that conclusion holds.
