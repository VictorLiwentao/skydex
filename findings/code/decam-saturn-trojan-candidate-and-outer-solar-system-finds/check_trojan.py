"""Does the candidate stay on the trailing side of Saturn? Needs: pip install rebound numpy
Integrates the best orbit and 60 orbits drawn from its fit errors with the Sun (plus inner planets' mass)
and the four giant planets, forward and back. --massless removes Saturn's pull as a control."""
import json, pathlib, sys
import numpy as np
import rebound

state = json.loads((pathlib.Path(__file__).parent / "saturn_trojan_state.json").read_text())
years = 11000
step = 25
massless = "--massless" in sys.argv

def run(sign):
    sim = rebound.Simulation()
    sim.G = 1.0
    for name, b in state["bodies"].items():
        gm = 0.0 if (massless and name == "saturn") else b["gm"]
        sim.add(m=gm, x=b["x"][0], y=b["x"][1], z=b["x"][2], vx=b["v"][0], vy=b["v"][1], vz=b["v"][2])
    sim.N_active = 5
    for b in [state["object"]] + state["clones"]:
        sim.add(x=b["x"][0], y=b["x"][1], z=b["x"][2], vx=b["v"][0], vy=b["v"][1], vz=b["v"][2])
    sim.move_to_com()
    sim.integrator = "whfast"
    sim.dt = sign * 100.0
    out = []
    for i in range(1, years // step + 1):
        sim.integrate(sign * i * step * 365.25, exact_finish_time=0)
        sun = sim.particles[0]
        sat = sim.particles[2].orbit(primary=sun).l
        out.append([(np.degrees(p.orbit(primary=sun).l - sat) + 180) % 360 - 180 for p in sim.particles[5:]])
    return np.array(out)

for sign, label in ((1, "ahead"), (-1, "back")):
    phi = run(sign)
    stays = ((phi < 0) & (phi > -180)).all(axis=0)
    print(f"{years} years {label}: {stays.sum()} of {phi.shape[1]} orbits stay behind Saturn; "
          f"angle from Saturn {phi[:, stays].min() if stays.any() else float('nan'):.0f} to "
          f"{phi[:, stays].max() if stays.any() else float('nan'):.0f} degrees")
