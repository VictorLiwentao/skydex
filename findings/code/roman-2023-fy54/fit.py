from pathlib import Path
import json,os,sys
import numpy as np,pandas as pd
from jplephem.spk import SPK
from astropy import units as u
from astropy.time import Time
from astropy.coordinates import EarthLocation
from astropy.utils import iers
from scipy.interpolate import CubicSpline
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
iers.conf.auto_download=False
iers.conf.auto_max_age=None
src=Path('prior/roman-1020-kbo-candidates')
epfile=Path(os.environ.get('DE440','external/de440s.bsp'))
sitefile=Path(os.environ.get('OBSCODES','origin/obscodes.txt'))
kernel=SPK.open(str(epfile))
sun=kernel[0,10]
GM=pd.read_csv('gm.csv').GM.to_numpy()
au=149597870.70
sec=180/np.pi*3600.
light=299792.458*86400./au
e0=61200.
eps=np.deg2rad(84381.448/3600.)
def norm(x):return np.linalg.norm(x,axis=-1)
def axes(ra,dec):
    a,b=np.deg2rad(ra),np.deg2rad(dec)
    n=np.stack([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)],axis=-1)
    e=np.stack([-np.sin(a),np.cos(a),np.zeros_like(a)],axis=-1)
    return n,np.stack([e,np.cross(n,e)],axis=-2)
def kepler(name):
    f=next(x for x in Path('origin/start.txt').read_text().splitlines() if name in x)
    v=f.split()
    assert v[3]=='K2669'
    m,w,W,i=np.deg2rad(list(map(float,v[4:8])))
    e=float(v[8]);a=float(v[10])
    f=m
    for _ in range(14):f-=(f-e*np.sin(f)-m)/(1-e*np.cos(f))
    x=np.array([a*(np.cos(f)-e),a*np.sqrt(1-e*e)*np.sin(f),0.])
    u=np.sqrt(GM[0]/a)/(1-e*np.cos(f))*np.array([-np.sin(f),np.sqrt(1-e*e)*np.cos(f),0.])
    Rx=lambda a:np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
    Rz=lambda a:np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
    R=Rx(eps)@Rz(W)@Rx(i)@Rz(w)
    S,V=sun.compute_and_differentiate(e0+2400000.5)
    return np.r_[R@x+S/au,R@u+V/au]
def earth(mjd):
    t=mjd+2400000.5
    return (kernel[0,3].compute(t)+kernel[3,399].compute(t)).T/au
def ground(name):
    d=json.loads(Path('origin',name.replace(' ','')+'-mpc.json').read_text())[0]['OBS80'].splitlines()
    z=[]
    for x in d:
        if len(x)!=80 or x[14] in 'SsVv':continue
        y,m,d=x[15:32].split()
        mjd=(pd.Timestamp(int(y),int(m),1)-pd.Timestamp(1858,11,17)).days+float(d)-1
        if mjd>=61337:continue
        a,b,c=map(float,x[32:44].split());ra=15*(a+b/60+c/3600)
        a,b,c=map(float,x[45:56].split());dec=(a+b/60+c/3600)*(-1 if x[44]=='-' else 1)
        z.append(dict(source=name,site=x[-3:],utc=mjd,ra=ra,dec=dec,obs80=x))
    q=pd.DataFrame(z);t=Time(q.utc.values,format='mjd',scale='utc')
    q['t']=t.tdb.mjd
    r=earth(q.t.to_numpy())
    for n,rows in q.groupby('site'):
        s=next(x for x in sitefile.read_text().splitlines() if x.startswith(n+' '))
        a=np.deg2rad(float(s[4:13]));b=float(s[13:21]);c=float(s[21:30])
        p=EarthLocation.from_geocentric(*(6378.137*np.array([b*np.cos(a),b*np.sin(a),c])),unit=u.km)
        off=p.get_gcrs_posvel(t[rows.index])[0].xyz.to_value(u.au).T
        r[rows.index]+=off
    q[['ox','oy','oz']]=r
    return q
def roman(number):
    name=f'SH-R1020-{number:03d}'
    d=pd.read_csv(src/'detections.csv')
    c=d[d.id==name].copy()
    start=Time(c.exposure_start_utc.to_list(),scale='utc').mjd
    h=pd.read_csv('prior/second-epoch-search/positions_used.csv')
    idx=np.argmin(np.abs(start[:,None]+155/86400.-h.mjd.values[None,:]),axis=1)
    dt=(h.mjd.to_numpy()[idx]-start)*86400.
    dur=np.where(abs(dt-155.)<1.,dt,155.)
    t=Time(start+dur/86400.,format='mjd',scale='utc')
    obs=h[['Rx','Ry','Rz']].values[idx]+(t.utc.mjd-h.mjd.values[idx])[:,None]*h[['Vx','Vy','Vz']].values[idx]+sun.compute(t.tdb.jd).T/au
    assert np.max(abs(t.utc.mjd-h.mjd.values[idx]))<1./120
    z=pd.DataFrame(dict(source=name,site='289',utc=t.utc.mjd,t=t.tdb.mjd,ra=c.ra_deg.values,dec=c.dec_deg.values,mid=dur,
                        filter=c['filter'].values,detector=c.detector.values,exp=h.exp.values[idx]))
    z[['ox','oy','oz']]=obs
    return z
def grid(lo,hi,step=2):
    ts=np.arange(np.floor(lo-5.),np.ceil(hi+7.),step)
    xx=np.stack([kernel[0,j].compute(ts+2400000.5).T/au for j in [10,1,2,3,4,5,6,7,8]],axis=1)
    return CubicSpline(ts,xx,axis=0)
def integrate(z,ts,planets):
    def ode(t,w):
        p=planets(t)-w[:3]
        r2=(p*p).sum(1)
        mu=GM/r2**1.5
        J=(p.T*(3*mu/r2))@p-np.eye(3)*mu.sum()
        d=w[6:].reshape(6,6)
        out=w.copy();out[:3]=w[3:6];out[3:6]=mu@p;out[6:24]=w[24:];out[24:]=(J@d[:3]).ravel()
        return out
    start=np.r_[z,np.eye(6).ravel()]
    f=[]
    for target in [min(e0-1,ts.min()-2),max(e0+1,ts.max()+1)]:
        sol=solve_ivp(ode,[e0,target],start,method='DOP853',rtol=2.e-11,atol=1.e-13,dense_output=True,max_step=45)
        assert sol.success
        f.append(sol.sol)
    def get(t):
        result=np.empty((len(t),42))
        for i,mask in enumerate([t<=e0,t>e0]):
            if mask.any():result[mask]=f[i](t[mask]).T
        return result
    return get
class fit:
    def __init__(self,data,ground_error=.21,roman_error=.025):
        self.data=data
        self.t=data.t.to_numpy()
        self.obs=data[['ox','oy','oz']].to_numpy()
        self.n,self.axes=axes(data.ra.values,data.dec.values)
        self.sigma=np.where(data.site=='289',roman_error,ground_error)
        self.planets=grid(min(e0,self.t.min()),max(e0,self.t.max()))
        self.memo=None
    def pred(self,z):
        if self.memo is None or np.any(self.memo[0]!=z):
            path=integrate(z,self.t,self.planets)
            t=self.t.copy()
            for _ in range(5):
                K=path(t)
                ran=K[:,:3]-self.obs;r=norm(ran)
                t=self.t-r/light
            h=ran/r[:,None]
            velocity=K[:,3:6]
            F=K[:,6:24].reshape(-1,3,6)
            J=F-velocity[:,:,None]*(h[:,None,:]@F)/(light+(h*velocity).sum(1))[:,None,None]
            G=(J-h[:,:,None]*(h[:,None,:]@J))/r[:,None,None]
            res=(self.axes@(h-self.n)[:,:,None])[:,:,0]*sec
            D=(self.axes@G)*sec
            self.memo=(z.copy(),res,D,K,h)
        return self.memo[1:]
    def run(self,z,hold=None,quiet=False,nfev=16):
        ind=np.ones(len(self.t),bool) if hold is None else ~hold
        def f(x):return (self.pred(x)[0]/self.sigma[:,None])[ind].ravel()
        def g(x):return (self.pred(x)[1]/self.sigma[:,None,None])[ind].reshape(-1,6)
        opt=least_squares(f,z,jac=g,max_nfev=nfev,method='lm',x_scale='jac',ftol=1.e-10,xtol=1.e-12)
        z=opt.x
        res,D,K,h=self.pred(z)
        if not quiet:
            print('Fit',2*opt.cost,'dof',len(opt.fun)-6,'iter',opt.nfev,'heliocentric distance',norm(K[-1,:3]-self.planets(self.t[-1])[0]))
            print('Residuals arcsec E/N',res.round(4))
        return z,res,D,K,h
