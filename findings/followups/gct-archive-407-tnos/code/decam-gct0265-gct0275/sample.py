"""Compare fixed positions and derive local centroids from DECam and reference images."""
from pathlib import Path
import json,hashlib,io
import numpy as np,pandas as pd
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.optimize import least_squares
from astropy.io import fits
from astropy.wcs import WCS
def measure(im,center,D,seeing):
 im=im.astype(float);im[~np.isfinite(im)]=np.nanmedian(im)
 s=seeing/2.355
 v=gaussian_filter(im,s)-gaussian_filter(im,3*s)
 a=np.mgrid[-4:5,-4:5].reshape(2,-1).T*4
 offs=np.vstack([[0,0],a[np.linalg.norm(a,axis=1)>0]])
 z=map_coordinates(v,(offs@D+center).T[::-1],order=1,cval=np.nan)
 med=np.nanmedian(z[1:]);mad=1.4826*np.nanmedian(abs(z[1:]-med))
 if not mad>0 or not np.isfinite(z[0]):raise ValueError('mask')
 z=(z-med)/mad
 i,j=np.rint(center).astype(int)
 cut=im[j-10:j+11,i-10:i+11].copy()
 y,x=np.mgrid[-10:11,-10:11];cut-=np.median(cut);sd=1.4826*np.median(abs(cut))
 def cost(t):
  amp,cx,cy,w,h,b=t
  return ((amp*np.exp(-.5*(((x-cx)/w)**2+((y-cy)/h)**2))+b-cut)/sd).flatten()
 t=least_squares(cost,[3*sd,center[0]-i,center[1]-j,s,s,0],bounds=([0,-5,-5,.5*s,.5*s,-5*sd],[np.inf,5,5,2*s,2*s,5*sd]),loss='soft_l1')
 e,n=np.linalg.solve(D.T,[i+t.x[1]-center[0],j+t.x[2]-center[1]])
 # Resample a sky-aligned square with east to the left. Only for display.
 gy,gx=np.mgrid[-60:61,-60:61];pix=-np.stack([gx,gy],axis=-1)@D*.22+center
 stamp=map_coordinates(gaussian_filter(im,1.15),pix.transpose(2,0,1)[::-1],order=1,cval=np.nan)
 stamp-=np.nanmedian(stamp);stamp/=1.4826*np.nanmedian(abs(stamp))
 return dict(score=z[0],better=(z[1:]>=z[0]).sum(),n=np.isfinite(z[1:]).sum(),east=e,north=n,offset=np.hypot(e,n),fwhm=seeing,wx=t.x[3]*2.355,wy=t.x[4]*2.355),z,stamp
def run():
 rows=[];grids=[];shows=[]
 def record(r,src,band,uri,sha,img,cen,D,width,ident):
  h,g,p=measure(img,cen,D,width)
  ra=r.ra+h['east']/3600/np.cos(np.radians(r.de));de=r.de+h['north']/3600
  rows.append(dict(obj=r.obj,date=r.date,key=ident,src=src,band=band,mjd=r.mjd if src=='DECam' else np.nan,**h,ra_fit=ra,de_fit=de,url=uri,sha256=sha))
  grids.append(g);shows.append(p.flatten())
 d=pd.read_csv('exposures.csv')
 for r in d.itertuples():
  f=Path('tiles')/(r.obj+'-'+r.key+'.npz')
  if not f.exists():continue
  with np.load(f) as a:
   m=json.loads(str(a['meta']))
   record(r,'DECam',r.band,m['uri'],m['sha256'],a['cut'],a['center'],a['D'],m['fwhm'],r.key)
 for item in sorted(map(json.loads,Path('sources.txt').read_text().splitlines()),key=lambda a:a['file']):
  k=item['file'];f=Path(k);r=d[(d.obj==k[:7])&(d.date==k[8:18])].iloc[0]
  assert hashlib.sha256(f.read_bytes()).hexdigest()==item['sha']
  group=d[(d.obj==k[:7])&(d.date==k[8:18])]
  # Project at each exposure's exact predicted coordinates, including the October pair.
  with fits.open(f,memmap=False) as h:
   for index,r in enumerate(group.itertuples()):
    suffix='-'+r.key
    w=WCS(h[-1].header,naxis=2);p=[r.ra,r.de]
    x,y=w.all_world2pix([p],0)[0];i,j=round(x),round(y)
    D=w.all_world2pix(p+np.eye(2)/[3600*np.cos(np.radians(r.de)),3600],0)-[x,y]
    if 'ls-' in k:
     for b,im in zip('grz',h[0].data):
      if not np.nanstd(im)>0:print('masked',k,b);continue
      record(r,k[19:-5],b,item['url'],item['sha'],im,[x,y],D,4.5,k+'-'+b+suffix)
    else:
     assert i>=100 and j>=100
     im=h[-1].section[j-100:j+101,i-100:i+101].astype(float)
     if np.isfinite(im[98:103,98:103]).sum()<23:print('masked',k);continue
     record(r,'PS1',k[19],item['url'],item['sha'],im,[x-i+100,y-j+100],D,4.5,k+suffix)
 q=pd.DataFrame(rows);q.to_csv('measurements.csv',index=False)
 pd.DataFrame(grids).to_csv('controls.csv',index=False,header=False)
 export(q,np.array(shows).reshape(-1,121,121))
 print(q[['key','score','better','n','east','north','offset','fwhm','wx','wy']].round(2).to_string(index=False))
def export(q,v):
 for j,(day,band) in enumerate([('2021-04-16','i'),('2024-03-01','i'),('2023-01-11','r')]):
  w=q[q.date==day]
  science=w[(w.src=='DECam')&(w.band==band)].index[0]
  ids=[science,w[(w.src=='PS1')&(w.band==band)&w.key.str.endswith(q.key.iloc[science])].index[0]]
  np.savetxt(f'panel-{j}.csv',v[ids].reshape(242,121),fmt='%.3f',delimiter=',')
if __name__=='__main__':run()
