# The oldest stars do not all orbit backwards

`recount.py` (MIT licence, needs numpy) reads `stars-77.csv`, computes each star's sense of rotation again and prints the counts of the entry.

Columns of `stars-77.csv`:

- `group`: "2024 paper" is Andales and others 2024 (Table 9), "2026 paper" is Hughes and others 2026, "new here" is this entry.
- `gaia_release`: where place, parallax and motion come from. 16 stars missing from the velocity part of DR4 use DR3.
- `velocity_km_s`: along the line of sight. Gaia's value where there is one, else the value of the paper; for the new stars from the UVES spectra.
- `distance_kpc`, `_lo`, `_hi`: median and 16 to 84 percent. From the parallax alone if it is better than 8 sigma (0.02 mas added in DR4, 0.035 in DR3), else combined with the brightness expected for a giant star of that colour (scatter 0.5 magnitudes), or for bluer stars with a smooth fall-off of the halo.
- `Fe_H`, `Sr_H`, `Ba_H`: from the 2024 paper, or ours for the new stars. `<` marks an upper limit.
- `V_minus_sun_circle_km_s`: speed in the direction of the Sun's circle, minus 233 km/s. This is the V of the 2024 paper.
- `Lz_kpc_km_s`, `_lo`, `_hi`: turning about the centre; positive is with the disk.
- `chance_forward`: share of the repeated runs in which the star goes with the disk.

Sun: 8.178 kpc from the centre, 20.8 pc above the plane, moving at (11.1, 12.24, 7.25) km/s relative to the circle.
