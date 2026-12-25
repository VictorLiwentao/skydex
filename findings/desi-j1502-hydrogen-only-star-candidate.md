---
id: desi-j1502-hydrogen-only-star-candidate
name: DESI J1502+3505
batch_count: 19
short_description: "Under 1/25,000 of the Sun's iron: only hydrogen stands out in its light, plus 18 more near-pristine candidates"
claim: "DESI J1502+3505 (Gaia DR3 1291694165683973248, G = 17.9) shows no significant metal line in its public DESI spectrum: calcium K is 0.14 +/- 0.07 A, which means [Fe/H] < -4.4 (97.5% confidence, for the usual calcium enhancement). It is the strongest of 19 near-pristine star candidates in DESI DR1 that we could not find published as such, among them the carbon-rich DESI J0028-0151 ([Fe/H] < -3.9, [C/H] about -0.5)."
claim_type: new discovery (candidate, needs a high-resolution spectrum)
kind: ultra-metal-poor-star-candidate
uat:
- Population II stars
- Metallicity
- Milky Way stellar halo
- Stellar abundances
moving: false
hunt: atypical-chemical-abundances
discoverer: "Wentao Li (@VictorLiwentao)"
discovered_date: '2026-12-24'
viewer: figure
images:
  figure: findings/assets/desi-j1502-hydrogen-only-star-candidate/vanishing.webp
  figure_caption: "Real DESI spectra of stars at the same temperature, from one like the Sun down to DESI J1502+3505. As the metals go, the dark bars go with them, until only hydrogen stands out."
  survey: legacy
  fov_arcsec: 60
coords:
  ra_deg: 225.569737
  dec_deg: 35.094274
  epoch_mjd: null
identifiers:
- Gaia DR3 1291694165683973248
- DESI DR1 TARGETID 39632981471529103
- DESI J0028-0151 = Gaia DR3 2541049677634443392 = TARGETID 39627742567727307
summary_rows:
- label: iron
  value: "[Fe/H] < -4.4"
  dim: "97.5%; under 1/25,000 of the Sun"
- label: calcium K line
  value: "0.14 A"
  dim: "+/- 0.07 A, about 1.0 A at 1/1,000 of the Sun"
- label: temperature
  value: "6,270 K"
  dim: "Gaia colour gives 6,220 K"
- label: velocity
  value: "-279.8 km/s"
  dim: "+/- 1.7 km/s"
- label: new candidates
  value: "19"
  dim: "7 published stars found again"
viewer_data: {}
reproduce:
  command: python3 findings/code/desi-j1502-hydrogen-only-star-candidate/measure.py
  files:
  - path: findings/code/desi-j1502-hydrogen-only-star-candidate/README.md
    label: Selection, columns and checks
  - path: findings/code/desi-j1502-hydrogen-only-star-candidate/measure.py
    label: Fetches the 26 public spectra and repeats the measurement in seconds
  - path: findings/code/desi-j1502-hydrogen-only-star-candidate/stars.csv
    label: All 26 stars with ids, positions, calcium, limits and carbon
  - path: findings/code/desi-j1502-hydrogen-only-star-candidate/calcium_curves.csv
    label: Calcium K strength predicted by the models
  - path: findings/code/desi-j1502-hydrogen-only-star-candidate/model_spectra.jl
    label: How the model spectra were made
  repo: null
  data_inputs: "DESI DR1 (iron) healpix coadds and the DR1 Milky Way Survey catalogue, https://data.desi.lbl.gov/public/dr1/"
credit:
  observed_by: DESI Collaboration
  measured_by: "Wentao Li, with Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li, with Claude Opus 5.6 (Anthropic)"
data:
  survey: DESI
  release: DR1
  usage_rules: "Public data, CC BY 4.0. DESI and Gaia acknowledgements apply."
known_check:
  date: '2026-12-24'
  sources:
  - SAGA and JINAbase compilations of metal-poor stars
  - SIMBAD, 4 arcsec around every star
  - VizieR, all catalogues within 2.5 arcsec
  - OpenAlex full-text search for every Gaia and DESI identifier
  - arXiv and Zenodo searches for metal-poor stars in DESI DR1
  - All Skydex entries of 2026-12-24
  result: "Seven of the 26 stars were already published, and they are marked in the table. None of the other 19 was found reported as an extremely metal-poor star from a spectrum. Automatic survey values exist for some: LAMOST DR11 gives J1426+5201 -2.4, near the bottom of its scale; Pristine calcium photometry gives J1426+5201, J0946-0340, J1228+4912, J1632+0612 and J0006+2724 -3.6 to -4.0, in line with ours, and higher values for others, including J1502+3505. All are in DESI's own public star catalogue, where the automatic metallicities stop at their lower limits. The DESI team published one such star, DESI 1917, on 17 December 2026 (arXiv:2612.29532) and may know others."
reported_to: not yet
---

## Plain-language summary

The first stars were made of hydrogen and helium, and almost every star since carries metals they made. DESI J1502+3505 has so little that only hydrogen stands out in its light, which makes it a candidate for a star born from nearly untouched gas.

## Introduction

Only a few dozen stars are known with less than 1/10,000 of the Sun's iron, and each one records what a very early supernova threw out. The public DESI spectra hold millions of stars, but the automatic metallicities stop at 1/10,000 or 1/100,000 of the Sun, so the most extreme stars pile up at those limits.

## Methods

We downloaded the 64,687 DESI DR1 spectra that the catalogue calls very metal-poor and fitted each with our own model spectra, which go down to [Fe/H] = -7 with free carbon. We then measured the calcium K line alone, the last metal line to disappear, and kept stars whose line is below the model for 1/3,000 of the Sun even after adding 3 sigma. White dwarfs and hot stars were removed with Gaia and Legacy Survey colours and parallaxes.

## Results

![Top: calcium K strength against temperature for the stars in the search, with the 19 new candidates and 7 published stars. Bottom left: the calcium K region of J1502+3505 beside two known stars. Bottom right: the carbon band of J0028-0151.](findings/assets/desi-j1502-hydrogen-only-star-candidate/calcium.webp)

| Star | G | Temperature (K) | [Fe/H], 97.5% limit | Carbon |
|---|---:|---:|---:|---|
| **DESI J1502+3505** | 17.9 | 6,270 | < -4.4 | not seen, [C/H] < -1.7 |
| DESI J1624+3507 | 18.4 | 6,000 | < -4.0 | [C/H] about -1.0 |
| **DESI J0028-0151** | 18.5 | 6,340 | < -3.9 | [C/H] about -0.5 |
| DESI J0838+7241 | 16.3 | 6,420 | < -3.7 | not seen |
| DESI J1426+5201 | 17.2 | 6,170 | < -3.6 | not seen, [C/H] < -3.0 |
| DESI J0946-0340 | 16.3 | 6,450 | < -3.5 | not seen, [C/H] < -3.0 |

- **The search works.** It returned J0023+0307, J1035+0641, J1034+0701, J1442-0015 and DESI 1917, all published as extreme, without being told about them.
- **J1502+3505.** Three exposures on three nights and a separate bright-time spectrum agree. In 300 simulated stars with the same noise and [Fe/H] = -4.0, none looked this extreme; at -4.5, 2 did. The orbit is nearly circular, 7 to 10 kpc from the Galactic centre, and almost over the poles.
- **J0028-0151.** A strong carbon band and no calcium or iron, the same pattern as DESI 1917.
- **The other candidates** are in `stars.csv`. DESI J0006+2724, J0407-0254 and J1632+0612 have noisy spectra (signal-to-noise 10 to 12) and are the least secure.

## Discussion

These are limits from low-resolution spectra. They rest on calcium, assume the usual calcium enhancement of halo stars and use simple one-dimensional models. On 19 well-studied stars below [Fe/H] = -3.3, our full fit scatters by 0.33 dex around published values and reads 0.17 dex high. The Pristine survey's calcium photometry gives J1502+3505 a higher metallicity, about -2.9, and broad SDSS colours give -1.1. Such photometry is weak for stars this hot: the same Pristine table gives -2.7 for DESI 1917 and -3.2 to -3.7 for J0023+0307, both published below -5. Gas between the stars can only add calcium absorption, so it cannot fake a missing line. One night of high-resolution spectroscopy on an 8-metre telescope would measure or rule out calcium in J1502+3505 and settle whether it belongs with the handful of stars below 1/100,000 of the Sun.
