# One university scan, two distribution paths

The seven discrepancies and two neighboring MF controls come from the [original sample](https://github.com/macrogrants/skydex/blob/73197df3bae66fc434f79d3cb1af8289e074cc88/findings/code/harvard-plate-header-dates/plates.csv). These are targeted comparisons, with no additional sampling of the archive. The handwritten dates on the seven jackets were checked in the parent report.

## Local check

From the repository root, use Python 3.10 or later with assertions enabled.

```sh
d=findings/followups/harvard-plate-header-dates/code/dasch-dr7-base-mosaics
python3 -B "$d/verify.py"
```

The script recalculates the seven signed day offsets and two exact controls from `comparison.csv`, checks the two digest columns, exposure counts, metadata source and durations, and compares the image dates and hashes to the pinned parent if its table is present. A digest comparison alone checks recorded values. Only the network step below reads the image bytes.

## Fresh comparison

Use curl and Astropy for downloads. Figures also use NumPy, SciPy, Matplotlib and Pillow with animated WebP support.

```sh
python3 -B "$d/fetch.py" --cache dr7-plates
python3 -B "$d/figures.py" --cache dr7-plates
```

Use `--plate mf07380` on the first command to test one case. Each record requires two metadata calls and two image downloads. The program stops on HTTP 429. No key is required. Only the base images are saved. The script uses each expiring URL immediately and omits it from the output. Shell examples assume a full checkout. The table panel alone can be redrawn with `figures.py --table-only`.

1. POST to `https://api.starglass.cfa.harvard.edu/public/dasch/dr7/mosaic_package` with e.g. `{"plate_id":"mc27709","binning":16}`. Read the sole record in `metadata.astrometry.exposures`. All nine have `number=0` and `dateSource=Logbook`. Retain `midpointDate`, `durMin` and `dateAccDays`. We did not build a value-added FITS product.
2. GET `https://api.starglass.cfa.harvard.edu/public/plates/p/mc27709/mosaic?bin_factor=16` and follow the returned `presigned_link`. Read `DATE-OBS` in the first compressed image extension (HDU 1, a binary table with ZIMAGE set). Compare SHA-256 with the recorded hash and pinned parent.
3. GET `https://dc.g-vo.org/dasch/q/getprod/qp/fits-16/mc27709`. Compare every byte and both digests. Substitute each lowercase plate ID. The two archives distribute the same scans. Treating them as independent observations would overstate the evidence.

## Units and interpretation

`rounded_days` is the nearest integer to the printed header date minus the logbook midpoint, using nominal 86,400-second calendar days. `remainder_sec` keeps the fractional residual. These are calendar offsets, without leap-second or historical time-scale corrections. Midpoints and uncertainty fields are transcribed from the service. The recorded precision does not establish sub-minute accuracy. The logbook and catalog can share sources. The observing date on a jacket can precede the UTC date by one day. The retrieval timestamps in the table are UTC.

The three displayed scans use the FITS WCS with north up and east left. Equal fields for MF07379 and MF07380 allow direct comparison. MF07381 points elsewhere. The contrast stretch and interpolation are for display only. No pixel value enters the date comparison.

The [DASCH DR7 API documentation](https://dasch.cfa.harvard.edu/dr7/web-apis/) already warns about the base headers. See also [value-added mosaic contents](https://dasch.cfa.harvard.edu/dr7/valueadd-mosaic-contents/). Data and plate images courtesy of Harvard College Observatory, DASCH and GAVO. The byte comparison locates a discrepancy in a shared file. It cannot date or attribute the original error.

Dot first cross-checked nine Harvard downloads against the published hashes, with four fresh GAVO comparisons. We separately retrieved all nine pairs and the exposure metadata on 29 December 2026. This is a follow-up to Wentao Li’s plate study.
