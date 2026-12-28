"""Reconstruct numerical inputs without storing binary kernels in the report."""
from pathlib import Path
import numpy as np,json
for n in ('decam','nsc'):
 a=json.loads(Path(n+'.json').read_text())
 np.savez(n+'.npz',**a)
