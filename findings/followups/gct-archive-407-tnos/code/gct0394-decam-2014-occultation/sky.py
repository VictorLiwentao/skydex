"""Build sky-registered mean images of both nights. No shift to center the moving object."""
from from_images import *
from scipy.ndimage import map_coordinates
def build():
 d=pd.read_csv('2014i.csv');m=pd.read_csv('late.csv').iloc[:2]
 y,x=np.mgrid[-190:191,-190:191]
 scale=np.array([np.cos(np.deg2rad(m.dec.mean()))*3600.,3600.]);cen=np.array([m.ra.mean(),m.dec.mean()])
 pp=cen+np.stack([-x,y],axis=-1)*.263/scale
 loc=(m[['ra','dec']].to_numpy()-cen)*scale*[-1.,1.]
 dates=[]
 for key,t in d.groupby('date'):
  images=[]
  for r in t.itertuples():
   ref=Path('cache')/(r.ref+'-'+str(r.refhdu)+'.fits')
   with fitsio.FITS(str(ref)) as f,fitsio.FITS(str(get(r))) as g:
    diff0,s,tpl,w,kernel,meta=diff(f,g,1,idx=1)
   xx,yy=w.all_world2pix(pp.reshape(-1,2),0).T
   z=map_coordinates(diff0,[yy,xx],order=1,cval=np.nan).reshape(x.shape)
   v=map_coordinates(tpl,[yy,xx],order=1,cval=0).reshape(x.shape)
   z[v==0]=np.nan
   images.append(z/mad(z))
  a=np.nanmean(np.stack(images),axis=0);a=a/mad(a)
  dates.append(a)
  print(key,'coverage',np.isfinite(a).mean(),'peak at fitted region',np.nanmax(a[(np.hypot(x*.263-loc[len(dates)-1,0],y*.263-loc[len(dates)-1,1])<1.5)]))
 np.savez_compressed('twonights.npz',im=dates,loc=loc)
if __name__=='__main__':build()
