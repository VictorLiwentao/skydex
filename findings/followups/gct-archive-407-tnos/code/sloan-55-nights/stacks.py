import numpy as np,pandas as pd
from scipy.ndimage import gaussian_filter
from pathlib import Path
a=pd.concat([pd.read_csv(k+'-image.csv') for k in ('orig','other')],ignore_index=True)
x=np.concatenate([np.load(k+'-stamps.npy') for k in ('orig','other')])[a.band.isin(['r','i'])]
a=pd.read_csv('paired.csv')
r=pd.read_csv('ref-image.csv')
y=np.load('ref-stamps.npy')
assert len(a)==len(x)
def standard(img):
 v=np.nan_to_num(img-np.nanmedian(img));z=gaussian_filter(v,1.25)-gaussian_filter(v,4.7)
 z-=np.median(z);return z/(1.4826*np.median(abs(z)))
z=np.stack([standard(j) for j in x])
b=np.stack([np.median([standard(y[j]) for j in r.index[r.id==k]],axis=0) for k in a.id])
out=[]
for n in ['GCT0290','GCT0275','GCT0232','FMG1007']:
 t=a[(a.target==n)&(a['sample']=='other')]
 dirty=t.loc[t.sky.abs()>3,'run']
 t=t[~t.run.isin(dirty)]
 for lab,m in [('moving',z),('control',b),('difference',z-b)]:
  v=np.clip(m[t.index],-4,4).mean(0)*np.sqrt(len(t))
  out.append([n,lab,*v.flatten()])
pd.DataFrame(out).to_csv('display.csv',index=False,header=False,float_format='%.3f')
