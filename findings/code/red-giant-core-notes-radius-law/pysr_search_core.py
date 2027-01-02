"""PySR search on the 495 stars of the search half. Usage: python3 pysr_search_core.py RUN   (0 to 5; 5 minutes each)

Runs 0 to 2 offered all eight inputs, radius included, and gave the law (pysr_front_core.csv).
Runs 3 to 5 came first and did not offer the radius: they returned mixes of Dnu with mass or numax,
such as (M / Dnu^2)^-0.127 with an iron term, which stand in for it.
"""

import sys
from pathlib import Path

import pandas as pd
from pysr import PySRRegressor

RUN = int(sys.argv[1])
ALL = ["R", "M", "D", "V", "T", "L", "g", "z"]
INPUTS = [ALL, ALL, ALL, ["D", "M", "z"], ["D", "M", "Z"], ["D", "V", "T", "z"]][RUN]
UNARY = [["log"], ["exp"], ["log"], ["exp", "square"], ["log"], ["log"]][RUN]
s = pd.read_csv(Path(__file__).resolve().parent / "stars.csv").query("half == 'search'")
x = pd.DataFrame(dict(R=s.R, M=s.M, D=s.Dnu, V=s.numax, T=s.teff / 4800, L=s.L, z=s.feh, Z=10**s.feh))
x["g"] = 10**4.438 * x.M / x.R**2 / 1000
if RUN > 2:  # the early runs used scaled frequencies
    x["D"], x["V"] = x.D / 10, x.V / 100
model = PySRRegressor(
    niterations=10000,
    timeout_in_seconds=300,
    populations=20,
    population_size=40,
    maxsize=14 if RUN < 3 else 20,
    binary_operators=["+", "-", "*", "/", "^"],
    unary_operators=UNARY,
    constraints={"^": (-1, 2)},
    precision=64,
    random_state=RUN % 3,
    elementwise_loss="l(p,t)= -log(exp(-0.5*((p-t)/0.007)^2)+0.01)",
    parsimony=1e-5,
)
model.fit(x[INPUTS].values, s.DPi1.values / 80, variable_names=INPUTS)
print(model.equations_[["complexity", "loss", "equation"]].to_string())
