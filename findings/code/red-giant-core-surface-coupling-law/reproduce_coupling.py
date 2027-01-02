"""Fits, frozen tests and controls for the coupling law, from the attached tables (about a minute).

Usage: python3 reproduce_coupling.py [OUT_DIR]   (writes results_coupling.json)
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from coupling_law import FORMS, LAW, coupling, fit, mad, published, stats

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
S, K, V, X, P = (pd.read_csv(HERE / f"{n}.csv") for n in ("coupling_stars", "second_team", "larger_giants", "extra_stars", "metal_poor"))
FROZEN = json.load(open(HERE / "frozen_constants.json"))
train, test = S[S.half == "search"], S[S.half == "test"].reset_index(drop=True)
MASS = "A P^b M^c 10^(d m)"
out = {}


def pack(d):
    return dict(P=d.DPi1.values, D=d.Dnu.values, M=d.M.values, m=d.MH.values, y=d.q.values)


def resample(q, seed):
    i = np.random.default_rng(seed).integers(0, len(q["y"]), len(q["y"]))
    return {k: a[i] for k, a in q.items()}


def table(name, q):
    out[name] = {k: stats(q["y"], f(q, FROZEN[k])) for k, (f, _) in FORMS.items()}
    out[name]["published line, its own constants"] = stats(q["y"], published(q["P"]))
    print(name)
    for k, s in out[name].items():
        print(f"   {k:34s}", s)


def free(q, form, draws):
    x, _ = fit(q, FORMS[form][0], FROZEN[form])
    err = np.std([fit(resample(q, s), FORMS[form][0], x)[0] for s in range(draws)], axis=0)
    return dict(fit=x.round(4).tolist(), error=err.round(4).tolist())


q = pack(train)
out["constants"] = {k: dict(refit=fit(q, f, start)[0].round(4).tolist(), frozen=np.round(FROZEN[k], 4).tolist()) for k, (f, start) in FORMS.items()}
out["constants"][LAW]["error"] = free(q, LAW, 30)["error"]
for k, c in out["constants"].items():
    print(f"{k:34s}", c)
table("search half", q)
table("T1 other half", pack(test))
table("T2 second team", pack(K))
table("T4 larger giants", pack(V))
P["law"] = coupling(P.DPi1, P.MH).round(3)
P["error_percent"] = (100 * (P.q / P.law - 1)).round(1)
out["T3 metal-poor stars"] = P.to_dict("records")
out["T3 median size of error"] = float(P.error_percent.abs().median())
print(P.to_string())
out["T1 free fit"] = free(pack(test), LAW, 30)
out["T2 free fit"] = free(pack(K), LAW, 30)
out["T4 free fit"] = free(pack(V), LAW, 100)
out["T5 free fit with mass"] = free(pack(test), MASS, 30)

# How sure is the gain over the rivals? Resample the test stars.
q = pack(test)
for k in ("a + b P (Mosser 2017 form)", "A Dnu^b 10^(c m)", "A Dnu^b M^c 10^(d m)"):
    d = []
    for s in range(1000):
        b = resample(q, s)
        d.append(100 * (mad(b["y"] / FORMS[k][0](b, FROZEN[k])) - mad(b["y"] / FORMS[LAW][0](b, FROZEN[LAW]))))
    out[f"T1 scatter of rival minus law: {k}"] = dict(mean=round(float(np.mean(d)), 2), low=round(float(np.quantile(d, 0.025)), 2), high=round(float(np.quantile(d, 0.975)), 2))

# Control: swap the metal content among 12 neighbours in period spacing.
o = test.sort_values("DPi1").reset_index(drop=True)
rng = np.random.default_rng(0)
out["metal shuffled among neighbours"] = round(float(np.mean([stats(o.q.values, coupling(o.DPi1, o.groupby(o.index // 12).MH.transform(lambda s: rng.permutation(s.values))))["scatter"] for _ in range(50)])), 2)
e = 100 * (test.q / coupling(test.DPi1, test.MH) - 1)
k = e.abs() < 15
out["rank correlation of the error"] = {c: round(float(e[k].corr(test[c][k], method="spearman")), 2) for c in ("R", "M", "teff", "MH", "DPi1")}
out["median measurement error of q, percent"] = round(float((100 * test.e_q / test.q).median()), 2)
# Not in the plan: 694 further stars with [Fe/H] from other surveys as listed by Li et al.
out["extra stars"] = stats(X.q.values, coupling(X.DPi1.values, X.FeH.values))
out["extra stars, power of DPi1 alone"] = stats(X.q.values, FORMS["A P^b"][0](dict(P=X.DPi1.values), FROZEN["A P^b"]))
both = K.merge(S[["KIC", "q"]], on="KIC", suffixes=("", "_li"))
out["second team against Li et al., same stars"] = stats(both.q.values, both.q_li.values)
for k in list(out)[5:]:
    print(k, json.dumps(out[k]))
(OUT / "results_coupling.json").write_text(json.dumps(out, indent=1))
