---
id: roman-243-lens-candidates-wide-survey
name: "J021947.90-041658.4 and 193 more new gravitational lens candidates in Roman's wide survey"
batch_count: 194
short_description: "194 new galaxies that seem to bend background galaxies into arcs and rings, from 1.9 million in Roman images"
claim: "A search of 1.9 million galaxies in 91 square degrees of Roman's wide-area survey (programme 1400) finds 243 clear strong-lens candidates, 194 of them not listed before, and 163 weaker ones. For 42 of the 243 (28 new) a lens model fits better than every look-alike model by a margin that none of 88 made-up chance neighbours and none of 46 spirals, rings and companions reaches. About 30 (95 % range 6 to 85) of the 134 clear ones in the largest field may be chance alignments. None of the new ones has a measured distance for the background galaxy, so they remain candidates."
claim_type: new discovery
kind: gravitational lens
uat:
  - Strong gravitational lensing
  - Einstein rings
  - Surveys
moving: false
hunt: strong-lenses-roman
discoverer: "Wentao Li (@VictorLiwentao)"
discovered_date: "2026-12-29"
viewer: figure
images:
  cutouts:
    - src: "findings/assets/roman-243-lens-candidates-wide-survey/best-30.webp"
      label: "30 of the best new candidates (brown: one Roman filter; colour: five Roman filters)"
    - src: "findings/assets/roman-243-lens-candidates-wide-survey/arcs.webp"
      label: "Twelve candidates: the galaxy in front fades away and the arcs stay"
    - src: "findings/assets/roman-243-lens-candidates-wide-survey/background-galaxy-line.webp"
      label: "J022228.28-050630.9: the DESI fibre on the arc and the line it recorded"
  crosshair: false
  fov_arcsec: 30.7
  scale_label: "each square is 5.1 arcsec wide, north up, east left"
  figure: "findings/assets/roman-243-lens-candidates-wide-survey/lens-test.webp"
  figure_caption: "How much better the lens model fits than the best look-alike model (two unlensed blobs or a plain ring). Chance neighbours are real quiet galaxies with real sky sources pasted beside them."
coords:
  ra_deg: 34.949584
  dec_deg: -4.282888
identifiers:
  - "Roman programme 1400"
  - "XMM-LSS"
summary_rows:
  - label: clear candidates
    value: "243"
    dim: "194 not listed before"
  - label: lens model wins clearly
    value: "42"
    dim: "28 new; 0 of 134 controls"
  - label: weaker candidates
    value: "163"
    dim: "in the table, many may be chance"
  - label: searched
    value: "1.9 million galaxies"
    dim: "91 deg²"
  - label: chance alignments
    value: "about 30 of 134"
    dim: "F158 field, 95 % range 6 to 85"
  - label: known lenses found again
    value: "14 of 27"
    dim: "that Roman shows clearly"
reproduce:
  command: "python3 findings/code/roman-243-lens-candidates-wide-survey/check_numbers.py"
  files:
    - path: findings/code/roman-243-lens-candidates-wide-survey/candidates.csv
      label: "All 406 candidates: positions, grades, ring sizes, model fits, distances, earlier listings"
    - path: findings/code/roman-243-lens-candidates-wide-survey/five_filter_colours.csv
      label: "Five-filter light of arc, second image and lens galaxy in XMM-LSS"
    - path: findings/code/roman-243-lens-candidates-wide-survey/lens_model_controls.csv
      label: "The lens model run on 134 things that are not lenses"
    - path: findings/code/roman-243-lens-candidates-wide-survey/blind_test.csv
      label: "Blind grades of 110 made-up chance neighbours and 70 real galaxies"
    - path: findings/code/roman-243-lens-candidates-wide-survey/lens_test.py
      label: "Lens model against look-alikes (uses model.py and fitone.py)"
    - path: findings/code/roman-243-lens-candidates-wide-survey/check_numbers.py
      label: "Recomputes the numbers in this entry from the tables"
  data_inputs: "Roman programme 1400 level 3 images from MAST: F158 pass 142, F129 pass 140, and F087, F106, F129, F146, F213 in XMM-LSS; DESI DR1; Legacy Surveys DR10"
credit:
  observed_by: "Nancy Grace Roman Space Telescope (NASA/STScI), programme 1400"
  measured_by: "Wentao Li, with Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li, with Claude Opus 5.6 (Anthropic)"
data:
  survey: "Roman wide-area survey, programme 1400"
  release: "MAST, public images to 29 December 2026"
  usage_rules: "Public, no proprietary period"
known_check:
  date: "2027-01-02"
  sources: ["lenscat (32,838 lenses and candidates)", "Euclid DR1 ECLIPSE", "arXiv 2612.29317 and 2612.33956", "SIMBAD (29 December)", "Skydex, all pages", "arXiv, OpenAlex and Zenodo searches"]
  result: "49 of the 243 clear and 4 of the 163 weaker candidates were listed before and are marked in the table. The rest have no match within 15 arcsec in the lens lists."
reported_to: "not yet"
---

## Plain-language summary
A massive galaxy bends space so strongly that a galaxy far behind it can appear as an arc, a ring or several copies. Among 1.9 million galaxies in the first weeks of Roman's wide survey, we found 243 that seem to do this, and 194 of them are in no list we could find.

## Introduction
Lenses weigh galaxies, dark matter included, and magnify distant ones. Roman is sharp enough to see arcs one arcsecond from a galaxy's centre, which blur away from the ground.

## Methods
A neural network scored every galaxy brighter than about magnitude 21. We looked at the best 7,100 and sorted them in three stages, the last with the image, a lens model and colours side by side. Then we tested the result in three ways:
- **Look-alike models.** Each candidate was fitted as a lens, as unlensed blobs and as a plain ring. The same was done for 134 things that are not lenses.
- **Chance neighbours.** We pasted real sky sources beside real quiet galaxies 188,000 times. Of those that fooled the network, 110 were graded blind among real galaxies; we called 3 of them strong.
- **Colours.** All images of one background galaxy must have the same colours. We checked this in five filters where a second image is bright enough.

## Results
- The lens model wins clearly for 42 candidates and for none of the 134 controls.
- J021947.90-041658.4 shows four images of one blue source around a red galaxy, and a lens model fits them down to the noise. Its images agree in colour within 0.17 magnitudes in every filter.
- J021835.31-032551.5 is a blue galaxy between two orange images whose colours, measured against F146, agree within 0.04 magnitudes in F106, F129 and F213 (0.16 in F087, where they are faintest).
- The colours of none of the 79 other arcs match the second image of either.
- For the earlier candidate J022228.28-050630.9 (lens galaxy at redshift 0.852), a DESI fibre placed on the arc shows one strong, lopsided line at 4022.4 Å. Read as hydrogen Lyman-alpha it puts the source at redshift 2.309, well behind the lens. We found no earlier report of it.
- Seven of our candidates were published by others on Skydex while this entry was being prepared (marked in the table). For three of them the ring sizes agree with ours: 1.71, 1.23 and 1.32 arcseconds against 1.71, 1.21 and 1.30.

## Discussion
- **Not confirmed.** Public DESI spectra of 35 of the new lens galaxies show no convincing light from the source. One spectrum per arc would settle each case.
- **What may be wrong.** Besides chance neighbours, some may be spiral arms, rings or merging galaxies. The network was partly trained on our own grades, and we chose the three tests, and the margin for the 42, after the first sorting.
- **Not complete.** Of 27 earlier candidates that Roman shows clearly in the largest field, the search recovered 14.
