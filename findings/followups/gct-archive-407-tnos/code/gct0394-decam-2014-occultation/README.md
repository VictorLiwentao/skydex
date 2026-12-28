# Seven DECam images from 2014 refine a possible 2027 stellar occultation by GCT0394

**Follow-up to [Gioele Cerati’s GCT survey](https://skydex.org/gct-archive-407-tnos).** 28 December 2026.

GCT0394 is a previously reported trans-Neptunian object in Neptune’s 3:2 resonance. Cerati lists 29 positions on 21 nights from 13 May 2019 to 21 July 2025 and an estimated diameter of 120–208 km. The GCT identifier belongs to Cerati. We recovered the same candidate independently in images of DECam field N52 and recognized it from a coordinate match to the published astrometry. The contribution here is a candidate precovery on 8 and 9 May 2014, plus a test of how the five earlier years affect a specific occultation forecast.



## Why the earlier positions matter

On **14 June 2027 near 10:21 UTC**, GCT0394 could pass in front of **Gaia DR3 4064105283421045760**, a G = 9.36 star also identified as TYC 6846-433-1 and 2MASS J18031526-2608410. The time is the modeled closest approach to Earth's center. Observers at different locations have different contact times. Our calculation uses geocentric astrometric directions, stellar proper motion and parallax. The nominal angular separation is 0.028 arcsec at a range of 30.19 au. Earth’s apparent equatorial radius is 0.291 arcsec there. The Sun is about 172° from the star. At 23.2 km/s, the diameter estimate suggests a central crossing of roughly 5–9 seconds, ignoring stellar diameter, diffraction and shape.

| Orbit input | Geocentric minimum UTC | Angular miss | Formal cross-track uncertainty | Formal timing uncertainty |
|---|---|---:|---:|---:|
| Published 29 positions | 10:16:32 | 0.059″ | 1,093 km | 236 s |
| Add two May 2014 nightly means | 10:21:13 | 0.028″ | 701 km | 72 s |
| Add 19 further 2025 dates as a sensitivity test | 10:21:41 | 0.019″ | 637 km | 61 s |
| Raise error floors on published and early positions | 10:21:01 | 0.021″ | 1,021 km | 107 s |

The **nominal centerline moves by about 700 km** near the center of the event and crosses the South Pacific. Formal orbit errors alone are several times the plausible body diameter. A favorable star and Earth intersection do not establish visibility at a particular observatory. Obtain fresh astrometry and a professional occultation prediction before deploying. Absolute timing and local path precision are limited by the fit, star multiplicity, future Earth orientation, photometric centers, neglected differential light deflection and shared calibration errors. The dashed lines below displace the nominal path by one formal cross-track standard deviation. They do not bound a shadow.

![Conditional shadow center comparison](../../assets/gct0394-decam-2014-occultation/test.webp)

In 23 fits omitting one night at a time the nominal center still intersects Earth, with closest-approach times shifting from −41 to +30 seconds relative to the augmented solution. An independent numerical integration of the same fitted state with SciPy DOP853 reproduced the nominal timing within 0.01 second. This is a numerical consistency check. It does not measure the observational error. Both the original fit and the longer fit predict an Earth intersection.

A second bright star, Gaia DR3 4064855700115805696 (G = 8.75), has a nominal close approach on 3 March 2027 near 22:20 UTC. The Sun is above the horizon at the nominal center at closest approach. This is a lower observing priority. Tycho-2 and 2MASS provide independent checks on the two stars' identities. No priority claim is made for either forecast.

## Evidence for the earlier arc

* The original 29 positions come from the ancillary data of [Cerati, arXiv:2611.14330](https://arxiv.org/abs/2611.14330), file `catalogue_positions_20261222.psv`, with the [live catalog](https://github.com/macrogrants/skydex/blob/main/findings/code/gct-archive-407-tnos/catalog.csv) used for identity and scope. The nominal 2014 locations come solely from fitting those 29 positions. The initial 2025 search and its 2024 recovery did not enter this prediction. The MPCORB comparison on its own missed this prior report.
* Seven public 70-second i-band exposures from Blanco 4 m / DECam, program 2014A-0035, cover the predicted positions. We subtracted a registered opposite-night reference, matched the point spread functions and scaled by common stars. The two dates reuse templates. All seven fixed centers are positive. One of 616 displaced tracks has an absolute central score at least as large (3.622), and none reaches the matched-filter score (4.051). The scores are clipped sums, not Gaussian significances. Correlated controls and search selection preclude interpreting the ranks as discovery probabilities. Changing both reference images retained all seven science frames and gave zero absolute exceedances on both tests.
* Five centroids passed the signal and search-boundary cuts. Two near a search boundary are recorded and excluded. Gaia DR3 local corrections use 30–70 reference stars per chip. Fitted positions are about 0.75″ east of the original prediction, whose formal major-axis uncertainty was about 0.60″. The target moves about 69.2″ in 18.98 hours. The same sky area is displayed in both frames of the blink, north up, east left. The science-minus-reference stacks show other subtraction residuals. No absolute i-band photometry is claimed because some headers lack zero points.
* To limit shared-error effects we averaged offsets per night and added 0.10″ in quadrature to the formal uncertainty of each mean, using the average single-frame error divided by the square root of the retained count. The combined 31-position fit spans 4,091.78 days instead of 2,260.79 days. It has χ² = 72.34 on 56 degrees of freedom. Shifting a single early position by 2″ along either coordinate in either direction raises the minimum refitted χ² to 191.08. A 20″ shift gives at least 12,552. The 2015 VR check failed the two-night requirement. May 20 had no usable paired central differences, and May 24 alone is excluded from the fit.
* A separate 2025 short-arc solution (`our2025.csv`) came from the N52 search independently of Cerati’s 29 positions. Its 19 dates absent from Cerati’s observing nights enter only the sensitivity test with a further 0.08″ error floor. Some templates are shared. All of these data come from the same instrument. We have not submitted the 2014 measurements to the MPC. Their official status is unverified.
* At the two May 2014 epochs the closest two-date RMS among 1,604,111 nominal MPCORB elliptic trajectories was 303.52″. This is a check for obvious confusion only. The small-body catalog omits provisional reports like GCT0394 and propagating uncertain orbits without their covariance has limitations. Cerati's dynamical classification is consistent with a separate 10 Myr integration. For 13 test orbits at both 0.5 and 0.25 year steps, the unwrapped 3:2 angle spanned less than 0.48 turns. This confirms consistency with a Plutino interpretation.

## Star search and scope

We retrieved Gaia DR3 through the [VizieR Harvard mirror](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv), catalog I/355/gaiadr3, in 140 overlapping cones covering four-day segments of the nominal track in 2027–28 at solar elongations above about 45°. Magnitude limit G < 17.5. There were 61,335 unique rows with proper motions and parallax. We used an hourly search with an initial 10″ tolerance and a refined continuous minimum. The 128 entries in the screening set have RUWE < 1.4 and nominal miss within one apparent Earth radius plus twice the formal orbital cross-track error. Of these 106 fall inside Earth's nominal radius. Some are daytime, near the limb or poorly constrained. The 64 entries in `screening-list.csv` have the nominal star above 20° and Sun below −12° at the centerline point at closest approach. Positions and times are approximate. This screen includes tracks over open ocean. Treat these as a target list for follow-up. Completeness is limited by the magnitude, proper motion, angular and elongation cuts. Uncertainties in the table are local linear orbital errors, with no stellar covariance or model systematics folded in.

## Reproduce

Run commands from this directory. Python 3.12, NumPy, pandas, SciPy, Astropy, jplephem, requests, fitsio, sep, matplotlib, Pillow and REBOUND 4.5 were used. The first command works offline. The other commands use a fresh working copy, g++ and the linked public archives.

```sh
python replay.py
g++ -O3 -std=c++17 -fPIC -shared engine.cpp -o engine.so
g++ -O3 -std=c++17 -fPIC -shared image.cpp -o image.so
curl -fL https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp -o de440s.bsp
python initial.py
python from_images.py
python sky.py
python refit.py
python sensitivity.py
python geometry.py
python independent.py
python jackknife.py
```

The image replay retrieves the seven NOIRLab archive chips and verifies byte hashes. It checks scores against the included control tables and separately replays the Gaia ties and centroids from stamps rebuilt from the images. The orbital replay starts with the published-only fitted state, then adds two nightly means. This compact release repeats the two bright-star forecasts using the rows in `passages.csv`. The larger screening list provides context only. `screen.py` contains the wider search method, which needs separate Gaia tables. Its functions are imported by the two-star calculation. Forecast calculations can emit ERFA warnings for future UTC conversions. Times assume the current leap-second table. Independent FITS reductions can differ slightly with dependency versions.

For the optional long integration, run `python dynamics.py 0.5 13 10000000` and repeat with `0.25`. The model collapses the terrestrial planets into a central mass and includes the four giant planets and massless clones. For the optional catalog comparison compile `trajectory.cpp` in the same way as the other C++ files and use `python fullscan.py MPCORB.DAT.gz de440s.bsp early-scan.csv ./trajectory.so comparison.csv`. The MPCORB snapshot hash and Gaia reference query are in `sources.jsonl`. Source chips are listed in `chip-manifest.jsonl`, including exploratory acquisitions and corrected detector selections. Use the final detector indices in `2014i.csv`. Coordinates use degrees, times are MJD UTC except for the dynamical state epoch of MJD 60760 TDB. The orbital state is barycentric, equatorial, in au and au per day. Files include all paired scores, projections, derivatives, excluded measurements and comparison variants.

Sources include NOIRLab / DECam, ESA Gaia and DPAC, CDS VizieR, Tycho-2, 2MASS, JPL DE440s, the Minor Planet Center, and public-domain Natural Earth land outlines. GCT0394 and its published baseline are credited to Gioele Cerati.

In a working copy after the fits, run `python figures.py` to make the orbital comparison and blink. For the map, retrieve [Natural Earth 1:50m land](https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson) as `land.json` and run `python track.py`. The public image credits are Blanco DECam, DANCe program 2014A-0035 (Bouy), NOIRLab. For the full exploratory list use a separate copy after the fits. Run `python gaia_cfa.py`, check that all 140 queries succeeded, then run `python screen.py`, `python geometry.py` and `python shortlist.py`. The original query receipts are in `cfa.jsonl`. A live service may return different or incomplete catalog data. The recorded two-star tests do not require the wider scan.
