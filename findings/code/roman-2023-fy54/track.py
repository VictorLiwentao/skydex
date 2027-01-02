from fit import *
from cover import *
from scipy.spatial import ConvexHull
from scipy.interpolate import CubicHermiteSpline
def vector(name):
    path=Path('origin')/('vector-'+name.replace(';','')+'.txt')
    text=path.read_text().split('$$SOE')[1].split('$$EOE')[0]
    rows=[]
    for line in text.strip().splitlines():
        z=line.split(',')
        rows.append([float(z[0])-2400000.5]+list(map(float,z[2:8])))
    x=np.array(rows)
    return CubicHermiteSpline(x[:,0],x[:,1:4],x[:,4:7])
def radec(h):
    return np.rad2deg(np.arctan2(h[...,1],h[...,0]))%360.,np.rad2deg(np.arcsin(h[...,2]))
def track(t):
    ro=vector('-211')(t)
    p=vector('2023FY54;')
    tau=t
    for _ in range(5):
        y=p(tau)-ro
        r=norm(y)
        tau=t-r/light
    return np.stack(radec(y/r[...,None]),axis=-1)
