# Time offsets of asteroid-tracking stations

Offsets are **reported time minus true time**, in seconds. Negative means that the reported times are too early.

An offset is not proof of a wrong clock. A camera shutter, the software, a rounding or a conversion can have the same
effect. The tables describe the data that the Minor Planet Center served on 25 December 2026.

## Tables in `results/`

| File | Content |
|---|---|
| `station_offsets.csv` | The dated offsets. Only stations with at least one period of status `off` or `good`, by MPC code |
| `station_history.csv` | Half-year means of the same stations, to see how steady each one is |
| `all_periods.csv` | Every period of every station, without codes, to show the whole population |
| `whole_seconds_*.csv` | Stations that send whole seconds against stations that send fractions: offsets, the stations that have sent both, single images, and counts by year |
| `halves.csv` | Offsets from two separate halves of the asteroids, for the real residuals and for the sideways control |
| `fireballs.csv` | Offsets measured on three asteroids that hit Earth and were timed by meteor cameras |
| `heldout.csv`, `flyby_2025_JA.csv` | Time errors on flybys that were left out of the solution, before and after correction |
| `planted.csv` | False offsets added to the data, and what came back |
| `campaign.csv`, `jpl.csv` | Comparison with NASA's timing campaigns and with JPL's own orbits |
| `variants.csv`, `rounding.csv`, `radar.csv` | Other analysis choices, rounded time stamps, orbits checked with radar |

Columns of `station_offsets.csv`: `error_s` is one standard error with the zero point included. `half_1_s` and `half_2_s`
come from separate asteroids. `whole_seconds_share` is the share of nights whose times were sent without fractions of a
second (empty where the digits are not known). `change_after` and `change_before` bracket the date on which the period began.
`programme` is filled where one observing programme at a station differs from the rest (MPC programme code). Several groups
can share a station code, so `main_programme` gives the programme that sent most of the nights (empty: no code given).

Status: `off` needs at least 8 asteroids, more than 0.25 s and 5 standard errors, and agreement of both halves. `good` is
within 0.15 s of zero with two standard errors added. `measured` has an error below 0.25 s but meets neither rule.
`speed-dependent` passes the rules for `off` but looks more like a constant shift on the sky than a time error.

## Using the table

To correct an observation, subtract `offset_s` from its reported time and add `nightly_scatter_s` to the time error:
offsets vary from night to night. Treat a period with status `speed-dependent` as a position error, not a time error.
Check the date: many stations have changed their equipment or software.

## Run it

`python reproduce.py` prints every number of the entry from the tables, in a second.

The whole analysis from the raw data takes about 20 minutes on 4 cores after the downloads (3 GB):

```
pip install -r requirements.txt
export STATION_CLOCK_DATA=station_clock_data
python download.py          # MPC observations, JPL orbits, close approaches, radar, Earth orientation
python observations.py      # observer positions and time scales
python fit_flybys.py        # one orbit per flyby, with radar where it exists
python reduce_flybys.py     # eliminate the orbits
python solve_offsets.py     # all stations together, with dates of change
python evidence.py          # which offsets repeat
```

The checks need two more solutions, then `checks.py` runs each test by name:

```
python reduce_flybys.py --sideways solution --out nights_sideways
python solve_offsets.py --nights nights_sideways --out solution_sideways --units-from solution
python evidence.py --nights nights_sideways --solution solution_sideways
python whole_seconds.py
python checks.py plant
python reduce_flybys.py --plant station_clock_data/checks/planted_list.csv --out nights_planted
python solve_offsets.py --nights nights_planted --out planted
for t in planted variants heldout campaign jpl fireballs radar rounding shuffle; do python checks.py $t; done
python make_tables.py
python figure_clocks.py results/station_offsets.csv clocks.svg
python figure_flyby.py results/flyby_2025_JA.csv flyby.svg
python figure_stills.py .
```

## Method in short

1. Every close approach within 0.1 au since 1995 is fitted on its own, with JPL's planetary positions (DE440), 16
   asteroids, Earth's flattening and relativity (ASSIST), star-catalogue corrections (Eggl et al. 2020) and radar.
2. The orbit and a small position error per station night are eliminated exactly, so all flybys can be solved together:
   offset of a night = offset of the period + nightly scatter with long tails.
3. Earth's rotation alone fixes the time of a flyby only to about 0.2 s. So ordinary flybys only compare stations with
   each other, and radar-tracked flybys set the zero.
4. Dates of change are found by dynamic programming. The penalty was set by shuffling the nights: it gives about one
   false change per 750 stations.
5. The ADES format keeps the digits of the reported time, so stations that send whole seconds can be told from those
   that send fractions (`whole_seconds.py`).
