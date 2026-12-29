from solar import *
from astropy.wcs import WCS
from astropy.io import fits
from scipy.ndimage import map_coordinates,gaussian_filter
import json,warnings
warnings.filterwarnings('ignore')
s=np.load('state.npz')
a=pd.read_csv('ps/attempted.csv')
rows=[]
for r in a.itertuples(index=False):
 f=Path('ps/warps')/(r.shortname+'.npz')
 if f.exists():
  try:
   with np.load(f) as q:rows.append(dict(**r._asdict(),**json.loads(str(q['row']))))
  except:pass
d=pd.DataFrame(rows)
for name,v in d.groupby('target'):
 t,o,_,ok=sky(v.mid.values,['F51']*len(v));assert ok.all()
 m=Motion(s[name+'_T'].item(),t,o,step=2.)
 for lab in ['joint','prior']:
  d.loc[v.index,[lab+'ra',lab+'de']]=np.stack(ang(m.path(s[name+'_'+lab])),1)
d['date']=Time(d.mid.to_numpy(),format='mjd').iso.astype(str);d.date=d.date.str[:10]
d.to_csv('ps/available.csv',index=False)
grid=np.mgrid[-10:11,-10:11].reshape(2,-1).T*3.
grid=np.vstack([[0.,0.],grid[norm(grid)>0]])
out=[];scores=[];stamps=[]
for v in d.itertuples():
 with np.load('ps/warps/'+v.shortname+'.npz') as f:
  a=f['stamp'].astype(float);w=WCS(fits.Header.fromstring(str(f['hdr'])))
  p=np.vstack([np.array([getattr(v,lab+'ra'),getattr(v,lab+'de')])+grid/np.array([np.cos(np.radians(v.ptd))*3600,3600]) for lab in ['joint','prior']])
  pix=w.all_world2pix(p,0)-[v.i0,v.j0]
  if not np.all(np.isfinite(pix)) or a.size<100:continue
  ix,iy=np.rint(pix[0]).astype(int)
  if min(ix,iy,a.shape[1]-ix,a.shape[0]-iy)<40:continue
  a=a[max(0,iy-178):iy+179,max(0,ix-178):ix+179];pix-=[max(0,ix-178),max(0,iy-178)]
  good=np.isfinite(a)
  if not good.any():continue
  arr=np.where(good,a-np.nanmedian(a),0.)
  gauss=lambda a,s:map_coordinates(gaussian_filter(a,s),pix.T[::-1],order=1,cval=np.nan)
  g,h=gauss(good*1.,2),gauss(good*1.,6)
  u=gauss(arr,2)/g-gauss(arr,6)/h
  u[(g<.97)|(h<.84)]=np.nan
  u=u.reshape(2,-1)
  mask=np.isfinite(u).all(0)
  if not mask[0] or mask.sum()<240:continue
  u[:,~mask]=np.nan
  med=np.nanmedian(u[:,1:],1)[:,None]
  sig=1.4826*np.nanmedian(abs(u[:,1:]-med),1)[:,None]
  if sig.min()<=0:continue
  z=(u-med)/sig
  scores.append(z)
  st=np.mgrid[-36:37,-36:37].astype(float)
  stamps.append(map_coordinates(a,st+pix[0,::-1,None,None],order=1,cval=np.nan))
  out.append(dict(target=v.target,file=v.shortname,url='https://ps1images.stsci.edu'+v.filename,date=v.date,mjd=v.mid,sha=v.sha,band=v.filter,joint=z[0,0],prior=z[1,0],shift=norm(pix[0]-pix[len(grid)])*.25,controls=mask.sum()-1))
p=pd.DataFrame(out);scores=np.array(scores)
p.to_csv('ps/result.csv',index=False)
np.save('ps/grid.npy',scores);np.save('ps/stamps.npy',stamps)
res=[]
for n,q in p.groupby('target'):
 for title,v in [('all',q),('ri',q[q.band.isin(['r','i'])]),('g',q[q.band=='g'])]:
  if not len(v):continue
  for j,k in enumerate(['joint','prior']):
   y=pd.DataFrame(np.clip(scores[v.index,j,:],-4,4)).groupby(v.date.values).mean().to_numpy()
   m=np.nanmean(y,axis=0)
   m[np.isfinite(y).sum(0)<len(y)*.72]=np.nan
   c=m[1:];z=(m-np.nanmedian(c))/(1.4826*np.nanmedian(abs(c-np.nanmedian(c))))
   res.append([n,title,k,len(v),len(y),sum(y[:,0]>0),z[0],np.nanmax(abs(z[1:])),sum(abs(z[1:])>=abs(z[0])),np.isfinite(z[1:]).sum()])
q=pd.DataFrame(res,columns='target sample fit n dates positive score max beat controls'.split())
print(q[q['sample']=='all'].round(2).to_string(index=False))
q.to_csv('ps/summary.csv',index=False)
