"""Geometric close-approach search for 2027 through 2028. Geocentric, NOT local contact predictions."""
from analysis import *
import requests,time,hashlib,json
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize_scalar
from concurrent.futures import ThreadPoolExecutor
from astropy.time import Time
from astropy.coordinates import get_sun
from astropy import units as un
import warnings
warnings.filterwarnings('ignore')
out=Path('stars');out.mkdir(exist_ok=True)
lo,hi=Time(['2027-01-01','2029-01-01']).mjd
def earth(t):
 return (eph[0,3].compute(t+2400000.5)+eph[3,399].compute(t+2400000.5)).T/au
def geocentric(label,dates):
 x,T,C=load(label)
 t=Time(dates,format='mjd',scale='utc').tdb.mjd
 ob=earth(t)
 m=Motion(T,t,ob,step=2.)
 pos=m.path(x)
 # Encode 1-sigma tangent offsets from a Cholesky decomposition of the fitted covariance.
 a,b=ang(pos);_,e,n=axes(a,b)
 U=np.linalg.cholesky(C).T
 delta=np.stack([.5*(m.path(x+v)-m.path(x-v)) for v in U],axis=1)
 h=(delta@np.stack([e,n],axis=-1))*sec
 # The propagation kernel normalizes position. Infer range from finite transverse baseline.
 eps=1.e-4
 q=Motion(T,t,ob+eps*e,step=2.).path(x)
 rho=eps/np.abs(((q-pos)*e).sum(1))
 sun=eph[0,10].compute(t+2400000.5).T/au-ob
 elong=np.degrees(np.arccos((unit(sun)*pos).sum(1).clip(-1,1)))
 return np.c_[pos,rho,ob,elong,h.reshape(len(h),12)]
def boxes():
 t=np.arange(lo,hi+.04,.125)
 v=geocentric('joint',t)
 a,b=ang(v[:,:3]);idx=np.arange(len(t))//(8*7)
 arr=[]
 for j in sorted(set(idx)):
  use=(idx==j)
  if not use.any():continue
  if max(v[use,7])<45:continue
  med=np.array([a[use].mean(),b[use].mean()])
  cos=np.cos(np.radians(med[1]))
  xy=(np.c_[a[use],b[use]]-med)*[cos,1.]
  vector=xy[-1]-xy[0]
  w=vector/(norm(vector)+1.e-15)
  if norm(w)<.5:w=np.array([1.,0.])
  S=np.array([w,[-w[1],w[0]]])
  p=xy@S.T
  mn=p.min(0)-[.006,.004];mx=p.max(0)+[.006,.004]
  verts=np.array([mn,[mx[0],mn[1]],mx,[mn[0],mx[1]]])@S/[cos,1]+med
  arr.append((j,verts))
 return arr
