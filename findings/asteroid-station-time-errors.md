---
id: asteroid-station-time-errors
name: Time errors of 167 asteroid-tracking stations, with dates
short_description: Many observatories time-stamp asteroids about half a second too early, often because fractions of a second are cut off
claim: >-
  Solving 19,767 close asteroid flybys together gives dated time offsets for the stations that observed them. At 167
  stations the reported times were off by more than 0.25 s in at least one period since 1995, nearly always too early, and
  72 of them were still off in data from the past year. One main cause can be seen in the data: time stamps sent without
  fractions of a second are 0.44 ± 0.07 s earlier than stamps with fractions from the same stations, as expected if the
  fractions are cut off and not rounded.
claim_type: measurement
kind: asteroid astrometry, timing errors
uat:
  - Near-Earth objects
  - Astrometry
  - Close encounters
  - Asteroids
moving: false
discoverer: "Wentao Li (@VictorLiwentao)"
discovered_date: "2026-12-25"
viewer: figure
images:
  cutout: null
  figure: findings/assets/asteroid-station-time-errors/clocks.svg
  figure_caption: "The 50 busiest stations of the table, 1998 to 2026. 12 o'clock is on time and each hour mark is one second."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers: []
summary_rows:
  - label: stations off at some time
    value: "167"
    dim: "by more than 0.25 s and 5 standard errors, repeated in two separate halves of the asteroids"
  - label: periods early / late
    value: "219 / 11"
    dim: "median of all 491 measured periods −0.42 s"
  - label: whole seconds minus fractions
    value: "−0.44 ± 0.07 s"
    dim: "same 23 stations; −0.5 s if the fraction is cut off, 0 if it is rounded"
  - label: whole seconds only in 2026
    value: "68 of 164 stations"
    dim: "stations with at least five nights whose digits are known"
  - label: past year
    value: "31% of flyby positions"
    dim: "came from stations that are off"
  - label: error on new flybys
    value: "0.62 to 0.34 s"
    dim: "typical error of a station night at 0.5 to 2 arcsec/s, before and after correction"
  - label: zero point
    value: "± 0.015 s"
    dim: "from 567 flybys tracked by radar"
viewer_data: {}
reproduce:
  command: python3 findings/code/asteroid-station-time-errors/reproduce.py
  files:
    - path: findings/code/asteroid-station-time-errors/results/station_offsets.csv
      label: The table, dated offsets by station code
    - path: findings/code/asteroid-station-time-errors/README.md
      label: How to read and use the table, method, and how to run everything from the raw data
    - path: findings/code/asteroid-station-time-errors/reproduce.py
      label: Prints every number of this entry from the tables
    - path: findings/code/asteroid-station-time-errors/results/station_history.csv
      label: Half-year means of the same stations
    - path: findings/code/asteroid-station-time-errors/results/all_periods.csv
      label: Every period of every station, without codes
    - path: findings/code/asteroid-station-time-errors/results/whole_seconds_pairs.csv
      label: The 23 stations that have sent whole seconds and fractions
    - path: findings/code/asteroid-station-time-errors/results/halves.csv
      label: Two separate halves of the asteroids, and the sideways control
    - path: findings/code/asteroid-station-time-errors/fit_flybys.py
      label: One orbit per flyby, with radar where it exists
    - path: findings/code/asteroid-station-time-errors/solve_offsets.py
      label: All stations together, with dates of change
    - path: findings/code/asteroid-station-time-errors/evidence.py
      label: Rules for calling a station off
    - path: findings/code/asteroid-station-time-errors/whole_seconds.py
      label: Whole seconds against fractions
    - path: findings/code/asteroid-station-time-errors/checks.py
      label: Planted offsets, flybys left out, impacts, NASA campaigns, JPL orbits, radar and other checks
  repo: null
  data_inputs: >-
    Minor Planet Center observations API (all near-Earth asteroids, read on 25 December 2026); JPL close approaches,
    orbits, DE440 and radar astrometry; star catalogue corrections of Eggl et al. 2020
credit:
  observed_by: "The observers who send astrometry to the IAU Minor Planet Center, and the radar teams at Goldstone and Arecibo"
  measured_by: "Wentao Li, with Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li, with Claude Opus 5.6 (Anthropic). That times are early on average, and that cut-off seconds can be a reason, was first reported by Farnocchia et al. 2022"
data:
  survey: IAU Minor Planet Center, JPL Solar System Dynamics
  release: Observations served on 25 December 2026
  usage_rules: Public data. Acknowledge the Minor Planet Center and JPL when reusing.
known_check:
  date: "2026-12-25"
  sources:
    - "Farnocchia et al. 2022, PSJ 3, 156 and Farnocchia et al. 2023, PSJ 4, 203: NASA and IAWN timing campaigns on 2019 XS and 2005 LW3, with causes of early times"
    - "arXiv:2612.23675 (2025 FA22): mostly early times again, and a call for a check over many objects"
    - "Vereš et al. 2017, Icarus 296, 139 (weights of observations) and Eggl et al. 2020, Icarus 339, 113596 (star catalogue corrections)"
    - "Seaman & Gibbs 2018, arXiv:1807.01370: shutter timing in hardware at the Catalina Sky Survey"
    - "Impacts timed by meteor cameras: 2022 WJ1 (arXiv:2411.14595), 2023 CX1 (arXiv:2509.12362), 2024 BX1 (arXiv:2403.00634)"
    - "ESA workshop on timing, October 2025 (ESA-S2P-EC-RP-0004), and web, arXiv and OpenAlex searches"
    - "Skydex findings and hunts (nothing on station time errors)"
  result: "Early times and their possible causes were known from single campaigns. We found no public table of dated offsets by station and no measurement of the cut-off fractions across the network."
reported_to: "not yet"
---

## Plain-language summary
When an asteroid races past Earth, a time stamp that is half a second off puts it kilometres from where it really was. We solved almost 20,000 flybys together and found 167 observing stations whose reported times have been off by more than a quarter of a second, nearly always too early. One main reason is simple: the fractions of a second are cut off.

## Introduction
Warnings about incoming asteroids rest on positions and times sent in by hundreds of telescopes. Timing campaigns on two asteroids showed that the times are early on average, but we found no public table that says which stations are off, by how much and since when.

## Methods
We fitted an orbit to every approach within 0.1 au since 1995 (1.24 million public positions from 1,378 stations), then solved all orbits, station offsets and dates of change together, with 567 radar-tracked flybys setting the zero. A station counts as off if at least eight asteroids show more than 0.25 s at more than five standard errors and two separate halves of them agree. The same search across the direction of motion, where a time error cannot act, finds no station, and 64 of 67 detectable offsets that we planted came back.

## Results

![Asteroid 2025 JA as 30 stations placed it, as reported and corrected](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/assets/asteroid-station-time-errors/flyby.svg)

- **How many:** 230 dated periods are off, 219 of them early, and 87 stations were off by more than 1 s at some time. In the past year 72 stations were still off, and they sent 31% of all flyby positions.
- **Cut-off seconds:** at 23 stations that have sent both kinds of time stamps, whole seconds are 0.44 ± 0.07 s earlier than stamps with fractions. Cutting the fraction off gives 0.5 s, rounding gives 0. In 2026, 68 of 164 stations sent whole seconds only.
- **It helps:** on flybys left out of the solution, the typical error of the listed stations falls from 0.62 to 0.34 s.

![Whole seconds against fractions](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/assets/asteroid-station-time-errors/cause.webp)

| Survey (code) | Reported minus true time |
|---|---|
| Mt. Lemmon (G96) | −0.46 ± 0.06 s until June 2016, 0.00 ± 0.03 s since |
| Pan-STARRS 1 (F51) | −0.46 ± 0.04 s until September 2022, −0.04 ± 0.06 s since |
| Pan-STARRS 2 (F52) | −0.50 ± 0.06 s until June 2022, −0.01 ± 0.06 s since |
| Catalina (703) | +4.6 ± 0.5 s from September 2008 to March 2009, −0.08 ± 0.03 s since December 2013 |
| LINEAR (704) | +6.1 ± 0.6 s until September 1999, then +0.07 ± 0.10 s |
| Spacewatch (691) | −0.67 ± 0.09 s, no change found |

The dates fit what is published: the Catalina Sky Survey, which runs Mt. Lemmon, shows shutter times taken in hardware from 31 May 2016, and the campaigns saw Pan-STARRS 2 at −0.5 s in 2021 and at zero in November 2022.

![Eight stations through the years](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/assets/asteroid-station-time-errors/histories.webp)

![Four tests](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/assets/asteroid-station-time-errors/tests.webp)

## Discussion
An offset is not proof of a wrong clock: a slow shutter, the software or a conversion acts the same way. Many stations are run by volunteers, and many have fixed their times since. Orbit computers already allow for unknown time errors, so our corrections hardly improve orbits that radar can check, and on the fastest flybys (above 5 arcsec per second) we saw no gain. A station can test its value in one night by imaging navigation satellites, whose positions are known to metres. Sending the fraction of the second would win back about half a second at the stations that now drop it. No observatory has been contacted. AI-assisted analysis, not peer reviewed.
