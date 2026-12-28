"""Restore the published-only seed, then solve again without either 2014 night."""
from analysis import *
u=json.loads(Path("initial.json").read_text())
np.savez("gct.npz",**u)
x,T,C=fit(ref(),np.array(u['x']),u['T'])
print("Change in seed", x-u["x"])
assert np.max(abs(x-u["x"]))<1.e-6
