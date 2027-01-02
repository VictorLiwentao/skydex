"""Screen observing opportunities with the 12-point reconstruction, with no pixel information."""
from joint import *
def observers(t,site):
    f=geocentre(t)
    if site!='500':
        s=next(x for x in sitefile.read_text().splitlines() if x.startswith(site+' '))
        a=np.deg2rad(float(s[4:13]));b=float(s[13:21]);c=float(s[21:30])
        p=EarthLocation.from_geocentric(*(6378.137*np.array([b*np.cos(a),b*np.sin(a),c])),unit=u.km)
        off=p.get_gcrs_posvel(t)[0].xyz.to_value(u.au).T
        f[['ox','oy','oz']]+=off
    return f
def state(role='baseline'):
    v=pd.read_csv('dynamics/solutions.csv').set_index('role').loc[role]
    C=pd.read_csv('dynamics/covariance.csv').set_index('role').loc[role]
    return v[['z'+str(i) for i in range(6)]].to_numpy(dtype=float),C[['c'+str(i) for i in range(6)]].to_numpy(dtype=float)
def forecast(t,site='500',role='baseline'):
    q=observers(t,site)
    m=fit(q)
    z,C=state(role)
    R,D,K,H=m.pred(z)
    ra,de=radec(H)
    _,A=axes(ra,de)
    V=K[:,3:6]
    J=K[:,6:24].reshape(-1,3,6)
    J=J-V[:,:,None]*(H[:,None,:]@J)/(light+(V*H).sum(-1))[:,None,None]
    T=A@J*sec/norm(K[:,:3]-m.obs)[:,None,None]
    lam,W=np.linalg.eigh(T@C@T.transpose(0,2,1))
    return pd.DataFrame(dict(mjd=t.utc.mjd,pta=ra,ptd=de,sx=np.sqrt(lam[:,1]),sy=np.sqrt(lam[:,0]),ex=W[:,0,1],ey=W[:,1,1]))
