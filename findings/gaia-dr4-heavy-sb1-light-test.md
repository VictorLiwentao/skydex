---
id: gaia-dr4-heavy-sb1-light-test
name: "87 Gaia binary orbits look too small for a dark companion"
short_description: "Starlight moves less than the measured velocities predict in 87 of 204 binaries"
claim: "Of 204 Gaia DR4 AstroSpectroSB1 systems with f(M) ≥ 1 solar mass and selected orbit precision, 87 have a photocentre orbit smaller than the visible star's inferred orbit throughout a box of three quoted errors per parameter. Only 4 of 204 matched lower-mass-function systems fail the same check."
claim_type: audit
kind: binary-orbit-audit
moving: false
uat:
  - Astrometric binary stars
  - Spectroscopic binary stars
  - Black holes
discoverer: "Wentao Li (@VictorLiwentao)"
discovered_date: "2026-12-24"
viewer: figure
images:
  cutouts:
    - src: findings/assets/gaia-dr4-heavy-sb1-light-test/3179591300281505664.webp
      label: "Gaia 3179591300281505664 · DR10 grz · 8.53′"
      crosshair: [0.500003, 0.500003]
    - src: findings/assets/gaia-dr4-heavy-sb1-light-test/5551991527895001728.webp
      label: "Gaia 5551991527895001728 · DR10 grz · 8.53′"
      crosshair: [0.500000, 0.500000]
  figure: findings/assets/gaia-dr4-heavy-sb1-light-test/orbit-sizes.webp
  figure_caption: "The two models compare orbital sizes at equal fractions of a period. Gold dots on the graph mark these systems among all 408."
identifiers:
  - "gaiadr4.nss_two_body_orbit, AstroSpectroSB1"
summary_rows:
  - label: Joint Gaia orbits screened
    value: "171,714"
    dim: "204 have a mass function of at least one solar mass"
  - label: Centre of light moves too little
    value: "87 / 204"
    dim: "4 / 204 matched controls, 6,509 / 65,091 in the full comparison pool"
  - label: RAVE and GALAH velocity check
    value: "8 / 9"
    dim: "Within a quarter of the orbital semi-amplitude, including 5 / 5 with short photocentre orbits"
viewer_data:
  plot:
    mode: scatter
    x_label: "Spectroscopic mass function (solar masses)"
    x_log: true
    y_label: "Photocentre size / inferred stellar orbit size"
    y_ref: 1
    series:
      - label: "Lower mass function (204)"
        color: "#468dbc"
        style: points
        points:
          - [0.050146, 1.141418]
          - [0.050519, 1.127257]
          - [0.050628, 1.178393]
          - [0.050981, 1.227960]
          - [0.051828, 1.107788]
          - [0.052047, 1.087632]
          - [0.052838, 1.183848]
          - [0.054389, 1.199196]
          - [0.054483, 1.178674]
          - [0.054693, 0.968741]
          - [0.054981, 1.157054]
          - [0.055813, 1.269051]
          - [0.055899, 1.064533]
          - [0.056194, 1.210829]
          - [0.057476, 1.290282]
          - [0.057554, 1.100123]
          - [0.057750, 1.494510]
          - [0.060465, 0.413734]
          - [0.061040, 1.029979]
          - [0.061413, 1.072667]
          - [0.062179, 1.571079]
          - [0.062561, 1.062675]
          - [0.062684, 0.940996]
          - [0.067809, 1.035622]
          - [0.069003, 1.177632]
          - [0.069738, 1.150120]
          - [0.070605, 1.004573]
          - [0.073499, 1.120305]
          - [0.073950, 1.272270]
          - [0.075942, 1.341081]
          - [0.076191, 1.058151]
          - [0.077167, 1.149943]
          - [0.077421, 1.186012]
          - [0.079337, 1.019613]
          - [0.081098, 1.160742]
          - [0.081772, 1.280557]
          - [0.081802, 0.947556]
          - [0.082520, 0.293385]
          - [0.082841, 0.875901]
          - [0.083621, 1.209396]
          - [0.084930, 1.021247]
          - [0.085487, 1.597188]
          - [0.086326, 1.095183]
          - [0.087965, 1.071139]
          - [0.088483, 1.201244]
          - [0.093515, 1.205178]
          - [0.094228, 1.221632]
          - [0.099814, 1.302836]
          - [0.102840, 0.933243]
          - [0.103578, 0.989989]
          - [0.104059, 1.148125]
          - [0.104622, 0.998295]
          - [0.104910, 1.058461]
          - [0.105635, 1.056002]
          - [0.107070, 1.019790]
          - [0.110540, 1.255516]
          - [0.110751, 1.087314]
          - [0.110865, 0.991105]
          - [0.111271, 1.224821]
          - [0.111699, 1.174401]
          - [0.111788, 1.277808]
          - [0.112247, 1.065824]
          - [0.114556, 1.024527]
          - [0.115416, 1.181285]
          - [0.116960, 1.089147]
          - [0.117960, 1.133351]
          - [0.119331, 0.973702]
          - [0.119705, 1.394960]
          - [0.119958, 1.215938]
          - [0.120782, 1.073612]
          - [0.121788, 1.039980]
          - [0.121871, 0.971472]
          - [0.122638, 1.313784]
          - [0.122961, 1.086179]
          - [0.123148, 0.910136]
          - [0.125425, 1.498269]
          - [0.125574, 1.464578]
          - [0.125832, 1.700490]
          - [0.127678, 1.249913]
          - [0.127801, 1.014611]
          - [0.128201, 1.016132]
          - [0.129158, 1.162045]
          - [0.129695, 1.059431]
          - [0.129803, 1.159641]
          - [0.130549, 2.343402]
          - [0.133722, 0.878347]
          - [0.134877, 1.019571]
          - [0.136200, 1.140071]
          - [0.137508, 1.118356]
          - [0.139690, 1.044321]
          - [0.140306, 1.219632]
          - [0.140427, 1.386685]
          - [0.141197, 1.019782]
          - [0.142396, 1.189642]
          - [0.142825, 0.875945]
          - [0.145739, 0.929121]
          - [0.145808, 1.154949]
          - [0.145868, 0.711196]
          - [0.146856, 1.168753]
          - [0.147255, 1.088559]
          - [0.148505, 1.321823]
          - [0.149030, 1.262504]
          - [0.150147, 0.992041]
          - [0.150299, 0.966339]
          - [0.150552, 1.098778]
          - [0.151676, 1.094773]
          - [0.151684, 1.016432]
          - [0.152838, 1.231078]
          - [0.155157, 1.249790]
          - [0.155597, 0.944855]
          - [0.155686, 0.851243]
          - [0.157192, 0.938381]
          - [0.157214, 0.994603]
          - [0.158070, 1.131446]
          - [0.159110, 1.423576]
          - [0.160044, 1.121878]
          - [0.161989, 1.112483]
          - [0.163402, 1.131368]
          - [0.163667, 1.024293]
          - [0.164158, 1.039678]
          - [0.167391, 1.155749]
          - [0.168086, 1.094197]
          - [0.169861, 1.027110]
          - [0.169999, 1.517677]
          - [0.171176, 0.953161]
          - [0.172793, 1.083445]
          - [0.173017, 1.107905]
          - [0.174124, 1.246543]
          - [0.176852, 1.241820]
          - [0.177147, 1.088285]
          - [0.178031, 1.005696]
          - [0.179512, 1.038983]
          - [0.180565, 1.247988]
          - [0.180714, 1.154929]
          - [0.180731, 1.186499]
          - [0.181852, 1.119045]
          - [0.183628, 0.755532]
          - [0.184126, 1.352402]
          - [0.185549, 0.985764]
          - [0.187246, 0.811904]
          - [0.189354, 1.085739]
          - [0.191114, 1.367909]
          - [0.192783, 1.039837]
          - [0.198883, 1.040923]
          - [0.199949, 1.433746]
          - [0.200160, 0.982148]
          - [0.202365, 0.789958]
          - [0.202550, 1.280925]
          - [0.202792, 1.047990]
          - [0.203774, 1.114502]
          - [0.204061, 1.179908]
          - [0.204782, 1.211458]
          - [0.205406, 0.988903]
          - [0.207784, 1.067513]
          - [0.210503, 1.207915]
          - [0.214897, 0.941736]
          - [0.215760, 1.287824]
          - [0.220953, 1.244616]
          - [0.221657, 1.027482]
          - [0.221805, 1.020559]
          - [0.222954, 1.182903]
          - [0.224468, 1.043565]
          - [0.226576, 0.922086]
          - [0.229437, 0.927534]
          - [0.232482, 0.932198]
          - [0.232790, 0.998770]
          - [0.233571, 1.190848]
          - [0.239308, 0.889155]
          - [0.239541, 1.218800]
          - [0.241247, 1.154904]
          - [0.242118, 1.333724]
          - [0.245006, 0.691360]
          - [0.246745, 1.038064]
          - [0.246822, 1.007084]
          - [0.248080, 0.995403]
          - [0.248182, 1.230513]
          - [0.250849, 1.163517]
          - [0.251474, 1.014193]
          - [0.252950, 0.886131]
          - [0.254432, 1.046582]
          - [0.254520, 1.128556]
          - [0.256272, 0.961221]
          - [0.256784, 0.879665]
          - [0.256894, 1.505528]
          - [0.257054, 1.104490]
          - [0.260183, 0.945273]
          - [0.261426, 1.441915]
          - [0.262123, 1.150323]
          - [0.263119, 1.138339]
          - [0.266007, 0.680494]
          - [0.268538, 1.343611]
          - [0.269993, 1.126318]
          - [0.276130, 0.890223]
          - [0.277234, 1.216185]
          - [0.277725, 1.037470]
          - [0.278062, 1.185337]
          - [0.279794, 1.153583]
          - [0.281013, 1.212964]
          - [0.281678, 0.933467]
          - [0.284018, 1.361840]
          - [0.294853, 0.970620]
          - [0.296334, 1.103837]
          - [0.298419, 0.900085]
          - [0.298552, 1.209521]
      - label: "High, passes size check (117)"
        color: "#24a879"
        style: points
        points:
          - [1.003333, 1.025693]
          - [1.003869, 1.344328]
          - [1.008231, 0.655417]
          - [1.011844, 0.937507]
          - [1.012094, 0.920882]
          - [1.012656, 0.692797]
          - [1.013241, 1.000953]
          - [1.015040, 1.010808]
          - [1.015525, 0.819981]
          - [1.017225, 1.189312]
          - [1.019084, 0.791250]
          - [1.019472, 0.959315]
          - [1.025737, 0.741176]
          - [1.034618, 0.748489]
          - [1.035867, 1.024163]
          - [1.036596, 0.723291]
          - [1.036987, 0.962140]
          - [1.038199, 0.902423]
          - [1.038225, 1.035523]
          - [1.039027, 0.868052]
          - [1.039585, 0.983693]
          - [1.040413, 0.750077]
          - [1.042906, 0.839223]
          - [1.048733, 0.802445]
          - [1.055880, 1.158609]
          - [1.058348, 0.720783]
          - [1.059241, 1.125635]
          - [1.060544, 0.881648]
          - [1.066615, 0.892036]
          - [1.070887, 0.854491]
          - [1.072142, 1.076569]
          - [1.077980, 0.736681]
          - [1.083518, 0.976211]
          - [1.085609, 1.236316]
          - [1.087669, 0.898711]
          - [1.091453, 1.053724]
          - [1.093738, 1.022605]
          - [1.094874, 1.212950]
          - [1.100698, 0.889921]
          - [1.104696, 0.936918]
          - [1.107274, 0.952499]
          - [1.107579, 1.018314]
          - [1.111718, 0.911852]
          - [1.111965, 1.031404]
          - [1.116673, 0.902528]
          - [1.122157, 0.771613]
          - [1.123122, 1.200845]
          - [1.141514, 0.824140]
          - [1.143244, 0.800524]
          - [1.145092, 1.112770]
          - [1.145795, 0.877009]
          - [1.164785, 1.058614]
          - [1.176076, 0.761216]
          - [1.177457, 0.574108]
          - [1.184920, 0.909868]
          - [1.202890, 0.728136]
          - [1.208070, 0.751868]
          - [1.222202, 1.142251]
          - [1.222357, 0.749294]
          - [1.228080, 1.029699]
          - [1.230996, 0.754423]
          - [1.243012, 0.700083]
          - [1.273231, 0.612825]
          - [1.295031, 0.752540]
          - [1.300502, 0.684172]
          - [1.317560, 0.980468]
          - [1.320581, 1.075332]
          - [1.335006, 0.747458]
          - [1.356329, 0.995475]
          - [1.363701, 0.918587]
          - [1.366747, 1.050473]
          - [1.377773, 0.995919]
          - [1.400415, 1.050721]
          - [1.431871, 0.765027]
          - [1.438188, 0.737300]
          - [1.441307, 1.023396]
          - [1.447777, 0.738516]
          - [1.507171, 0.756830]
          - [1.509084, 0.925368]
          - [1.524926, 0.555533]
          - [1.530635, 0.730089]
          - [1.551183, 0.781281]
          - [1.556149, 1.068755]
          - [1.576834, 1.266846]
          - [1.583070, 0.578191]
          - [1.626388, 1.193576]
          - [1.632995, 0.867602]
          - [1.638778, 0.812749]
          - [1.707886, 0.446177]
          - [1.741662, 1.050228]
          - [1.759421, 0.731443]
          - [1.827796, 0.886808]
          - [1.850614, 1.199006]
          - [1.861850, 0.720468]
          - [1.911107, 0.840049]
          - [1.913848, 0.790420]
          - [1.954465, 0.992588]
          - [1.956027, 0.940185]
          - [1.964036, 1.061886]
          - [1.974942, 0.634071]
          - [1.994674, 0.697940]
          - [2.010393, 0.805960]
          - [2.077061, 1.217672]
          - [2.138180, 0.754454]
          - [2.250083, 0.712521]
          - [2.274853, 0.801176]
          - [2.295082, 1.144902]
          - [2.496987, 0.817878]
          - [2.569658, 0.818093]
          - [2.791324, 1.345844]
          - [2.980201, 0.958884]
          - [3.332486, 0.535564]
          - [3.424851, 1.040025]
          - [3.804230, 1.182993]
          - [5.358059, 0.634546]
          - [7.438899, 1.065578]
          - [7.504198, 0.741165]
      - label: "High, too small (87)"
        color: "#db7842"
        style: points
        points:
          - [1.007221, 0.286586]
          - [1.010911, 0.754788]
          - [1.012897, 0.584234]
          - [1.017364, 0.673243]
          - [1.030280, 0.446156]
          - [1.033655, 0.593244]
          - [1.038964, 0.392816]
          - [1.041356, 0.567471]
          - [1.041838, 0.221471]
          - [1.041917, 0.509584]
          - [1.042929, 0.610042]
          - [1.047034, 0.816106]
          - [1.047079, 0.436730]
          - [1.057430, 0.787942]
          - [1.058178, 0.535992]
          - [1.058672, 0.247018]
          - [1.058784, 0.425215]
          - [1.058870, 0.092708]
          - [1.067274, 0.604766]
          - [1.071628, 0.320796]
          - [1.091424, 0.527580]
          - [1.102395, 0.661774]
          - [1.113562, 0.417660]
          - [1.120962, 0.521858]
          - [1.122977, 0.705255]
          - [1.126140, 0.744935]
          - [1.132630, 0.551123]
          - [1.137521, 0.516395]
          - [1.147496, 0.492554]
          - [1.191371, 0.641519]
          - [1.192047, 0.506794]
          - [1.196422, 0.726986]
          - [1.201601, 0.796599]
          - [1.203852, 0.560189]
          - [1.203891, 0.690968]
          - [1.210878, 0.580847]
          - [1.222295, 0.417060]
          - [1.229078, 0.728837]
          - [1.254868, 0.443979]
          - [1.263686, 0.836849]
          - [1.268362, 0.417163]
          - [1.270263, 0.686866]
          - [1.273038, 0.303336]
          - [1.273127, 0.520167]
          - [1.274013, 0.203854]
          - [1.276042, 0.745208]
          - [1.296650, 0.505354]
          - [1.305503, 0.765851]
          - [1.309394, 0.462878]
          - [1.309638, 0.550156]
          - [1.310028, 0.512746]
          - [1.316847, 0.419183]
          - [1.317582, 0.347497]
          - [1.328864, 0.470022]
          - [1.329608, 0.644595]
          - [1.336440, 0.442469]
          - [1.343165, 0.469796]
          - [1.362179, 0.488133]
          - [1.364047, 0.826562]
          - [1.364195, 0.326585]
          - [1.378445, 0.523447]
          - [1.380688, 0.161202]
          - [1.396820, 0.555036]
          - [1.407321, 0.633569]
          - [1.443295, 0.459742]
          - [1.454450, 0.461616]
          - [1.461934, 0.513820]
          - [1.504508, 0.237120]
          - [1.527216, 0.532926]
          - [1.572323, 0.508496]
          - [1.574584, 0.498692]
          - [1.576121, 0.669235]
          - [1.590212, 0.151453]
          - [1.651540, 0.563582]
          - [1.720443, 0.746219]
          - [1.760723, 0.767977]
          - [1.778672, 0.386920]
          - [1.857986, 0.565445]
          - [1.926808, 0.348477]
          - [1.938144, 0.360796]
          - [1.942605, 0.349994]
          - [2.037202, 0.802727]
          - [2.393163, 0.419730]
          - [2.439026, 0.485908]
          - [2.611490, 0.595094]
          - [3.312804, 0.327284]
          - [3.430908, 0.739023]
reproduce:
  command: "python3 findings/code/gaia-dr4-heavy-sb1-light-test/standalone.py"
  files:
    - path: findings/code/gaia-dr4-heavy-sb1-light-test/presentation.py
      label: "Compare two orbital models and plot all 408 systems"
    - path: findings/code/gaia-dr4-heavy-sb1-light-test/orbits.py
      label: "Draw the 408 orbit shapes and animate the RAVE example"
    - path: findings/code/gaia-dr4-heavy-sb1-light-test/standalone.py
      label: "Offline orbit-size and external velocity checks"
    - path: findings/code/gaia-dr4-heavy-sb1-light-test/orbits.csv
      label: "204 high mass functions and 204 paired controls"
    - path: findings/code/gaia-dr4-heavy-sb1-light-test/external.csv
      label: "Ten RAVE and GALAH spectra of nine stars"
    - path: findings/code/gaia-dr4-heavy-sb1-light-test/lamost11.csv
      label: "Eleven LAMOST DR11 spectra of eight additional stars"
    - path: findings/code/gaia-dr4-heavy-sb1-light-test/lamost_check.py
      label: "Crossmatch LAMOST and test velocity predictions"
    - path: findings/code/gaia-dr4-heavy-sb1-light-test/joint.adql
      label: "Full parent selection from the ESA Gaia Archive"
    - path: findings/code/gaia-dr4-heavy-sb1-light-test/choose.py
      label: "Recreate the control matches and verify the parent sample"
    - path: findings/code/gaia-dr4-heavy-sb1-light-test/ground.py
      label: "Crossmatch RAVE and GALAH measurements"
    - path: findings/code/gaia-dr4-heavy-sb1-light-test/methods.md
      label: "Survey links, formulas, selection and test limitations"
  data_inputs: "ESA Gaia DR4 NSS and source tables, RAVE DR6 III/283, GALAH DR4 allspec 240705, LAMOST DR11 LRS stellar v1.0"
credit:
  observed_by: "ESA Gaia mission and DPAC, RAVE Collaboration, GALAH Collaboration, LAMOST Collaboration and DESI Legacy Imaging Surveys"
  measured_by: "Catalog positions, orbital solutions and spectroscopy by the survey teams. Analysis by Wentao Li with AI assistance from GPT-6.3 Astra (OpenAI)."
  found_by: "Wentao Li (@VictorLiwentao), with AI assistance from GPT-6.3 Astra (OpenAI)."
data:
  survey: "Gaia, RAVE, GALAH, LAMOST, DESI Legacy Imaging Surveys"
  release: "Gaia DR4, RAVE DR6, GALAH DR4, LAMOST DR11, Legacy Surveys DR10"
  usage_rules: "Public stellar catalogs. See the cited survey releases for acknowledgments and conditions."
known_check:
  date: "2026-12-24"
  sources: ["Skydex llms.txt and public findings", "arXiv", "OpenAlex", "Zenodo", "Crossref"]
  result: "The orbit-size comparison is established. Other Skydex audits overlap individual targets and use similar tests. See methods.md. No identical population test surfaced in successful searches. Some queries were rate-limited. Priority remains uncertain."
reported_to: "not yet"
---

## Plain-language summary

A star orbiting a dark companion should move as far across the sky as its measured speed and orbital tilt predict. In 87 of 204 selected binaries the centre of light moves too little, even after allowing generous errors.

The fields show two unresolved binaries. In the diagrams, the gold path traces the centre of light. The blue-green path shows the orbit inferred for the visible star. We give each system one full turn per loop to compare the shapes. Their actual periods differ.

The graph below the orbits plots the ratio of those sizes against the spectroscopic mass function. The dashed line marks equal sizes. Blue points represent the controls and purple points the high mass function sample. Gold highlights the examples.

## Introduction

A large spectroscopic mass function can suggest a massive companion. If both stars shine, the centre of light can follow a much smaller orbit than the star whose absorption lines dominate the spectrum. This audit applies that familiar geometric check to a broad [Gaia DR4](https://arxiv.org/abs/2612.04623) sample, complementing [earlier candidate checks](https://doi.org/10.5281/zenodo.25422450) and [LAMOST follow-up](https://arxiv.org/abs/2612.09854).

The first [Legacy Surveys DR10](https://www.legacysurvey.org/dr10/) field shows Gaia 3179591300281505664. The star saturates the detector. Its orbit is far too small to resolve here. The diagram compares two fitted sizes in the orbital plane over one 862-day cycle. The centre of light traces just **29%** of the semimajor axis inferred for the visible star. For this system RAVE measured 67.13 ± 1.56 km/s at an epoch when the Gaia orbit predicts 68.60 km/s.

![A fixed optical field and an animated orbital model for Gaia 3179591300281505664. The two semimajor axes are 0.344 and 1.201 milliarcseconds.](findings/assets/gaia-dr4-heavy-sb1-light-test/orbit.webp)

## Methods

We selected 171,714 joint orbits with periods between 5 and 4,000 days, eccentricities below 0.95, velocity amplitudes exceeding ten quoted errors and periods exceeding thirty. We compared the measured photocentre size to the stellar orbit inferred from the velocity amplitude, period, eccentricity and inclination. We maximized their ratio over three quoted errors in each input, including parallax and angular orbit size. The error box has no assigned confidence level.

For each of 204 systems with a mass function of at least one solar mass, we matched one system between 0.05 and 0.30 solar masses on period, eccentricity and three precision measures. The mass-function cut preceded inspection. Geometry and control analyses were exploratory.

## Results

![Fitted orbits aligned by centre and major axis. Gold marks systems whose light travels too little throughout the three-error box.](findings/assets/gaia-dr4-heavy-sb1-light-test/ellipses.webp)

The ellipses share a scale. In each system the white bar spans the major axis inferred from the velocity and inclination. Centring and rotating the fitted ellipses lets us compare their sizes across different stars.

The median size ratio was 0.746 against 1.104 for controls. Even the maximum ratio fell below one for 87 systems versus four controls. Widening the box to five errors left 49 versus two. Gaia BH12 and BH26 passed, as did a [known eclipsing contaminant](https://skydex.org/gaia-dr4-spectro-bh-null-and-refutations). Removing Gaia-labelled eclipsing systems left 61 of 166 flagged.

RAVE and GALAH supplied usable spectra for nine high-mass-function systems. Eight agreed with the predicted velocity to a quarter of the orbital semi-amplitude, including all five flagged systems. Randomizing orbital phase predicts 2.09 agreements. Stricter spectral flags leave six agreements in seven. In a separate LAMOST check, six of eight additional systems agreed versus 1.40 expected, including one of two flagged systems.

## Discussion

The short orbits challenge a simple dark binary interpretation. Light from a second star, a third body, blended velocities or biased astrometry can all contribute. The size ratio and mass function share inputs, and matching does not control stellar type. These counts cannot measure the fraction of black holes. Repeated spectra resolving both stars would test the luminous-companion explanation.

## Corrections

2026-12-24 — Added a second star field and two orbital models above the sample plot. Retained the 408 plotted values and updated the AI acknowledgment. The measurements and conclusions are unchanged.
