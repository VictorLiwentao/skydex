"""Compare wavelength shifts and red-epoch offsets on identical historical patches."""

import numpy as np
import pandas as pd
from diagnostics import weighted_medians
from refraction import displacement, hour


def matched(lock, filters, mixed, red):
    keys = ["field", "E", "N"]
    d = lock[keys + ["ra", "dec", "x", "y", "u", "v", "q"]].copy().rename(columns={"q": "A_B"})
    for j in [0, 3]:
        h = filters[filters.i.between(j, j + 2)]
        g = h.groupby(keys, as_index=False)[["q", "reverse", "slit", "rho"]].median()
        g.columns = keys + [k + ("18" if j == 0 else "26") for k in ["color", "back", "slit", "rho"]]
        d = d.merge(g, on=keys)
    f = mixed[(mixed.plate == "A") & (mixed.end > 20260000000000)]
    d = d.merge(f[keys + ["q"]].rename(columns={"q": "A_26"}), on=keys)
    d = d.merge(red[red.i == 0][keys + ["q"]].rename(columns={"q": "R18_26"}), on=keys)
    d = d.dropna(subset=["A_B", "A_26", "R18_26", "color18", "color26"])
    r = np.hypot(d.x, d.y)
    orient = (d.x * d.u + d.y * d.v) / r
    pa = np.degrees(np.arctan2(d.x, d.y)) % 360
    d["sector"] = (pa // 30).astype(int) * 30
    return d[(r > 900) & (orient > 0.7) & (pa < 90)].reset_index(drop=True)


def layers(d):
    rng = np.random.default_rng(8319)
    rows = []
    for sector, x in d.groupby("sector"):
        for width in (120.0, 240.0, 360.0):
            _, j = np.unique(
                np.floor(x[["x", "y"]].to_numpy() / width).astype(int), axis=0, return_inverse=True
            )
            mass = rng.exponential(size=(2000, j.max() + 1))[:, j]
            for key in [
                "A_B",
                "A_26",
                "R18_26",
                "color18",
                "color26",
                "back18",
                "back26",
                "slit18",
                "slit26",
            ]:
                y = x[key].to_numpy()
                good = np.isfinite(y)
                q = y[good]
                s = weighted_medians(np.broadcast_to(q, (len(mass), len(q))), mass[:, good])
                rows.append(
                    dict(
                        sector=sector,
                        block=width,
                        n=len(q),
                        blocks=len(np.unique(j[good])),
                        key=key,
                        median=np.median(q),
                        outward=np.sum(q > 0.0),
                        p025=np.quantile(s, 0.025),
                        p975=np.quantile(s, 0.975),
                    )
                )
    return pd.DataFrame(rows)


def atmosphere(d, filters, hours):
    rows = []
    for i, h in filters.groupby("i"):
        sid = hours[hours.slot == i].iloc[0]
        for wave_b, wave_r in [(480.0, 620.0), (450.0, 600.0), (520.0, 680.0)]:
            r = displacement(d, hour(sid.sidereal), 656.3, wave_r)
            b = displacement(d, hour(sid.green_sidereal), 500.7, wave_b)
            shift = (b - r)[:, 0] * d.u.to_numpy() + (b - r)[:, 1] * d.v.to_numpy()
            rows.append(
                dict(
                    slot=i,
                    dt_days=h.dt_days.median(),
                    green_nm=wave_b,
                    red_nm=wave_r,
                    max_N=np.max(abs(shift[d.sector == 0])),
                    max_all=np.max(abs(shift)),
                    max_stellar_vector=np.hypot(h.starE, h.starN).max(),
                )
            )
    return pd.DataFrame(rows)


def inspect(folder, here):
    def read(k):
        return pd.read_csv(folder / (k + ".csv"))

    f = read("filters")
    d = matched(read("lock"), f, read("mixed"), read("r_pairs"))
    s = layers(d)
    c = atmosphere(d, f, pd.read_csv(here / "hours.csv"))
    print("Matched northern patches, arcseconds")
    print(
        s[(s.sector == 0) & (s.block == 240)][["key", "n", "median", "outward", "p025", "p975"]]
        .round(3)
        .to_string(index=False)
    )
    return dict(
        matched=d,
        colors=s,
        atmosphere=c,
        profile_check=checks(d, read("profiles")),
        comparison=comparison(d, read("r_pairs"), read("mixed")),
    )


def checks(d, profiles):
    out = []
    q = d.merge(profiles, on=["field", "E", "N"])
    for sector, g in q.groupby("sector"):
        for name, group in [
            ("all", g),
            ("correlated", g[(g.rho18 > 0.8) & (g.rho26 > 0.8)]),
            ("slits", g.dropna(subset=["slit18", "slit26", "old", "long"])),
        ]:
            if len(group) < 3:
                continue
            y = group.color18.to_numpy()
            z = group.color26.to_numpy()
            out.append(
                dict(
                    sector=sector,
                    test=name,
                    n=len(y),
                    both=int(np.sum((y > 0) & (z > 0))),
                    rank=group.color18.corr(group.color26, method="spearman"),
                    scatter=np.median(abs(z - y)),
                    offset18=np.median(y),
                    offset26=np.median(z),
                    time42=group.A_B.median(),
                    time72=group.A_26.median(),
                    profile18=group.slit18.median(),
                    profile26=group.slit26.median(),
                    profile42=group.old.median(),
                    profile72=group.long.median(),
                )
            )
    return pd.DataFrame(out)


def comparison(d, ccd, mixed):
    """Directly compare six time shifts and two filter offsets using identical patches."""
    from common import DT

    keys = ["field", "E", "N"]
    h = d[d.sector == 0].copy()
    m = len(h)
    years = {"1954–1997": DT, "2018–2026": ccd[ccd.i == 0].dt.median()}
    shifts = {"1954–1997": h.A_B, "2018–2026": h.R18_26}
    for (plate, date), part in mixed.groupby(["plate", "end"]):
        a = h[keys].merge(part, on=keys, validate="one_to_one")
        start = {"A": "1954", "B": "1997"}[plate]
        edge = start + "–" + str(date)[:4]
        years[edge] = a.dt.median()
        shifts[edge] = a.q
    rows = []
    for edge, delta in shifts.items():
        assert delta.notna().sum() == m
        rows.append(
            dict(
                interval=edge,
                years=years[edge],
                count=m,
                red=delta.median(),
                green18=h.color18.median(),
                green26=h.color26.median(),
            )
        )
    return pd.DataFrame(rows).sort_values("years").reset_index(drop=True)
