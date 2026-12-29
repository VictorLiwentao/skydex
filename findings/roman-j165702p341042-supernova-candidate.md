---
id: roman-j165702p341042-supernova-candidate
name: Roman J165702.27+341042.4
short_description: "A new point of light that brightened two to four times in two weeks and had faded again by December"
claim: "A point source at RA 254.25948, Dec +34.17845 brightened by a factor of about 2 to 4 in all eight Roman filters between 2026-10-15 and 2026-10-29, reaching 23.6 AB in F087, and had faded again in all eight by 2026-12-14. Legacy Survey images from 2016 to 2018 show nothing there. It is a supernova candidate, AT 2026astw; there is no spectrum and no firm host galaxy."
claim_type: new discovery
kind: supernova-candidate
uat:
  - Supernovae
  - Transient sources
moving: false
discoverer: "Wentao Li (@VictorLiwentao)"
discovered_date: "2026-12-22"
viewer: data-plot
images:
  cutouts:
    - src: findings/assets/roman-j165702p341042-supernova-candidate/legacy_r.webp
      label: "2016 to 2018 · Legacy Survey r"
    - src: findings/assets/roman-j165702p341042-supernova-candidate/roman_oct15.webp
      label: "2026-10-15 · Roman F087, F129 and F146 combined"
    - src: findings/assets/roman-j165702p341042-supernova-candidate/roman_oct29.webp
      label: "2026-10-29 · Roman F087, F129 and F146 combined"
    - src: findings/assets/roman-j165702p341042-supernova-candidate/roman_dec14.webp
      label: "2026-12-14 · Roman F087, F129 and F146 combined"
  cutout_label: "16 arcsec wide, N up, E left"
  fov_arcsec: 16
  scale_label: null
coords:
  ra_deg: 254.259478
  dec_deg: 34.178450
  epoch_mjd: 61342.41
identifiers:
  - AT 2026astw
  - Roman J165702.27+341042.4
summary_rows:
  - label: brightness
    value: "24.8 AB on Oct 15, 23.6 on Oct 29, 24.8 on Dec 14 (F087)"
    dim: "errors 0.13, 0.03 and 0.19 mag"
  - label: rise
    value: "about 2 to 4 times in eight filters in 14 days"
    dim: "19 to 29 comparison sources changed by 0 to 4% (median) in the four filters checked"
  - label: fade
    value: "down to 0.2 to 0.7 of the Oct 29 light by Dec 14"
    dim: "at least 3 sigma in each of eight filters; comparison sources 6 to 7% lower (median) in the two checked"
  - label: before
    value: "61 ± 153 (g), 20 ± 188 (r), 220 ± 347 (z) nJy"
    dim: "Legacy Surveys DR9, 2016 to 2018"
  - label: possible host
    value: "two galaxies 7.1 and 7.7 arcsec away, photometric redshift 0.41 and 0.40"
    dim: "a faint red source 0.8 arcsec away is also possible"
viewer_data:
  plot:
    mode: timeseries
    x_label: "Days since 15 October 2026"
    y_label: "Brightness (nJy)"
    y_ref: 0
    series:
      - label: "F087"
        style: line
        points:
          - [0.0, 420, 49]
          - [13.8, 1307, 40]
          - [15.6, 1372, 65]
          - [60.4, 426, 73]
      - label: "F106"
        style: line
        points:
          - [0.1, 416, 52]
          - [13.5, 1078, 63]
          - [15.5, 1218, 83]
          - [60.4, 718, 85]
      - label: "F129"
        style: line
        points:
          - [0.1, 334, 45]
          - [13.6, 824, 50]
          - [15.5, 823, 63]
          - [60.4, 376, 63]
      - label: "F146"
        style: line
        points:
          - [0.0, 234, 28]
          - [13.8, 779, 24]
          - [15.6, 832, 37]
          - [60.4, 275, 43]
reproduce:
  command: "python3 findings/code/roman-j165702p341042-supernova-candidate/check_h1.py && python3 findings/code/roman-j165702p341042-supernova-candidate/check_december.py"
  files:
    - path: findings/code/roman-j165702p341042-supernova-candidate/check_h1.py
      label: Photometry on the two October dates, with comparison sources
    - path: findings/code/roman-j165702p341042-supernova-candidate/visits.json
      label: Roman visits used by the first script
    - path: findings/code/roman-j165702p341042-supernova-candidate/results.json
      label: Output of the first script for four filters
    - path: findings/code/roman-j165702p341042-supernova-candidate/check_december.py
      label: Separate check of the fading on single exposures, with comparison sources
    - path: findings/code/roman-j165702p341042-supernova-candidate/exposures.json
      label: Roman exposures of all four dates, eight filters
    - path: findings/code/roman-j165702p341042-supernova-candidate/results_december.json
      label: Output of the December check for F087 and F146
  repo: null
  data_inputs: "Roman L3 visit mosaics of sky cell 253p34x48y68, programs 1093 and 1009 (public bucket stpubdata); level 2 exposures of the same programs to 2026-12-15 from MAST"
credit:
  observed_by: "Nancy Grace Roman Space Telescope, programs 1093 and 1009; Legacy Surveys (BASS and MzLS)"
  measured_by: "Wentao Li, with Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li, with Claude Opus 5.6 (Anthropic)"
data:
  survey: "Roman WFI commissioning, programs 1093 and 1009; Legacy Surveys DR9"
  release: "Roman public L3 and level 2 products; DR9"
  usage_rules: "Public data"
known_check:
  date: "2026-12-29"
  sources: [Transient Name Server, Fink and ALeRCE (ZTF alerts), Legacy Surveys DR9, Skydex]
  result: "No other transient within 60 arcsec on the Transient Name Server before our report. The only ZTF alert within 10 arcsec is ZTF20ababnhj, one detection in 2020 at 2.9 arcsec with a deep-learning real/bogus score of 0.07, so an artifact. The nearest Roman transient is AT 2026aobm, 7.9 arcmin away. Not on Skydex."
reported_to: "Transient Name Server, 29 December 2026: AT 2026astw"
---

## Plain-language summary
A faint point of light grew two to four times brighter in two weeks in October, in every colour the Roman Space Telescope observed, and had faded again by mid-December. Nothing was there in ground images from 2016 to 2018, so it is probably an exploding star.

## Introduction
Roman has observed one field in Hercules in eight filters on several dates since October. That makes it possible to find faint sources that change, and to check each change in several colours.

## Methods
Public visit mosaics from 15 and 28 to 31 October were subtracted in F106 and F158 to find changes, and a second script, written separately, repeated the measurement in four filters beside other compact sources nearby. For the December update we fitted the source on 448 single exposures from four visits (15 October, 28 to 29 October, 31 October, 14 to 15 December) with Roman's point-source model, leaving out damaged ones. A third script checks the fading with simple apertures.

## Results
The source rose by a factor of about 2 to 4 in every filter by 28 to 29 October, was slightly brighter still on 31 October in F106 and F158, and had faded in every filter by mid-December. The table gives its light as a share of that on 28 to 29 October.

| Filter | light on 15 October | light on 14 to 15 December | fade, in sigma |
|---|---|---|---|
| F062 | 0.24 ± 0.17 | 0.19 ± 0.22 | 3.4 |
| F087 | 0.32 ± 0.04 | 0.33 ± 0.06 | 11.4 |
| F106 | 0.39 ± 0.04 | 0.67 ± 0.07 | 4.5 |
| F129 | 0.41 ± 0.05 | 0.46 ± 0.07 | 7.1 |
| F146 | 0.30 ± 0.04 | 0.35 ± 0.06 | 11.0 |
| F158 | 0.39 ± 0.06 | 0.42 ± 0.09 | 6.0 |
| F184 | 0.36 ± 0.05 | 0.53 ± 0.08 | 5.8 |
| F213 | 0.56 ± 0.12 | 0.37 ± 0.19 | 3.1 |

With simple apertures the December share is 0.32 ± 0.18 in F087 and 0.52 ± 0.14 in F146, while 21 and 44 comparison sources have a median of 0.93 and 0.94. In October, 19 to 29 comparison sources changed by 0 to 4%. The flux peaks between about 0.9 and 1.1 micron.

## Discussion
A rise over about two weeks and a fade by December fit a supernova, which is what we reported to the Transient Name Server. The type is not known. The faint light of 15 October and the added light of 29 October coincide to 0.01 ± 0.01 arcsec, and in most filters the December light is back at the 15 October level. So part of the faint light may be steady, from a very small galaxy or an active nucleus that flared, and an active galaxy is not excluded. If the source belongs to the galaxies at redshift 0.4, its absolute magnitude on 29 October was about -18. A later image will show whether anything steady is left.

Update, 29 December: official name, December images and calibrated magnitudes added. Magnitudes and the graph now use point-source fits tied to stars, so they differ by about 0.1 from the first version of this page, which used image mosaics.
