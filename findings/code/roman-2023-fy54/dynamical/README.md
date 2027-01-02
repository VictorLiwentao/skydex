# An independent orbit calculation for 2023 FY54

The old optical data admit two quite different orbits. Using the six Minor Planet Center positions alone, the best fit has a barycentric semimajor axis of 71.458 au at MJD 60400 TDB. Fixing it at 63.927 au instead costs only 0.094 in χ² after adjusting the other five coordinates. With six Roman directions added, that ambiguity disappears **if the new association is correct**. The joint fit gives 63.927 au, e = 0.43145, q = 36.345 au and i = 4.703°. This calculation reuses the measured sky coordinates from the main analysis. The code and initial guesses are independent. The photons are the same.

## The dynamical consequence

The nominal ground-only orbit shows bounded oscillation of the principal 11:3 angle over 100,000 years in either time direction. The total angular ranges are 148° forward and 142° backward. All 52 members in our main joint-fit test instead cover over 312 revolutions of unwrapped angular range in both directions. The principal 3:1 angle also circulates. The ratio of osculating periods by itself is insufficient to classify a resonance.

The earlier public classifications differ between services, as the main report explains. We test a specific possible resonant interpretation. We cannot infer that an official classification was wrong, that FY54 is nonresonant at every order, or that a nominal ground orbit represented a secure dynamical state.

## Run offline

Use Python with NumPy, pandas and SciPy. The simulation options additionally use REBOUND 4.5.0. Run from this directory.

```bash
python check.py
python check.py --more-fits --profile
python check.py --simulation short --out my_short_runs
python check.py --simulation long --out my_long_runs
```

The first command takes the twelve measured directions and the ten directions of the alternative, computes trial states from assumed distances and refits. It also checks that propagated states agree with the starting table of the simulations. The second adds starting guesses from 37 to 90 au, omitted nights, filters, splits and fixed-semimajor-axis comparisons. Short integrations take roughly a minute on our machine. Allow substantially longer for the full two 10 Myr integrations. No external download is required.

## Orbit and data

* `points.csv` contains the six OBS80 directions of 2023 FY54 (568 and 304), six Roman measurements (`joint`) and the ten public SH-R1020-012 measurements (`alternative`). RA and declination are in ICRS degrees. Time is reception MJD, both UTC and TDB. The observer vector is barycentric equatorial au. The site code 289 labels Roman in this calculation. Geometry comes from the vectors. The alternative positions come from [the original Roman search](https://github.com/macrogrants/skydex/blob/main/findings/code/roman-1020-kbo-candidates/detections.csv) by SH-R1020-012 identifier, blob `533f42b85fbbc3b39968181d8696b35644f7643d`. We used exposure start + 154.961 s for these positions. The alternative test uses that track **in place of** the new Roman positions.
* The ground observers use DE440s plus the MPC observatory longitude and parallax factors with an IAU 2006/2000A Earth rotation matrix, ignoring polar motion. For Roman, we used a cubic Hermite interpolation of 30-minute geometric ICRF states from JPL Horizons for −211 relative to @0, 24–26 October 2026 TDB. The two calculations agree on observing times and to less than 16 m on observer positions.
* `ephemeris.csv` supplies Cartesian barycentric positions in au at seven-day intervals. `bodies.csv` contains the matching GMs (au³/day²) and states at MJD 61200 TDB. The active bodies are the Sun and planetary system barycenters from Mercury through Neptune. From [JPL DE440s](https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp), SHA256 `c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2`. The short-arc replay interpolates those positions with cubic splines. It integrates the barycentric variational equations with DOP853 and iterates one-way light time. The code projects the residuals onto east and north.
* `refits.csv` uses equatorial barycentric states at MJD 60400 TDB, in au and au/day. The reference fits used a separate two-day fixed-step integration with fresh intermediate DE440s positions, Hermite interpolation and finite-difference derivatives. The compact replay recovers the ground-only semimajor axis to better than 0.001 au. It also reproduces the test in which replacing the six new positions by the ten SH-R1020-012 detections leaves ground RMS about 297″, even allowing an unbound fit. This rules against that association under our model. It says nothing adverse about the existence of SH-R1020-012.
* `sensitivity.csv` reports the G (ground) and RR (Roman) radial two-coordinate RMS in arcseconds. For equally weighted east and north the RMS per coordinate is smaller by √2. A and q are in au, i in degrees. The largest held-out separation and one projected major-axis error are given in arcseconds. Formal sigA, a01 and a99 are the standard deviation and percentiles 1 and 99 of the semimajor axis in 5,000 local Gaussian covariance perturbations. These test assumptions about astrometric precision. They are not uncertainties calibrated from an independent sample.

### Noise choices

Per coordinate we sum a diagonal variance and a variance shared within site and integer UTC MJD. All values below are standard deviations in arcseconds.

| Model | Ground single | Roman single | Ground shared | Roman shared |
|---|---:|---:|---:|---:|
| standard | 0.21 | 0.025 | 0 | 0 |
| correlated | 0.14 | 0.012 | 0.18 | 0.03 |
| conservative | 0.25 | 0.05 | 0.31 | 0.08 |
| sharp | 0.12 | 0.012 | 0.05 | 0.008 |
| loose_Roman | 0.21 | 0.25 | 0 | 0.10 |
| loose_ground | 0.75 | 0.025 | 0 | 0.04 |

`noF...` omits that filter. `first` and `last` retain the indicated number of Roman detections in time order. `without...` drops one optical night. `dt` adds the indicated seconds to the Roman times and reevaluates the observer position. `sys` shifts all directions at one site by 0.20″ on the ground or 0.05″ for Roman, with degrees measured northward from east. The main limitation is visible in `without60024`. Removing both 21 March 2023 measurements broadens the formal semimajor-axis uncertainty from 0.089 to 2.08 au. The predicted positions on that omitted night differ from the observations by up to 4.48″ for a 4.82″ first major-axis error. A future measurement on another night with good geometric leverage would help.

## Direct test at a fixed semimajor axis

`profile.csv` gives selected fixed-axis fits in au. Given the trial position and velocity direction, set the speed by the two-body energy relation using the total GM. Refit the three position components and the two remaining velocity degrees of freedom. The original fit retained the smaller χ² of two starts, one near the unrestricted fit and one from a trial range of 55 au. The column delta2 gives the difference between the two final χ² values. Some remote starts converge to poor local minima. This is a numerical comparison, with no guarantee of global uniqueness.

The `--profile` option repeats the two main fixed values using the independent derivative calculation. The comparison at 71.5 au adds 5,093 to χ² in the standard joint model and 1,126 in the conservative one. Without the March 2023 pair the cost drops to 6.03. The latter is a sensitivity check on the same data, not an additional detection. An instantaneous value of 71.5 au alone does not define the resonance.

## Integrations

`states.csv` gives the unrounded starting states used for the numerical tests, at MJD 61200 TDB (ICRF, au and au/day). The main set comprises the first four noise models above and 16 local linearized covariance draws from each of the first three. We also record separate sensitivity fits, the ground-only solution, Pluto and six other comparisons selected near nominal commensurabilities. Comparison states were converted from [MPCORB](https://minorplanetcenter.net/iau/MPCORB/MPCORB.DAT.gz), SHA256 `97617ddcdbe342f560455222ef79e6be95d72acd2af8636c873cd00dab175e43` for the compressed snapshot. The catalog comparison states serve as numerical controls. We do not classify those orbits here.

The code uses [REBOUND](https://doi.org/10.1051/0004-6361/201118085) and [WHFast](https://doi.org/10.1093/mnras/stv1257). It rotates the states to the ecliptic of J2000, replaces the inner four planets and Sun by their barycenter and total mass, retains all four giant planets, and treats the distant bodies as massless. We use the principal angle jλ − kλ_N − (j−k)ϖ, with λ the barycentric mean longitude, λ_N that of Neptune and ϖ the longitude of perihelion. We also compute several inclination terms in the replay. `angles.csv` reports cumulative unwrapped angular ranges in degrees. For example, c11_3_0_total is the principal 11:3 range. A range below 360° can support libration over the tested interval only.

The short tests step by +0.25 and −0.33 years, sampling at 10 and 9.90 years for approximately 100,000 years. Long tests use +0.40 and −0.25 year steps, records at 48 and 50 years, and 40 windows of about 250,000 years each. The final time t1 is in years from the common epoch. min11 and min3 are the smallest within-window principal ranges. The minimum distance is to Neptune in au, at the sampled times. max_dE is the maximum absolute fractional energy change checked at window endpoints. It measures the massive-body integration, not each massless orbit.

Over 10 Myr the ground-only nominal orbit spans 158° forward and 153° backward in the principal 11:3 angle. In each time direction all 52 joint-fit variants cover at least 27,100 turns of unwrapped range in 11:3 and 1,190 in 3:1. None of their 250,000-year windows has a span below 360° in either angle. Close approach times and specific long-term element histories can vary with rounding, numerical step and massive-body model. This test cannot exclude short episodes of libration or every weak, mixed or higher-order resonance. No conclusion about a lifetime follows from the fraction of these variants that pass a test.
