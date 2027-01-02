"""Pixel checks at seven frozen Program 1020 directions.
Fit rates on the native Roman detector grid. Pixel origin and calendar from product headers.
"""
import ast,re,os
from pathlib import Path
from functools import lru_cache
from types import SimpleNamespace as NS
import numpy as np,pandas as pd
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates,spline_filter
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from astropy.time import Time
root=Path('pixel');root.mkdir(exist_ok=True)
crds=Path(os.getenv('WFICRDS','crds'))
def norm(x):return np.linalg.norm(x,axis=-1)
def mad(x,axis=None):return 1.4826022185*np.nanmedian(np.abs(x-np.nanmedian(x,axis=axis,keepdims=True)),axis=axis)
def reference():
    p=pd.read_csv('predictions/frozen.csv')
    assert p['filter'].tolist()==['f213','f062','f106','f129','f158','f184','f087']
    k=np.cos(np.deg2rad(p.dec.median()))
    p[['east','north']]=CubicSpline((p.utc-p.utc.mean())*24.,np.c_[p.ra.values*k,p.dec.values]*3600.,axis=0)((p.utc-p.utc.mean())*24.,1)
    return p
def table(exp):
    z=pd.DataFrame.from_records(np.load('cats/'+exp+'.npz')['data'])
    return z[np.isfinite(z[['ra_psf','dec_psf','x_psf','y_psf']]).all(axis=1)].copy().reset_index(drop=True)
def poly(x,y,n=6):return np.stack([x**j*y**(k-j) for k in range(n+1) for j in range(k+1)],axis=-1)
def buildplate(r):
    c=table(r.exp)
    sky0=np.array([r.ra,r.dec]);w=np.array([np.cos(np.deg2rad(r.dec)),1.])*3600.
    sky=(c[['ra_psf','dec_psf']].values-sky0)*w
    xy=c[['x_psf','y_psf']].values
    R=norm(sky)
    field=(R>5)&(np.max(np.abs(xy-2044.),axis=1)<2044.)
    use=field.copy();use[::5]=False
    P=poly(*(sky.T/220.))
    for _ in range(4):
        theta=np.linalg.lstsq(P[use],xy[use],rcond=None)[0]
        delta=norm(P@theta-xy)
        use&=delta<max(.002,5.*np.median(delta[use]))
    valid=field.copy();valid[:]=False;valid[::5]=True;valid&=field
    center=theta[0];J=theta[[2,1]]/220.
    test=np.quantile(delta[valid],[.5,.99])
    assert test[1]<.05
    pred=lambda skycoord:poly(*(((np.asarray(skycoord)-sky0)*w).T/220.))@theta
    return NS(center=center,J=J,map=pred,cv=test,xy=xy,sky=sky,c=c,stars=use,hold=valid,coef=theta,w=w)
def make(r):
    f=r.exp
    s=buildplate(r)
    h=np.load('images/'+f+'-head.npz')['yaml'].item()
    phot=h.split('photometry: {')[1].split('}')[0]
    conv,dc,pa=[float(x.split(':')[1]) for x in phot.split(',')]
    step=float(re.search(r'frame_time: ([\d.]+)',h)[1])
    reads=[ast.literal_eval(x) for x in re.findall(r'- (\[.*?\])',h.split('read_pattern:\n')[-1].split('start_time:')[0])]
    ns=tuple(map(len,reads));assert len(ns)==15 and sum(ns)==97 and reads[0]==[1] and reads[-1]==[97]
    assert np.all(np.array(sum(reads,[]))==np.arange(1,98))
    code=re.search(r'epsf: crds://([^ ]*)\n',h)[1]
    base=crds/('WFI17-'+r.filter.upper()+'.npz')
    with np.load(base) as q:
        models=q['psf'].astype(float)
        # Header naming in some CRDS versions is a reference basename, in others a URI.
    yy,xx=s.center[1]/2043.5,s.center[0]/2043.5
    assert 0.<yy<1. and 0.<xx<1.
    psf=(models[:,0,0]*(1-xx)+models[:,0,1]*xx)*(1-yy)+(models[:,1,0]*(1-xx)+models[:,1,1]*xx)*yy
    kernels=np.stack([spline_filter(m,order=3) for m in psf])
    with np.load('images/'+f+'-sci.npz') as q:
        origin=int(q['origin'])
        a=q['data'].astype(float)
    with np.load('images/'+f+'-dq.npz') as q:
        dq=q['dq'];assert not q['dq2'].any()
        x0=int(q['x0']);y0=int(q['y0'])
    with np.load('images/'+f+'-jump.npz') as q:jumps=q['jumps']
    ms={}
    for k,y,x in jumps:
        xy=int(x-x0),int(y-y0)
        ms[xy]=ms.get(xy,())+(int(k),)
    y,x=np.indices(dq.shape)
    cal=a[y+y0-origin,x+x0]
    one,two=[np.load('raw/'+f+'.'+str(k)+'.npy').astype(float) for k in [0,14]]
    raw=(two-one)/(96.*step)
    assert dq.shape==raw.shape
    c=s.center-[x0,y0]
    assert np.max(abs(c-58.))<27
    v=np.array([r.east,r.north])@s.J*step/3600.
    nearest=norm(s.sky).argmin();dist=norm(s.sky)[nearest]
    cat=s.c.iloc[nearest]
    return NS(r=r,f=f,s=s,a=a,origin=origin,cal=cal,dq=dq,jumps=jumps,ms=ms,raw=raw,
              x0=x0,y0=y0,x=x,y=y,c=c,ns=ns,step=step,v=v,models=models,kernels=kernels,
              conv=conv*pa*1.e15,dc=dc/conv,code=code,cat=cat,dist=dist)
@lru_cache(2048)
def ramp(ns,step,mask,regime):
    N=sum(ns)
    t=np.arange(1,N+1)*step
    M=np.repeat(np.eye(len(ns)),ns,axis=1)/np.array(ns)[:,None]
    B=np.diff(M,axis=0);use=np.ones(len(B),bool)
    if mask:use[np.array(mask)-1]=False
    if not np.any(use):return np.full(N-1,np.nan)
    if regime=='flat':return np.ones(N-1)/(N-1)
    B=B[use]
    # Nominal interpolation between independent read noise and source count variance.
    C=np.minimum.outer(t,t)*float(regime!='read')+np.eye(N)*{'read':1.,'nominal':20.,'count':0.}[regime]
    V=B@C@B.T;dt=B@t
    coeff=np.linalg.solve(V,dt)
    weights=coeff/(dt@coeff)
    response=-np.cumsum(weights@B)[:-1]*np.diff(t)
    assert abs(response.sum()-1)<1.e-7
    return response
def profile(a,x,y,mask=False,timing='nominal',spectrum=1,shift=(0.,0.),c=None,speed=1.):
    c=a.c if c is None else c
    dx=x-c[0]-shift[0];dy=y-c[1]-shift[1]
    t=np.arange(1.5,97.)-49.
    grid=np.array([48+4*(dy[:,None]-speed*a.v[1]*t[None,:]),48+4*(dx[:,None]-speed*a.v[0]*t[None,:])])
    m=map_coordinates(a.kernels[spectrum],grid,prefilter=False,order=3,mode='constant')
    p=m@ramp(a.ns,a.step,(),timing)
    if mask:
        for j,xy in enumerate(zip(x,y)):
            cuts=a.ms.get(xy,())
            if cuts:p[j]=m[j]@ramp(a.ns,a.step,cuts,timing)
    return p
def solution(a,kind='cal',flags='clean',timing='nominal',spectrum=1,shift=(0.,0.),speed=1.,radius=4.1,plane=True,save=False,c=None,data=None):
    c=a.c if c is None else c
    dx,dy=a.x-c[0],a.y-c[1]
    r=np.hypot(dx,dy)
    im=getattr(a,kind) if data is None else data
    bkg=(r>7)&(r<=21)&np.isfinite(im)&(a.dq==0)
    sky=np.nanmedian(im[bkg]);noise=mad(im[bkg])
    keep=(r<radius)&np.isfinite(im)
    if flags=='clean':keep&=a.dq==0
    elif flags=='jump':keep&=(a.dq&~np.uint32(4))==0
    elif flags=='low':keep&=(a.dq&1)==0
    elif flags!='all':raise ValueError(flags)
    x=a.x[keep];y=a.y[keep]
    p=profile(a,x,y,mask=(flags=='jump'),timing=timing,spectrum=spectrum,shift=shift,c=c,speed=speed)
    sel=np.isfinite(p);p=p[sel];x=x[sel];y=y[sel]
    if len(p)<12 or max(p)<.005:return None
    u=x-c[0];v=y-c[1];z=im[y,x]-sky
    B=np.column_stack([p,np.ones(len(p)),u,v])[:,:4 if plane else 2]
    v0=np.full(len(p),noise**2)
    for _ in range(3):
        C=np.linalg.inv((B.T/v0)@B)
        coeff=C@((B.T/v0)@z)
        v0=noise**2+np.maximum(0.,p*coeff[0])/(a.step*96*1.7)
    res=z-B@coeff
    chi=np.sum(res**2/v0)
    err=np.sqrt(C[0,0])
    if save:
        table=pd.DataFrame(dict(band=a.r.filter,kind=kind,x=x+a.x0,y=y+a.y0,u=u,v=v,
              weight=1/v0,dnps=z,profile=p,sky=sky,local_bg=B@coeff-p*coeff[0],residual=res,dq=a.dq[y,x]))
        table.to_csv(root/(a.r.filter+'-'+kind+'-core.csv'),index=False)
    return dict(rate=coeff[0],se=err,sn=coeff[0]/err,noise=noise,sky=sky,bg=coeff[1],chi=chi,dof=len(p)-len(coeff),n=len(p),F=coeff[0]*a.conv,sF=err*a.conv)
def centroid(a,kind):
    dx,dy=a.x-a.c[0],a.y-a.c[1]
    r=np.hypot(dx,dy)
    im=getattr(a,kind)
    bkg=(r>7)&(r<=21)&np.isfinite(im)&(a.dq==0)
    sky=np.nanmedian(im[bkg]);noise=mad(im[bkg])
    keep=(r<4.1)&np.isfinite(im)&(a.dq==0)
    x=a.x[keep];y=a.y[keep];z=im[keep]-sky
    u=x-a.c[0];v=y-a.c[1]
    t='nominal' if kind=='cal' else 'flat'
    p=profile(a,x,y,timing=t)
    flux=p@z/(p@p)
    sd=np.sqrt(noise**2+np.maximum(p*flux,0.)/(1.7*a.step*96))
    def fn(k):
        return (z-k[0]*profile(a,x,y,timing=t,shift=k[-2:])-k[1]-u*k[2]-v*k[3])/sd
    lim=[np.inf]*4+[.9,.9]
    o=least_squares(fn,[flux,0,0,0,0,0],bounds=(-np.array(lim),lim),ftol=1.e-8,max_nfev=16)
    du,dv=o.x[-2:]@np.linalg.inv(a.s.J)
    return dict(dx=o.x[-2],dy=o.x[-1],dE=du,dN=dv,chi=2*o.cost,n=len(x))
def collect():
    rows=[];checks=[];fits=[]
    for r in reference().itertuples():
        a=make(r)
        dx,dy=a.x-a.c[0],a.y-a.c[1]
        rad=np.hypot(dx,dy);use=rad<4.1
        x=a.x[use];y=a.y[use]
        p=profile(a,x,y)
        flag=a.dq[y,x]
        rec=dict(band=r.filter,utc=r.utc,exp=a.f,ra=r.ra,dec=r.dec,x=a.s.center[0],y=a.s.center[1],
            vx=a.v[0]*96,vy=a.v[1]*96,catdist=a.dist,catflux=a.cat.psf_flux,caterr=a.cat.psf_flux_err,
            ex=a.s.J[0,0],ey=a.s.J[0,1],nx=a.s.J[1,0],ny=a.s.J[1,1],dq_fraction=p[flag>0].sum()/p.sum(),
            jump_fraction=p[(flag&4)!=0].sum()/p.sum(),njumps=int(np.count_nonzero((flag&4)!=0)),conv=a.conv,
            calib_frac=a.dc,epsf=a.code,plate_med_px=a.s.cv[0],plate_99_px=a.s.cv[1])
        rows.append(rec)
        options=[('nominal','cal',{}),('jump','cal',{'flags':'jump'}),('all','cal',{'flags':'all'}),('low','cal',{'flags':'low'}),
                ('read','cal',{'timing':'read'}),('count','cal',{'timing':'count'}),('flat','cal',{'timing':'flat'}),
                ('blue','cal',{'spectrum':0}),('red','cal',{'spectrum':2}),('r3','cal',{'radius':3.}),
                ('r5','cal',{'radius':5.}),('constant','cal',{'plane':False}),('stationary','cal',{'speed':0.}),
                ('endpoint','raw',{'timing':'flat'})]
        for label,kind,opt in options:
            result=solution(a,kind=kind,save=label in ('nominal','endpoint'),**opt)
            checks.append(dict(band=r.filter,test=label,**result))
        for kind in ('cal','raw'):
            result=centroid(a,kind)
            fits.append(dict(band=r.filter,kind=kind,**result))
        print(r.filter,'center,cat,F,sn,Fraw,snraw,dq%,jump%,dE,dN',
          np.round([*a.s.center,a.cat.psf_flux,checks[-len(options)]['F'],checks[-len(options)]['sn'],checks[-1]['F'],checks[-1]['sn'],
          rec['dq_fraction']*100,rec['jump_fraction']*100,fits[-2]['dE']*1000,fits[-2]['dN']*1000],3),flush=True)
    pd.DataFrame(rows).to_csv(root/'coordinates.csv',index=False)
    pd.DataFrame(checks).to_csv(root/'forced.csv',index=False)
    pd.DataFrame(fits).to_csv(root/'centroids.csv',index=False)
if __name__=='__main__':collect()
