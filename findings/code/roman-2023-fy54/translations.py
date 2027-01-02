"""Delay and shift controls on catalogues only. Use identical sky translations across six filters."""
from wfi_target import *
from scipy.spatial import ConvexHull
from scipy.spatial.distance import cdist
from strip import fields,part,corr,line,U,V,cos,ra0,dec0
import re,sys
def tested(local=False):
    q=reference();z0=q.iloc[3][['ra','dec']].values.astype(float)
    factor=3600.*np.array([np.cos(np.deg2rad(z0[1])),1.])
    P=(q[['ra','dec']].values-z0)*factor
    x,y=np.meshgrid(np.arange(-350.,350.01,.95),np.arange(-120.,475.01,.95))
    points=np.c_[x.ravel(),y.ravel()]
    # A five-arcsecond guard keeps the real moving source out of the translated controls.
    points=points[norm(points)>5.]
    p=np.zeros((1,2));centers=[];cats=[];fits=[]
    if local:compact=pd.read_csv(root/'field-positions.csv')
    plates=[]
    for r in q.itertuples():
        if local:
            c=None
            z=compact[compact.code==r.Index][['east','north']].values/1.e6
        else:
            a=buildplate(r)
            c=a.c
            keep=(c.psf_flux>0)&(c.psf_flux_err>0)
            c=c[keep].reset_index(drop=True)
            z=(c[['ra_psf','dec_psf']].values-z0)*factor
            plates.append(pd.DataFrame(dict(code=r.Index,east=np.rint(z[:,0]*1.e6).astype(int),north=np.rint(z[:,1]*1.e6).astype(int))))
        tree=cKDTree(z)
        # The convex hull trims light from locations beyond the detector boundary.
        h=ConvexHull(z)
        for e,n,b in h.equations:
            points=points[points[:,0]*e+points[:,1]*n+b<-4.]
        cats.append((z,c,tree,h))
    # Additional control using each observed F106 detection as the seed rather than arbitrary translations.
    anchors=cats[2][0]-P[2]
    anchors=anchors[norm(anchors)>5.]
    for z,c,tree,h in cats:
        k=h.equations
        anchors=anchors[(anchors@k[:,:2].T+k[:,2]<-4.).all(1)]
    print('Equal translations and actual F106 seeds',len(points),len(anchors),flush=True)
    result=[];obs=[]
    for tag,sites in [('actual',p),('grid',points),('F106',anchors)]:
        for mode,path in [('forward',P),('fixed',0.*P),('backward',-P)]:
            if tag=='F106' and mode!='forward':path=path+(P[2]-path[2])
            M=[];I=[]
            for j,(z,c,tree,h) in enumerate(cats):
                dist,ix=tree.query(sites+path[j])
                M.append(dist)
                I.append(ix)
            M=np.array(M).T;I=np.array(I).T
            if tag=='actual' and not local:
                for j,(z,c,tree,h) in enumerate(cats):
                    obs.append(dict(mode=mode,band=q['filter'].iat[j],distance=M[0,j],label=c.label.iat[I[0,j]],sn=c.psf_flux.iat[I[0,j]]/c.psf_flux_err.iat[I[0,j]],F=c.psf_flux.iat[I[0,j]],extended=c.is_extended.iat[I[0,j]]))
            for radius in [.12,.03]:
                hit=M<radius
                pilot=hit[:,2:4].all(1);training=hit[:,1:4].all(1);heldout=hit[:,4:].sum(1)
                out=dict(tag=tag,mode=mode,radius=radius,total=len(hit),pair=pilot.sum(),early3=training.sum(),
                  late2=sum(heldout>=2),late3=sum(heldout==3),pair_and_two=sum(pilot&(heldout>=2)),all6=sum(training&(heldout==3)))
                result.append(out)
                if radius==.12:print(out,flush=True)
    if local:
        pd.testing.assert_frame_equal(pd.DataFrame(result),pd.read_csv(root/'translation-tests.csv'))
        print('All translation counts reproduced.')
        return
    pd.concat(plates,ignore_index=True).to_csv(root/'field-positions.csv',index=False)
    pd.DataFrame(result).to_csv(root/'translation-tests.csv',index=False)
    pd.DataFrame(obs).to_csv(root/'translation-target.csv',index=False)
    tools=[]
    for j,(z,c,tree,h) in enumerate(cats):
        nearest,ix=tree.query(P)
        for k in range(len(P)):tools.append(dict(band=q['filter'].iat[j],at=q['filter'].iat[k],distance=nearest[k],label=c.label.iat[ix[k]],sn=c.psf_flux.iat[ix[k]]/c.psf_flux_err.iat[ix[k]]))
    pd.DataFrame(tools).to_csv(root/'stationary-grid.csv',index=False)
def lanes():
    f=fields()
    ext=part(f,margin=185.)
    # All measurements and controls share the original declination-width definition.
    cat=ext[['x','y']].to_numpy()
    t=cKDTree(cat)
    stat=t.query_ball_point(cat,.15,return_length=True)
    result=[];triples=[]
    for sign in [1,-1,0]:
        u,v,h=corr(ext.x.values,ext.y.values,ext.dt.values,sign)
        p=np.column_stack((u,v));kd=cKDTree(p)
        nei=kd.query_ball_point(p,.15)
        for center in list(np.arange(-160.,161.,20.)):
            unique=set();early=[]
            for i in np.where((abs(h-center)<8.)&(u>=-300)&(u<=915))[0]:
                jj=nei[i]
                if len(jj)<2:continue
                for _ in range(2):
                    new=kd.query_ball_point(p[jj].mean(axis=0),.15)
                    if new:jj=new
                key=tuple(sorted(jj))
                if len(jj)<2 or key in unique:continue
                unique.add(key)
                z=ext.iloc[jj]
                if z.jw.nunique()<2:continue
                nf=z.band.nunique();compact=(~z.is_extended).all()
                rms=1000.*np.sqrt(np.mean((p[jj]-p[jj].mean(axis=0))**2))
                vals=dict(rate=sign,lane=center,n=len(jj),nf=nf,rms=rms,span=np.ptp(z.dt.values),east=u[jj].mean(),
                     cross=h[jj].mean(),maxstationary=stat[jj].max(),compact=compact,clean=bool((z.psf_flags==0).all()),minsn=z.sn.min(),
                     labels=' '.join(str(x.exposure[15:16])+'-'+str(x.det)+'-'+str(x.dith)+'-'+str(x.label) for x in z.itertuples()))
                early.append(vals)
                if nf>=3 or (nf==2 and stat[jj].max()==1 and sign==1 and center==0):triples.append(vals)
            if early:
                a=pd.DataFrame(early)
                good=(a.nf>=3)&(a.maxstationary==1)
                result.append(dict(rate=sign,lane=center,groups=len(early),n3=sum(a.n>=3),nf3=sum(a.nf>=3),
                                   isolated=sum(good),point=sum(good&a.compact),precise=sum(good&(a.rms<=10.)),
                                   good=sum(good&a.compact&(a.rms<=10.)&(a.minsn>=7.))))
    t=pd.DataFrame(result);t.to_csv(root/'lane-summary.csv',index=False)
    z=pd.DataFrame(triples)
    z=z[(z.rate!=0)|(z.lane==0)].sort_values(['rate','lane','rms'])
    z.to_csv(root/'multiples.csv',index=False)
    print(t.groupby('rate').sum().to_string())
    print(t[t.lane==0].to_string(index=False))
    print(z[(z.rate!=0)&(z.maxstationary==1)&(z.nf>=3)].sort_values('rms').head(9).to_string(index=False))
if __name__=='__main__':
    for k in sys.argv[1:]:{'lanes':lanes,'detector':tested,'offline':lambda:tested(local=True)}[k]()
