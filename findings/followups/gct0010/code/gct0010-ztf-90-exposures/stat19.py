"""Held-out images. Raw signed center and shifted-track score plus time perturbations."""
from survey import *
import warnings
from scipy.ndimage import gaussian_filter,maximum_filter
from astropy.wcs import WCS
from astropy.io import fits
from pathlib import Path
warnings.filterwarnings('ignore')
u,v=np.mgrid[-10:11,-10:11]*4.5
good=np.hypot(u,v)>6.
grid=np.r_[[[0.,0.]],np.stack([u[good],v[good]],1)]
dy,dx=np.mgrid[-32:33,-32:33]*.4
fine=np.stack([-dx,dy],axis=2).reshape(-1,2)
def score(z,frac=.8):
 c=np.isfinite(z).sum(0)
 h=np.nansum(np.clip(z,-3.5,3.5),axis=0)/np.sqrt(np.maximum(1,c))
 return np.where(c>=frac*len(z),h,np.nan)
def run(prefix='S',sample='plan.csv',folder='ztf',filetag=''):
 d=pd.read_csv(sample).sort_values('mjd')
 assert len(d)==d.filefracday.nunique()
 if sample=='plan.csv':assert not d.filefracday.isin(pd.read_csv('used.csv').filefracday).any()
 b,t0,cc=load('nsc')
 t=d.mjd.values
 other=np.stack(ang(Motion(t0,*sky(t,['I41']*len(t))[:2],step=3).path(b)),1)
 tvalues=np.stack([np.stack(predict(t+n),1) for n in (-1,-.24,.24,1)]+[other],1)
 obs=[];stamps=[];scores=[];errors=[]
 for i,r in enumerate(d.itertuples()):
  p=Path(folder)/(prefix+str(r.filefracday)+'.fits')
  if not p.exists():continue
  with fits.open(p) as h:
   z=next(m for m in h if m.data is not None)
   w=WCS(z.header)
   a=z.data.astype(float)
   if prefix=='D':
    bad=~np.isfinite(a)|(abs(a)>1e5)
    if bad.mean()>.1:continue
    im=gaussian_filter(np.where(bad,0,a),float(z.header.get('SEEING',r.seeing))/2.355)
    im[maximum_filter(bad,size=9)]=np.nan
   else:
    med=np.nanmedian(a);mad=np.nanmedian(abs(a-med))*1.4826
    s=r.seeing/2.355
    im=np.clip((a-med)/mad,-5,5)
    im=gaussian_filter(im,s)-gaussian_filter(im,3*s)
   loc=np.array([r.pta,r.ptd]);fac=np.array([np.cos(np.deg2rad(r.ptd)),1])*3600
   co=w.all_world2pix(np.vstack([loc+grid/fac,loc+fine/fac,tvalues[i]]),0)
   val=map_coordinates(im,co.T[::-1],order=1,cval=np.nan)
   g=val[:len(grid)]
   if not np.isfinite(g[0]) or np.isfinite(g).mean()<.8:continue
   center=np.nanmedian(g[1:]);scale=np.nanmedian(abs(g[1:]-center))*1.4826
   if not scale>0:continue
   vals=(val-center)/scale
   obs.append(dict(date=r.date,frame=r.filefracday,band=r.filtercode,fresh=r.fresh,score=vals[0],x=co[0,0],y=co[0,1],mjd=r.mjd))
   scores.append(vals[:len(grid)]);stamps.append(vals[len(grid):-5].reshape(dx.shape));errors.append(vals[-5:])
 if not obs:return
 q=pd.DataFrame(obs);a=np.stack(scores);st=np.stack(stamps);alt=np.stack(errors)
 key=filetag+prefix
 q.to_csv(key+'-used.csv',index=False)
 np.savetxt(key+'-responses.csv',np.c_[a,alt],delimiter=',',fmt='%.9g')
 np.savez_compressed(key+'-stamps.npz',cube=st)
 assert len(grid)==437
 out=[]
 for band in ['zg','zr','zi']:
  use=(q.band==band).values
  if not use.any():continue
  for tag,mask in [('all',use),('new_dates',use&q.fresh.values),('same_dates',use&~q.fresh.values),('odd',use&((np.cumsum(use)%2)==1)),('even',use&((np.cumsum(use)%2)==0))]:
   if not mask.any() or (tag=='new_dates' and np.array_equal(mask,use)):continue
   n=int(mask.sum())
   h=score(a[mask]);ctr=h[1:];obs0=h[0]
   beat=int(np.sum(abs(ctr)>=abs(obs0)));pos=int((a[mask,0]>0).sum())
   stack=score(st[mask]);yy,xx=np.unravel_index(np.nanargmax(stack),stack.shape)
   test=score(alt[mask])
   out.append(dict(band=band,sample=tag,n=n,positive=pos,score=obs0,maxctrl=np.nanmax(abs(ctr)),nctrl=int(np.isfinite(ctr).sum()),beats=beat,passed=(n>=8 and pos>=.70*n and obs0>5 and beat==0),east=-dx[yy,xx],north=dy[yy,xx],peak=stack[yy,xx],early=test[0],minus6=test[1],plus6=test[2],late=test[3],old=test[4]))
 res=pd.DataFrame(out);res.to_csv(key+'-summary.csv',index=False)
 print(key,res.round(2).to_string(index=False),flush=True)
if __name__=='__main__':
 import sys
 for pref in sys.argv[1:] or ['S','D']:run(pref)
