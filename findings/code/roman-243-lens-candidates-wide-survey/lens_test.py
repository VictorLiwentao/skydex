"""automatic look-alike test of one candidate. 1) subtract the galaxy; 2) find light patches in the residual; 3) fit lens; patches the lens
cannot explain and that lie apart from the arc are masked (counted) and everything is fitted again; 4) fit the rivals on the same pixels."""
import sys;sys.path.insert(0,'.')
from fitone import *
from scipy.ndimage import label,binary_dilation
import pandas as pd
def patches(o,thr=2.2):
    F=o['F'];cx,cy=o['cx'];r=np.hypot(F.X-cx,F.Y-cy);z=gaussian_filter(o['R1']*F.w,1.3)*3.3;L,n=label((z>4.5)&(r>.3));P=[]
    for i in range(1,n+1):
        m=L==i
        if m.sum()<12: continue
        w=np.maximum(o['R1'],0)*m;s=w.sum();rr=(w*r).sum()/s;th=np.arctan2(F.Y-cy,F.X-cx);c=(w*np.exp(1j*th)).sum()/s;tw=np.sqrt(max(-2*np.log(abs(c)+1e-9),0))*rr;rw=np.sqrt(max((w*(r-rr)**2).sum()/s,1e-6));P.append(dict(i=i,m=m,flux=s,sn=(o['R1']*F.w)[m].sum()/np.sqrt(m.sum()),r=rr,th=np.angle(c),tan=tw,rad=rw))
    return sorted(P,key=lambda p:-p['sn'])
def crop(o,P,rout):
    F=o['F'];n=F.n;h=min((n-1)//2,int(np.ceil((rout+.35)/PX)));c=(n-1)//2;z=(slice(c-h,c+h+1),)*2;zf=(slice(2*(c-h),2*(c+h+1)),)*2
    F.X,F.Y,F.I,F.w=[np.ascontiguousarray(a[z]) for a in (F.X,F.Y,F.I,F.w)];F.XF,F.YF=F.XF[zf],F.YF[zf];F.B=F.B[:,z[0],z[1]].copy();F.n=2*h+1
    k=(F.psf.shape[0]-1)//2;j=min(k,18);F.psf=F.psf[k-j:k+j+1,k-j:k+j+1];F.psf=F.psf/F.psf.sum()
    for q in ('R','R1','Mgal'): o[q]=o[q][z].copy()
    for p in P: p['m']=p['m'][z].copy()
    F.setq()
def run(D,S,psf,rmax=2.7,full=True):
    o=smooth(fit(D,S,psf));F=o['F'];P=patches(o);P=[p for p in P if p['r']<rmax]
    if not P: return None
    # main arc: bright and stretched along the circle
    a=max(P[:5],key=lambda p:p['sn']*np.clip(p['tan']/p['rad'],.5,3)*(1 if p['r']>.35 else .3));o['arc']=a
    rout=min(max(1.45*a['r']+.35,1.),2.75);crop(o,P,rout);region(o,rout);masked=[]
    te=[max(.3,a['r']*f) for f in (.65,.85,1.)]
    for it in range(2):
        lensfit(o,te0=te,nstart=2)
        bad=[]
        for p in P:
            if p['r']>rout or p['i'] in masked or p is a: continue
            left=((o['R1']-o['Mlens'])*p['m']).sum()/p['flux'];d=np.hypot(p['r']*np.cos(p['th'])-a['r']*np.cos(a['th']),p['r']*np.sin(p['th'])-a['r']*np.sin(a['th']))
            if left>.5 and p['sn']>8 and d>.5: bad.append(p)
        if not bad or it==1: break
        for p in bad: masked.append(p['i']);F.w=np.where(binary_dilation(p['m'],iterations=4),0,F.w)
        F.setq()
    o['masked']=len(masked);rivals(o);M=o['Mlens'];r=np.hypot(F.X-o['cx'][0],F.Y-o['cx'][1]);th=np.arctan2(F.Y-o['cx'][1],F.X-o['cx'][0])
    # counter-image: lens-model light more than 90 degrees from the arc, and what the image shows there
    q=(np.abs(np.angle(np.exp(1j*(th-a['th']))))>1.6)&(r>.12)&(M>.15*M[(np.abs(np.angle(np.exp(1j*(th-a['th']))))>1.6)&(r>.12)].max())&(F.w>0)
    Rc=o['R']-F.corr(M);o['ci']=(M[q].sum()/max(M[F.on].sum(),1e-9),(Rc*F.w)[q].sum()/np.sqrt(q.sum()) if q.any() else 0.,(M*F.w)[q].sum()/np.sqrt(q.sum()) if q.any() else 0.)
    o['ndof']=int((F.on&(r>.25)).sum());o['ravg']=a['r'];return o
def summary(n,o):
    p=o['lens'];b=min(o['riv'],key=lambda k:o['riv'][k][0]);nd=o['ndof'];a=o['arc']
    return dict(n=n,te=p[0],q=p[3],g=np.hypot(p[5],p[6]),lre=p[9],r=a['r'],tan=a['tan'],rad=a['rad'],sn=a['sn'],flux=a['flux'],c0=o['c2none']/nd,cl=o['c2lens']/nd,cb=o['riv'][b][0]/nd,best=b,nd=nd,masked=o['masked'],ci=o['ci'][0],ci_obs=o['ci'][1],ci_mod=o['ci'][2])
if __name__=='__main__':
    flt=sys.argv[1];pt,npt=int(sys.argv[2]),int(sys.argv[3]);sel=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None
    from hard2 import grades
    S=pd.read_pickle(f'data/seen_{flt}.pkl').set_index('n');psf=np.load(f'data/psf_{flt}.npy');P,R=grades(flt);N=sel or [int(x) for x in open(os.environ['LST']).read().split(',')];os.makedirs(f'data/fit_{flt}',exist_ok=True)
    for n in N[pt::npt]:
        i=int(S.id[n]);f=f'data/fit_{flt}/{i}.pkl'
        if os.path.exists(f) and not sel: continue
        if not os.path.exists(f'data/nat_{flt}/{i}.npz'): continue
        z=np.load(f'data/nat_{flt}/{i}.npz');t0=time.time()
        try: o=run(z['D'].astype(float),z['s'].astype(float),psf)
        except Exception as e: print(n,'failed',repr(e)[:100],flush=True);continue
        if o is None: print(n,'no patches',flush=True);continue
        s=summary(n,o);print(' '.join(f'{k}={v:.2f}' if isinstance(v,float) else f'{k}={v}' for k,v in s.items()),'%.0f s'%(time.time()-t0),flush=True)
        pickle.dump((s,o),open(f,'wb'))
