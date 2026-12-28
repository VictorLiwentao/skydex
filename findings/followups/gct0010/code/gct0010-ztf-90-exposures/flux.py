"""Approximate linear flux diagnostic on the science frames with local background and injected PSFs."""
import os,warnings
import numpy as np,pandas as pd
from pathlib import Path
from astropy.io import fits
from astropy.wcs import WCS
from stat19 import grid
warnings.filterwarnings('ignore')
def one(h,r,kind):
 w=WCS(h.header)
 sky=np.asarray(h.data,dtype=float)
 zp=h.header['MAGZP'];scale=10**(.4*(22.5-zp))
 fwhm=h.header['SEEING'];s=fwhm/2.355
 x,y=w.all_world2pix(np.array([r.pta,r.ptd])+grid/[np.cos(np.deg2rad(r.ptd))*3600,3600],0).T
 y0,x0=np.mgrid[-9:10,-9:10];i=np.rint(x).astype(int)[:,None,None]+x0;j=np.rint(y).astype(int)[:,None,None]+y0
 rr=(i-x[:,None,None])**2+(j-y[:,None,None])**2
 if i.min()<0 or j.min()<0 or i.max()>=sky.shape[1] or j.max()>=sky.shape[0]:raise ValueError('edge')
 a=sky[j,i]*scale
 if kind=='Gaussian':psf=np.exp(-.5*rr/s**2)/(2*np.pi*s**2)
 else:
  beta=3.5;alpha=fwhm/2./np.sqrt(2**(1./beta)-1.)
  psf=(beta-1)/(np.pi*alpha**2)*(1+rr/alpha**2)**(-beta)
 weights=psf-psf.mean((1,2),keepdims=True)
 den=(weights*psf).sum((1,2))
 raw=(a*weights).sum((1,2))/den
 med=np.nanmedian(raw[1:])
 mad=np.nanmedian(abs(raw[1:]-med))*1.4826
 mag={'zg':23.,'zr':22.3,'zi':22.2}[r.filtercode]
 inject=10**(.4*(22.5-mag))
 test=((a+inject*psf)*weights).sum((1,2))/den
 return np.stack([raw-med,test-med]),mad
def calc():
 rng=np.random.default_rng(619)
 new=pd.concat([pd.read_csv(f) for f in ['planA.csv','stageB.csv']]).sort_values('mjd')
 old=pd.DataFrame()

 results=[]
 for kind in ['Gaussian','Moffat']:
  for name,q,base in [('new',new,Path('ztf'))]:
   for (band,year),v in q.groupby(['filtercode',q.date.str[:4]]):
    values=[];noise=[]
    for r in v.itertuples():
     with fits.open(base/f'S{r.filefracday}.fits') as h:
      y,s=one(h[0],r,kind)
      values.append(y);noise.append(s)
    z=np.array(values);noise=np.array(noise)
    w=np.minimum(noise**-2,np.median(noise**-2)*3.)
    z=np.clip(z/noise[:,None,None],-3.5,3.5)*noise[:,None,None]
    a=np.average(z,axis=0,weights=w)
    target=a[0,0]
    ctrl=a[0,1:]
    expected=10**(.4*(22.5-{'zg':23.,'zr':22.3,'zi':22.2}[band]))
    injected=np.median(a[1,1:]-a[0,1:])
    scores=pd.DataFrame(dict(num=z[:,0,0]*w,den=w,day=v.date.values)).groupby('day').sum().values
    n=len(scores)
    sim=scores[rng.integers(n,size=(4000,n))].sum(1)
    lo,hi=np.percentile(sim[:,0]/sim[:,1],[16,84])
    results.append(dict(model=kind,data=name,year=year,band=band,N=len(v),days=n,flux=target,lo=lo,hi=hi,mag=22.5-2.5*np.log10(target),ctrl_sd=np.std(ctrl),worst=max(abs(ctrl)),beat=sum(abs(ctrl)>=abs(target)),injection=expected,recovered=injected))
 d=pd.DataFrame(results);d.to_csv('new-flux.csv',index=False)
 print(d.round(3).to_string(index=False))
if __name__=='__main__':calc()
