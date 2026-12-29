from pathlib import Path
import numpy as np,pandas as pd
from scipy.ndimage import map_coordinates,gaussian_filter
from astropy.wcs import WCS
from astropy.io import fits
import json,warnings
warnings.filterwarnings('ignore')
def sample(f,sky):
 with np.load(f) as file:
  meta=json.loads(str(file['row']))
  x=file['stamp'].astype(float)
  w=WCS(fits.Header.fromstring(str(file['hdr'])))
  pix=w.all_world2pix(sky,0)-[meta['i0'],meta['j0']]
  good=np.isfinite(x)
  x=np.where(good,x-np.nanmedian(x),0.)
  g=lambda x,s:map_coordinates(gaussian_filter(x,s),pix.T[::-1],order=1,cval=np.nan)
  a=g(good*1.,2);b=g(good*1.,6)
  u=g(x,2)/a-g(x,6)/b
  u[(a<.97)|(b<.84)]=np.nan
  if not np.isfinite(u[0]) or np.isfinite(u).sum()<240:return None,meta
  med=np.nanmedian(u[1:]);z=(u-med)/(1.4826*np.nanmedian(abs(u[1:]-med)))
  return z,meta
def process():
 r=pd.read_csv('ps/result.csv')
 p=pd.read_csv('ps/available.csv').set_index('shortname').loc[r.file]
 q=pd.read_csv('ps/same-sky.csv');out=[]
 raw=np.load('ps/grid.npy')[:,0,:]
 base=np.full_like(raw,np.nan)
 grid=np.mgrid[-10:11,-10:11].reshape(2,-1).T*3.
 grid=np.vstack([[0.,0.],grid[np.linalg.norm(grid,axis=1)>0]])
 for j,row in enumerate(p.itertuples()):
  sel=q[q.orig==row.Index]
  sky=grid/[np.cos(np.radians(row.ptd))*3600,3600]+[row.jointra,row.jointde]
  z=[]
  for v in sel.itertuples():
   f=Path('ps/warps')/(v.shortname+'.npz')
   if not f.exists():continue
   t,m=sample(f,sky)
   out.append(dict(orig=v.orig,ref=v.ref,sep=v.sep,sha=m['sha'],score=t[0] if t is not None else np.nan,mid=m['mid']))
   if t is not None:z.append(t)
  if z:base[j]=np.nanmedian(z,axis=0)
 pd.DataFrame(out).to_csv('ps/offsky.csv',index=False)
 np.save('ps/base.npy',base)
 r['off']=base[:,0];r['sub']=raw[:,0]-r.off;r.to_csv('ps/final.csv',index=False)
 for n,v in r[r.off.notna()].groupby('target'):
  y=pd.DataFrame(np.clip(raw[v.index]-base[v.index],-4,4)).groupby(v.date.values).mean().to_numpy()
  m=np.nanmean(y,axis=0);m[np.isfinite(y).sum(0)<len(y)*.72]=np.nan
  c=m[1:];w=(m-np.nanmedian(c))/(1.4826*np.nanmedian(abs(c-np.nanmedian(c))))
  print(n,len(v),len(y),sum(y[:,0]>0),round(w[0],2),round(np.nanmax(abs(w[1:])),2),np.isfinite(c).sum(),flush=True)
if __name__=='__main__':process()
