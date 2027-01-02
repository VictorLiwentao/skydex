"""PySR search on the 495 stars of the search half. Usage: python3 pysr_search_coupling.py RUN   (0 to 2; 200 s each)

Run 2 was not offered the period spacing. Results of all three: pysr_front_coupling.csv.
"""

import sys
from pathlib import Path

import pandas as pd
from pysr import PySRRegressor

RUN = int(sys.argv[1])
INPUTS = [["P", "R", "M", "D", "T", "V", "g", "mh"], ["P", "R", "M", "D", "T", "V", "g", "X"], ["R", "M", "D", "T", "V", "g", "X"]][RUN]
s = pd.read_csv(Path(__file__).resolve().parent / "coupling_stars.csv").query("half == 'search'")
x = pd.DataFrame(dict(P=s.DPi1 / 80, R=s.R, M=s.M, D=s.Dnu, T=s.teff / 4800, V=s.numax / 10, g=36 * s.M / s.R**2, mh=s.MH, X=10**s.MH))
model = PySRRegressor(
    niterations=10000,
    timeout_in_seconds=200,
    populations=20,
    population_size=40,
    maxsize=16,
    binary_operators=["+", "-", "*", "/", "^"],
    unary_operators=[["exp"], ["log"], ["exp"]][RUN],
    constraints={"^": (-1, 2)},
    precision=64,
    random_state=RUN,
    elementwise_loss="l(p,t)= -log(exp(-0.5*((p-t)/(0.035*t))^2)+0.01)",
    parsimony=1e-5,
)
model.fit(x[INPUTS].values, s.q.values / 0.14, variable_names=INPUTS)
print(model.equations_[["complexity", "loss", "equation"]].to_string())
