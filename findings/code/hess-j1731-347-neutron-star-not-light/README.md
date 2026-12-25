# HESS J1731-347: is its neutron star really that light?

In 2022 the neutron star XMMU J173203.3-344518 was weighed at 0.77 Suns, lighter than standard supernova theory makes
([Doroshenko et al. 2022](https://doi.org/10.1038/s41550-022-01800-1)). This folder holds the code and tables behind our second look.

Quick check, with numpy and scipy only (a few seconds):

    python reproduce.py

It reads the small tables here, prints every main number and writes `results.json`. `reproduce_output.txt` is what it printed for us.

## Files

| file | what it is |
|---|---|
| `reproduce.py` | the glow test, the masses and the telescope comparison, from the tables here |
| `reproduce_output.txt`, `results.json` | its output |
| `extract_xmm.sh` | makes the XMM-Newton spectra from the public raw data, with every circle, background and flare limit |
| `fit_xspec.py` | the 2022 set-up, evenly spread dust and three dust sheets in XSPEC, mass stepped |
| `fit_mass.py` | the second analysis: calibration errors as covariance, sampler |
| `fit_rivals.py` | the rival models |
| `rivals.csv` | chi-square, degrees of freedom and p of every rival, first analysis |
| `rivals_refit.csv` | the same rivals as `fit_rivals.py` finds them, with other bins and the three dust sheets |
| `PLAN.md` | the plan, written before the first mass fit, unchanged |
| `DECISION.md` | the choices of the second analysis, written before its first mass fit, unchanged |
| `DEVIATIONS.md` | everything done differently from the plan, why, and all planned results, also the ones that speak against us |
| `pictures/` | the scripts behind the pictures (need matplotlib, scipy and Pillow) |
| `samples/` | 2,000 samples per case, picked from the full chains evenly in mass: mass, radius, temperature (million K), absorption (1e22 hydrogen atoms per square cm) |

`tables/`:

| file | what it is |
|---|---|
| `masses.csv` | median, 68% and 95% ranges and P(<1.0), P(<1.17) of every case, from the full chains |
| `chandra_rings.csv`, `chandra_pileup.csv` | photons per ring and energy band in the two Chandra images; light lost where two photons arrive at once |
| `scattering_strength.csv` | how strongly the dust scatters at each energy, from XSPEC's `xscat` table |
| `xmm_ring_ratio.csv` | light within 50 over light within 20 arcsec in XMM-Newton, seen and predicted |
| `glow_profile.csv` | the glow at 1.4 to 2 keV against distance from the star |
| `xspec_masses.csv` | output of `fit_xspec.py`: fit statistic at each mass |
| `dust_layouts.csv` | the dust layouts used, and how well each fits the images |
| `telescope_bands.csv`, `telescopes_0.9-1.1_keV.csv` | the star's soft light in nine spectra from five instruments against one common model, which was fitted to the MOS spectra |
| `camera_groups.csv`, `camera_lookalikes.csv`, `camera_lookalikes_by_observation.csv` | XMM-Newton's pn against MOS for hundreds of other sources, and for 19 that look like this star |

## The choices that matter

1. **Where the dust is.** Dust between us and the star scatters some of its light into a glow. How much of the lost light comes back into the circle in which we measure depends on where the dust is.
   The 2022 paper put all of it in one sheet at 88% of the way. The glow in the images rules that out at the strength assumed. The two images hold 1,117 photons of glow between 11 and 56 arcsec; that sheet predicts about 3,580, evenly spread dust about 1,130.
   The place in the images is measured without any mass.
2. **Soft light below 1.2 keV.** XMM-Newton's cameras disagree there: pn sees more than MOS. Chandra and Suzaku side with MOS. We do not know that pn is wrong. We leave its light below 1.2 keV out and show both ways.
3. **Distance.** 2.5 kpc, as in 2022, unless said. Mass rises by about 0.45 Suns per kpc. At 1.8 kpc the fit gives about 1.1 Suns and a radius of 7.9 km, too small for an ordinary neutron star, so there the carbon model itself is in doubt. The glow slightly prefers a distance near 1.8 kpc (see `DEVIATIONS.md`).
4. **The atmosphere.** Pure carbon over the whole surface, one temperature. A 1.4-Sun star with a small hot spot, or with hydrogen on a tenth of its surface, fits as well, so the light alone does not prove what the star is.
   (The hydrogen fit wants 3.3 million K, just past the end of the `nsatmos` tables at 3.16; the model is continued there.)

## The masses in short (Suns)

| | median | 68% | 95% |
|---|---|---|---|
| 2022 set-up, our refit | 0.71 | 0.56 to 0.89 | 0.45 to 1.07 |
| dust put right | 1.07 | 0.88 to 1.25 | 0.73 to 1.39 |
| pn from 1.2 keV | 1.25 | 1.08 to 1.37 | 0.90 to 1.45 |
| both | 1.40 | 1.25 to 1.51 | 1.10 to 1.59 |
| both, with calibration errors | 1.32 | 1.10 to 1.47 | 0.84 to 1.60 |
| **second analysis, method fixed before the first fit** | **1.42** | 1.14 to 1.60 | 0.84 to 1.74 |

Chains started again give medians that differ by 0.01 to 0.03, so the last digit here and in `reproduce_output.txt` can differ.

## Running the full fits

1. Get the raw data (ODF) of observations 0405680201, 0694030101, 0722090101 and 0722190201 from the [XMM-Newton Science Archive](https://nxsa.esac.esa.int/) and unpack each into `odf/<number>/`.
2. `bash extract_xmm.sh` (SAS 22.1.0). The commands and numbers are the ones we used; we ran them one spectrum at a time, not as this one script.
3. `python fit_mass.py tables` once (needs XSPEC; writes a 400 MB file), then `python fit_mass.py fit`, `python fit_rivals.py` and `python fit_xspec.py 2022`.

The four steps, `rivals.csv`, the distances and sets C and D come from an earlier code of ours that does the same sums from tables of counts and takes the dust from the images with their errors. It is not in this folder;
`fit_mass.py`, `fit_rivals.py` and `fit_xspec.py` do the same jobs in a form that can be read and run. The Chandra spectrum in "with 2014 and Chandra" is not read by `fit_mass.py`.
No raw data are included. They are public at the XMM-Newton, [Chandra](https://cxc.harvard.edu/cda/) (9139, 11234, 22423, 22968, 23146), Suzaku (401099010) and Swift archives.
