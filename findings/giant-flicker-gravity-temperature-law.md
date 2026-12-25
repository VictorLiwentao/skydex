---
id: giant-flicker-gravity-temperature-law
name: "One-Constant Law for the Flicker of Red Giants"
short_description: "A red giant's flicker times the square root of its gravity times its temperature to the fourth power is a constant"
claim: "PySR finds that the flicker of a red giant, read from three numbers in the Gaia DR4 catalogue, falls as the square root of surface gravity times the fourth power of temperature. The single constant, fitted to 1,628 Kepler giants, is 2.405 ± 0.011 thousandths of a magnitude at log g 1.5 and 4400 K. It predicts 135 K2 giants, 23,756 SDSS DR20 giants and 29,162 APOGEE DR17 giants to within 0.02–0.03 dex in the median, with an rms error of 0.11–0.12 dex. Published relations in gravity or oscillation frequency, refitted on the same stars, do 17–42% worse, and forms that add metallicity or mass 6–11% worse. That flicker follows gravity was known; the temperature term, which replaces mass, and the single constant are new. The law holds for oscillation frequencies of 1–12 µHz. Larger giants flicker more than it says, and giants in the Magellanic Clouds are about 25% above it."
claim_type: new discovery
kind: astrophysical-scaling-law
uat:
  - Red giant stars
  - Stellar granulation
  - Asteroseismology
  - Scaling relations
moving: false
hunt: symbolic-regression-laws
discoverer: "Wentao Li (@VictorLiwentao)"
discovered_date: "2026-12-24"
viewer: figure
equation:
  latex: 's\,\sqrt{g}\;T_{\mathrm{eff}}^{4} = \mathrm{constant},\qquad s = s_{0}\left(\frac{g}{10^{1.5}}\right)^{-1/2}\left(\frac{T_{\mathrm{eff}}}{4400\ \mathrm{K}}\right)^{-4}'
  params: 's₀ = 2.405 ± 0.011 mmag · s = flicker in the Gaia G band after removing the instrument noise, g in cm/s² · log g 0.9–1.95 (numax 1–12 µHz), 3500–5000 K, [Fe/H] above −1.5'
  baseline: 'Unseen giants, rms error of refitted published forms relative to the law: gravity only +24 to +31%, numax only (Kallinger+ 2014) +17 to +32%, numax and [Fe/H] (Corsaro+ 2017) +7 to +11%'
images:
  figure: "findings/assets/giant-flicker-gravity-temperature-law/flicker.svg"
  figure_caption: "Animated: five Kepler giants from the training sample, sizes to scale, brightening and fading as Gaia measured them. Brightness changes are enlarged for the eye, and discs are joined smoothly between measurements. The largest star lies outside the range of the law and flickers more than it says."
  figures:
    - src: "findings/assets/giant-flicker-gravity-temperature-law/law.webp"
      caption: "Left: flicker against gravity for three temperatures, with one constant for all lines. Points are medians within 100 K; some lie up to 20% off their line. Right: law against measurement for about 53,000 giants not used in the fit; symbols are medians."
    - src: "findings/assets/giant-flicker-gravity-temperature-law/rivals.webp"
      caption: "Left: error of each rival relative to the law, with its number of constants. Forms that need a mass can only be tested in K2. Right: below 1 µHz giants flicker more than the law says. Magellanic Cloud gravities come from the known distances."
    - src: "findings/assets/giant-flicker-gravity-temperature-law/checks.webp"
      caption: "Median departure from the law against mass and metal content, and the PySR error against formula length."
summary_rows:
  - label: constant
    value: "2.405 ± 0.011 mmag at log g 1.5 and 4400 K"
    dim: "1,628 Kepler giants with seismic gravity. With free powers: gravity −0.490 ± 0.011, temperature −4.21 ± 0.17"
  - label: K2 giants
    value: "135: median +0.031 dex, rms 0.122 dex"
    dim: "passed the frozen rule (0.04 dex)"
  - label: new SDSS DR20 giants
    value: "23,756: median −0.018 dex, rms 0.115 dex"
    dim: "gravity only 0.142, numax only 0.140, numax and [Fe/H] 0.127, no formula 0.220"
  - label: APOGEE DR17 giants
    value: "29,162: median −0.016 dex, rms 0.112 dex"
    dim: "gravity only 0.147, numax only 0.148, numax and [Fe/H] 0.121"
  - label: against a flexible model
    value: "same error to within 2%"
    dim: "10-constant polynomial in gravity, temperature and [Fe/H]: 0.2% and 1.1% worse, 2.0% better"
  - label: where it fails
    value: "numax below 1 µHz, Magellanic Clouds, [Fe/H] below −1.5"
    dim: "Two frozen rules for the Clouds and one for the free power of gravity failed"
reproduce:
  command: "python3 findings/code/giant-flicker-gravity-temperature-law/reproduce.py"
  files:
    - path: findings/code/giant-flicker-gravity-temperature-law/reproduce.py
      label: Fit, every rival, test samples, controls and the two-constant version (seconds)
    - path: findings/code/giant-flicker-gravity-temperature-law/flicker_law.py
      label: The law as functions of Gaia catalogue columns
    - path: findings/code/giant-flicker-gravity-temperature-law/results.json
      label: Output of reproduce.py for the complete samples
    - path: findings/code/giant-flicker-gravity-temperature-law/test_outcomes.csv
      label: Every test with its rule and result, failures included
    - path: findings/code/giant-flicker-gravity-temperature-law/preregistration.md
      label: The plans, frozen before each data set was opened
    - path: findings/code/giant-flicker-gravity-temperature-law/frozen_constants.json
      label: Noise floor and all constants as frozen
    - path: findings/code/giant-flicker-gravity-temperature-law/pysr_search.py
      label: The PySR search (one minute)
    - path: findings/code/giant-flicker-gravity-temperature-law/pysr_front.csv
      label: Error against formula length
    - path: findings/code/giant-flicker-gravity-temperature-law/kepler.csv
      label: 2,369 Kepler giants (training, and the range below 1 µHz)
    - path: findings/code/giant-flicker-gravity-temperature-law/k2.csv
      label: 140 K2 giants
    - path: findings/code/giant-flicker-gravity-temperature-law/sdss_dr20_part.csv
      label: 7,500 of the SDSS DR20 giants, chosen at random
    - path: findings/code/giant-flicker-gravity-temperature-law/apogee_dr17_part.csv
      label: 6,829 of the APOGEE DR17 giants
    - path: findings/code/giant-flicker-gravity-temperature-law/clouds.csv
      label: 4,973 giants in the Magellanic Clouds, gravity from distance
    - path: findings/code/giant-flicker-gravity-temperature-law/select_stars.py
      label: Cross-match, cuts and flicker, from the catalogues to these tables
    - path: findings/code/giant-flicker-gravity-temperature-law/light_curves.csv
      label: Gaia light curves of the five stars in the animation
    - path: findings/code/giant-flicker-gravity-temperature-law/make_motion.py
      label: Animation
    - path: findings/code/giant-flicker-gravity-temperature-law/make_figures.py
      label: Figures
  data_inputs: "Gaia DR4 (GaiaSourceWithRv, epoch photometry); APOKASC-3; APO-K2; SDSS DR17 and DR20 APOGEE (ASPCAP)"
credit:
  observed_by: "ESA Gaia; NASA Kepler and K2; SDSS APOGEE and Milky Way Mapper"
  measured_by: "Gravities and temperatures: APOKASC-3, APO-K2 and SDSS ASPCAP. Flicker and fits: Wentao Li, with Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li, with Claude Opus 5.6 (Anthropic)"
data:
  survey: "Gaia, Kepler/K2, SDSS APOGEE"
  release: "Gaia DR4; SDSS DR17 and DR20; APOKASC-3; APO-K2"
  usage_rules: "All inputs are public. The attached tables hold the columns used for the stars used."
known_check:
  date: "2026-12-24"
  sources:
    - "Skydex llms.txt and the earlier entries of this hunt"
    - "arXiv, OpenAlex and web searches: granulation or flicker with gravity, temperature, mass and metallicity; Gaia photometric scatter of giants"
    - "Bastien et al. (2013, 2016); Kallinger et al. (2014, arXiv:1408.0817); Samadi et al. (2013); Corsaro et al. (2017); Tayar et al. (2019, arXiv:1812.04010); Yu et al. (2020); Rodríguez Díaz et al. (2022); Barber & Mann (2023, arXiv:2302.09084); Maíz Apellániz et al. (2023, arXiv:2304.14249); Hey et al. (2023, arXiv:2305.19319)"
  result: "The square root of gravity is in Kallinger et al. (2014), who add a weak power of mass. No published relation with a fourth power of temperature, or with one constant for giants in Gaia data, was found."
reported_to: "not yet"
---

## Plain-language summary

Red giants boil. Huge bubbles of hot gas rise and sink, and pulsations shake the whole star, so its light flickers by a few parts in a thousand. We found a short rule for how much. Multiply the flicker by the square root of the star's surface gravity and by its temperature to the fourth power, and every giant gives the same number. The rule needs neither the star's mass nor its chemistry.

The flicker comes from Gaia, which has measured far more giants than have been observed with a spectrograph. With a temperature, the rule turns flicker into a surface gravity good to about 0.2 dex.

## Introduction

Kepler showed that flicker follows gravity (Bastien et al. 2013; Kallinger et al. 2014). Kallinger et al. found an amplitude close to (g²M)^−1/4, with M the mass. Corsaro et al. (2017) added a dependence on metals. These relations use continuous Kepler light curves and need a mass or a metallicity to do their best. Barber & Mann (2023) and Maíz Apellániz et al. (2023) showed that Gaia's catalogue errors reveal variable stars.

## Methods

Gaia lists the error of a star's mean brightness. That error and the number of measurements give the scatter of single measurements. We subtracted the scatter of constant stars of equal brightness; the rest is the flicker s.

PySR searched for log s from oscillation frequency, temperature, mass and [Fe/H] of Kepler giants. Its best short formula used only frequency and temperature. Refitted with gravity, the powers came out as 0.497 ± 0.013 and 4.10 ± 0.20. We rounded them to 1/2 and 4 and froze the law, the rivals and the pass rules before opening the test samples. Every rival was refitted on the same Kepler stars.

## Results

| rms error in log s, stars not used in the fit | K2 (135) | SDSS DR20 (23,756) | APOGEE DR17 (29,162) |
|---|---:|---:|---:|
| **This law (1 constant)** | **0.122** | **0.115** | **0.112** |
| 2nd-degree polynomial (10) | 0.122 | 0.116 | 0.109 |
| numax, mass, [Fe/H], Corsaro form (4) | 0.129 | – | – |
| numax, [Fe/H], Corsaro form (3) | 0.131 | 0.127 | 0.121 |
| numax, free power (2) | 0.133 | 0.140 | 0.151 |
| Kallinger+ 2014, numax^−0.609 (1) | 0.142 | 0.140 | 0.148 |
| Gravity only, g^−1/2 (1) | 0.155 | 0.142 | 0.147 |
| Kallinger+ 2014, (g²M)^−1/4 (1) | 0.172 | – | – |
| Temperature only (2) | 0.148 | 0.156 | 0.169 |

Departures from the law stay within 0.03 dex for masses of 0.5–5 Suns and for [Fe/H] from −1.5 to +0.6. Shuffling gravity or temperature between stars raises the DR20 error to 0.207 and 0.172.

## Discussion

The law has a simple reading: the light a star radiates per unit area goes as temperature to the fourth power, so flicker falls as √g times that surface brightness. This is our interpretation, not a derivation. Among giants of equal gravity, temperature also follows mass and metals, which is probably why the law can do without them. Added to the free fit, mass enters with a power of only −0.065 ± 0.017.

**The road here had failures.** Our first formula predicted luminosity from flicker and colour. It passed in the Milky Way, missed both Magellanic Clouds by 0.6–0.8 mag and was dropped. The present law then passed its frozen rules in K2 and in the Milky Way, but failed them in the Clouds by 0.22 dex. The cause was range: all training stars had numax above 1 µHz, and most Cloud giants lie below it. There flicker climbs above the law, to 2.7 times its value at 0.25 µHz, in Kepler stars too.

We therefore quote the law only above 1 µHz. That limit is the edge of the training sample, but we applied it to the test samples after seeing the Clouds. DR17 gravities were also put on the seismic scale after the first test. The DR20 stars were new, and their gravity scale was fixed beforehand. Above 1 µHz, Cloud giants with gravities from the known distances still lie about 0.1 dex, or 25%, above the law.

A version with a second constant for the climb passed on 30,952 new DR20 stars down to 0.2 µHz (median −0.023 dex). It is in the code but is not our claim, because no unused stars exist in the Clouds to test it.

Below [Fe/H] = −1.5 the law is too high by 0.05–0.12 dex. A 10% error in the noise floor would shift the DR20 median by 0.03 dex. The scatter around the law does not reveal the mass of single stars.
