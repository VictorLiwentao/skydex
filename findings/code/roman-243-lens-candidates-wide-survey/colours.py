"""five-filter test for the XMM-LSS lenses: does the light at the predicted second image have the colour of the arc or of the lens galaxy?"""
import sys;sys.path.insert(0,'.');import os;None;sys.argv=['x','F146']
import numpy as np,pandas as pd,pickle
from scipy.ndimage import gaussian_filter
s=open('scripts/strict.py').read();exec(s[s.index('def ellsub'):s.index('def im(')])
FW=dict(F087=.073,F106=.087,F129=.106,F146=.110,F158=.128,F213=.175);PX=.055;BL=list(FW)
def sed(n,S,GR):
    i=int(S.id[n]);z=np.load(f'data/mb_F146/{i}.npz');sm,o=pickle.load(open(f'data/fit_F146/{i}.pkl','rb'));bb=[b for b in BL if b in z.files and z[b].shape==(145,145)]
    M=np.nan_to_num(o['Mlens']);h=M.shape[0]//2;P=np.zeros((145,145));q=min(h,72);P[72-q:73+q,72-q:73+q]=M[h-q:h+q+1,h-q:h+q+1];P=gaussian_filter(P,1.4)
    yy,xx=np.mgrid[-72:73,-72:73]*PX;cx,cy=o['cx'];r=np.hypot(xx-cx,yy-cy);th=np.arctan2(yy-cy,xx-cx);a=o['arc'];d=np.abs(np.angle(np.exp(1j*(th-a['th']))))
    out={};R={};G={};E={}
    for b in bb:
        D=np.nan_to_num(z[b]).astype(float);s=np.median(z[b+'_s'][np.isfinite(z[b+'_s'])]);sg=np.sqrt(.2**2-FW[b]**2)/2.355/PX;D=gaussian_filter(D,sg);e=s/np.sqrt(1)  # per-pixel noise before smoothing, summed below
        r1,m1=ellsub(D/s);R[b]=r1*s;G[b]=m1*s;E[b]=s
    ref='F146';arc=(d<1.2)&(np.abs(r-a['r'])<.45)&(R[ref]>.35*np.percentile(R[ref][(d<1.2)&(np.abs(r-a['r'])<.45)],98));w=P*((d>1.6)&(r>.22));cm=w>.45*w.max() if w.max()>0 else np.zeros_like(arc)
    core=r<.35;q=dict(n=n,ra_=a['r'],te=sm['te'],cl=sm['cl'],cb=sm['cb'],narc=int(arc.sum()),nc=int(cm.sum()),rc=float((r*cm).sum()/max(cm.sum(),1)),bands=len(bb))
    def f(m):
        v=np.array([R[b][m].sum() for b in bb]);e=np.array([np.hypot(E[b]*np.sqrt(m.sum()),.04*np.abs(G[b][m].sum())) for b in bb]);return v,e
    A,eA=f(arc);C,eC=f(cm);H=np.array([G[b][core].sum() for b in bb])
    ang=[]
    for t in (np.pi/2,-np.pi/2):   # same patch turned by a quarter: what the galaxy subtraction leaves by itself
        from scipy.ndimage import rotate
        m=rotate(cm.astype(float),np.degrees(t),reshape=False,order=1)>.5;v,e=f(m);ang.append(v[bb.index(ref)]/e[bb.index(ref)])
    def fit(v,e,t):
        k=(v*t/e**2).sum()/(t*t/e**2).sum();return k,((v-k*t)**2/e**2).sum()
    ks,xs=fit(C,np.hypot(eC,.05*C),A);kh,xh=fit(C,np.hypot(eC,.05*C),H);ka,xa=fit(A,np.hypot(eA,.05*A),H)
    q.update(sn=C[bb.index(ref)]/eC[bb.index(ref)],turn=max(ang),x_arc=xs,x_host=xh,k=ks,arc_vs_host=xa,A=dict(zip(bb,A)),C=dict(zip(bb,C)),eC=dict(zip(bb,eC)),eA=dict(zip(bb,eA)),H=dict(zip(bb,H)));return q
if __name__=='__main__':
    S=pd.read_pickle('data/seen_F146.pkl').set_index('n');g={int(n):l[0] for l in open('data/final_F146.txt') for n in l.split(':')[1].split()};o=[]
    for n in g:
        if g[n]=='C' or not os.path.exists(f'data/fit_F146/{int(S.id[n])}.pkl'): continue
        try: q=sed(n,S,g);q['g']=g[n];o.append(q)
        except Exception as e: print(n,repr(e)[:100])
    d=pd.DataFrame(o);d.to_pickle('data/sed.pkl');pd.set_option('display.width',200)
    print(d[['n','g','te','ra_','rc','bands','sn','turn','x_arc','x_host','k','arc_vs_host']].round(2).sort_values('sn').to_string())
