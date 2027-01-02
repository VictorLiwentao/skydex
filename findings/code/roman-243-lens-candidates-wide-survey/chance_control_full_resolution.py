"""native-resolution version of the chance-alignment fakes that pass the finder"""
import sys;sys.path.insert(0,'.');import os;None
import time,numpy as np,pandas as pd,glob,pickle
from nat import *
from scipy.ndimage import gaussian_filter
from concurrent.futures import ThreadPoolExecutor as T
files=pickle.load(open('data/files_F158.pkl','rb'));tg=pd.read_pickle('data/targets_F158.pkl').set_index('id')
B=pd.concat([pd.read_pickle(f)[2] for f in sorted(glob.glob('data/fake_F158_?.pkl'))],ignore_index=True);q=B[B.s2>.35]
def full(fl,x,y):
    O=[]
    for n in fl:                      # every exposure must either answer or say it does not cover the place
        for k in range(6):
            try: r=one(n,x,y,72);break
            except Exception as e: r=e;time.sleep(1)
        if isinstance(r,Exception): raise r
        if r is not None and np.isfinite(r[0]).mean()>.3: O.append((n,r[0]*r[2],r[2]))
    if not O: raise ValueError('no cover')
    return O
def g(r):
    f=f'data/fk/{int(r.id)}_{r.sc}_{int(r.fx)}_{int(r.fy)}.npz'
    if os.path.exists(f): return
    try:
        t=tg.loc[r.id];Da,sa=stack(full(files[t.sc],t.x,t.y));Db,sb=stack(full(files[r.sc],r.fx,r.fy));m=np.median(sb[np.isfinite(sb)]);F=np.nan_to_num(Db)/m
        S=np.clip(gaussian_filter((gaussian_filter(F,2.)>.55).astype(float),2.)*1.6,0,1);z=gaussian_filter(F*S,2.)[18:-18,18:-18]
        if z.max()<.7: raise ValueError('nothing pasted %.2f'%z.max())
        np.savez(f,D=Da+F*S*m,s=sa,s2=r.s2)
    except Exception as e: print(repr(e)[:90],flush=True)
with T(5) as ex: list(ex.map(g,q.itertuples()))
print(len(q),len(os.listdir('data/fk')))
