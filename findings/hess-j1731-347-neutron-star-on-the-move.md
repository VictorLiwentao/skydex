---
id: hess-j1731-347-neutron-star-on-the-move
name: The neutron star in HESS J1731-347 seems to be moving
short_description: "Two X-ray images 13 years apart suggest the neutron star is racing away. Its bright neighbour is a massive O star"
claim: "Candidate motion: between 2008 and 2021 the neutron star in HESS J1731-347 moved north-west by 26.5 ± 6.4 mas per year (3.8 sigma), about 310 km/s at 2.5 kiloparsecs. The bright star next to it, whose distance is used for the neutron star, is a massive star of about type O6.5 to O7 with an unseen companion, not a dying low-mass star. The measured motion does not easily fit a common start of the two in the explosion."
claim_type: candidate
kind: compact-object
uat:
- Neutron stars
- Proper motions
- Supernova remnants
- O stars
moving: false
discoverer: "Wentao Li (@VictorLiwentao)"
discovered_date: '2026-12-25'
viewer: figure
images:
  cutouts:
  - src: findings/assets/hess-j1731-347-neutron-star-on-the-move/chandra-2008.webp
    label: "2008 · Chandra, 0.5 to 7 keV"
    crosshair: null
  - src: findings/assets/hess-j1731-347-neutron-star-on-the-move/chandra-2021.webp
    label: "2021 · Chandra, shift marked"
    crosshair: null
  fov_arcsec: 4.4
  figure: findings/assets/hess-j1731-347-neutron-star-on-the-move/path.webp
  figure_caption: "The way back over 5,000 years, if the measured motion is right. Spitzer infrared, with Chandra X-rays in blue on the right."
coords:
  ra_deg: 263.01421
  dec_deg: -34.75461
  epoch_mjd: null
identifiers:
- XMMU J173203.3-344518
- HESS J1731-347
- G353.6-0.7
- IRAS 17287-3443
- Gaia DR4 5975119332093959552
summary_rows:
- label: motion
  value: "26.5 ± 6.4 mas/yr"
  dim: "candidate, 3.8 sigma, towards the north-west"
- label: speed across the sky
  value: "314 ± 75 km/s"
  dim: "at 2.5 kiloparsecs; scales with the distance"
- label: shift, 2008 to 2021
  value: "0.34 ± 0.08 arcsec"
- label: neighbour
  value: "about O6.5 to O7, giant to supergiant"
  dim: "24 arcsec away; companion of 5 to 7.5 Suns if dark"
- label: neighbour's distance
  value: "2.50 (+0.14, -0.12) kiloparsecs"
  dim: "Gaia DR4"
viewer_data: {}
reproduce:
  command: python3 findings/code/hess-j1731-347-neutron-star-on-the-move/reproduce.py
  files:
  - path: findings/code/hess-j1731-347-neutron-star-on-the-move/README.md
    label: How it was done, what was seen first, and the weak points
  - path: findings/code/hess-j1731-347-neutron-star-on-the-move/reproduce.py
    label: Motion, past path, O star and third image, from the tables below
  - path: findings/code/hess-j1731-347-neutron-star-on-the-move/results.json
    label: Every number it prints
  - path: findings/code/hess-j1731-347-neutron-star-on-the-move/field_sources.csv
    label: Shifts of the 20 X-ray sources around the star
  - path: findings/code/hess-j1731-347-neutron-star-on-the-move/motion_tests.csv
    label: The motion with other choices
  - path: findings/code/hess-j1731-347-neutron-star-on-the-move/ostar_lines.csv
    label: Line strengths of the neighbour and five known O stars
  - path: findings/code/hess-j1731-347-neutron-star-on-the-move/spectrum.csv
    label: Spectrum of the neighbour and three known O stars
  - path: findings/code/hess-j1731-347-neutron-star-on-the-move/pictures.py
    label: Draws all pictures
  repo: null
  data_inputs: Chandra ObsIDs 9139 and 22423, ESO MUSE programme 0104.C-0181, FEROS spectra of O stars, Gaia DR3 and DR4, Spitzer GLIMPSE and MIPSGAL. All public.
credit:
  observed_by: NASA Chandra, ESO VLT/MUSE, ESA Gaia, NASA Spitzer
  measured_by: "Wentao Li, with Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li, with Claude Opus 5.6 (Anthropic)"
data:
  survey: Chandra
  release: Chandra Data Archive, Gaia DR4, ESO archive
  usage_rules: Public archive data. Acknowledgements for NASA/CXC, ESO, ESA/Gaia/DPAC and NASA/JPL-Caltech.
known_check:
  date: '2026-12-25'
  sources:
  - Mayer & Becker (2021), the survey of motions of such neutron stars, full text
  - arXiv search for HESS J1731-347 (the 100 newest papers) and for the neutron star's name
  - OpenAlex full-text search for the remnant with "proper motion", and for the neighbour's Gaia number
  - VizieR, the Alma Luminous Star catalogue and the Galactic O-Star Catalogue for the neighbour (SIMBAD could not be reached)
  - Skydex, all entries, searched by name
  result: "No published motion of this neutron star was found. Mayer & Becker (2021) state that none exists for lack of data; the second image was taken that year. No spectral type O from a spectrum was found for the neighbour. It is listed as a post-AGB star."
reported_to: not yet
---

## Plain-language summary

HESS J1731-347 is the wreck of an exploded star, with a neutron star in its middle that was once called the lightest known. Two X-ray images taken 13 years apart suggest that this neutron star is flying north-west at about 300 kilometres per second. We call this a candidate, because a third image is needed to be sure. The bright star beside it turns out to be a young, massive star, not a dying small one as thought.

## Introduction

The low mass published for this neutron star ([Doroshenko et al. 2022](https://doi.org/10.1038/s41550-022-01800-1)) rests on the distance of a star 24 arcseconds away. That star was taken for an old low-mass star in a dust shell and for the neutron star's former partner ([Doroshenko et al. 2016](https://arxiv.org/abs/1508.03557), [Zhang et al. 2024](https://arxiv.org/abs/2411.19382)). Two things could test this story: a real spectrum of the neighbour, and the motion of the neutron star. In 2021 no motion could be measured, as only one good image existed ([Mayer & Becker 2021](https://arxiv.org/abs/2106.00700)).

## Methods

The second image was taken with the same pointing as the first, so the telescope blurs both alike. We lined up Chandra's images of April 2008 and April 2021 on 20 X-ray sources around the neutron star and on Gaia stars, and measured how far it moved. We tested this with simulated images and 20 changes of method. For the neighbour we used an archive spectrum from MUSE, compared it with known O stars, and took its orbit and distance from Gaia DR4.

## Results

![Left: shifts from 2008 to 2021; two mismatched sources lie outside. Right: measured motion, and the one needed to come from the O star.](findings/assets/hess-j1731-347-neutron-star-on-the-move/evidence.webp)

- **The neutron star moved.** It shifted by 0.34 ± 0.08 arcseconds, 17.6 ± 6.4 thousandths of an arcsecond per year (mas/yr) west and 19.8 ± 6.2 north. That is 5.1 sigma from counting photons alone and 3.8 with our allowance for hidden errors (4 mas/yr per direction, chosen after seeing how the tests scatter).
- **A second program agrees.** It gives 12.1 west and 20.4 north. It uses the same photons, so this checks the software only.
- **The neighbour is an O star.** Ionised helium, carbon and oxygen lines resemble those of stars of type O6.5 to O7. A dying low-mass star of this brightness would have to be closer than 0.8 kiloparsecs, but Gaia puts it at 2.5. According to Gaia DR4 it circles an unseen companion every 4.3 years.
- **They probably did not start together.** The remnant is estimated at 2,400 to 9,000 years, if its shell has not slowed down ([Doroshenko et al. 2023](https://arxiv.org/abs/2309.14716)). To have left the O star that long ago, the neutron star should move at most 7 mas/yr. The measured motion differs from this by 2.8 to 4.0 sigma. Its path does lead back past the O star, but only about 750 years ago.

![The neighbour against three known O stars. Labelled lines of helium, oxygen and carbon match; "dust" marks matter in between.](findings/assets/hess-j1731-347-neutron-star-on-the-move/o-star-spectrum.webp)

## Discussion

If the motion is right, the explosion happened 1 to 4 arcminutes south-east of the neutron star. That is well inside the shell, whose radius is 14, but not at its centre, where the neutron star sits today.

This leaves a puzzle. An unrelated O star this close is unlikely, with a chance of about 0.3%, at most 2%, once we allow for having noticed it first. The O star also drifts away from the neutron star, at about 30 km/s, as a former partner might, though that is faster than such a break-up would easily give. Both could simply come from the same group of young stars. So the shared distance remains likely, but it is not proven.

The motion could still be wrong. The sources used for the alignment are faint, and seven of the 20 carry most of the weight; the other 13 alone show no clear motion. The westward part is less secure than the northward one, and the second program finds only half the motion when limited to photons below 3 keV. [Doroshenko et al. (2023)](https://arxiv.org/abs/2309.14716) compared the same two images to measure the shell; they quote a leftover misalignment of up to 0.8 arcseconds from the scatter of single sources and report no motion of the neutron star. A third Chandra image as deep as these would settle it. In mid-2027 the neutron star should be 0.51 ± 0.12 arcseconds from its 2008 place, and the motion would reach about 6 sigma. If it has not moved further north-west, the claim is wrong.
