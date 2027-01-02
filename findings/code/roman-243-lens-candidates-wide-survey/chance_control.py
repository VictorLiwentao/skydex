"""chance-alignment control. host: untouched real cut-out of a galaxy with nothing between 0.55 and 3 arcsec. added: the real sources (only) found around a random place 7 to 20 arcsec from some other galaxy"""
import sys;pt=int(sys.argv[1]);nc=int(sys.argv[2]);sys.path.insert(0,'.');import os;None
s=open('scripts/fake.py').read();sys.argv=['x','F158',str(pt),'2','0'];s=s[s.index('import numpy'):s.index('for c in allc:')].replace("sys.argv=['x',flt,str(pt),str(npt),'1']","sys.argv=['x','F158',str(pt),'2','1']");flt='F158';npt=2
exec(s);from top import mm;import glob
from scipy.ndimage import label
rng=np.random.default_rng(700+pt);h=36;T4=pd.read_pickle('data/targets_F158.pkl').set_index('id');fs=sorted(glob.glob('data/cut_F158/*.npz'));pf=f'data/pool_{pt}.pkl'
if not os.path.exists(pf):
    H=[];n=0
    for f in rng.permutation(fs)[:16]:
        ids=np.load(f)['id'];img=mm(f);m=T4.mag.reindex(ids).values;ok=np.flatnonzero(m<20.5)
        for i in np.sort(rng.choice(ok,min(60,len(ok)),replace=False)):
            a=np.nan_to_num(np.array(img[i],'f4'))[8:-8,8:-8].astype(float);n+=1
            if a[30:42,30:42].max()>2e4 or a[33:39,33:39].max()<15: continue
            res,mod=ellsub(np.pad(a,((0,1),(0,1)),mode='edge'));res=res[:N,:N]/np.sqrt(1+np.clip(mod[:N,:N],0,None)/60+(.05*np.clip(mod[:N,:N],0,None))**2)
            z=gaussian_filter(res,1.);out=(rr>9)&(rr<27);inn=(rr>5)&(rr<=9)
            if ((z>1.3)&out).sum()<25 and ((z>1.3)&inn).sum()<16 and ((z<-1.3)&(out|inn)).sum()<10: H.append((ids[i],a))
    a,b=score(np.stack([x[1] for x in H]));H=[x for x,q in zip(H,b) if q<.2];pd.to_pickle((n,H),pf);print('pool',n,len(H),flush=True)
n,H=pd.read_pickle(pf);NF=0;NS=0;R=[];t0=time.time();cl=list(G.keys());cl=[cl[i] for i in rng.permutation(len(cl))][:nc]
for c in cl:
    try:
        X=[];
        for q in files[c][:3]:
            o=ld(q)
            if o is None: continue
            X.append((np.nan_to_num((o[0]-o[1])/o[2],nan=0.),))
        if len(X)<2: continue
        nv=len(X);B=sum(x[0] for x in X)/np.sqrt(nv);mn=np.min([x[0] for x in X],0);B=np.where((B>2.5)&(gaussian_filter(mn,1.)<.25*gaussian_filter(B,1.)/np.sqrt(nv)),0,B);del X;g=G[c];M=[];I=[]   # a real source shows in every exposure
        for _ in range(4000):
            r=g.iloc[rng.integers(len(g))];d=rng.uniform(7,20)/.11;f=rng.uniform(0,2*np.pi);u,v=int((r.x-.5)/2+d*np.cos(f)),int((r.y-.5)/2+d*np.sin(f))
            if min(u,v)<h+1 or max(u,v)>2500-h-1: continue
            F=B[v-h:v+h,u-h:u+h];i,a=H[rng.integers(len(H))]
            if F[h-4:h+4,h-4:h+4].max()>.25*a[h-3:h+3,h-3:h+3].max() or (F==0).mean()>.05: continue
            S_=np.clip(gaussian_filter((gaussian_filter(F,1.)>1.1).astype(float),1.)*1.6,0,1);T_=F*S_;NF+=1
            if ((gaussian_filter(T_,1.)>1.6)&an).sum()<6: continue
            z=gaussian_filter(T_,1.)*an;Lb,nl=label(z>1.4);ok=False
            for j in range(1,nl+1):
                m_=Lb==j
                if m_.sum()<8: continue
                w=z*m_;W=w.sum();x0,y0=(w*xx).sum()/W,(w*yy).sum()/W;a1,b1,c1=(w*(xx-x0)**2).sum()/W,(w*(yy-y0)**2).sum()/W,(w*(xx-x0)*(yy-y0)).sum()/W;t_=np.hypot(a1-b1,2*c1);q_=np.sqrt((a1+b1+t_)/max(a1+b1-t_,.1));f_=.5*np.arctan2(2*c1,a1-b1);ms=abs(np.angle(np.exp(2j*(f_-np.arctan2(y0,x0)-np.pi/2)))/2)
                if q_>1.5 and ms<.7: ok=True;break
            if not ok: continue
            NS+=1;M.append((a+T_).astype('f4'));I.append((c,i,2*u+.5,2*v+.5))
        a,b=score(np.stack(M))
        for q,x,y in zip(I,a,b): R.append(q+(x,y))
        pd.to_pickle((NF,NS,pd.DataFrame(R,columns=['sc','id','fx','fy','s1','s2'])),f'data/fake_F158_{pt}.pkl');print(c,NF,NS,sum(q[-1]>.35 for q in R),'%.0f'%(time.time()-t0),flush=True)
    except Exception as e: print(c,repr(e)[:200],flush=True)
print('done')
