"""Recompute differential responses and rotation diagnostics using saved star cutouts."""
import os,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
from checkghost import score
import numpy as np, pandas as pd
from pathlib import Path
def test(name):
    d=pd.read_csv(name+'-checks.csv')
    a=pd.read_csv(name+"-responses.csv").values[:,2:].astype(float).reshape(len(d),2,360)
    if "--pixels" in sys.argv:
        raw=score(d)
        np.testing.assert_allclose(raw,a,rtol=.00025,atol=.00003)
        a=raw
    np.testing.assert_allclose(a[:,:,0],d[['p','q']],rtol=2e-4,atol=2e-5)
    out=[]
    for sel,m in [('all',np.ones(len(d),dtype=bool)),('bright',np.minimum(d.peak,d.peak2)>5000)]:
        if name=='primer' and sel=='bright':
            m=d.idx>=4
            sel='outside discovery fields'
        x=a[m];b=np.median(np.min(x,axis=1),axis=0)
        out.append(dict(sample=name,subset=sel,n=len(x),both=int(np.sum(np.all(x[:,:,0]>0,axis=1))),score=float(b[0]),max_control=float(b[12:349].max()),rotations_ge=int((b[12:349]>=b[0]).sum())))
    return out
if __name__=='__main__':
    df=pd.DataFrame([row for n in ['train','hold','primer'] for row in test(n)])
    print(df.round(3).to_string(index=False))
    pd.testing.assert_frame_equal(df,pd.read_csv('summary.csv'),atol=3.e-5,rtol=2.e-4,check_dtype=False)

if __name__=='__main__':
    from otherfields import run
    run()
