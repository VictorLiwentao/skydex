---
id: gaia-dr4-bright-giant-almost-no-iron
name: "A star bright enough for small telescopes with about 1/12,000 of the Sun's iron"
batch_count: 21
short_description: "Gaia's newest data hide a giant star of magnitude 12.5 that is almost free of iron, plus 20 more candidates"
claim: "In Gaia DR4 we found a giant star, Gaia DR4 4441490624997206400 (G = 12.50), whose fine spectrum shows almost no metals. Its calcium lines give a metal content of [M/H] = -4.3 and its iron lines, taken alone, [Fe/H] = -4.05 (+0.25, -0.15); we adopt [Fe/H] about -4.1 +/- 0.25, or 1/12,000 of the Sun. Very few stars this bright are known with so little iron. We found no earlier spectrum and no entry in SIMBAD. We list 20 more giants with values between -3.6 and -4.25, also without a published spectrum as far as we found. On eight similar Gaia picks with public VLT spectra, the iron measured from the sharp spectra was -3.2 to -3.9, on average 0.19 higher than the Gaia value. All 21 are candidates until a sharper spectrum is taken."
claim_type: candidate-detection
kind: star
uat:
- Population II stars
- Metallicity
- Galaxy stellar halos
- Red giant stars
moving: false
hunt: atypical-chemical-abundances
discoverer: "Wentao Li (@VictorLiwentao), Samir Mohammad (@eidolon3), Mithil Salunkhe (@mithils3)"
discovered_date: '2026-12-29'
viewer: figure
images:
  cutout: null
  figure: findings/assets/gaia-dr4-bright-giant-almost-no-iron/iron.webp
  figure_caption: "Real Gaia spectra of 13 giant stars of about the same temperature, from one with as much iron as the Sun to the new star. The dark lines fade as the metals run out. This light is infrared; the colours are painted in. The iron values of the steps in between are approximate."
coords:
  ra_deg: 253.481105
  dec_deg: 7.219709
  epoch_mjd: null
identifiers:
- "Gaia DR4 4441490624997206400"
- "20 more in findings/code/gaia-dr4-bright-giant-almost-no-iron/candidates.csv"
summary_rows:
- label: Brightness
  value: "G = 12.50"
- label: Iron
  value: "about 1/12,000 of the Sun"
  dim: "[Fe/H] about -4.1 +/- 0.25, from Gaia's spectrum"
- label: From calcium
  value: "-4.30"
  dim: "Gaia values run about 0.1 to 0.2 too low"
- label: From iron lines alone
  value: "-4.05 (+0.25, -0.15)"
- label: Temperature
  value: "about 4,475 K"
  dim: "a red giant, from its colour"
- label: Distance
  value: "about 36,000 light years"
  dim: "34,000 to 40,000"
- label: Velocity
  value: "-213 km/s"
  dim: "towards us; a star of the old halo"
- label: More candidates
  value: "20 giants"
  dim: "G = 12.4 to 14.6, values from -3.6 to -4.25"
reproduce:
  command: python3 findings/code/gaia-dr4-bright-giant-almost-no-iron/measure.py
  files:
  - path: findings/code/gaia-dr4-bright-giant-almost-no-iron/measure.py
    label: "Measures the calcium lines of the new star and four known ones (needs only numpy)"
  - path: findings/code/gaia-dr4-bright-giant-almost-no-iron/spectra.csv
    label: "The five Gaia spectra"
  - path: findings/code/gaia-dr4-bright-giant-almost-no-iron/candidates.csv
    label: "All 21 stars"
  - path: findings/code/gaia-dr4-bright-giant-almost-no-iron/README.md
    label: "Columns and rules"
  repo: null
  data_inputs: "Gaia DR4 averaged fine spectra (RVS), 250,022,156 stars, and Gaia DR4 low-resolution spectra; ESO Science Archive, UVES spectra"
credit:
  observed_by: "ESA/Gaia/DPAC; ESO VLT/UVES (comparison stars; programmes 109.237M, 112.25XW, 113.26N7 and 114.27D3)"
  measured_by: "Wentao Li, Samir Mohammad and Mithil Salunkhe, with Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li, Samir Mohammad and Mithil Salunkhe, with Claude Opus 5.6 (Anthropic)"
data:
  survey: Gaia
  release: "Gaia DR4 (December 2026)"
  usage_rules: "Public data. This work uses data from the European Space Agency mission Gaia, processed by the Gaia Data Processing and Analysis Consortium, and data obtained from the ESO Science Archive Facility."
known_check:
  date: '2027-01-02'
  sources:
  - "SIMBAD, LAMOST DR11 and the ESO archive by position, for all 21 (two look-ups failed: SIMBAD for 1388753524561982080 and LAMOST for 694810504586905600)"
  - "For the brightest star also VizieR, SDSS DR20, Keck HIRES and Gemini"
  - "About 40 papers on such stars, by Gaia number"
  - "Skydex (by star number) and web searches were repeated on 2 January 2027; the other checks are from 29 December 2026"
  result: "None of the 21 is in SIMBAD (one look-up failed) and we found no published spectrum. Gemini observed 6689087349327677312 with GMOS in 2023; we found no paper on it. Some catalogues made from Gaia's low-resolution data list some of these stars as metal-poor without a spectrum."
reported_to: not yet
---

## Plain-language summary

**The oldest stars contain almost no iron, because hardly any had been made when they were born. In Gaia's newest data we found one with about 1/12,000 of the Sun's iron that is bright enough for a small telescope.** Most stars this poor in iron are so faint that they need the largest telescopes. This one has magnitude 12.5. We also list 20 fainter candidates.

## Introduction

Stars with less than 1/10,000 of the Sun's iron carry the ashes of the very first stars. A few dozen are known, and among them only a handful are as bright as this one, such as [CD-38 245](https://simbad.cds.unistra.fr/simbad/sim-id?Ident=CD-38+245). Gaia DR4 holds averaged fine spectra of 250 million stars around three strong calcium lines. In a normal red giant these lines are broad and black; in a star without metals they nearly vanish.

## Methods

- **Search.** We read all 250 million spectra and kept stars whose calcium lines are far too weak for their colour. We removed hot, active, double and pulsating stars, which can fake this.
- **Metal content.** We compared the lines with model spectra and set the scale on known stars.
- **Second look.** Gaia's low-resolution spectra show the violet calcium lines, which must be weak too.
- **Test with sharp spectra.** Eight stars that the same search picks had unpublished spectra in the archive of the Very Large Telescope. We measured their iron directly.

## Results

**The new star, Gaia DR4 4441490624997206400, has calcium lines of the same strength as CD-38 245, although it is about 400 degrees cooler, and cooler stars should show stronger lines.** Next to HE 0048-6408, a known giant of the same temperature with 1/6,000 of the Sun's iron, its lines are a third weaker. The iron lines alone, added up, give 1/11,000 of the Sun. Its violet calcium lines are weak as well, and it shows no sign of extra carbon.

![Iron against the metal content from Gaia's calcium lines for 198 known stars, eight test stars and the new star. They follow the diagonal with a scatter of a factor of two.](findings/assets/gaia-dr4-bright-giant-almost-no-iron/check.webp)

**The method holds up.** All eight test stars turned out to have between 1/1,500 and 1/8,000 of the Sun's iron. Of 25 known stars with a Gaia value below -3.6, all 25 have less than 1/1,000 of the Sun's iron, and 18 less than 1/3,000.

**The 20 other candidates** are giants between magnitude 12.4 and 14.6. The most extreme are 5828479257325605248 (-4.25), 4528147774950887936 (-4.18, perhaps rich in carbon) and 4200307217542024576 (-4.0). The brightest is 4301854980439047424 (magnitude 12.4, -3.6).

## Discussion

**What could be wrong.** Gaia's spectrum covers a small piece of infrared light, so the iron value rests on a few weak lines. The temperature comes from the colour, corrected for dust; if the star were 150 degrees warmer, the value would rise by about 0.2. Values from calcium assume the usual mix of calcium and iron in old stars. Most of the 20 fainter stars have noisier spectra, and for some of them the true value will be higher than listed.

**What would settle it.** An hour or two with a sharp spectrograph on a 2 to 4 metre telescope would give the iron and a dozen other elements of the new star. It is well placed in the evening sky from May to August, from both halves of the Earth.

An AI model did the search and the checks under Wentao Li's direction; no professional astronomer has checked it yet.
