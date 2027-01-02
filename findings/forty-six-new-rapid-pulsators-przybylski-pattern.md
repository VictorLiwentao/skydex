---
id: forty-six-new-rapid-pulsators-przybylski-pattern
name: "46 new stars that beat every 7 to 18 minutes like Przybylski's Star"
batch_count: 46
short_description: "46 bright stars that look like Przybylski's Star, one of the strangest known, also pulse every few minutes like it"
claim: "We compared the fine spectrum of Przybylski's Star (HD 101065) with all 250 million averaged fine spectra in Gaia DR4 and found 830 stars that share its pattern of dips. Of the 792 with TESS pictures taken every 200 seconds, 77 pulse faster than 75 times a day; of 508 ordinary stars searched the same way, none does. 22 of the pulsating stars were known before. Nine more, which we found on 29 December 2026, were reported first on Skydex by Misha Sychoff on 1 January 2027, with the same periods. The other 46 are new candidate rapidly oscillating Ap stars with periods of 7.5 to 17.5 minutes and G = 8.5 to 12.8. A second, separately written measurement sees 38 of the 46 with high confidence. In seven of them the beat is split by the rate at which the star turns, as in a tilted magnetic pulsator. One of them, TYC 5917-966-1, most likely beats every 4.36 minutes, shorter than the published range of 4.7 to 26 minutes for such stars."
claim_type: candidate-detection
kind: variable-star
uat:
- Rapidly oscillating Ap star
- Chemically peculiar stars
- Stellar oscillations
- Stellar rotation
moving: false
hunt: atypical-chemical-abundances
discoverer: "Wentao Li (@VictorLiwentao), Samir Mohammad (@eidolon3), Mithil Salunkhe (@mithils3)"
discovered_date: '2026-12-29'
viewer: figure
images:
  cutout: null
  figure: findings/assets/forty-six-new-rapid-pulsators-przybylski-pattern/sky.webp
  figure_caption: "The whole sky, with the Milky Way across the middle. Each dot is a star that beats every few minutes and blinks here at its real rate, sped up 1,500 times. Orange: 48 new ones (the 46 of this entry and 2 slower, less certain ones). Blue: 33 that others reported first."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- "TYC 3305-789-1 (TIC 285560655)"
- "TYC 5917-966-1 (TIC 46639153)"
- "TYC 9157-1327-1 (TIC 29832785)"
- "TYC 7630-542-1 (TIC 22638074)"
- "TYC 3558-343-1 (TIC 240221469)"
- "TYC 8583-3646-1 (TIC 356249560)"
- "TYC 733-1811-1 (TIC 340979668)"
- "TYC 8651-94-1 (TIC 405853049)"
- "HD 17431, HD 176384B, HD 73703, HD 10197, HD 293920, HD 344726, HD 199246"
- "all 81 in findings/code/forty-six-new-rapid-pulsators-przybylski-pattern/stars-81.csv"
summary_rows:
- label: Stars with the pattern
  value: "77 of 792 beat"
  dim: "faster than once in 19 minutes. Among stars of magnitude 9 to 10 it is 1 in 4"
- label: Ordinary stars
  value: "0 of 508 beat"
  dim: "same search, same brightness and colour. By chance the difference would come up fewer than once in 10^16 cases"
- label: New
  value: "46"
  dim: "7.5 to 17.5 minutes; 4 slower ones, 2 of them new, may be ordinary pulsating stars and are not counted"
- label: Found twice
  value: "9"
  dim: "reported first by Misha Sychoff on 1 January 2027; both searches give the same periods"
- label: Seen again by separate code
  value: "38 of the 46"
  dim: "at better than 1 in a million; the other 8 are marked weaker"
- label: Best new star
  value: "TYC 3305-789-1"
  dim: "beats every 8.55 minutes, turns in 4.37 days, 12 tones in an even ladder"
- label: Perhaps the fastest known
  value: "4.36 minutes"
  dim: "TYC 5917-966-1, one TESS visit; needs pictures every 2 minutes to be sure"
- label: Found again blindly
  value: "22 known ones"
  dim: "among them Przybylski's Star itself"
- label: Magnetic field
  value: "not measured"
  dim: "in any of the 46, as far as we know"
reproduce:
  command: python3 findings/code/forty-six-new-rapid-pulsators-przybylski-pattern/recount.py
  files:
  - path: findings/code/forty-six-new-rapid-pulsators-przybylski-pattern/recount.py
    label: "Counts the numbers of the entry again (no extra software)"
  - path: findings/code/forty-six-new-rapid-pulsators-przybylski-pattern/find_beats.py
    label: "Looks for the beat of any star in the public TESS pictures, in about a minute"
  - path: findings/code/forty-six-new-rapid-pulsators-przybylski-pattern/stars-81.csv
    label: "The 81 pulsating stars: names, places, all beats, turning times, both measurements"
  - path: findings/code/forty-six-new-rapid-pulsators-przybylski-pattern/all-stars.csv
    label: "All 1,300 stars searched, with the pattern and ordinary, and the best beat of each"
  - path: findings/code/forty-six-new-rapid-pulsators-przybylski-pattern/README.md
    label: "Columns and exact rules"
  repo: null
  data_inputs: "Gaia DR4 averaged fine spectra (RVS), 250,022,156 stars; TESS full pictures every 200 seconds, sectors 56 to 105, and 2-minute light curves, public at MAST"
credit:
  observed_by: "ESA/Gaia/DPAC (spectra); NASA/MIT TESS (brightness)"
  measured_by: "Wentao Li, Samir Mohammad and Mithil Salunkhe, with Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li, Samir Mohammad and Mithil Salunkhe, with Claude Opus 5.6 (Anthropic). Searching Gaia DR4 for the pattern of Przybylski's Star, and looking for a fast beat in such stars with TESS, were done first by Owen Colegrove (@emrgnt-cmplxty); @SinatrasC published nine such spectra the same day. Misha Sychoff (@misha-sychoff) found 9 of these pulsating stars independently and reported them first"
data:
  survey: Gaia, TESS
  release: "Gaia DR4 (December 2026); TESS sectors 56 to 105"
  usage_rules: "Public data. This work uses data from the European Space Agency mission Gaia, processed by the Gaia Data Processing and Analysis Consortium, and data collected by the TESS mission, obtained from the MAST archive at the Space Telescope Science Institute."
known_check:
  date: '2027-01-02'
  sources:
  - "Skydex: all entries and tables on such stars, by TIC, Gaia, TYC and HD number"
  - "Holdsworth and others 2021 and 2024, Rolo and others 2026, Balona 2021, Cunha and others 2019, Mathys and others 2020 and 2022, Zhong and others 2024 and nine more papers on rapidly oscillating Ap stars, by number"
  - "Balona's list of 127,607 classified TESS stars (version of March 2024), by position"
  - "AAVSO VSX by position, SIMBAD by Gaia number"
  - "Skydex (by star number) and web searches were repeated on 2 January 2027; the other checks are from 29 December 2026"
  result: "22 of the 81 pulsating stars were known: 15 from papers and 7 from Skydex. Eleven more (9 fast, 2 slow) were reported on 1 January 2027 by Misha Sychoff in a follow-up to the record of 60 stars. For none of the other 46 did we find an earlier report of a fast beat. Two carry other labels in Balona's list: TYC 3556-3660-1 is a delta Scuti star there, and HD 176384 (both stars of the pair together) an unusual delta Scuti star that turns in 4.18 days. TYC 5422-3029-1 is labelled as a delta Scuti, gamma Doradus or SX Phoenicis star in VSX. Five are already on Skydex for their spectra, without a beat: HD 73703, TYC 6568-1590-1, TYC 794-568-1 and TYC 3629-289-1 in the lists of @emrgnt-cmplxty, and TYC 6568-1590-1 and TYC 8689-785-1 in the entry of @SinatrasC on nine stars like Przybylski's."
reported_to: not yet
---

## Plain-language summary

**Przybylski's Star is one of the strangest stars known: full of rare metals, and pulsing every 12 minutes. We searched every fine spectrum in Gaia's newest data for stars that look like it, and 46 of them turn out to pulse as well, with beats for which we found no earlier report.** Only about 100 stars of this kind were known, so if they hold up this adds almost half as many again.

![81 rows, one per star, each with a bright mark at the rate at which that star beats. New stars have orange names.](findings/assets/forty-six-new-rapid-pulsators-przybylski-pattern/wall.webp)

## Introduction

A few warm stars have strong magnetic fields, skins loaded with rare metals such as neodymium and praseodymium, and a pulse of only minutes. Astronomers call them rapidly oscillating Ap stars. They are rare, and nobody can yet predict which stars pulse. Owen Colegrove found [60 stars](https://skydex.org/sixty-stars-pattern-przybylskis-star) with the light pattern of Przybylski's Star among 10,683 unusual Gaia spectra, and then a [fast beat in 11 of 138](https://skydex.org/przybylski-pattern-stars-that-flicker). Misha Sychoff added [231 stars](https://skydex.org/sixty-stars-pattern-przybylskis-star) from 20.7 million colour spectra on 1 January 2027, 13 of them with a possible fast beat. We searched all 250 million spectra.

## Methods

- **Spectra.** We slid the dips of Przybylski's Star over each Gaia spectrum and kept the 830 stars in which both halves of the spectrum match on their own. Averaged together, their dips fall on laboratory lines of praseodymium, samarium and neodymium.
- **Beat.** We cut the pixels around each star out of the TESS full pictures and looked for beats between 45 and 216 times a day. A star counts if chance would make its best beat less than once in a million searches. Then we measured all 81 hits again from the raw pixels with separately written code.
- **Check.** We ran the same search on 508 ordinary stars of the same brightness and colour. None beats faster than 75 times a day; 3 beat 57 to 67 times a day, which ordinary delta Scuti stars can do. So we count only stars faster than 75 and list 4 slower ones apart.

## Results

**77 of the 792 stars with the pattern beat. 22 were known before, and 46 are new.** The other 9 are also in Misha Sychoff's list, which came out three days after our measurement and before this page. The two searches used different code and agree on every period to within 0.02 minutes. Among stars of magnitude 9 to 10 one in four does; for fainter stars the pictures are too noisy to see a weak beat.

**TYC 3305-789-1 is the showpiece.** It is a star of magnitude 10.2 about 1,100 light years away. It rings in 12 tones that form an even ladder, 3.17 beats per day apart. Each tone is split by 0.229 beats per day, and that is exactly how often the star turns: its spots come round every 4.37 days. The beat is four times stronger when one side faces us. That is what a star does that rings along a magnetic axis tilted against its spin.

![Top: the tones of TYC 3305-789-1. Bottom: its brightness and the strength of its beat rise and fall together, once per turn of 4.37 days.](findings/assets/forty-six-new-rapid-pulsators-przybylski-pattern/ladder.webp)

![Moving drawing of a star that rings along a tilted axis. The beat is strong when a pole faces us and weak when it is turned aside.](findings/assets/forty-six-new-rapid-pulsators-przybylski-pattern/bell.webp)

**Six more new stars show the same link between beat and spin:** TYC 7630-542-1 (5.62 days), TYC 9157-1327-1 (1.68), TYC 3692-2462-1 (3.9), TYC 1749-862-1 (6.65), HD 10197 (5.5) and TIC 34590873 (3.1). The spin comes from slow brightness changes and, separately, from the spacing of the tones. The last two rest on one TESS visit each.

**TYC 5917-966-1 may be the fastest of all.** TESS took one picture every 200 seconds, so a beat of 14.2 minutes and one of 4.36 minutes look almost alike. But TESS moves around the Sun and pauses to send data, and over 57 days only the fast one keeps time. In simulated data with the same time stamps the slow beat is ruled out at almost nine times the scatter. The published periods of such stars run from 4.7 to 26 minutes.

![Two panels for TYC 5917-966-1. With a beat of 14.2 minutes the spike is broad and the timing drifts; with 4.36 minutes it is sharp and steady.](findings/assets/forty-six-new-rapid-pulsators-przybylski-pattern/fast.webp)

## Discussion

**What speaks against it.** No magnetic field has been measured in any of the 46 as far as we know, and that is the usual proof for this kind of star. Eight of the 46 were not seen clearly by the second measurement and are marked "new, weaker" in the table. Six of the other 38 have only one TESS visit. For 25 of the 46 the true beat could be the mirror rate (432 minus the listed one, per day), which is still minutes long. A TESS pixel is 21 arcseconds wide; the beat sits on the listed star in the pictures, but a much fainter star within a few arcseconds cannot be excluded, and HD 176384B shares its pixels with its brighter companion.

**What would settle it.** One spectrum in polarised light per star shows whether it has a magnetic field, and 24 of the 46 are brighter than magnitude 11, within reach of medium-sized telescopes. TESS pictures every 2 minutes would show whether TYC 5917-966-1 really is the fastest.

An AI model did the search and the checks under Wentao Li's direction; no professional astronomer has checked it yet.
