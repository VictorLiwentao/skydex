from wfi_target import *
def aperture(a,c=None,im=None,speed=1.):
    c=a.c if c is None else c
    im=a.cal if im is None else im
    x=a.x;y=a.y;n=np.hypot(x-c[0],y-c[1])
    valid=np.isfinite(im)&(a.dq==0)
    sky=(n>7.)&(n<=21.)&valid
    bias=np.median(im[sky]);sg=mad(im[sky])
    use=(n<2.5)&valid
    p=profile(a,x[use],y[use],c=c,speed=speed)
    if p.sum()<.4:return dict(F=np.nan,se=np.nan,sn=np.nan,frac=p.sum(),n=use.sum())
    counts=np.sum(im[use]-bias)
    err=np.sqrt(use.sum()*sg**2+max(0.,counts)/(1.7*a.step*96)+np.pi/2*use.sum()**2*sg**2/sky.sum())
    return dict(F=counts*a.conv/p.sum(),se=err*a.conv/p.sum(),sn=counts/err,frac=p.sum(),n=use.sum())
def previous(a,pr):
    c=a.s.center-np.array([1213-35,1704-35])
    output=[]
    for p in pr:
        f=Path('images',p+'-prior.npz')
        if not f.exists():continue
        z=np.load(f)['data'].astype(float)
        y,x=np.indices(z.shape);d=np.hypot(x-c[0],y-c[1])
        sky=(d>7)&(d<=19)&np.isfinite(z)
        med=np.median(z[sky]);noise=mad(z[sky]);r=(d<2.5)&np.isfinite(z)
        total=np.sum(z[r]-med);peak=np.max(z[r]-med)
        output.append(dict(band=a.r.filter,prior=p,x=a.s.center[0],y=a.s.center[1],aperture=total,peak=peak,noise=noise,sky=med,sn=total/(noise*np.sqrt(r.sum()))))
    return output
def controls():
    w=reference()
    actual=[];prior=[];others=[]
    for j,r in enumerate(w.itertuples()):
        a=make(r)
        predecessors=[r.exp.replace('_0002_','_0001_')]+([w.exp.iat[j-1].replace('_0002_','_0004_')] if j else [])
        prior.extend(previous(a,predecessors))
        for label,im in [('cal',a.cal),('raw',a.raw)]:
            val=aperture(a,im=im)
            actual.append(dict(band=r.filter,kind=label,**val))
        for k,oth in enumerate(w.itertuples()):
            xy=a.s.map(np.array([oth.ra,oth.dec]))
            c=xy-[a.x0,a.y0]
            z=solution(a,c=c,speed=0.)
            others.append(dict(band=r.filter,at=oth.filter,separation=norm(c-a.c),F=z['F'],se=z['sF'],sn=z['sn']))
    p=pd.DataFrame(prior);p.to_csv(root/'illumination.csv',index=False)
    o=pd.DataFrame(others);o.to_csv(root/'static.csv',index=False)
    b=pd.DataFrame(actual);b.to_csv(root/'aperture.csv',index=False)
    print('Illumination priors: max peak above local median in count/s, min/max aperture S/N',p.peak.max(),p.sn.min(),p.sn.max())
    print('Moving 2.5px aperture')
    print(b.round(3).to_string(index=False))
    print('Fixed points in each filter')
    print(o.pivot(index='band',columns='at',values='sn').round(2).to_string())
def stellar(a):
    s=a.s.c
    use=(s.y_psf>a.origin+23)&(s.y_psf<a.origin+a.a.shape[0]-23)&s.x_psf.between(23,4064)
    use&=~s.is_extended&(s.psf_flags==0)&(s.image_flags==0)&(s.psf_flux/s.psf_flux_err>12.)&(s.psf_flux<1.e5)&(s.nn_distance>1.2)
    use&=(norm(a.s.sky)>5.)
    sub=s[use].copy()
    out=[]
    for t in sub.itertuples():
        ix,iy=np.rint([t.x_psf,t.y_psf]).astype(int)
        x0=ix-21;y0=iy-21;y,x=np.indices((43,43))
        z=a.a[y+y0-a.origin,x+x0]
        if not np.isfinite(z[18:25,18:25]).all():continue
        c=np.array([t.x_psf-x0,t.y_psf-y0]);xx,yy=t.x_psf/2043.5,t.y_psf/2043.5
        bx=int(xx>=1);by=int(yy>=1);xx-=bx;yy-=by
        m=a.models[1]
        k=spline_filter(((1-xx)*m[by,bx]+xx*m[by,bx+1])*(1-yy)+((1-xx)*m[by+1,bx]+xx*m[by+1,bx+1])*yy)
        b=NS(**vars(a));b.x=x;b.y=y;b.dq=np.zeros_like(x);b.x0=x0;b.y0=y0;b.c=c;b.cal=z;b.v=np.zeros(2);b.kernels=np.stack([k,k,k])
        result=solution(b)
        if result is None:continue
        u=aperture(b,speed=0.)
        delta=centroid(b,'cal')
        out.append(dict(band=a.r.filter,label=t.label,x=t.x_psf,y=t.y_psf,snr=t.psf_flux/t.psf_flux_err,
                F=t.psf_flux,psf_ratio=result['F']/t.psf_flux,ap_ratio=u['F']/t.psf_flux,dE=delta['dE'],dN=delta['dN']))
    return out
def stars():
    result=[]
    for r in reference().itertuples():
        out=stellar(make(r))
        result.extend(out)
        pd.DataFrame(result).to_csv(root/'field-stars.csv',index=False)
        q=pd.DataFrame(out)
        print(r.filter,len(q),'ratios/offsets',q[['psf_ratio','ap_ratio','dE','dN']].median().values.round(5),flush=True)
def per_source(a,loc,sig,rng):
    c=a.c+loc@a.s.J
    z=solution(a,c=c)
    if z is None:return dict(fit=False)
    clean=norm(a.s.sky-loc).min()
    mode=['count','read'][rng.integers(2)]
    shift=rng.normal(0.,.04,2)
    x=a.x;y=a.y;sel=np.hypot(x-c[0],y-c[1])<7
    p=profile(a,x[sel],y[sel],c=c,speed=1.,shift=shift,timing=mode)
    g=1.7*a.step*96
    data=a.cal.copy()
    data[sel]+=rng.poisson(np.maximum(p*sig/a.conv*g,0.))/g
    inject=solution(a,c=c,data=data)
    if inject is None:return dict(fit=False)
    ap=aperture(a,c,data)
    blank=aperture(a,c,a.cal)
    return dict(fit=True,clear=clean>.6,nearby=clean,timing=mode,jitter_x=shift[0],jitter_y=shift[1],truth=sig,
                F0=z['F'],blankSN=z['sn'],F=inject['F'],se=inject['sF'],sn=inject['sn'],ap=ap['F'],ap0=blank['F'],apSN=ap['sn'],
                ratio=inject['F']/sig,ap_ratio=ap['F']/sig,diff=(inject['F']-z['F'])/sig,ap_diff=(ap['F']-blank['F'])/sig)
def injections():
    w=reference();rng=np.random.default_rng(296927)
    loc=rng.uniform(-3.35,3.35,(10000,2))
    loc=loc[(norm(loc)<3.35)&(norm(loc)>1.0)][:256]
    spectra=dict(f213=350.,f062=300.,f106=500.,f129=550.,f158=550.,f184=450.,f087=500.)
    output=[]
    for r in w.itertuples():
        a=make(r)
        sig=spectra[r.filter]
        for j,position in enumerate(loc):
            item=per_source(a,position,sig,rng)
            output.append(dict(band=r.filter,trial=j,east=position[0],north=position[1],**item))
        pd.DataFrame(output).to_csv(root/'adds.csv',index=False,float_format='%.7g')
        print(r.filter,'done',flush=True)
    q=pd.DataFrame(output)
    brief=[]
    for b,g in q.groupby('band'):
        for label,h in [('all',g[g.fit]),('clear',g[g.fit&g.clear])]:
            brief.append(dict(band=b,area=label,n=len(h),sn5=(h.sn>=5).sum(),sn7=(h.sn>=7).sum(),
                   medSN=h.sn.median(),blankmed=h.blankSN.median(),blankmad=mad(h.blankSN.values),blank5=(h.blankSN>=5).sum(),
                   ratio=h.ratio.median(),mad=mad(h.ratio.values),diff=h['diff'].median(),
                   aperture=h.ap_ratio.median(),ap_diff=h.ap_diff.median(),ap_mad=mad(h.ap_ratio.values)))
    d=pd.DataFrame(brief);d.to_csv(root/'injections.csv',index=False)
    print(d.round(4).to_string(index=False))
if __name__=='__main__':
    import sys
    for key in sys.argv[1:]:{'controls':controls,'stars':stars,'inject':injections}[key]()
