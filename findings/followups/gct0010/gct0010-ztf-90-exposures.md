---
id: gct0010-ztf-90-exposures
parent: gct0010
title: 90 more ZTF exposures support a possible 2026 recovery of dwarf planet candidate GCT0010
kind: follow-up
author: Wentao Li (@VictorLiwentao)
date: '2026-12-28'
summary: The predicted position of trans-Neptunian object GCT0010 was brighter than the local background on 17 of 18 previously unused dates. Across all 43 dates in 2026 the science stack beat 436 shifted tracks. Four controls beat it after reference subtraction.
evidence:
- label: Additional observations
  value: 90 ZTF exposures on 43 UTC dates, 9 January to 20 October 2026
- label: Previously unused dates
  value: 44 exposures on 18 dates. The daily response was positive on 17.
- label: Second r-band sample
  value: 17 of 18 positive, score 5.62 against a maximum absolute control of 3.59
- label: Combined science images
  value: 38 of 43 dates positive. Score 6.18 against 3.41 for the strongest control.
- label: Combined difference images
  value: Score 5.70 against 6.40 for the strongest control. Four controls were at least as strong.
images:
  cutout: findings/followups/gct0010/assets/gct0010-ztf-90-exposures/blink.webp
  cutout_label: ZTF g and r science images stacked along the DECam prediction. The animation switches filters on a common scale. Ticks mark the prediction. North is up and east is left.
  crosshair: false
  fov_arcsec: 26.0
  figure: findings/followups/gct0010/assets/gct0010-ztf-90-exposures/comparison.webp
  figure_caption: The right-hand stack uses only previously unused dates. Each dot below gives the daily track score for a sample. Each bar reaches its largest absolute control score.
reproduce:
  command: python3 -B findings/followups/gct0010/code/gct0010-ztf-90-exposures/replay.py
  data_inputs: Fixed-position measurements for 90 ZTF exposures and 436 shifted tracks per image, with DECam orbit inputs and IRSA cutout checksums. Offline replay uses Python, NumPy and pandas.
  files:
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/README.md
    label: Methods, protocols and full reconstruction
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/benchmark.txt
    label: Earlier 2025 and 2026 benchmark scores
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/display.csv
    label: Three registered image stacks
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/independent.csv
    label: 90 exposure times and predicted positions
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/overview.py
    label: Rebuild the animation and chart
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/pooled.csv
    label: All date and exposure comparisons
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/protocol.txt
    label: Initial test protocol
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/receipts.jsonl
    label: IRSA URLs and image checksums
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/replay.py
    label: Verify the scores offline
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/robustness.csv
    label: Date omissions and control comparisons
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/second.txt
    label: Second test protocol
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/BD-responses.csv
    label: BD-responses.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/BD-summary.csv
    label: BD-summary.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/BD-used.csv
    label: BD-used.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/BS-responses.csv
    label: BS-responses.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/BS-summary.csv
    label: BS-summary.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/BS-used.csv
    label: BS-used.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/D-responses.csv
    label: D-responses.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/D-summary.csv
    label: D-summary.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/D-used.csv
    label: D-used.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/DE440.csv
    label: DE440.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/S-responses.csv
    label: S-responses.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/S-summary.csv
    label: S-summary.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/S-used.csv
    label: S-used.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/analysis.py
    label: analysis.py
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/broad.py
    label: broad.py
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/decam.csv
    label: decam.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/decam.json
    label: decam.json
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/engine.cpp
    label: engine.cpp
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/fetch.py
    label: fetch.py
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/flux.csv
    label: flux.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/flux.py
    label: flux.py
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/flux.txt
    label: flux.txt
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/geom.py
    label: geom.py
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/init.py
    label: init.py
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/joint.py
    label: joint.py
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/nsc.csv
    label: nsc.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/nsc.json
    label: nsc.json
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/obscodes.txt
    label: obscodes.txt
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/planA.csv
    label: planA.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/recompute.py
    label: recompute.py
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/robustness.py
    label: robustness.py
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/solar.py
    label: solar.py
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/stageB.csv
    label: stageB.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/stat19.py
    label: stat19.py
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/survey.py
    label: survey.py
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/used.csv
    label: used.csv
  - path: findings/followups/gct0010/code/gct0010-ztf-90-exposures/verify_frame.py
    label: verify_frame.py
---

## A fresh test of the 2026 signal

Gioele Cerati reported **GCT0010**, a detached trans-Neptunian object and dwarf planet candidate, in DECam images. [Our earlier ZTF study](https://skydex.org/gct0010#followup-gct0010-ztf-2025-2026) found a strong signal in 2025. In 2026 the result depended on how we removed the background.

We excluded all 375 earlier exposures. We then aligned 90 other Zwicky Transient Facility images from Palomar at positions predicted from eight DECam measurements in [Federico M. Giorgi’s NSC0202 entry](https://doi.org/10.5281/zenodo.25157200) and two from December 2024. We kept the prediction fixed throughout.

## Which tests passed?

We compared the predicted path with 436 parallel paths shifted across the same images. The test required at least eight dates, positive responses on at least 70% of them, a score above 5 and a stronger response than every control in absolute value. The scores are empirical comparisons. The controls are correlated.

| Science images | Positive dates | Score | Strongest absolute control |
|---|---|---|---|
| Initial g band | 25/37 | 4.26 | 3.02 |
| Initial r band | 14/15 | 4.44 | 3.94 |
| Additional g band | 13/15 | 4.30 | 3.49 |
| Additional r band | 17/18 | 5.62 | 3.59 |
| Additional i band | 3/4 | 1.85 | 3.40 |

Both initial samples fell short. We defined the second test after inspecting the first results. Only the additional r-band science sample passed. Seventeen of its 18 dates overlap the first test. In the difference images from those same r exposures, 57 controls matched or exceeded the target.

## How much depends on the date or reduction?

In an exploratory combination we averaged exposures within each UTC date. The science-image score exceeded 5 and all controls every time we removed one of the 43 dates. Restricting the analysis to the 18 dates absent from our earlier study gave **5.18 against 3.57**. A positive daily response means that the filtered brightness exceeded the local control median. Individual dates can be too faint to identify the source on their own.

Across all 43 dates, subtracting a reference image changed the result. Four controls beat the predicted track. Both reductions use the same photons. The additional exposures strengthen the case for a 2026 recovery, which remains provisional pending independent astrometry. These stacks cannot establish a last observation date, measure a diameter or settle dwarf planet status.

Wentao Li (@VictorLiwentao), with AI assistance from GPT-6.3 Astra (OpenAI).
