---
id: kic-7505473-t-dwarf-companion
name: "J185339.8+431012 (KIC 7505473 companion)"
batch_count: 2
short_description: "Cold brown dwarf travelling with a flaring red dwarf 131 light years away, plus a second lone one, found with Roman"
claim: "Candidate T5 (give or take one type) brown dwarf, J185339.8+431012, 25.9 arcsec (about 1,040 au) from the M5 flare star KIC 7505473 at 40.2 pc. Both move about 87 mas/yr in the same direction. Its brightness at the distance of the star matches that of known T5 dwarfs. Kepler data show two spin periods in the star, which is therefore probably a close pair of red dwarfs, making this a triple. A second T dwarf candidate, J192155.7+370632, has no star beside it. The case rests on photometry and motion; there are no spectra."
claim_type: new discovery
status: candidate
kind: t-dwarf-companion-candidate
uat:
  - T dwarfs
  - Substellar companion stars
  - Flare stars
  - Wide binary stars
moving: false
discoverer: "Wentao Li (@VictorLiwentao)"
discovered_date: "2026-12-24"

viewer: data-plot

coords:
  ra_deg: 283.415779
  dec_deg: 43.169813
  epoch_mjd: 61322.0

identifiers:
  - "CWISE J185339.82+431012.5"
  - "KIC 7505473 (the star)"
  - "Gaia DR4 2104992681847323264 (the star)"
  - "CWISE J192155.71+370632.7 (the second T dwarf candidate)"

images:
  cutouts:
    - src: "findings/assets/kic-7505473-t-dwarf-companion/2013.webp"
      label: "2013, UKIRT J"
    - src: "findings/assets/kic-7505473-t-dwarf-companion/2026.webp"
      label: "Oct 2026, Roman F146"
  crosshair: false
  fov_arcsec: 40
  survey: auto
  blink_surveys: []
  scale_label: "40 arcsec wide; rings stay at the 2026 positions, both objects slide into them"
  figure: "findings/assets/kic-7505473-t-dwarf-companion/figure.webp"
  figure_caption: "Both T dwarf candidates from 0.87 to 4.6 microns. Rings: expected position at each date"

summary_rows:
  - label: separation
    value: "25.9 arcsec, about 1,040 au projected"
    dim: "at 40.2 pc (Gaia DR4 parallax of the star 24.85 ± 0.09 mas)"
  - label: motion
    value: "-36 ± 3, -82 ± 3 mas/yr"
    dim: "UKIRT 2013 to Roman 2026; star -35.0, -77.9 (Gaia DR4)"
  - label: brightness
    value: "J = 17.73 ± 0.04, K = 18.15 ± 0.23"
    dim: "UKIRT; Roman F146 = 19.70 (AB); WISE W1 = 17.21, W2 = 15.77"
  - label: type from colours and brightness
    value: "T5 ± 1"
    dim: "M_J = 14.71, M_W2 = 12.75, W1 - W2 = 1.44, J - K = -0.42"
  - label: mass
    value: "about 20 to 60 Jupiter masses"
    dim: "from models, for ages of 0.4 to 4 billion years; the age is not known"
  - label: the star
    value: "spin periods 0.184 and 0.319 days"
    dim: "Kepler quarters 14 to 17; one flare reached 4.6 times normal brightness"
  - label: second candidate
    value: "J192155.7+370632, about T5 to T6, about 35 pc"
    dim: "J = 17.52, H = 17.89, K = 17.55, W1 - W2 = 1.58; moves +24, -66 mas/yr"

viewer_data:
  export_pill: "Colour and brightness against known brown dwarfs"
  plot:
    mode: scatter
    x_label: "W1 - W2 colour (magnitudes)"
    y_label: "minus absolute W2 magnitude (brighter is up)"
    legend_pos: top-right
    series:
      - label: "Known L dwarfs"
        style: points
        color: "#94a3b8"
        points:
          - [0.29, -9.17]
          - [0.28, -10.04]
          - [0.29, -11.01]
          - [0.23, -10.35]
          - [0.20, -9.16]
          - [0.31, -9.83]
          - [0.25, -10.53]
          - [0.27, -11.58]
          - [0.21, -10.14]
          - [0.41, -11.08]
          - [0.27, -9.64]
          - [0.23, -9.66]
          - [0.40, -10.05]
          - [0.20, -11.44]
          - [0.27, -10.39]
          - [0.21, -10.08]
          - [0.21, -10.23]
          - [0.48, -11.28]
          - [0.34, -10.84]
          - [0.31, -9.44]
          - [0.29, -9.84]
          - [0.25, -9.32]
          - [0.28, -9.98]
          - [0.47, -11.07]
          - [0.27, -10.01]
          - [0.30, -9.44]
          - [0.09, -10.38]
          - [0.23, -10.07]
          - [0.28, -9.90]
          - [0.24, -10.03]
          - [0.24, -9.61]
          - [0.28, -10.24]
          - [0.19, -9.46]
          - [0.27, -10.53]
          - [0.35, -9.86]
          - [0.25, -9.44]
          - [0.30, -9.70]
          - [0.24, -10.14]
          - [0.20, -10.06]
          - [0.26, -10.53]
          - [0.31, -10.54]
          - [0.25, -9.68]
          - [0.24, -10.47]
          - [0.45, -10.41]
          - [0.37, -9.37]
      - label: "Known T0 to T3.5"
        style: points
        color: "#a855f7"
        points:
          - [1.03, -11.61]
          - [0.76, -11.94]
          - [0.62, -11.24]
          - [0.49, -11.78]
          - [0.72, -11.85]
          - [0.79, -12.40]
          - [0.96, -12.18]
          - [0.54, -11.79]
          - [1.20, -12.78]
          - [0.90, -12.19]
          - [0.70, -12.35]
          - [0.80, -12.31]
          - [0.89, -12.21]
          - [1.09, -12.38]
          - [1.02, -11.61]
          - [0.98, -12.24]
          - [0.52, -10.37]
          - [1.18, -12.15]
          - [0.84, -11.10]
          - [0.70, -10.96]
          - [0.62, -11.69]
          - [0.53, -10.23]
          - [0.46, -11.69]
          - [0.87, -11.78]
          - [1.17, -11.76]
          - [0.81, -12.26]
          - [0.64, -11.01]
          - [0.56, -11.25]
          - [0.62, -11.88]
          - [1.07, -10.70]
          - [0.83, -10.99]
          - [0.67, -11.29]
          - [0.73, -11.16]
          - [1.14, -11.66]
          - [0.54, -11.33]
          - [0.86, -12.27]
          - [0.80, -12.25]
          - [1.07, -12.45]
          - [0.76, -11.18]
          - [0.96, -11.77]
          - [0.68, -11.86]
          - [1.12, -12.53]
          - [0.76, -11.81]
          - [1.01, -12.08]
          - [0.89, -12.06]
      - label: "Known T4 to T6.5"
        style: points
        color: "#1d4ed8"
        points:
          - [1.58, -12.36]
          - [1.70, -12.74]
          - [2.52, -12.97]
          - [1.56, -12.55]
          - [2.09, -13.46]
          - [1.84, -13.11]
          - [1.94, -11.88]
          - [2.07, -13.05]
          - [1.26, -12.38]
          - [1.11, -12.01]
          - [2.03, -12.87]
          - [2.16, -12.65]
          - [2.54, -12.30]
          - [2.14, -11.98]
          - [1.40, -12.32]
          - [1.21, -12.40]
          - [2.20, -13.39]
          - [2.93, -13.42]
          - [1.28, -12.94]
          - [0.92, -11.10]
          - [1.73, -13.18]
          - [1.47, -12.89]
          - [2.42, -12.74]
          - [1.89, -12.93]
          - [2.30, -13.02]
          - [1.38, -12.18]
          - [1.54, -12.70]
          - [1.76, -12.91]
          - [2.16, -13.21]
          - [1.54, -12.91]
          - [1.22, -12.34]
          - [1.74, -13.02]
          - [2.57, -13.30]
          - [1.32, -12.81]
          - [1.25, -12.04]
          - [1.60, -12.44]
          - [2.51, -13.04]
          - [1.69, -12.70]
          - [1.47, -12.97]
          - [1.37, -12.33]
          - [2.14, -13.01]
          - [1.79, -13.11]
          - [1.87, -12.07]
          - [1.88, -13.18]
          - [1.47, -12.50]
      - label: "Known T7 and later"
        style: points
        color: "#0f766e"
        points:
          - [2.58, -13.51]
          - [2.38, -14.72]
          - [1.91, -13.19]
          - [3.41, -13.99]
          - [2.82, -14.85]
          - [2.67, -13.29]
          - [3.50, -14.66]
          - [2.30, -13.87]
          - [3.37, -14.69]
          - [2.54, -13.56]
          - [2.37, -13.11]
          - [2.53, -13.53]
          - [3.04, -13.61]
          - [3.31, -13.80]
          - [2.49, -11.63]
          - [2.66, -13.76]
          - [2.80, -13.49]
          - [2.48, -13.67]
          - [3.31, -13.92]
          - [2.30, -13.02]
          - [2.34, -13.55]
          - [3.05, -13.98]
          - [3.38, -14.69]
          - [3.42, -13.09]
          - [1.92, -13.76]
          - [2.99, -14.06]
          - [2.52, -13.63]
          - [2.47, -14.57]
          - [3.18, -14.13]
          - [2.04, -13.86]
          - [2.17, -12.38]
          - [2.84, -13.52]
          - [2.60, -13.08]
          - [1.95, -12.37]
          - [2.80, -14.60]
          - [3.09, -14.14]
          - [2.62, -13.98]
          - [2.68, -13.24]
          - [2.96, -14.99]
          - [2.34, -13.39]
          - [2.39, -13.31]
          - [3.08, -13.51]
          - [2.31, -13.58]
          - [3.05, -13.37]
          - [3.36, -14.56]
      - label: "J1853+4310 at the distance of the star"
        style: points
        color: "#dc2626"
        points:
          - [1.44, -12.75, 0.04]
reproduce:
  command: "python3 findings/code/kic-7505473-t-dwarf-companion/check_companion.py --kepler"
  files:
    - path: findings/code/kic-7505473-t-dwarf-companion/check_companion.py
      label: "Motion, separation, chance-match odds, type and Kepler spin periods"
    - path: findings/code/kic-7505473-t-dwarf-companion/positions.csv
      label: "Positions tied to Gaia DR4 stars"
    - path: findings/code/kic-7505473-t-dwarf-companion/nearby_stars.csv
      label: "Stars within 100 pc in the field (Gaia Catalogue of Nearby Stars)"
    - path: findings/code/kic-7505473-t-dwarf-companion/known_dwarfs.csv
      label: "Comparison dwarfs with measured distances (UltracoolSheet)"
    - path: findings/code/kic-7505473-t-dwarf-companion/moving_red_dwarfs.csv
      label: "All 28 moving L and T dwarfs and candidates from this search"
  repo: null
  data_inputs: "Roman program 1087 level 4 source catalogues and level 2 images (MAST, s3 stpubdata/roman/public/1087); UKIRT Hemisphere Survey DR3 (WFCAM Science Archive); CatWISE2020 (IRSA); Pan-STARRS1; Gaia DR4; Kepler light curves (MAST)"

credit:
  observed_by: "NASA Nancy Grace Roman Space Telescope, program 1087; UKIRT Hemisphere Survey; NASA WISE and NEOWISE; NASA Kepler; Pan-STARRS1; ESA Gaia (DPAC)"
  measured_by: "Roman source catalogues; UKIRT Hemisphere Survey (Dye et al. 2018); CatWISE2020 (Marocco et al. 2021); Gaia DR4; comparison dwarfs from the UltracoolSheet (Best et al.); masses from Sonora Bobcat models (Marley et al. 2021); motion and spin periods measured by Wentao Li, with Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li (@VictorLiwentao), with Claude Opus 5.6 (Anthropic) running the search"

data:
  survey: "Roman, UKIRT Hemisphere Survey, WISE, Gaia, Kepler, Pan-STARRS1"
  release: "Roman program 1087; UHS DR3; CatWISE2020; Gaia DR4; Kepler DR25; PS1"
  usage_rules: "All public data. This paper uses data from the Nancy Grace Roman Space Telescope and the Kepler mission, obtained from MAST at the Space Telescope Science Institute. The UKIRT Hemisphere Survey is a partnership between the UK STFC, the University of Hawaii, the University of Arizona, Lockheed Martin and NASA. This publication makes use of data products from the Wide-field Infrared Survey Explorer. This work has benefitted from The UltracoolSheet. This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC, https://www.cosmos.esa.int/web/gaia/dpac/consortium)."

known_check:
  date: "2026-12-24"
  sources:
    - "UltracoolSheet, Schneider et al. 2023 (UKIRT L, T and Y dwarfs), Best et al. 2018, Kirkpatrick et al. 2021 and 2024: neither object listed; all five searches do return the known T dwarfs in the field that they should"
    - "Schneider et al. 2026 (arXiv 2604.01323, 3,086 L and T dwarf candidates), Rothermich et al. 2024 and Marocco et al. 2024 (wide companions): not listed"
    - "SIMBAD by position (South African mirror): the star is there (M5Ve), neither faint object is"
    - "Skydex, including the Roman and Pan-STARRS list of moving objects in the Kepler field: no entry on either object"
    - "OpenAlex and a web search for the names and the Gaia number: no match"
    - "The star's flares (Yang and Liu 2019) and fast spin are known; that catalogue gives 0.37 days, twice our first period"
    - "Not checked: the ADS full-text search"
  result: "Both objects are in survey catalogues, but neither their nature nor the link to KIC 7505473 is listed in these sources. Not found means not found in these sources on this date."

reported_to: "not yet"
---

## Plain-language summary
We found a brown dwarf, an object too light to shine like a star, drifting through space together with a small red star that throws out giant flares. At about 800 degrees Celsius it is cool enough to have methane in its air, and the star tells us how far away it is: 131 light years.

## Introduction
T dwarfs are cold brown dwarfs, and without a distance or an age their masses are guesswork. One that travels with a star gets its distance, and in time its age, from the star. NASA's Roman telescope photographed 145 square degrees of the Kepler field in one infrared band in October and November 2026. An earlier search of these images for moving objects used Pan-STARRS as the first date and needed a detection in red light, so it could not see T dwarfs.

## Methods
We compared 27.7 million Roman detections with the UKIRT Hemisphere Survey. The difference between Roman F146 and UKIRT J works as a thermometer: it is about 1.2 for ordinary stars and 1.9 to 2.6 for T dwarfs. Some Roman exposures are blurred and read too faint, so we first calibrated each detector image on UKIRT stars. We then kept point sources that moved more than about 0.9 arcsec, measured their motion against Gaia DR4 stars, and compared it with that of every nearby star around them. The search recovered the two known T dwarfs that both surveys imaged clearly, a T4 and a T6.

## Results
Two new T dwarf candidates came out. J185339.8+431012 moves with KIC 7505473 (chi-square 2.1 for two axes, against 1,124 for standing still). Chance would produce such a match about twice in a million tries, and none of the 26 other moving dwarfs we tested has a matching star within 5 arcmin. Its brightness and colours fit T5 at the distance of the star, without any adjustment.

The star is interesting too. Kepler shows two independent rhythms, 0.184 and 0.319 days, both coming from the star's own pixels. It is about half a magnitude too bright for a single star of its colour, and Gaia's position fit is poor (RUWE 6.0). All three point to two fast-spinning red dwarfs very close together. Fast spin and flares hint at a fairly young system, but do not give an age.

The second candidate, J192155.7+370632, has the blue near-infrared colours of a T5 or T6 dwarf and no star moving with it.

## Discussion
The types come from colours, not spectra, and the mass and temperature are model values for a typical T5 dwarf. The pair of red dwarfs is inferred, not seen. The K brightness is only a 5 sigma detection. The search works best for objects brighter than about J = 17.5 that move faster than about 70 mas/yr, so fainter and slower T dwarfs probably remain in these images.

A near-infrared spectrum on a 4 to 8 m telescope would settle the type, and sharp imaging of KIC 7505473 would show whether it is two stars.
