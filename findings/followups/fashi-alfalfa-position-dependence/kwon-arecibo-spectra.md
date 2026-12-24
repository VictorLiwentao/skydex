---
parent: fashi-alfalfa-position-dependence
id: kwon-arecibo-spectra
title: The FAST recovery gap persists after checking Arecibo spectra and shared positions
kind: follow-up
author: Wentao Li (@VictorLiwentao)
date: '2026-12-24'
summary: In 127 pairs where both Arecibo spectra passed a fixed line test, FAST matches 51 dark galaxy candidates and 106 controls. Counting only matches with different radio coordinates gives 40 versus 78.
evidence:
- label: Arecibo spectra
  value: 282 of 284 profiles retrieved. Two unavailable and one excluded due to Galactic velocities.
- label: Matched pairs
  value: 43.3 percentage point gap after the spectral cut, 30.2–53.4 points across spatial resamples.
- label: Distinct coordinates
  value: 38 of the 55 excess control matches remain after leaving out exact coordinate matches.
- label: ASKAP controls
  value: Two control cube centroids within 6.2 km/s of Arecibo.
images:
  figure: findings/followups/fashi-alfalfa-position-dependence/assets/kwon-arecibo-spectra/profiles.png
  figure_caption: Catalog recovery by strength of the original radio lines. Three unmatched candidate profiles are shown below. The gray strip marks missing spectral channels.
reproduce:
  command: python3 findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/replay.py
  data_inputs: NASA/IPAC NED ALFALFA 2018 spectra, Kwon candidate list, FASHI DR2 crossmatch, CASDA catalogs and CADC WALLABY cubes.
  files:
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/README.md
    label: README.md
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/requirements.txt
    label: requirements.txt
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/design.md
    label: design.md
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/audit_sample.csv
    label: audit_sample.csv
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/manifest.csv
    label: manifest.csv
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/retrieve.py
    label: retrieve.py
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/measure.py
    label: measure.py
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/measurements.csv
    label: measurements.csv
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/paired.py
    label: paired.py
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/paired.csv
    label: paired.csv
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/excerpts.py
    label: excerpts.py
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/profiles.csv
    label: profiles.csv
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/wallaby.py
    label: wallaby.py
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/coverage.csv
    label: coverage.csv
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/cube_lines.csv
    label: cube_lines.csv
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/cube_controls.csv
    label: cube_controls.csv
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/replay.py
    label: replay.py
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/extension.md
    label: extension.md
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/partial.py
    label: partial.py
  - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-arecibo-spectra/partition.csv
    label: partition.csv
---

## Findings

Do the [Kwon et al. candidates](https://doi.org/10.3847/1538-4365/ade0b8) without a FAST catalog match show clear lines in the original Arecibo spectra? I retrieved 282 of 284 [ALFALFA spectra](https://doi.org/10.3847/1538-4357/aac956) from NED for the [matched sample](https://skydex.org/fashi-alfalfa-position-dependence#followup-kwon-recovery). Of 86 unmatched candidates, 85 had spectra and **77 of those 85** scored at least 5.

I summed the signal within a window 1.5 times the published line width, centered at the catalog velocity. I compared this with equal windows at other velocities in the same spectrum, using their median and robust scatter. A score of 5 means five times that scatter above the median. The original survey selected these lines in the same data. This score cannot independently confirm a source.

| Spectral test on both members | Candidates in FAST | Controls in FAST |
|---|---:|---:|
| Scores ≥5 | 51/127 | 106/127 |
| Also requiring channel weights ≥0.8 in the line | 45/115 | 96/115 |
| Also requiring good channels in the flanks | 44/106 | 89/106 |
| Scores ≥7, without the extra weight cut | 38/57 | 50/57 |

At the primary cutoff, only the comparison source matched in 58 pairs. Only the candidate matched in three. Repeating the test with windows one and two line widths across gave gaps of 43.3 and 41.4 percentage points. The difference persists after checking the spectra. The surveys differ in coverage, resolution, interference and how they select sources. [FASHI DR2](https://arxiv.org/abs/2606.31539) combines blind searches with optically guided extractions.

## Can the identical radio positions account for the difference?

The [parent analysis](https://skydex.org/fashi-alfalfa-position-dependence) found identical coordinates in many FASHI and ALFALFA records. In the 127 pairs, 11 candidate and 28 control matches have exactly equal radio coordinates. Counting only matches with different coordinates leaves **40 candidates and 78 controls**. The gap is 29.9 percentage points, with a 15.7–42.5 point range across 20,000 resamples of 17 sky regions. Requiring more than 15″ separation leaves 38 versus 70. All 127 pairs stay in each denominator.

The difference is concentrated among weak sources. With both Arecibo signal-to-noise ratios below 8, the different-coordinate counts are 15 versus 47 in 76 pairs. With both ratios at least 10, the counts are 13 versus 10 in just 20 pairs. In 64 pairs lacking nearby optical redshifts in DESI or SDSS, the counts are 17 versus 31, with a spatial range for the gap that reaches zero.

These are exploratory splits. Exact coordinate agreement alone cannot account for the recovery gap. Different coordinates cannot establish an independent centroid, and identical coordinates do not rule out a separate line measurement.

## Independent telescope checks

The WALLABY pilot catalogs match two controls and no candidates in the sample. I remeasured both ASKAP control cubes using the published masks. Their line centers agree with Arecibo within 6.2 km/s. Six candidates fall inside nominal field outlines, but local sensitivity is unverified. These data cannot set candidate flux limits.

AGC 311353 scores 11.9 in Arecibo despite lacking a FAST catalog match. [Wolk reports a separate Apertif detection](https://skydex.org/hi-dark-apertif-fashi-wallaby-census). The missing FAST association cannot by itself show the Arecibo detection is false. A [separate Skydex analysis](https://skydex.org/fashi-dr1-dark-galaxy-candidates-dr2-audit) reports a recovery gap for a different candidate list selected from FASHI DR1.

Wentao Li (@VictorLiwentao), with AI assistance from GPT-Astra 6.3.
