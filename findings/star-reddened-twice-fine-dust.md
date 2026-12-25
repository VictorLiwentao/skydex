---
id: star-reddened-twice-fine-dust
name: Gaia DR4 4126127222472805120
short_description: Sun-like star that faded and reddened in 2017 and again in 2025, probably behind very fine dust
claim: A Sun-like dwarf star (about 5,260 K, 550 pc) that was steady from 2009 to 2016 faded for months in early 2017 and again in 2025. Both times it lost about 21% of its blue light but only 7 to 11% of its red light, a much steeper colour dependence than interstellar dust gives. Candidate obscuration by clouds of unusually fine dust orbiting the star.
claim_type: new discovery
status: candidate
kind: dust-obscured-star-candidate
uat:
- Circumstellar dust
- Variable stars
- G dwarf stars
- Debris disks
moving: false
discoverer: Wentao Li (@VictorLiwentao)
discovered_date: '2026-12-24'
viewer: data-plot
coords:
  ra_deg: 255.16905
  dec_deg: -21.69805
  epoch_mjd: 57793.8
identifiers:
- Gaia DR4 4126127222472805120
- Gaia DR3 4126127222472805120
- ZTF21abvaydc
images:
  cutout: findings/assets/star-reddened-twice-fine-dust/story.webp
  cutout_label: Real images dimmed and coloured by the measured amounts; the large star is an artist's view
  crosshair: false
  fov_arcsec: 1080
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
summary_rows:
- label: fading of 2017
  value: 21.4% blue, 13.5% G, 7.3% red
  dim: Gaia BP, G, RP on 9 Feb 2017
- label: fading of 2025
  value: 21% in g, 11% in r
  dim: ZTF, 30 May to 9 July 2025; single nights up to 26% in g
- label: blue to red ratio, 2017
  value: 3.26 ± 0.12
  dim: BP over RP in magnitudes; interstellar dust gives 1.70
- label: blue to red ratio, 2025
  value: 2.12 ± 0.05
  dim: g over r in magnitudes; interstellar dust gives about 1.4
- label: infrared
  value: no change
  dim: NEOWISE 3.4 µm, 7 Mar 2017, scatter 0.02 mag
- label: star
  value: about 5,260 K, G = 14.5
  dim: 550 pc; moves about 90 km/s across the sky; no infrared excess to 4.6 µm
viewer_data:
  export_pill: Blue and red brightness of the star, 2015 to 2025
  plot:
    mode: scatter
    x_label: year
    y_label: brightness (% of normal)
    legend_pos: bottom-left
    series:
    - label: Blue (Gaia BP, ZTF g)
      style: points
      color: '#1d4ed8'
      points:
      - - 2015.668
        - 100.14
      - - 2015.764
        - 100.36
      - - 2015.803
        - 100.27
      - - 2016.173
        - 99.95
      - - 2016.275
        - 98.92
      - - 2016.276
        - 98.02
      - - 2016.301
        - 99.13
      - - 2016.563
        - 102.01
      - - 2016.595
        - 99.82
      - - 2016.697
        - 100.15
      - - 2017.068
        - 84.44
      - - 2017.11
        - 78.6
      - - 2017.201
        - 86.06
      - - 2017.585
        - 92.87
      - - 2017.64
        - 93.88
      - - 2017.727
        - 87.93
      - - 2018.091
        - 97.65
      - - 2018.229
        - 100.94
      - - 2018.354
        - 98.25
      - - 2018.393
        - 95.95
      - - 2018.434
        - 92.6
      - - 2018.45
        - 92.53
      - - 2018.466
        - 95.32
      - - 2018.475
        - 92.24
      - - 2018.499
        - 93.62
      - - 2018.611
        - 96.33
      - - 2018.681
        - 92.67
      - - 2019.117
        - 98.6
      - - 2019.256
        - 99.29
      - - 2019.269
        - 100.42
      - - 2019.299
        - 99.27
      - - 2019.436
        - 97.07
      - - 2019.452
        - 99.97
      - - 2019.466
        - 96.78
      - - 2019.501
        - 93.68
      - - 2019.513
        - 96.46
      - - 2019.526
        - 93.36
      - - 2019.537
        - 93.88
      - - 2019.553
        - 95.56
      - - 2019.572
        - 96.34
      - - 2019.646
        - 98.1
      - - 2019.657
        - 96.28
      - - 2019.703
        - 100.27
      - - 2019.769
        - 99.3
      - - 2020.252
        - 99.4
      - - 2020.378
        - 100.0
      - - 2020.41
        - 98.76
      - - 2020.443
        - 96.4
      - - 2020.487
        - 99.93
      - - 2020.511
        - 98.54
      - - 2020.522
        - 97.43
      - - 2021.257
        - 94.89
      - - 2021.262
        - 93.68
      - - 2021.285
        - 95.2
      - - 2021.299
        - 95.32
      - - 2021.314
        - 93.11
      - - 2021.339
        - 94.33
      - - 2021.347
        - 96.63
      - - 2021.369
        - 93.59
      - - 2021.379
        - 94.35
      - - 2021.4
        - 97.52
      - - 2021.415
        - 97.2
      - - 2021.432
        - 96.8
      - - 2021.448
        - 97.74
      - - 2021.47
        - 97.06
      - - 2021.481
        - 95.41
      - - 2021.498
        - 99.59
      - - 2021.516
        - 97.79
      - - 2021.524
        - 98.62
      - - 2021.541
        - 95.06
      - - 2021.571
        - 94.76
      - - 2021.597
        - 93.67
      - - 2021.617
        - 95.06
      - - 2021.636
        - 93.71
      - - 2021.65
        - 89.65
      - - 2021.658
        - 89.7
      - - 2022.256
        - 101.49
      - - 2022.286
        - 99.93
      - - 2022.311
        - 103.13
      - - 2022.322
        - 100.55
      - - 2022.36
        - 102.09
      - - 2022.365
        - 100.27
      - - 2022.409
        - 102.86
      - - 2022.42
        - 100.75
      - - 2022.428
        - 99.73
      - - 2022.451
        - 100.52
      - - 2022.466
        - 100.18
      - - 2022.485
        - 100.84
      - - 2022.502
        - 100.02
      - - 2022.517
        - 99.77
      - - 2022.557
        - 101.51
      - - 2022.573
        - 98.88
      - - 2022.586
        - 97.47
      - - 2022.615
        - 96.04
      - - 2022.649
        - 95.15
      - - 2023.296
        - 96.83
      - - 2023.304
        - 98.13
      - - 2023.318
        - 99.03
      - - 2023.356
        - 98.82
      - - 2023.372
        - 99.92
      - - 2023.386
        - 101.72
      - - 2023.403
        - 99.57
      - - 2023.428
        - 101.12
      - - 2023.433
        - 99.88
      - - 2023.46
        - 99.76
      - - 2023.468
        - 100.46
      - - 2023.487
        - 99.21
      - - 2023.518
        - 101.49
      - - 2023.538
        - 99.81
      - - 2023.553
        - 99.98
      - - 2023.567
        - 99.49
      - - 2023.594
        - 100.02
      - - 2023.619
        - 100.96
      - - 2023.66
        - 100.79
      - - 2024.26
        - 93.79
      - - 2024.282
        - 95.08
      - - 2024.307
        - 95.21
      - - 2024.326
        - 96.29
      - - 2024.339
        - 96.86
      - - 2024.358
        - 95.59
      - - 2024.375
        - 93.76
      - - 2024.405
        - 94.48
      - - 2024.418
        - 94.88
      - - 2024.438
        - 91.34
      - - 2024.454
        - 92.48
      - - 2024.476
        - 89.74
      - - 2024.495
        - 92.88
      - - 2024.52
        - 97.55
      - - 2024.555
        - 96.0
      - - 2024.57
        - 94.76
      - - 2024.588
        - 94.1
      - - 2024.596
        - 92.43
      - - 2024.634
        - 96.49
      - - 2024.648
        - 97.15
      - - 2025.262
        - 93.95
      - - 2025.276
        - 93.45
      - - 2025.306
        - 92.33
      - - 2025.33
        - 91.04
      - - 2025.358
        - 87.26
      - - 2025.393
        - 81.98
      - - 2025.404
        - 78.83
      - - 2025.425
        - 81.82
      - - 2025.456
        - 76.2
      - - 2025.473
        - 77.48
      - - 2025.497
        - 79.4
      - - 2025.505
        - 79.38
      - - 2025.526
        - 85.19
      - - 2025.539
        - 88.16
      - - 2025.554
        - 88.74
      - - 2025.571
        - 91.29
      - - 2025.609
        - 89.46
      - - 2025.623
        - 92.18
      - - 2025.636
        - 92.64
    - label: Red (Gaia RP, ZTF r)
      style: points
      color: '#d9383a'
      points:
      - - 2015.282
        - 100.41
      - - 2015.668
        - 100.4
      - - 2015.803
        - 100.17
      - - 2016.173
        - 99.61
      - - 2016.275
        - 100.09
      - - 2016.276
        - 99.75
      - - 2016.301
        - 99.55
      - - 2016.563
        - 99.97
      - - 2016.595
        - 100.6
      - - 2016.697
        - 99.72
      - - 2017.068
        - 95.38
      - - 2017.11
        - 92.71
      - - 2017.201
        - 95.15
      - - 2017.585
        - 97.88
      - - 2017.727
        - 95.97
      - - 2018.091
        - 99.39
      - - 2018.229
        - 99.26
      - - 2018.379
        - 99.71
      - - 2018.392
        - 98.61
      - - 2018.428
        - 98.52
      - - 2018.446
        - 99.23
      - - 2018.458
        - 98.02
      - - 2018.474
        - 98.15
      - - 2018.499
        - 99.38
      - - 2018.503
        - 97.98
      - - 2018.595
        - 97.36
      - - 2018.611
        - 98.37
      - - 2018.627
        - 97.89
      - - 2018.671
        - 95.1
      - - 2018.681
        - 97.41
      - - 2019.117
        - 100.18
      - - 2019.256
        - 99.85
      - - 2019.269
        - 100.17
      - - 2019.299
        - 101.3
      - - 2019.337
        - 99.7
      - - 2019.364
        - 100.51
      - - 2019.435
        - 100.03
      - - 2019.452
        - 98.19
      - - 2019.466
        - 98.27
      - - 2019.481
        - 98.65
      - - 2019.493
        - 97.52
      - - 2019.511
        - 98.11
      - - 2019.521
        - 98.34
      - - 2019.548
        - 98.52
      - - 2019.553
        - 97.03
      - - 2019.575
        - 99.06
      - - 2019.626
        - 100.6
      - - 2019.646
        - 99.31
      - - 2019.657
        - 99.2
      - - 2019.703
        - 99.68
      - - 2019.769
        - 99.64
      - - 2020.252
        - 100.42
      - - 2020.377
        - 100.14
      - - 2020.41
        - 100.38
      - - 2020.443
        - 98.82
      - - 2020.478
        - 100.2
      - - 2020.526
        - 100.02
      - - 2021.257
        - 97.63
      - - 2021.262
        - 97.52
      - - 2021.281
        - 97.33
      - - 2021.303
        - 99.88
      - - 2021.341
        - 98.12
      - - 2021.352
        - 98.24
      - - 2021.369
        - 97.45
      - - 2021.38
        - 99.36
      - - 2021.4
        - 97.5
      - - 2021.418
        - 98.17
      - - 2021.448
        - 99.57
      - - 2021.464
        - 99.6
      - - 2021.483
        - 97.9
      - - 2021.497
        - 99.2
      - - 2021.511
        - 99.4
      - - 2021.53
        - 98.98
      - - 2021.579
        - 99.03
      - - 2021.604
        - 95.55
      - - 2021.617
        - 100.38
      - - 2021.636
        - 95.16
      - - 2021.65
        - 94.54
      - - 2021.658
        - 95.67
      - - 2022.256
        - 100.86
      - - 2022.292
        - 100.43
      - - 2022.33
        - 101.95
      - - 2022.354
        - 100.11
      - - 2022.385
        - 99.91
      - - 2022.401
        - 99.64
      - - 2022.434
        - 99.92
      - - 2022.451
        - 100.63
      - - 2022.466
        - 100.53
      - - 2022.485
        - 101.09
      - - 2022.505
        - 100.05
      - - 2022.533
        - 99.97
      - - 2022.57
        - 98.62
      - - 2022.587
        - 97.55
      - - 2022.611
        - 98.39
      - - 2022.628
        - 96.16
      - - 2022.649
        - 95.67
      - - 2023.266
        - 98.6
      - - 2023.291
        - 99.28
      - - 2023.304
        - 99.87
      - - 2023.321
        - 100.26
      - - 2023.334
        - 100.1
      - - 2023.372
        - 99.62
      - - 2023.386
        - 100.45
      - - 2023.4
        - 101.36
      - - 2023.427
        - 99.69
      - - 2023.46
        - 100.58
      - - 2023.474
        - 99.36
      - - 2023.485
        - 99.19
      - - 2023.52
        - 99.69
      - - 2023.531
        - 100.34
      - - 2023.553
        - 100.1
      - - 2023.567
        - 100.18
      - - 2023.586
        - 99.55
      - - 2023.597
        - 100.47
      - - 2023.624
        - 101.28
      - - 2023.654
        - 98.35
      - - 2024.266
        - 97.78
      - - 2024.306
        - 97.37
      - - 2024.337
        - 99.06
      - - 2024.356
        - 99.17
      - - 2024.377
        - 97.94
      - - 2024.388
        - 95.62
      - - 2024.405
        - 96.69
      - - 2024.419
        - 98.39
      - - 2024.438
        - 96.65
      - - 2024.47
        - 93.63
      - - 2024.487
        - 92.63
      - - 2024.52
        - 99.22
      - - 2024.552
        - 97.5
      - - 2024.585
        - 97.02
      - - 2024.602
        - 97.4
      - - 2024.656
        - 99.31
      - - 2025.259
        - 98.22
      - - 2025.276
        - 95.82
      - - 2025.3
        - 97.51
      - - 2025.309
        - 98.1
      - - 2025.33
        - 96.1
      - - 2025.35
        - 92.35
      - - 2025.36
        - 94.72
      - - 2025.393
        - 91.14
      - - 2025.408
        - 87.58
      - - 2025.425
        - 92.24
      - - 2025.434
        - 90.49
      - - 2025.456
        - 88.21
      - - 2025.479
        - 88.57
      - - 2025.497
        - 88.74
      - - 2025.506
        - 90.54
      - - 2025.525
        - 92.21
      - - 2025.537
        - 94.42
      - - 2025.556
        - 93.96
      - - 2025.574
        - 96.68
      - - 2025.585
        - 97.85
      - - 2025.604
        - 94.63
      - - 2025.62
        - 95.38
      - - 2025.642
        - 98.79
reproduce:
  command: python3 findings/code/star-reddened-twice-fine-dust/analyze.py findings/code/star-reddened-twice-fine-dust
  files:
  - path: findings/code/star-reddened-twice-fine-dust/analyze.py
    label: Depths and colour ratios
  - path: findings/code/star-reddened-twice-fine-dust/gaia_dr4_epoch_photometry.csv
    label: Gaia DR4 light curve
  - path: findings/code/star-reddened-twice-fine-dust/ztf_dr24.csv
    label: ZTF DR24 light curve
  - path: findings/code/star-reddened-twice-fine-dust/neowise.csv
    label: NEOWISE single exposures
  - path: findings/code/star-reddened-twice-fine-dust/panstarrs_dr2.csv
    label: Pan-STARRS DR2 detections
  - path: findings/code/star-reddened-twice-fine-dust/control_stars.csv
    label: Neighbouring stars on the same Gaia dates
  - path: findings/code/star-reddened-twice-fine-dust/results.json
    label: Results
  repo: null
  data_inputs: Gaia DR4 epoch photometry (ESA), ZTF DR24 and NEOWISE single exposures (IRSA), Pan-STARRS DR2 (MAST)
credit:
  observed_by: ESA Gaia; Zwicky Transient Facility; NASA NEOWISE; Pan-STARRS1; Digitized Sky Survey 2 (image)
  measured_by: Wentao Li, with Claude Opus 5.6 (Anthropic)
  found_by: Wentao Li, with Claude Opus 5.6 (Anthropic)
data:
  survey: Gaia, ZTF, NEOWISE, Pan-STARRS
  release: Gaia DR4, ZTF DR24, NEOWISE-R, PS1 DR2
  usage_rules: Public data with acknowledgement
known_check:
  date: '2026-12-24'
  sources:
  - SIMBAD
  - VSX
  - OpenAlex
  - Zenodo
  - Skydex
  - ZTF dippers (Tzanidakis et al. 2025, arXiv 2508.03964)
  - ASAS-SN big dippers (JoHantgen et al. 2026, arXiv 2507.19594)
  result: Listed only as an RS CVn type variable by the automatic Gaia DR3 classifier, and as an unclassified ZTF alert; no report of the fadings found.
reported_to: not yet
---

## Plain-language summary
A quiet Sun-like star turned dimmer and redder for a few months in 2017, recovered, and did it again in 2025. The missing light is mostly blue, which suggests that clouds of unusually fine dust are passing in front of it, perhaps from bodies grinding each other down in orbit.

## Introduction
Ordinary middle-aged stars rarely dim by a tenth or more, and a few that do have become well-known puzzles. How strongly the fading depends on colour tells us the size of the dust grains responsible.

## Methods
We found the star among about 150,000 Gaia DR4 light curves of otherwise steady stars, then measured both fadings with Gaia (2017) and ZTF (2025), two independent telescopes. On the dates of the 2017 fading, 88 neighbouring stars stayed within about 0.1% of normal on average, and Pan-STARRS shows the star steady to about 1 to 2% between 2009 and 2014.

## Results
In magnitudes, the blue loss was 3.26 ± 0.12 times the red loss in 2017 (Gaia BP and RP) and 2.12 ± 0.05 times in 2025 (ZTF g and r), against 1.70 and about 1.4 for average interstellar dust (Wang & Chen 2019). NEOWISE saw no change at 3.4 µm in March 2017, as expected for fine dust. Shallower fadings of 5 to 10% in blue light appear in several other years.

## Discussion
The timing is irregular, so no repeat can be predicted, and a cloud far from the star is not excluded. Dark starspots would change blue and red light more equally, but a spectrum has not been taken and unusual stellar activity remains to be ruled out. A spectrum during the next fading, compared with one in the bright state, would show dust or gas absorption directly.
