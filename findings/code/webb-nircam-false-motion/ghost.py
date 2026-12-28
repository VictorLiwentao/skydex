from acquisition import fname, fits, WCS
from pathlib import Path
import pandas as pd, numpy as np, sys
from scipy.ndimage import maximum_filter
def robust(x):
 lo,med,hi=np.nanpercentile(x,[15.8655,50.,84.1345])
 return med,(hi-lo)/2.0
from scipy.ndimage import map_coordinates,gaussian_filter
import json
def patch(r):
 with fits.open(fname(r.obs_id)) as h:
  z=h[1].data.astype('f4');w=WCS(h[1].header)
  z[abs(z)>5000]=np.nan
  med,s=robust(z[::5,::5])
  z=np.nan_to_num((z-med)/s)
  return z,w
def centers(z):
 y,x=np.where((z==maximum_filter(z,size=25))&(z>500)&(z<1e5))
 use=(x>48)&(y>48)&(x<1999)&(y<1999)
 yy,xx=np.mgrid[-9:10,-9:10]
 out=[]
 for u,v in zip(x[use],y[use]):
  cut=z[yy+v,xx+u]
  wt=np.clip(cut-20,0,230)
  if (cut>70).sum()<13:continue
  c=np.array([(wt*xx).sum(),(wt*yy).sum()])/wt.sum()
  out.append([u+c[0],v+c[1],z[v,u]])
 return np.array(out).reshape(-1,3)
def fix(a):
 yy,xx=np.mgrid[:77,:77]
 u=v=38.
 for rad in [9.,6.,5.]:
  t=np.maximum(0,np.minimum(a-15,180))*((xx-u)**2+(yy-v)**2<rad**2)
  if t.sum()<2:return np.nan,np.nan
  u=(xx*t).sum()/t.sum();v=(yy*t).sum()/t.sum()
 return u,v
def stamps(v,w,ra,de,C):
 j,i=np.mgrid[-38:39,-38:39]
 xy=w.all_world2pix([ra,de]+np.c_[i.ravel(),j.ravel()]@C.T/[np.cos(np.deg2rad(de)),1.],0)
 t=gaussian_filter(v,.68)
 a=map_coordinates(t,xy.T[::-1],order=1,cval=0.).reshape(77,77)
 x,y=fix(a)
 if not np.isfinite(x+y):return None
 return map_coordinates(a,[j+y,i+x],order=3,cval=0.)
def prep(p,log=False):
 a,b=rows.loc[p.tag],rows.loc[p.next]
 x,w=patch(a);y,u=patch(b)
 ca,cb=centers(x),centers(y)
 P,Q,V=np.linalg.svd(w.pixel_scale_matrix)
 C=(P@V)*np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))
 result=[]
 for i,(l,m,h) in enumerate(ca):
  ra,de=w.all_pix2world([[l,m]],0)[0]
  l2,m2=u.all_world2pix([[ra,de]],0)[0]
  if len(cb)==0:continue
  ds=np.linalg.norm(cb[:,:2]-[l2,m2],axis=1)
  if ds.min()>3.5:continue
  l2,m2,bh=cb[ds.argmin()]
  q1=stamps(x,w,ra,de,C);q2=stamps(y,u,ra,de,C)
  if q1 is None or q2 is None:continue
  if any(np.hypot(l-d['x'],m-d['y'])<12 for d in result):continue
  tag=p.tag+'-'+p.next
  info=dict(pair=tag,dt=p.dt,ra=ra,de=de,x=l,y=m,x2=l2,y2=m2,peak=h,peak2=bh,idx=i)
  result.append(info)
  np.savez_compressed(Path('proof')/(tag+'-'+str(i)+'.npz'),a=q1,b=q2)
 return result
if __name__=='__main__':
 rows=pd.read_csv('ordered.csv');rows['t']=rows.v+'-'+rows.d;rows=rows.set_index('t')
 Path('proof').mkdir(exist_ok=True)
 q=pd.read_csv('paired-b.csv')
 train=sys.argv[1]=='train';out=[]
 for r in q[q.train==train].itertuples():
  try:out+=prep(r)
  except Exception as e:print(r.tag,type(e).__name__,str(e)[:96])
 d=pd.DataFrame(out);d.to_csv(sys.argv[1]+'-stars.csv',index=False)
 print(len(d))
 if train:print(d.nlargest(9,'peak').round(4).to_string(index=False)[:1100])
