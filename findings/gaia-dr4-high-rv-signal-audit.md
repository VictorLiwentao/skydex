---
id: gaia-dr4-high-rv-signal-audit
name: Checking extreme Gaia DR4 radial velocities against ground spectra
short_description: Ground spectra challenge 255 of 270 extreme Gaia velocities with weak signals and low outlier scores
claim: Among Gaia DR4 matches with |RV| > 400 km/s and outlier score ≤ 0.05, ground velocities differ by >100 km/s for 255 of 270 stars at expected RVS S/N ≤ 3 and 0 of 67 above 3. Two subsequent samples of new stars reproduce this split.
claim_type: catalog audit
kind: catalog audit
uat:
- Hypervelocity stars
- Stellar kinematics
- Radial velocity
moving: false
hunt: galactic-centre-cluster-hvs
discoverer: Wentao Li (@VictorLiwentao)
github:
- VictorLiwentao
discovered_date: '2026-12-24'
viewer: figure
images:
  cutout: null
  figure: findings/assets/gaia-dr4-high-rv-signal-audit/figure.png
  figure_caption: Absolute velocity differences and fractions exceeding 100 km/s in three disjoint samples of stars. Bars show 95% Wilson counting intervals.
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers: []
viewer_data: {}
reproduce:
  command: python3 findings/code/gaia-dr4-high-rv-signal-audit/reproduce.py
  files:
  - path: findings/code/gaia-dr4-high-rv-signal-audit/README.md
    label: README.md
  - path: findings/code/gaia-dr4-high-rv-signal-audit/comparisons_0.csv
    label: comparisons_0.csv
  - path: findings/code/gaia-dr4-high-rv-signal-audit/comparisons_1.csv
    label: comparisons_1.csv
  - path: findings/code/gaia-dr4-high-rv-signal-audit/comparisons_2.csv
    label: comparisons_2.csv
  - path: findings/code/gaia-dr4-high-rv-signal-audit/counts.json
    label: counts.json
  - path: findings/code/gaia-dr4-high-rv-signal-audit/fetch.py
    label: fetch.py
  - path: findings/code/gaia-dr4-high-rv-signal-audit/figure.py
    label: figure.py
  - path: findings/code/gaia-dr4-high-rv-signal-audit/lines.csv
    label: lines.csv
  - path: findings/code/gaia-dr4-high-rv-signal-audit/lines.py
    label: lines.py
  - path: findings/code/gaia-dr4-high-rv-signal-audit/reproduce.py
    label: reproduce.py
  repo: null
  data_inputs: Gaia DR4 gaia_source, LAMOST DR11 v1.0 LRS stellar catalog and spectra, APOGEE DR17 III/286, GALAH DR3 J/MNRAS/506/150.
credit:
  observed_by: ESA Gaia, LAMOST, SDSS-IV APOGEE and GALAH
  measured_by: Gaia DPAC and the participating spectroscopic survey teams. Crossmatches and line checks by Wentao Li with AI assistance.
  found_by: Wentao Li (@VictorLiwentao), with AI assistance from GPT-Astra 6.3.
data:
  survey: Gaia, LAMOST, APOGEE and GALAH
  release: Gaia DR4, LAMOST DR11 v1.0, APOGEE DR17, GALAH DR3
  usage_rules: Public archive measurements and derived tables. Survey credits and links in README.md.
known_check:
  date: '2026-12-24'
  sources:
  - Gaia DR4 data model and ESA DR4 papers list
  - Taylor 2026, Zenodo 10.5281/zenodo.24853266, record and abstract
  - Fu et al. 2026, arXiv 2612.25759
  - Skydex index, Gaia DR4 velocity and hypervelocity reports
  - arXiv, Zenodo and accessible OpenAlex search results
  result: Spurious extreme velocities and S/N cuts are known. The reviewed records did not establish priority for this ground-based comparison. Some literature queries were rate limited and the Taylor archive files were unavailable. This report concerns a population and makes no individual discovery claim.
reported_to: not yet
---

## Plain-language summary

A faint spectrum can make an ordinary star appear fast enough to escape the Milky Way. Ground telescopes measured very different speeds for 255 of 270 weak Gaia signals that had passed a stringent cut on the catalog outlier score.

## Introduction

[Taylor (2026)](https://doi.org/10.5281/zenodo.24853266) reported contamination among extreme Gaia velocities, and [Fu et al. (2026)](https://arxiv.org/abs/2612.25759) required stronger signals in their search. We asked how often independent spectra agree when the [Gaia outlier score](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_main_source_catalogue/ssec_dm_gaia_source.html#gaia_source-rv_single_outlier_probability) looks favorable.

## Methods

We matched 92,619 Gaia DR4 sources with absolute radial velocity above 400 km/s in five completed source-ID intervals to 8,057,781 quality-selected APOGEE, GALAH and LAMOST rows. We found 2,906 unique matches and eight after shifting ground positions by 30 arcseconds. We fixed the score ceiling of 0.05 and discrepancy threshold of 100 km/s before matching, chose the expected Gaia signal-to-noise (S/N) split after inspecting the initial sample, then tested it on two new groups of LAMOST stars.

## Results

| Stars differing by over 100 km/s | S/N ≤ 3 | S/N > 3 |
|---|---:|---:|
| Initial sample | 39/46 | 0/35 |
| Held-out stars | 80/87 | 0/12 |
| Additional stars | 136/137 | 0/20 |
| Combined | 255/270 | 0/67 |

The pooled 95% Wilson intervals are 91.0–96.6% and 0–5.4%. Tighter positional, identifier and Gaia quality cuts retain the contrast at 199/213 versus 0/61, as do stable repeated ground measurements at 19/24 versus 0/19. For Gaia DR4 895429835732036608, Gaia gives −860 km/s while nine hydrogen line centers fitted across three LAMOST spectra give +14 to +42 km/s.

## Discussion

The Gaia score ranks possible outliers, and this velocity-selected comparison cannot calibrate the whole catalog. Archive timeouts limited sky coverage, the samples share selection effects, and binaries or blends can cause genuine disagreements. None of the 155 sources passing the independent velocity, astrometry and parallax checks reached our 600 km/s Galactocentric threshold. Repeat high-resolution spectra of the discrepant stars could separate orbital motion from measurement errors.
