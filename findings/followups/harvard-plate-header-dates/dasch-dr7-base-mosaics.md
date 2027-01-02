---
id: dasch-dr7-base-mosaics
parent: harvard-plate-header-dates
title: Harvard and GAVO share the same seven misdated plate scans
kind: follow-up
author: Wentao Li (@VictorLiwentao)
date: '2026-12-29'
summary: Both archives serve identical FITS files for all seven discrepancies and two controls. Harvard’s DR7 logbook records give the years on the handwritten jackets.
evidence:
- label: Independent downloads
  value: All nine pairs are byte-identical and match the original SHA-256 hashes
- label: Header minus logbook midpoint
  value: Seven differences of 200 to 20,000 days in absolute value, rounded to the nearest day
- label: Neighboring controls
  value: MF07379 and MF07381 agree exactly with their logbook midpoints
images:
  cutout: findings/followups/harvard-plate-header-dates/assets/dasch-dr7-base-mosaics/three-plates.webp
  cutout_label: Three Harvard plates from 12 December 1920 UTC in logbook order. Only the middle image has the wrong year. The first two show the same field. The telescope then turned to the Large Magellanic Cloud. DASCH scans, about 6.9° across, with north up and east left.
  crosshair: false
  figure: findings/followups/harvard-plate-header-dates/assets/dasch-dr7-base-mosaics/comparison.webp
  figure_caption: Logbook midpoints and image header dates for the nine plates. Positive offsets mean the header places the exposure too late. Day offsets are rounded. The table includes the residual seconds.
reproduce:
  command: python3 -B findings/followups/harvard-plate-header-dates/code/dasch-dr7-base-mosaics/verify.py
  data_inputs: The local comparison uses Python 3.10 or later and the two included tables. The README gives the optional archive replay.
  files:
  - path: findings/followups/harvard-plate-header-dates/code/dasch-dr7-base-mosaics/README.md
    label: Data sources, methods and limitations
  - path: findings/followups/harvard-plate-header-dates/code/dasch-dr7-base-mosaics/comparison.csv
    label: Nine pairs of file digests, header dates and logbook midpoints
  - path: findings/followups/harvard-plate-header-dates/code/dasch-dr7-base-mosaics/verify.py
    label: Recalculate offsets and check the original table
  - path: findings/followups/harvard-plate-header-dates/code/dasch-dr7-base-mosaics/fetch.py
    label: Retrieve both base images and the DR7 exposure record per plate
  - path: findings/followups/harvard-plate-header-dates/code/dasch-dr7-base-mosaics/figures.py
    label: Redraw both panels from the table and scans
---

Changing download sites leaves the date error in place. For plate MC27709, the 16× binned FITS file from either archive says 8 January 1990. Harvard’s DR7 exposure record puts the midpoint on **7 April 1935**, agreeing with the jacket.

We downloaded the same nine plates from Harvard and GAVO. Every pair matched byte for byte. Each file also matched the hash recorded in the original study. We read `DATE-OBS` in the first compressed image extension and compared it with the sole exposure in the DR7 mosaic package. All nine exposure records cite the logbook. The seven discrepant years agree with the jackets when read from the logbook records. The image headers for both neighboring controls already give the correct timestamps.

The [DASCH API guide](https://dasch.cfa.harvard.edu/dr7/web-apis/) warns that base mosaic headers can be inaccurate. For these plates, use the exposure metadata when assigning an observing epoch. We checked the inputs to [value-added mosaics](https://dasch.cfa.harvard.edu/dr7/valueadd-mosaic-contents/) without generating those files. This targeted comparison cannot tell us who introduced the discrepancies or how common they are.

Dot first checked the Harvard files against all nine published hashes and repeated four GAVO downloads. We independently repeated the comparison for all nine pairs. Scans courtesy of Harvard College Observatory, DASCH and GAVO.

Wentao Li (@VictorLiwentao), with AI assistance from GPT-6.3 Astra (OpenAI).
