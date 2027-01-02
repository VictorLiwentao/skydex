"""Trace the moving point within a single Roman exposure, without enforcing direction on either half.
Run measurement() for source and neighboring-star checks, injection() for the control ensemble."""
from wfi_target import *
import sys
inc=Path('increments')
def response(a):
    t=np.arange(1,sum(a.ns)+1)
    average=np.repeat(np.eye(len(a.ns)),a.ns,axis=1)/np.array(a.ns)[:,None]
    start=average[0];center=(average[7]+average[8])/2;end=average[-1]
    assert np.count_nonzero(center)==24 and abs(center@t-48.5)<1.e-8
    coef=np.array([center-start,end-center])
    weights=-coef.cumsum(axis=1)[:,:-1]
    dt=weights.sum(1)
    weights/=dt[:,None]
    s=(t[:-1]+t[1:])/2.-49.
    tm=weights@s
    lag=np.diff(tm).item()
    return NS(start=start,mid=center,end=end,dt=dt*a.step,t=s,w=weights,tm=tm,lag=lag,drift=a.v*lag)
def increments(a,R):
    def load(j):
        b=np.load(inc/(a.f+'.'+str(j)+'.npy'),mmap_mode='r')
        assert b.shape==(512,4096) and b.dtype==np.uint16
        return b[:,4:-4].astype('f4')
    first=load(0);middle=.5*(load(7)+load(8));last=load(14)
    im=np.stack([(middle-first)/R.dt[0],(last-middle)/R.dt[1]])
    assert np.allclose((im[0]*R.dt[0]+im[1]*R.dt[1])[a.y+a.y0-1532,a.x+a.x0],a.raw*(96*a.step),rtol=.0001,atol=.0001)
    return im
def local_psf(m,center):
    x,y=np.array(center)/2043.5;i=int(x>=1);j=int(y>=1)
    cx=x-i;cy=y-j
    Z=((1-cx)*m[j,i]+cx*m[j,i+1])*(1-cy)+((1-cx)*m[j+1,i]+cx*m[j+1,i+1])*cy
    return spline_filter(Z,order=3)
def sample(k,x,y):
    return map_coordinates(k,[y*4+48,x*4+48],order=3,prefilter=False,mode='constant')
def stamp(im,center):
    x,y=np.rint(center).astype(int);Y,X=np.mgrid[-16:17,-16:17]
    z=im[:,Y+y-1532,X+x].astype(float)
    u=X+x-center[0];v=Y+y-center[1];d=np.hypot(u,v)
    ring=(d>=7)&(d<=16);core=d<=4.5
    sky=np.median(z[:,ring],axis=1);sigma=mad(z[:,ring],axis=1)
    q=z[:,core]-sky[:,None]
    return NS(X=X[core]+x,Y=Y[core]+y,u=u[core],v=v[core],z=q,sky=sky,noise=sigma)
def centroid(k,u,v,z,noise,duration):
    s=sample(k,u,v)
    amp=max(float(s@z/(s@s)),noise)
    sd=np.sqrt(noise**2+np.maximum(s*amp,0.)/(duration*1.7))
    initial=np.r_[amp,0.,0.,0.,0.,0.]
    def res(q):
        shape=sample(k,u-q[4],v-q[5])
        return (z-shape*q[0]-q[1]-q[2]*u-q[3]*v)/sd
    def jac(q):
        x=u-q[4];y=v-q[5]
        h=.002
        dx=(sample(k,x+h,y)-sample(k,x-h,y))/(2*h)
        dy=(sample(k,x,y+h)-sample(k,x,y-h))/(2*h)
        return np.column_stack([-sample(k,x,y),-np.ones_like(u),-u,-v,q[0]*dx,q[0]*dy])/sd[:,None]
    lim=np.array([np.inf]*4+[1.5,1.5]);lo=-lim;lo[0]=0.
    opt=least_squares(res,initial,jac=jac,bounds=(lo,lim),f_scale=4.,loss='soft_l1',ftol=2.e-6,xtol=2.e-6,max_nfev=20)
    dx=opt.x[-2:]
    err=np.sqrt(abs(np.linalg.pinv(opt.jac.T@opt.jac)[0,0]))
    return dict(dx=dx[0],dy=dx[1],rate=opt.x[0],initial=amp,err=err,sn=opt.x[0]/err if err>0 else 0,
                chi=2*opt.cost,n=len(z),ok=bool(opt.success),edge=bool(np.max(abs(dx))>1.495))
def compare(k,R,z,extra=None):
    d=[]
    for i in [0,1]:
        signal=z.z[i] if extra is None else z.z[i]+extra[i]
        d.append(centroid(k,z.u,z.v,signal,z.noise[i],R.dt[i]))
    first,last=d
    dx=last['dx']-first['dx'];dy=last['dy']-first['dy']
    return dict(dx=dx,dy=dy,**{'early_'+k:v for k,v in first.items()},**{'late_'+k:v for k,v in last.items()})
def project(rows,R,d):
    v=R.drift
    unit=v/norm(v)
    base=d[['dx','dy']].median().values
    drift=np.stack([unit,[-unit[1],unit[0]]],axis=1)
    xy=rows[['dx','dy']].values
    rows[['along','across']]=(xy-base)@drift
    rows[['uncorrected','raw_cross']]=xy@drift
    rows['expected']=norm(v);rows['expected_x']=v[0];rows['expected_y']=v[1]
    rows['median_x']=base[0];rows['median_y']=base[1]
    return rows
def measurement():
    frames=[];stamps=[]
    for r in reference().itertuples():
        a=make(r);R=response(a);im=increments(a,R)
        s=a.s.c
        use=s.y_psf.between(1550,2025)&s.x_psf.between(18,4069)&(~s.is_extended)&(s.psf_flags==0)&(s.image_flags==0)
        use&=(s.psf_flux/s.psf_flux_err>=10)&(s.psf_flux<5.e4)&(s.nn_distance>1.2)&(norm(a.s.sky)>5.)
        c=s[use]
        sources=[(-1,*a.s.center)]+list(c[['label','x_psf','y_psf']].itertuples(index=False,name=None))
        obs=[]
        for label,x,y in sources:
            z=stamp(im,[x,y]);k=local_psf(a.models[1],[x,y])
            val=compare(k,R,z)
            obs.append(dict(band=r.filter,label=label,x=x,y=y,duration_early=R.dt[0],duration_late=R.dt[1],mean_early_s=R.tm[0]*a.step,mean_late_s=R.tm[1]*a.step,noise1=z.noise[0],noise2=z.noise[1],**val))
            if label==-1:
                stamps.append(pd.DataFrame(dict(band=r.filter,x=z.X,y=z.Y,u=z.u,v=z.v,early=z.z[0],late=z.z[1],sky_early=z.sky[0],sky_late=z.sky[1])))
        d=pd.DataFrame(obs)
        assert len(d)>=5
        q=project(d,R,d.iloc[1:])
        t=q.iloc[0]
        print(r.filter,'n',len(c),'pred observed along across S/N 1/2, median shifts and MAD',
             np.round([t.expected,t.uncorrected,t.along,t.across,t.early_sn,t.late_sn,t.median_x,t.median_y,
                 mad(q.along.values[1:]),mad(q.across.values[1:])],4),flush=True)
        frames.append(q)
    w=pd.concat(frames,ignore_index=True)
    t=w[w.label==-1]
    print('mean along cross expected',t[t.band!='f213'][['along','across','expected']].mean().values.round(4))
    print('target boundary',np.sum(t.early_edge|t.late_edge))
    pd.concat(stamps,ignore_index=True).to_csv(root/'increment-cores.csv',index=False)
    w.to_csv(root/'increment-stars.csv',index=False)
    t.to_csv(root/'increment-motion.csv',index=False)
def paint(k,R,z,a,amp,sign,shift,rng):
    if sign==0:
        p=sample(k,z.u-shift[0],z.v-shift[1])[:,None]*np.ones(len(R.t))
    else:
        p=sample(k,z.u[:,None]-shift[0]-sign*R.t[None,:]*a.v[0],z.v[:,None]-shift[1]-sign*R.t[None,:]*a.v[1])
    lam=np.maximum(p,0.)*amp*a.step*1.7/a.conv
    e=rng.poisson(lam)
    return R.w@e.T/(1.7*a.step)
def injection():
    spectra=dict(f213=350.,f062=300.,f106=500.,f129=550.,f158=550.,f184=450.,f087=500.)
    obs=pd.read_csv(root/'increment-stars.csv')
    seed=np.random.default_rng(116282701)
    complete=[]
    for i,r in enumerate(reference().itertuples()):
        cache=inc/(r.filter+'-adds.csv')
        rng=np.random.default_rng(seed.integers(1,2**32))
        if cache.exists():
            complete.append(pd.read_csv(cache));continue
        a=make(r);R=response(a);im=increments(a,R)
        q=obs[(obs.label!=-1)&(obs.band==r.filter)]
        xy=rng.uniform([18.,1550.],[4069.,2025.],(2000,2))
        # 10 native pixels are about 1.1 arcseconds in each direction.
        keep=(cKDTree(a.s.xy).query(xy)[0]>10.)&(norm(xy-a.s.center)>18.)
        xy=xy[keep][:256]
        assert len(xy)==256
        tests=[]
        for j,position in enumerate(xy):
            z=stamp(im,position);k=local_psf(a.models[1],position)
            shift=rng.normal(0.,.04,2)
            for direction in [-1,0,1]:
                inject=paint(k,R,z,a,spectra[r.filter],direction,shift,rng)
                result=compare(k,R,z,inject)
                tests.append(dict(band=r.filter,trial=j,sign=direction,x=position[0],y=position[1],**result))
        d=project(pd.DataFrame(tests),R,q)
        d.to_csv(cache,index=False)
        complete.append(d)
        print(r.filter,d.groupby('sign').along.median().values.round(4),flush=True)
    c=pd.concat(complete,ignore_index=True)
    c[['band','trial','sign','x','y','along','across','early_sn','late_sn','early_edge','late_edge']].to_csv(root/'increment-adds.csv',index=False,float_format='%.6g')
    w=c[c.band!='f213'].groupby(['sign','trial'])[['along','across']].mean()
    w.to_csv(root/'increment-checks.csv')
    x=obs[(obs.label==-1)&(obs.band!='f213')].along.mean()
    print('target',round(x,5))
    for sign,d in w.groupby(level=0):
        print('sign',sign,'percentiles',np.quantile(d.along,[.01,.16,.5,.84,.99]).round(4),'at least target',sum(d.along>=x),'of',len(d))
if __name__=='__main__':
    for key in sys.argv[1:]:{'measure':measurement,'inject':injection}[key]()
