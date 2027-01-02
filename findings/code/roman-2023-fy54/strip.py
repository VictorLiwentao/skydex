from cover import *
from scipy.interpolate import CubicSpline
from scipy.spatial import ConvexHull
import sys,itertools
ref=61337.50454241898
table=pd.read_csv('corridor.csv').sort_values('ra')
ra0=156.72933;dec0=9.65675;cos=np.cos(np.deg2rad(dec0))
X=(table.ra.values-ra0)*cos*3600;Y=(table.dec.values-dec0)*3600
line=CubicSpline(X,Y)
U=CubicSpline(X,table.east.values*cos/np.cos(np.deg2rad(table.dec.values)))
V=CubicSpline(X,table.north.values)
def corr(x,y,dt,sign=1):
    z=x.copy()
    for j in range(2):
        z=x-U(z)*dt*sign
    n=y-V(z)*dt*sign
    return z,n,n-line(z)
def fields(hold=False):
    lst=[]
    for f in sorted(cats.glob('*.npz')):
        if bands.index(f.stem[-4:])>=4 and not hold:continue
        z=geometry(f)
        m=json.loads(f.with_suffix('.json').read_text())
        t=Time([m['roman.meta.exposure.'+w+'_time'] for w in ['start','end']],scale='utc').mjd.mean()
        dt=(t-ref)*24.
        x=np.arange(-300,915,.05)
        pts=np.c_[ra0+(x+U(x)*dt)/(3600.*cos),dec0+(line(x)+V(x)*dt)/3600.]
        ext=np.array([[z['r'+str(i)],z['d'+str(i)]] for i in range(4)])
        h=ConvexHull(ext)
        inside=((h.equations[:,:-1]@pts.T+h.equations[:,-1:])<0).all(0)
        if inside.any():
            z.update(lo=x[inside].min(),hi=x[inside].max(),dt=dt,time=t)
            lst.append(z)
    return pd.DataFrame(lst).sort_values('dt')
def part(fields,margin=8.):
    out=[]
    for f in fields.itertuples():
        d=pd.DataFrame.from_records(np.load(cats/(f.name+'.npz'))['data'])
        d=d[np.isfinite(d.ra_psf)&np.isfinite(d.dec_psf)&(d.psf_flux>0)&(d.psf_flux_err>0)].copy()
        x=(d.ra_psf.values-ra0)*cos*3600;y=(d.dec_psf.values-dec0)*3600
        d['x']=x;d['y']=y;d['dt']=f.dt
        d['exposure']=f.name;d['band']=f.band;d['det']=f.det;d['dith']=f.dith
        d['u'],d['v'],d['h']=corr(x,y,f.dt)
        d['sn']=d.psf_flux/d.psf_flux_err;d['mag']=31.4-2.5*np.log10(d.psf_flux)
        d['jw']=d.exposure.str.slice(0,25)
        out.append(d[(d.u>=-305)&(d.u<=920)&(abs(d.h)<margin+3)])
    return pd.concat(out,ignore_index=True)
def group(d,sign=1,margin=8.,base=0.):
    u,v,h=corr(d.x.values,d.y.values,d.dt.values,sign)
    p=np.c_[u,v]
    mask=(u>=-300)&(u<=915)&(abs(h-base)<margin)
    tree=cKDTree(p)
    g=tree.query_ball_point(p,.15)
    groups=[]
    for i,inds in enumerate(g):
        if not mask[i]:continue
        inds=np.array(inds)
        for _ in range(2):
            center=p[inds].mean(axis=0)
            ind2=tree.query_ball_point(center,.15)
            if ind2:inds=np.array(ind2)
        key=tuple(sorted(inds))
        if key in groups:continue
        groups.append(key)
    t=cKDTree(d[['x','y']].values)
    counts=t.query_ball_point(d[['x','y']].values,.15,return_length=True)
    rec=[]
    for key in groups:
        z=d.iloc[list(key)];index=np.array(key)
        if len(set(z.jw))<2:
            rec.append(dict(n=1,nf=1,span=0.,u=u[index].mean(),h=h[index].mean(),stat=counts[index].max(),stmed=np.median(counts[index]),rows=key))
            continue
        off=p[index]-p[index].mean(axis=0)
        rec.append(dict(n=len(set(z.jw)),nf=z.band.nunique(),span=np.ptp(z.dt.values),u=u[index].mean(),h=h[index].mean(),
                        rms=1000*np.sqrt(np.mean(off**2)),stat=counts[index].max(),stmed=np.median(counts[index]),mag=np.median(z.mag),
                        sn=np.median(z.sn),rows=key))
    return pd.DataFrame(rec).sort_values(['n','nf','span'],ascending=False)
if __name__=='__main__':
    f=fields()
    f.to_csv('used.csv',index=False)
    print(f[['det','dith','band','lo','hi','dt']].round(2).to_string(index=False))
    d=part(f)
    d.to_csv('early.csv',index=False)
    for s in [1,0,-1]:
        z=group(d,s)
        z.to_csv('groups-'+str(s)+'.csv',index=False)
        print('Rate x',s,'n-multiplicity',z.n.value_counts().sort_index().to_dict())
        print(z.head(7).round(3).to_string(index=False))
        if s==1:
            for key in z[z.n>=3].rows.head(4):
                print(d.iloc[list(key)][['band','dt','u','h','mag','sn','psf_flags','is_extended','image_flags','x_psf','y_psf']].round(3).to_string(index=False))
