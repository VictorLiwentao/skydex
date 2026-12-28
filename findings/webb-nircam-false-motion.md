---
id: webb-nircam-false-motion
name: A detector change can mimic motion beside bright stars in Webb images
short_description: A small spot appears to jump when Webb switches NIRCam detectors. The direction follows the detector in two programs.
claim: A 0.30″ shift between NIRCam B4 and B2 predicts both signs of the residual near 13 of 13 bright test stars in MINERVA and 16 of 16 stars with paired PRIMER images. The programs share stars.
claim_type: instrumental effect
kind: NIRCam image artifact
uat:
- Astronomy image processing
- Near infrared astronomy
- Space telescopes
moving: false
discoverer: Wentao Li (@VictorLiwentao), Samir Mohammad (@eidolon3), Mithil Salunkhe (@mithils3)
github:
- VictorLiwentao
- eidolon3
- mithils3
discovered_date: '2026-12-28'
viewer: figure
identifiers: []
summary_rows:
- label: Apparent displacement
  value: 9.57 pixels, about 0.30″
- label: MINERVA test stars
  value: 13 of 13 bright stars, 24 of 31 overall
- label: PRIMER repeat observations
  value: 16 of 16, including 7 with B2 first
- label: Control orientations
  value: 337 correlated rotations per star
credit:
  observed_by: NASA, ESA and CSA JWST NIRCam. MINERVA GO 7814 (PI Adam Muzzin) and PRIMER GO 1837 (PI James S. Dunlop).
  measured_by: Wentao Li and collaborators using public calibrated MAST images.
  found_by: Wentao Li, Samir Mohammad and Mithil Salunkhe, with AI assistance from GPT-6.3 Astra (OpenAI).
data:
  survey: JWST NIRCam MINERVA and PRIMER
  release: Public calibrated short-wave images from MAST. The detector tests use F162M with F150W2 and PRIMER F150W.
  usage_rules: NASA, ESA and CSA public JWST observations via STScI MAST. Derived contrasts, display cutouts and exposure IDs are provided.
known_check:
  date: '2026-12-28'
  sources:
  - STScI NIRCam documentation
  - Crossref
  - Skydex
  - OpenAlex (rate limited)
  result: NIRCam scattered light and field-dependent point spread functions are known. This test quantifies a specific detector offset. The optical cause and priority of this measurement remain unresolved.
reported_to: not yet
images:
  cutout: findings/assets/webb-nircam-false-motion/blink.webp
  cutout_label: MINERVA visits 001 and 002. Each frame averages 12 registered exposures on one NIRCam detector. Ticks track the apparent spot near a bright star. The field spans about 1.9″ in the B4 orientation.
  crosshair: false
  fov_arcsec: 1.9
  figure: findings/assets/webb-nircam-false-motion/test.webp
  figure_caption: A different star observed by two Webb programs. The colored images show B4 minus B2. Circles mark the predicted excess and deficit. The graph compares the fixed predictions at zero degrees with rotated pairs.
reproduce:
  command: python3 -B findings/code/webb-nircam-false-motion/replay.py
  data_inputs: Signed detector responses at 360 orientations, stellar selections and MAST exposure receipts. The README gives the reconstruction from 73 public calibrated exposures.
  files:
  - path: findings/code/webb-nircam-false-motion/README.md
    label: Methods, limitations, sources and reconstruction instructions
  - path: findings/code/webb-nircam-false-motion/checkghost.py
    label: Filter the star cutouts and rotate the two offsets
  - path: findings/code/webb-nircam-false-motion/download.py
    label: Retrieve calibrated MAST data and verify SCI byte ranges
  - path: findings/code/webb-nircam-false-motion/ghost.py
    label: Stellar selection and image registration
  - path: findings/code/webb-nircam-false-motion/hold-responses.csv
    label: Both detector contrasts at all 360 angles for the test stars
  - path: findings/code/webb-nircam-false-motion/primer-responses.csv
    label: PRIMER contrasts at all 360 angles
  - path: findings/code/webb-nircam-false-motion/replay.py
    label: Offline numerical checks
  - path: findings/code/webb-nircam-false-motion/replicate.py
    label: Apply the fixed test to the independent program
  - path: findings/code/webb-nircam-false-motion/summary.csv
    label: Sample sizes, signs and rotated controls
  - path: findings/code/webb-nircam-false-motion/acquisition.py
    label: acquisition.py
  - path: findings/code/webb-nircam-false-motion/comparison-receipts.jsonl
    label: comparison-receipts.jsonl
  - path: findings/code/webb-nircam-false-motion/comparison.csv
    label: comparison.csv
  - path: findings/code/webb-nircam-false-motion/design.txt
    label: design.txt
  - path: findings/code/webb-nircam-false-motion/examples.jsonl
    label: examples.jsonl
  - path: findings/code/webb-nircam-false-motion/hold-checks.csv
    label: hold-checks.csv
  - path: findings/code/webb-nircam-false-motion/hold-stars.csv
    label: hold-stars.csv
  - path: findings/code/webb-nircam-false-motion/near01.csv
    label: near01.csv
  - path: findings/code/webb-nircam-false-motion/near25.csv
    label: near25.csv
  - path: findings/code/webb-nircam-false-motion/ordered-receipts.jsonl
    label: ordered-receipts.jsonl
  - path: findings/code/webb-nircam-false-motion/ordered.csv
    label: ordered.csv
  - path: findings/code/webb-nircam-false-motion/paired-b.csv
    label: paired-b.csv
  - path: findings/code/webb-nircam-false-motion/primer-checks.csv
    label: primer-checks.csv
  - path: findings/code/webb-nircam-false-motion/primer.txt
    label: primer.txt
  - path: findings/code/webb-nircam-false-motion/primerfetch.py
    label: primerfetch.py
  - path: findings/code/webb-nircam-false-motion/seal.txt
    label: seal.txt
  - path: findings/code/webb-nircam-false-motion/search-summary.csv
    label: search-summary.csv
  - path: findings/code/webb-nircam-false-motion/train-checks.csv
    label: train-checks.csv
  - path: findings/code/webb-nircam-false-motion/train-responses.csv
    label: train-responses.csv
  - path: findings/code/webb-nircam-false-motion/train-stars.csv
    label: train-stars.csv
  - path: findings/code/webb-nircam-false-motion/trial-jw07814001001-b4-jw07814001002-b2.csv
    label: trial-jw07814001001-b4-jw07814001002-b2.csv
  - path: findings/code/webb-nircam-false-motion/trial-jw07814001025-b4-jw07814001026-b2.csv
    label: trial-jw07814001025-b4-jw07814001026-b2.csv
---

## Plain-language summary

A small spot near a bright star appeared to move by almost ten pixels between two Webb visits. When Webb used the detectors in reverse order in other observations, the apparent motion reversed too.

## Introduction

We searched 144 public NIRCam exposures in six paired fields for distant Solar System objects. In one example the spot jumped between visits 9.15 hours apart, yet barely moved during either visit. That mismatch prompted a test of the camera.

## Methods

We used two pairs of MINERVA fields to predict where the feature would appear relative to a bright star on detectors B4 and B2. We aligned the images on the star, subtracted B2 from B4 and required a positive residual at the B4 prediction and a negative one at the B2 prediction. We then rotated both offsets together through 337 control angles and repeated the test using a different filter in [PRIMER](https://www.stsci.edu/jwst/science-execution/program-information?id=1837).

## Results

The two predicted locations are 9.57 pixels apart. The brighter subset required peaks on both detectors above 5,000 times the robust image scatter. The median of the weaker signed contrast exceeded every rotated median in both programs.

| Test sample | Both signs correct | Median contrast | Largest rotated median |
| --- | --- | --- | --- |
| MINERVA, all test stars | 24/31 | 0.26 | −0.02 |
| MINERVA, bright subset | 13/13 | 4.08 | 0.09 |
| PRIMER, paired stars | 16/16 | 3.61 | 0.05 |
| PRIMER, excluding stars in the two original pairs | 12/12 | 3.90 | 0.17 |

PRIMER observed the same stars at other dates, with B2 first in seven pairs. The programs share targets and the rotated controls are correlated. The values measure filtered image contrast and have no direct conversion to statistical significance.

## Discussion

Before accepting a two-visit moving object near a bright star, check motion within each visit and compare positions relative to the star on each detector. [Scattered light](https://jwst-docs.stsci.edu/known-issues/nircam-known-issues/nircam-scattered-light-artifacts) or changes in the [point spread function](https://jwst-docs.stsci.edu/jwst-near-infrared-camera/nircam-performance/nircam-point-spread-functions) could contribute. Testing new stars at other spacecraft orientations would help distinguish those possibilities. We claim no Solar System discovery or first identification of the optical cause.
