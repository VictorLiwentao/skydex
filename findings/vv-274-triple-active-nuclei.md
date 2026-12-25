---
id: vv-274-triple-active-nuclei
name: "VV 274 triple active galaxy"
batch_count: 4
short_description: "Three colliding spirals, each with signs of a feeding black hole, plus three new black hole pairs in other trios"
claim: "VV 274 (z = 0.060) is a candidate triple active galaxy: its two outer spirals were a known pair of active nuclei, and two public DESI DR1 spectra show that the middle spiral, 28 and 42 kpc from them, also has gas lit in the way a weak feeding black hole does. Three other close galaxy trios each hold a pair of active nuclei for which we found no earlier report: J1730+1710 (z = 0.243, 31 kpc apart), J1422+3217 (z = 0.207, 31 kpc) and J0916+0409 (z = 0.314, 27 kpc)."
claim_type: candidate
kind: active-galaxy-group
moving: false
known_host: true
uat:
  - Active galactic nuclei
  - Galaxy mergers
  - Supermassive black holes
  - Interacting galaxies
discoverer: "Wentao Li (@VictorLiwentao)"
discovered_date: "2026-12-24"
viewer: figure
images:
  cutouts:
    - src: findings/assets/vv-274-triple-active-nuclei/film-vv274.webp
      label: "VV 274, real Legacy Surveys picture. Yellow rings: active nuclei already known. Pink: the middle nucleus. Below, the hydrogen and nitrogen lines of each, left to right as in the picture"
    - src: findings/assets/vv-274-triple-active-nuclei/film-j1730.webp
      label: "J1730+1710: a nucleus with fast gas (broad lines) and a dust-hidden one, 31 kpc apart. The third galaxy, bottom left, looks like it is forming stars"
    - src: findings/assets/vv-274-triple-active-nuclei/film-j1422.webp
      label: "J1422+3217: a hidden active nucleus inside a ring-shaped spiral and a weaker one below it, 31 kpc apart"
    - src: findings/assets/vv-274-triple-active-nuclei/film-j0916.webp
      label: "J0916+0409: a known quasar with a hidden active nucleus in the galaxy next to it, 27 kpc away"
  crosshair: false
  fov_arcsec: 56
  figure: findings/assets/vv-274-triple-active-nuclei/figure.svg
  figure_caption: "Animated. Top left: VV 274 in the Legacy Surveys. Top right: gas lines of the three nuclei after removing the starlight (grey: data, colour: fit). Bottom: how far the line ratios of each nucleus lie above the most that young stars can produce, in two separate tests. Pink: nuclei whose activity we report here."
coords:
  ra_deg: 223.874250
  dec_deg: 32.831600
  epoch_mjd: null
identifiers:
  - "VV 274"
  - "UGC 9603"
  - "MCG+06-33-010"
  - "MCG+06-33-009"
  - "MCG+06-33-011"
  - "DESI 2843277166379009"
  - "DESI 39632936231767558"
  - "J1730+1710"
  - "DESI 39628199935612875"
  - "DESI 39628199935612770"
  - "J1422+3217"
  - "DESI 39628527858877837"
  - "DESI 39628527858877828"
  - "J0916+0409"
  - "DESI 39627889699720062"
  - "DESI 39627889699720059"
summary_rows:
  - label: "VV 274, middle nucleus"
    value: "+0.04 ± 0.04 and +0.34 ± 0.07 dex"
    dim: "above the star-formation limit in the nitrogen and sulfur tests; two spectra agree"
  - label: "VV 274, spacing"
    value: "28, 42 and 66 kpc"
    dim: "middle to B, middle to A, A to B; speeds along our view agree within 70 km/s"
  - label: "J1730+1710"
    value: "31 kpc, z = 0.243"
    dim: "broad-line nucleus (about 3,500 km/s) and a hidden one, +2.9 ± 1.0 dex"
  - label: "J1422+3217"
    value: "31 kpc, z = 0.207"
    dim: "hidden nucleus +0.75 ± 0.10 dex; weaker one +0.9 ± 0.7 dex"
  - label: "J0916+0409"
    value: "27 kpc, z = 0.314"
    dim: "known quasar and a hidden nucleus, +1.1 ± 0.5 dex"
  - label: "control: 1,556 galaxy trios"
    value: "6 with two or more active nuclei"
    dim: "6.6 ± 2.5 expected if activity ignored the neighbours; none with three, 0.15 expected"
reproduce:
  command: "python3 findings/code/vv-274-triple-active-nuclei/check_nuclei.py"
  files:
    - path: findings/code/vv-274-triple-active-nuclei/check_nuclei.py
      label: Removes the starlight and measures every nucleus from the public spectra (about one minute)
    - path: findings/code/vv-274-triple-active-nuclei/nuclei.csv
      label: Positions, redshifts and spectrum numbers
    - path: findings/code/vv-274-triple-active-nuclei/measured.csv
      label: Line strengths, ratios and errors
    - path: findings/code/vv-274-triple-active-nuclei/sdss-1647-53531-0107.csv
      label: SDSS spectrum of VV 274 B, copied here because the SDSS server was unreliable
    - path: findings/code/vv-274-triple-active-nuclei/search/read.py
      label: Search step 1, reads the DESI DR1 active galaxy catalogue
    - path: findings/code/vv-274-triple-active-nuclei/search/sdss.py
      label: Search step 2, downloads the SDSS redshifts
    - path: findings/code/vv-274-triple-active-nuclei/search/groups.py
      label: Search step 3, links spectra into close groups
    - path: findings/code/vv-274-triple-active-nuclei/search/cls.py
      label: Search step 4, activity type of each spectrum
    - path: findings/code/vv-274-triple-active-nuclei/search/cls2.py
      label: Search step 5, adds the rule for faint hydrogen and lists the groups
    - path: findings/code/vv-274-triple-active-nuclei/search/control.py
      label: Control with activity labels swapped between similar galaxies
    - path: findings/code/vv-274-triple-active-nuclei/search/leak.py
      label: Leak of a bright nucleus into neighbouring DESI fibres
  data_inputs: "DESI DR1 spectra from data.desi.lbl.gov; one SDSS spectrum; star templates from github.com/micappe/ppxf_data. The search scripts also need the 8.7 GB DESI DR1 file agnqso_desi.fits"
credit:
  observed_by: "DESI Collaboration (DR1); Sloan Digital Sky Survey; DESI Legacy Surveys. VV 274 A and B were listed as a pair of active nuclei by Liu et al. 2011 (ApJ 737, 101)"
  measured_by: "Wentao Li (@VictorLiwentao), with Claude Opus 5.6 (Anthropic)"
  found_by: "Wentao Li (@VictorLiwentao), with Claude Opus 5.6 (Anthropic)"
data:
  survey: "DESI DR1 and SDSS spectra; Legacy Surveys pictures; VLASS radio and ROSAT X-ray catalogue as checks"
  release: "DESI DR1 (iron, AGN/Galaxy Classification catalogue v1.0); SDSS DR20; Legacy Surveys DR9"
  usage_rules: "All public. DESI DR1 is CC BY 4.0."
known_check:
  date: "2026-12-25"
  sources: ["Liu et al. 2011 pairs of active nuclei", "DESI DR1 quasar pairs (arXiv:2505.03103)", "Cosmic Pairs, DESI DR1 dual active galaxies (arXiv:2607.27390, text only)", "SIMBAD (South Africa copy)", OpenAlex, Zenodo, Skydex]
  result: "VV 274 A and B are a known pair; no report found of activity in the middle galaxy. The other three trios are not in the lists searched, although the J0916+0409 quasar itself is known. Cosmic Pairs says it leaves out groups of three or more; its object table was not available to us, and neither was the Big MAC catalogue."
reported_to: "not yet"
---

## Plain-language summary
When galaxies collide, the giant black holes in their centres can start to feed. Systems where two feed at once are now known in the thousands, but three at once is very rare. VV 274 is a chain of three colliding spirals about 800 million light-years away. The outer two were known to be active; new public spectra show that the one in the middle probably is too.

## Introduction
A large DESI study listed over 7,000 candidate pairs of active galaxies but deliberately left out groups of three or more. We searched those groups.

## Methods
We combined 20 million DESI DR1 and SDSS spectra and found 18,395 groups with three or more separate spectra, each within 50 kpc and 600 km/s of another (2,000 km/s for distant quasars). In 46 groups, three or more spectra were flagged as active. Most were false: one bright nucleus whose light leaks into fibres placed on the same galaxy. In DESI, a broad-line nucleus shows up in 74% of neighbouring fibres 1.6 to 2 arcsec away, but in none of 115 at 5 to 7 arcsec. The pairs reported here are 5.8 to 9.1 arcsec apart, and the VV 274 nuclei at least 24. After the first look we added a rule for nuclei whose hydrogen is too faint to see in blue light. We then removed the starlight from each spectrum and compared the gas lines with the most that star formation can produce.

## Results
The middle galaxy of VV 274 was observed twice by DESI. Both spectra put it clearly above the limit in the sulfur and oxygen tests and only just above it in the nitrogen test. Hydrogen is too strong (equivalent width 9 Å) for old stars to be the cause. In each of the other trios two nuclei are active, shown by broad lines or by passing the nitrogen and sulfur tests, and the third galaxy passes neither. As a control we took 1,556 DESI trios with well separated galaxies and swapped the activity labels between similar galaxies: the real count of trios with two or more active nuclei is what chance predicts.

## Discussion
The middle nucleus of VV 274 is a candidate, not a proof. Its lines are of the weak type called LINER, which shocks in colliding gas can also make, and other starlight models move the nitrogen test between +0.02 and +0.09. The three galaxies also differ in radio light: only A has a compact radio core at 3 GHz. A type Ia supernova went off 2.9 arcsec from the middle nucleus in 2020, but its lines would be far broader than these. ROSAT saw X-rays from the group but cannot say from which galaxy. A short Chandra exposure would settle it: three separate X-ray points would make VV 274 one of the few confirmed triples. The weaker nucleus in J1422+3217 has faint lines and needs a deeper spectrum.
