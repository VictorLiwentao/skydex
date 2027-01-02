# Law 8, frozen plan (written before the test half was used)
Law: DPi1 = 49.07 s + 162.36 s / R, R = radius in Suns; constants +- 0.24 s, 1.27 s (bootstrap). With iron: DPi1 = 49.02 + 163.48 / R + 1.77 [Fe/H]. Constants fixed in all tests.
DPi1 = asymptotic period spacing of dipole gravity modes. Stars: hydrogen-shell-burning red giants, mass below 1.6 Suns, R 4 to 9 Suns.
Training: 495 stars of Li et al. 2024 (DPi1 to 0.03 s) with even KIC number and radius, mass, [Fe/H] from APOKASC-3 (seismic scaling with corrections). PySR was offered R, M, Dnu, numax, Teff, L, g, [Fe/H] and chose 1/R (third search; the first two were not offered R and returned M/Dnu^2 and Dnu^2/numax, both proxies of R).
Known before: DPi1 and Dnu follow one sequence for low-mass giants (Mosser 2012, Vrard 2016), from the degenerate core; Deheuvels 2022 fit a cubic in Dnu; Farnir 2021 argue that core mass sets both core density and, mostly, the radius. Mass shift of the sequence known qualitatively.
Seen before this plan: medians of the Vrard 2016 table in bins of Dnu and mass, all stars; range of all 2,495 Li stars NOT inspected for odd numbers.

Rivals, refitted on the same training stars: power of Dnu (2 constants); cubic in Dnu (4, the published form); Dnu^b M^c (3); power of luminosity; power of gravity; power of R.
Outliers: |residual| above 5% counted and reported, left out of rms only.

T1 odd KIC, APOKASC-3 radii. Pass: |median| < 0.3%, MAD scatter < 1.0%, below the cubic in Dnu and the power of Dnu.
T2 odd KIC, Gaia radii (APOKASC-3 inverse radius, error below 3%), which share no seismic data. Pass: |median| < 0.5%, scatter < 1.4%, below the cubic in Dnu on the same stars.
T3 larger giants: Vrard 2016 RGB stars not in Li et al., Dnu below 8 uHz, no alias, both codes, APOKASC-3 RGB, mass below 1.6. Extrapolation to R = 12. Pass: |median| < 1%, scatter < 2.0% and below the cubic in Dnu.
T4 mass independence, T1 stars: free fit A R^b M^c gives |c| < 0.06.
T5 iron: adding the frozen [Fe/H] term lowers the scatter in T1.
T6 red giants in eclipsing binaries with radii from orbits and eclipses and a DPi1 in Li or Vrard. Pass: |median| < 2%.
Controls: radii shuffled between stars of the same Dnu (scatter must rise); direction scan M^a R^b; fit on Gaia radii alone.
Report every result.
