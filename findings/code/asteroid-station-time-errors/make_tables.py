"""Step 7: write the small public tables in results/ from the finished solution and the checks.

Stations appear by code only where the evidence repeats (status "off" or "good" in at least one period).
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from common import DATA, year
from joint_model import robust_mean

RESULTS = Path(__file__).resolve().parent / "results"
CHECKS = DATA / "checks"
PAST_YEAR = 61034       # MJD of 25 December 2025, one year before the data were downloaded


def day(mjd):
    return (pd.Timestamp("1858-11-17") + pd.to_timedelta(np.floor(mjd), unit="D")).dt.strftime("%Y-%m-%d")


def save(table, name, digits=3):
    table = table.copy()
    for column in table.select_dtypes("float"):
        table[column] = table[column].round(digits)
    table.to_csv(RESULTS / name, index=False)
    print(name, len(table), "rows,", (RESULTS / name).stat().st_size // 1024, "KB")


def split_unit(unit):
    """'J69/01' is programme 01 at station J69."""
    parts = unit.str.split("/", expand=True).reindex(columns=[0, 1])
    return parts[0], parts[1].fillna("")


def history(nights, periods, named):
    """Half-year means of the single nights of each named station, for the periods in station_offsets.csv."""
    shown = periods.index[periods.unit.isin(named) & (periods.status != "weak")]
    n = nights[nights.period.isin(shown) & np.isfinite(nights.measured)]
    n = n.assign(bin=np.floor(year(n.mjd) * 2) / 2, variance=n.measured_variance + n.scatter**2, year=year(n.mjd))
    rows = []
    for (unit, _, _), g in n.groupby(["unit", "period", "bin"]):
        if g.des.nunique() < 3:
            continue
        offset, error = robust_mean(g.measured.to_numpy(), g.variance.to_numpy())
        if error < 1:
            rows.append((unit, np.average(g.year, weights=1 / g.variance), offset, error, len(g), g.des.nunique()))
    table = pd.DataFrame(rows, columns=["unit", "year", "offset_s", "error_s", "nights", "asteroids"])
    station, programme = split_unit(table.unit)
    return pd.concat([station.rename("station"), programme.rename("programme"), table.drop(columns="unit")], axis=1)


def main():
    RESULTS.mkdir(exist_ok=True)
    p = pd.read_csv(DATA / "solution/evidence.csv", dtype={"station": str, "unit": str})
    nights = pd.read_parquet(DATA / "solution/nights.parquet")
    named = set(p.unit[p.status.isin(["off", "good"])])

    # share of the nights whose reported times are whole seconds, where the digits are known
    kind = pd.read_parquet(CHECKS / "kind_of_nights.parquet")
    nights = nights.merge(kind, on=["des", "flyby", "night"], how="left")
    digits = nights[(nights.period >= 0) & nights.kind.isin(["whole", "fraction"])].groupby("period").kind
    p["whole_seconds"] = digits.apply(lambda k: (k == "whole").mean()).where(digits.size() >= 5)

    # the observing programme that sent most of the nights, since several groups can share a station code
    codes = nights[nights.period >= 0].groupby("period").prog
    p["main_programme"] = codes.apply(lambda c: c.fillna("").mode()[0])
    p["main_programme_share"] = codes.apply(lambda c: c.fillna("").value_counts(normalize=True).max())

    q = p[p.unit.isin(named) & (p.status != "weak")].sort_values(["unit", "first_mjd"])
    station, programme = split_unit(q.unit)
    save(pd.DataFrame(dict(
        station=station, programme=programme, status=q.status, first_night=day(q.first_mjd), last_night=day(q.last_mjd),
        offset_s=q.offset_s, error_s=q.total_error_s, asteroids=q.asteroids, nights=q.nights, nightly_scatter_s=q.scatter_s,
        half_1_s=q.offset_A, half_1_error_s=q.error_A, half_2_s=q.offset_B, half_2_error_s=q.error_B,
        change_after=day(q.change_from_mjd), change_before=day(q.change_to_mjd), whole_seconds_share=q.whole_seconds.round(2),
        main_programme=q.main_programme, main_programme_share=q.main_programme_share.round(2))), "station_offsets.csv")
    save(history(nights, p, named), "station_history.csv")
    # all periods without the station codes, to show the whole population
    last = p.groupby("unit").last_mjd.transform("max") == p.last_mjd
    save(p.assign(last_period=last & (p.last_mjd > 61041), middle_year=year((p.first_mjd + p.last_mjd) / 2).round())[
        ["status", "offset_s", "total_error_s", "asteroids", "nights", "middle_year", "last_period"]].sample(frac=1, random_state=1), "all_periods.csv")

    halves = ["offset_A", "error_A", "offset_B", "error_B", "asteroids_A", "asteroids_B", "status"]
    sideways = pd.read_csv(DATA / "solution_sideways/evidence.csv")
    both = pd.concat([p[halves].assign(residuals="along the track"), sideways[halves].assign(residuals="sideways")])
    save(both[(both.asteroids_A >= 4) & (both.asteroids_B >= 4)], "halves.csv")

    def code(stations):
        return [s if s in named else "not named" for s in stations]

    whole = pd.read_csv(CHECKS / "whole_seconds_offsets.csv")
    save(whole[whole.kind.notna()].drop(columns="unit").sort_values(["kind", "offset_s"]), "whole_seconds_offsets.csv")
    pairs = pd.read_csv(CHECKS / "whole_seconds_pairs.csv", dtype={"unit": str})
    save(pairs.assign(unit=code(pairs.unit)).rename(columns=dict(unit="station")), "whole_seconds_pairs.csv")
    for name in ("whole_seconds_scatter.csv", "whole_seconds_histogram.csv", "whole_seconds_by_year.csv"):
        save(pd.read_csv(CHECKS / name), name)
    fireballs = pd.read_csv(CHECKS / "fireballs.csv", dtype={"station": str})
    save(fireballs.assign(station=code(fireballs.station)), "fireballs.csv")
    held = pd.read_parquet(CHECKS / "heldout.parquet")
    g = held[(held.des == "2025 JA") & (held.seen_error < 0.25) & held.status.isin(["off", "good", "measured"])]
    save(g.assign(station=code(g.stn))[["station", "seen", "seen_error", "predicted", "status"]].rename(
        columns=dict(seen="measured_s", seen_error="error_s", predicted="predicted_s")), "flyby_2025_JA.csv")
    save(pd.read_csv(CHECKS / "heldout.csv"), "heldout.csv")
    save(pd.read_csv(CHECKS / "planted.csv").drop(columns="station"), "planted.csv")
    campaign = pd.read_csv(CHECKS / "campaign.csv", dtype={"stn": str})
    save(campaign[campaign.stn.isin(named)], "campaign.csv")
    jpl = pd.read_csv(CHECKS / "jpl.csv", dtype={"station": str})
    save(jpl.assign(station=code(jpl.station)).drop(columns="period"), "jpl.csv")
    save(pd.read_csv(CHECKS / "variants.csv"), "variants.csv")
    save(pd.read_csv(CHECKS / "rounding.csv"), "rounding.csv")
    save(pd.read_csv(CHECKS / "radar.csv"), "radar.csv")
    recent, latest = nights[nights.mjd > PAST_YEAR], p.sort_values("last_mjd").groupby("unit").status.last()
    share = recent.groupby(recent.unit.map(latest))["n"].sum() / recent["n"].sum()
    (RESULTS / "summary.json").write_text(json.dumps(dict(
        json.loads((DATA / "solution/summary.json").read_text()), positions=int(nights["n"].sum()), stations=int(nights.stn.nunique()),
        periods=len(p), units=int(p.unit.nunique()), past_year_share_of_positions=share.round(3).to_dict()), indent=1))


if __name__ == "__main__":
    main()
