---
id: oldest-stars-do-not-all-orbit-backwards
name: "The oldest stars do not all orbit backwards"
batch_count: 77
short_description: "A 2024 study said the oldest stars all circle the Galaxy the wrong way. With Gaia DR4, more than half go the right way"
claim: "Andales and others (2024) reported that stars with almost no strontium ([Sr/H] below -4.5), which they take to be the oldest stars, all move backwards around the Milky Way, 'with essentially no prograde motion present'. We computed the sense of rotation of their 63 stars from Gaia DR4. 36 go forwards and 27 backwards; counting only stars whose direction is sure at 97.5%, 30 forwards and 22 backwards. The paper took a negative V as backwards, but it counts V from the Sun's circular path, so a negative V only means slower than the Sun: 62 of the 63 stars have it, and so do 506 of 521 other very old candidate stars. Eight stars from a 2026 follow-up paper split 3 to 5. We add six stars of the same kind, found in public VLT spectra ([Sr/H] -4.6 to -5.95); all six go forwards."
claim_type: refutation
kind: star
uat:
- Population II stars
- Galaxy stellar halos
- Stellar kinematics
- Chemical abundances
moving: false
hunt: atypical-chemical-abundances
discoverer: "Wentao Li (@VictorLiwentao), Samir Mohammad (@eidolon3), Mithil Salunkhe (@mithils3)"
discovered_date: '2026-12-29'
viewer: figure
images:
  cutout: null
  figure: findings/assets/oldest-stars-do-not-all-orbit-backwards/orbits.webp
  figure_caption: "The Milky Way from above, with the computed paths of 77 stars that have almost no strontium over the last 420 million years. Blue: 45 stars that go round with the disk. Orange: 32 that go against it. White rim: the six new stars. The disk is a drawing."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- "Gaia DR4 6808426589057541248"
- "Gaia DR4 5802080601596002560"
- "Gaia DR4 1802728414158526848"
- "Gaia DR4 6702809391888974976"
- "Gaia DR4 6474672755023824128"
- "HE 2050-5247 (Gaia DR4 6477310964455946240)"
- "all 77 in findings/code/oldest-stars-do-not-all-orbit-backwards/stars-77.csv"
summary_rows:
- label: Stars of the 2024 paper
  value: "36 forwards, 27 backwards"
  dim: "sure at 97.5%: 30 forwards, 22 backwards"
- label: Same stars, V below zero
  value: "62 of 63"
  dim: "slower than the Sun's circle; this was read as backwards"
- label: Stars of the 2026 paper
  value: "3 forwards, 5 backwards"
  dim: "eight stars, same definition"
- label: New stars
  value: "6, all forwards"
  dim: "from public VLT spectra nobody had published, as far as we found"
- label: Least strontium among the new ones
  value: "1/900,000 of the Sun"
  dim: "Gaia DR4 6808426589057541248, [Sr/H] -5.95 +/- 0.2; the lowest known is -6.4"
- label: Check against a 2019 paper
  value: "same direction for 14 of 15"
  dim: "Sestito and others; the odd one, HE 0107-5240, has almost no rotation"
reproduce:
  command: python3 findings/code/oldest-stars-do-not-all-orbit-backwards/recount.py
  files:
  - path: findings/code/oldest-stars-do-not-all-orbit-backwards/recount.py
    label: "Computes every star's sense of rotation again (needs only numpy)"
  - path: findings/code/oldest-stars-do-not-all-orbit-backwards/stars-77.csv
    label: "The 77 stars: Gaia values, distances, speeds, directions, abundances"
  - path: findings/code/oldest-stars-do-not-all-orbit-backwards/README.md
    label: "Columns and exact rules"
  repo: null
  data_inputs: "Gaia DR4 (DR3 for 16 faint stars), public; ESO Science Archive, UVES spectra of programmes 109.237M, 113.26N7 and 114.27D3, public"
credit:
  observed_by: "ESA/Gaia/DPAC (positions, motions, velocities); ESO VLT/UVES, programmes 109.237M (PI Da Costa), 113.26N7 and 114.27D3 (PI Nordlander) (spectra)"
  measured_by: "Wentao Li, Samir Mohammad and Mithil Salunkhe, with Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li, Samir Mohammad and Mithil Salunkhe, with Claude Opus 5.6 (Anthropic). The list of 63 stars is from Andales and others 2024 and the papers they cite; eight more are from Hughes and others 2026. The six new stars were first picked out and observed by the teams of the ESO programmes above"
data:
  survey: Gaia, ESO
  release: "Gaia DR4 (December 2026); ESO Science Archive"
  usage_rules: "Public data. This work uses data from the European Space Agency mission Gaia, processed by the Gaia Data Processing and Analysis Consortium, and data obtained from the ESO Science Archive Facility."
known_check:
  date: '2027-01-02'
  sources:
  - "The ten papers that cite Andales and others 2024 in OpenAlex; nine searched in full text for this claim, one only as an abstract"
  - "Web searches for a correction or a discussion of the backwards claim"
  - "SIMBAD, ESO's list of papers per programme, and web searches for the six new stars by Gaia number"
  - "Skydex, by title"
  - "Skydex (by star number) and web searches were repeated on 2 January 2027; the other checks are from 29 December 2026"
  result: "We found no paper that corrects the claim. Sestito and others showed in 2019 that about a quarter of the most iron-poor stars go round close to the disk and forwards, and several of those are in the 2024 list. We found no published abundances for the six new stars. HE 2050-5247 has a name from an older survey."
reported_to: not yet
---

## Plain-language summary

**In 2024 a widely reported study said that the oldest stars all circle the Milky Way the wrong way. With the newest Gaia data, 36 of its 63 stars go the right way.** The study measured speeds against the Sun's own path. A star that is slower than the Sun then looks as if it goes backwards, but most of these stars are only slower. We also found six more stars of the same kind in public spectra, and all six go forwards.

![77 dots along a scale of speed around the centre of the Milky Way. 32 lie left of zero, really backwards; most of the others lie between zero and the speed of the Sun's circle.](findings/assets/oldest-stars-do-not-all-orbit-backwards/swarm.webp)

## Introduction

The first stars made almost no strontium, so a star that has nearly none is probably very old. [Andales and others](https://arxiv.org/abs/2405.07856) collected 64 entries of such stars, with less than about 1/30,000 of the Sun's share, and argued that they came from tiny galaxies which the Milky Way swallowed. Part of the case was their motion: "all with retrograde motion", with "essentially no prograde motion present". [MIT's news story](https://www.space.mit.edu/news/universes-oldest-stars-found-going-the-wrong-way) said they were "going the wrong way".

## Methods

- **Direction.** We took place, motion and distance from Gaia DR4 (DR3 for 16 of them), added the velocity along the line of sight, and computed whether each star turns about the centre of the Galaxy with the disk or against it. For stars too far away for a good Gaia distance we also used brightness and colour. We repeated this 1,000 to 4,000 times with the errors mixed in.
- **One star less.** Two of the 64 entries are the same star under two names (HE 0057-5959 and SMSS J005953.98-594329.9), so 63 remain.
- **New stars.** Six stars that our search of Gaia DR4 picked as nearly free of metals have sharp spectra in the public archive of the Very Large Telescope. We measured iron, strontium and barium in two ways: from the strength of single lines, and by fitting model spectra. A known star measured the same way (BPS CS 30336-049) gave iron of -4.03 and -4.04, where the published values are near -4.06.

## Results

**The stars go both ways.** Of the 63 stars, 36 go forwards and 27 backwards. Leaving out all stars whose direction is not sure, it is 30 against 22. Other choices for the distances or for the speed of the Sun's circle move the first number between 32 and 38. With the velocities printed in the paper it is 35.

**Where the claim most likely comes from.** The paper writes "retrograde V motions of all of our stars (i.e., V < 0)". Its V is counted from the Sun's circular path, which runs at about 230 km/s. A star that hardly turns at all has a V near -230. So V is below zero for 62 of the 63 stars, and also for 506 of 521 other very iron-poor candidates from our Gaia search, of which 299 go forwards. The paper's own table shows it: for its star HE 2319-5228 it lists V = -191 km/s, which leaves about 30 km/s forwards.

**Eight newer stars agree.** [Hughes and others](https://arxiv.org/abs/2608.17001) added eight such stars in 2026. We find 3 forwards and 5 backwards.

**Six new stars, all forwards.** Values are logarithms compared with the Sun; -5 means 1/100,000. The errors are about 0.2.

| Star (Gaia DR4) | Brightness | Iron | Strontium | Barium | Distance (light years) |
|---|---|---|---|---|---|
| 6808426589057541248 | 14.1 | -3.9 | -5.95 | -5.45 | 90,000 |
| 5802080601596002560 | 14.0 | -3.9 | -5.4 | -5.2 | 45,000 |
| 1802728414158526848 | 13.7 | -3.7 | -5.4 | -5.0 | 18,000 |
| 6477310964455946240 (HE 2050-5247) | 14.1 | -3.5 | -5.1 | -5.5 | 120,000 |
| 6702809391888974976 | 13.9 | -3.7 | -4.9 | -4.3 | 63,000 |
| 6474672755023824128 | 14.4 | -3.6 | -4.6 | -4.3 | 130,000 |

The first has about 1/900,000 of the Sun's strontium. Only a handful of stars are known with that little; the lowest measured value is -6.4.

![Seven spectra around a strontium line. The line is deep in an ordinary old star and almost gone in the new ones.](findings/assets/oldest-stars-do-not-all-orbit-backwards/strontium.webp)

*The depth also depends on how warm the star is. That is why the last star has the least strontium although its line is slightly deeper than the one above.*

## Discussion

**What this changes.** These stars may still come from swallowed dwarf galaxies: their paths are long and steep, as in the rest of the old halo. But direction is no proof of it, and a backwards path should not be used to pick such stars. On average the 77 stars turn with the disk at 17 +/- 18 km/s, so we see no preferred direction.

**What could be wrong.** Four of the six new stars are so far away that Gaia cannot measure their distance well, and we rely on their brightness. Their direction would flip at 40 to 65% of our distance, which Gaia's own measurements disfavour at 2.4 to 4 times their error. For 5802080601596002560 the margin is smallest: it goes forwards beyond about 33,000 light years, and we put it at 45,000. The last star of the table only just meets the limit of -4.5 for strontium. Barium rests on one line per star. The abundances come from simple models of still, layered atmospheres. We did not have the authors' own code, so the reason for the difference is our reading of their text and table.

An AI model did the search and the checks under Wentao Li's direction; no professional astronomer has checked it yet.
