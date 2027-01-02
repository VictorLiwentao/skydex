# Law 9, frozen plan (written before the test data were opened)
Law: q = 0.1393 (DPi1 / 80 s)^1.4935 10^(-0.1483 [M/H]); errors 0.0002, 0.042, 0.0043 (bootstrap). Constants fixed in all tests.
q = coupling factor of dipole mixed modes (tan theta_p = q tan theta_g), DPi1 = period spacing, [M/H] = [Fe/H] + log10(0.694 10^[a/Fe] + 0.306).
Training: 495 stars of Li et al. 2024 with even KIC number (hydrogen-shell-burning giants below 1.6 Suns, R 4 to 8.4 Suns, [M/H] -1.03 to 0.47). PySR was offered DPi1, R, M, Dnu, Teff, numax, gravity and metal; the law is its 7-node formula in two of three runs (third run was not offered DPi1). An earlier search with [Fe/H] in place of [M/H] gave the same shape.
Known before: Mosser 2017 give q = -0.0034 + DPi1/597 and q = q_M (Dnu/10)^0.096 with q_M by mass; Kuszlewicz 2023 show that q is higher at low metal, no formula; Li 2024 say the same.
Seen before this plan: q of KIC 4671239 (0.291 at [M/H] -2.44) and KIC 8144907 (0.309 at -2.70) in a summary of Kuszlewicz 2023; three rows each of the Kuszlewicz and Mosser tables. No odd-KIC q of Li et al. seen (odd stars were used for law 8 with DPi1 only).
Rivals refitted on the same stars: power of DPi1; line in DPi1 (published form); line in Dnu, with and without [M/H]; M^b Dnu^c (published form); Dnu^b 10^(c m); Dnu^b M^c 10^(d m) (4 constants); law with mass.
Outliers: beyond 15%, counted, left out of rms only.

T1 odd KIC of Li et al., mass below 1.6. Pass: |median| < 1%, scatter < 4.2%, below every rival without DPi1 AND [M/H] together.
T2 Kuszlewicz 2023 (other team, other method), stars not in the training half, with [M/H], mass below 1.6, their own q, DPi1 and [M/H], mean q error below 12%. Pass: |median| < 5%; scatter below the published line in DPi1 refitted; free fit gives a metal slope within 0.05 of -0.148 and a power within 0.3 of 1.49.
T3 stars with [M/H] below -1.2 in Kuszlewicz 2023 Table 2 (6 stars): median |error| < 10%, though the metal term is extrapolated up to 1.7 dex. Not blind for two.
T4 larger giants: Mosser 2017, DPi1 < 78, Dnu < 8, not in Li et al., APOKASC-3 RGB, mass below 1.6. Pass: |median| < 7% and metal slope negative at 3 sigma.
T5 mass: adding M^c in T1 gives |c| < 0.2.
Controls: [M/H] shuffled among neighbours in DPi1; scatter against the measurement errors; residual against the other inputs.
Report every result.
