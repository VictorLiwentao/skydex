from sloan import *
from scipy.ndimage import map_coordinates,gaussian_filter
import sys
def coordinates(a):
 for target,v in a.groupby('target'):
  n=next(k for k in targets if targets[k]==target)
  z,T=init(n);d=rows(n)
  for season,g in v.groupby('drop'):
   fitd=d[~d.date.str.startswith(str(season))] if season>0 else d
   x,C,chi=fit(fitd,z,T)
   a.loc[g.index,['pra','pde']]=predict(x,T,g.time.values)
   if season>0:a.loc[g.index,['jra','jde']]=predict(np.load('state.npz')[target+'_joint'],T,g.time.values)
 return a
def center(r):
 with fits.open(trans(r.run)[1]) as hd:
  q=extract(hd,r.run,r.cam,r.band,r.field)
  x,y=inverse(q,r.pra,r.pde)
  x1,y1=inverse(q,r.pra+1/3600,r.pde)
  x2,y2=inverse(q,r.pra,r.pde+1/3600)
  return x,y,np.array([[x1-x,y1-y],[x2-x,y2-y]])
def score(im,x,y):
 # The same 32x32 grid in pixels on each visit. Wrap its indices at a detector edge.
 a,b=np.mgrid[-16:16,-16:16].reshape(2,-1)
 off=np.c_[a,b]*10
 off=np.vstack([[0,0],off[(a!=0)|(b!=0)]])
 p=off+[x,y]
 p += (p<11)*320-(p>[2036,1477])*320
 i,j=np.rint(p).astype(int).T
 xx,yy=np.meshgrid(np.arange(-9,10),np.arange(-9,10))
 rr=(xx-(x-round(x)))**2+(yy-(y-round(y)))**2
 w=np.exp(-rr/8); w=w-(rr>36)*w.sum()/np.sum(rr>36)
 f=np.einsum('ijk,jk->i',im[j[:,None,None]+yy,i[:,None,None]+xx],w)
 med=np.median(f[1:]);rms=1.4826*np.median(abs(f[1:]-med))
 return (f-med)/rms,med,rms
def summary(d,q):
 z=[]
 for (target,sample),v in d.groupby(['target','sample']):
  for bands in ['ri','r','i','g','uzg','rig','riuzg']:
   f=v[v.band.isin(list(bands))]
   if len(f)==0:continue
   a=np.clip(q[f.index],-4,4)
   u=a.sum(0)/np.sqrt(len(f));c=u[1:];m=np.median(c);s=1.4826*np.median(abs(c-m))
   w=(u-m)/s
   z.append(dict(target=target,sample=sample,bands=bands,frames=len(f),runs=f.run.nunique(),positive=int((pd.Series(a[:,0]).groupby(f.run.values).sum()>0).sum()),raw=u[0],score=w[0],beat=int(np.sum(abs(w[1:])>=abs(w[0]))),best=abs(w[1:]).max()))
 return pd.DataFrame(z)
def main(mode):
 a=pd.read_csv('frames.csv' if mode=='orig' else 'extra.csv')
 a['sample']=mode
 a['drop']=Time(a.time.to_numpy(),format='mjd').datetime.astype(object)
 a['drop']=a['drop'].map(lambda u:u.year) if mode=='orig' else 0
 a=coordinates(a)
 a.to_csv(mode+'-pred.csv',index=False)
 stamps=[];values=[];out=[]
 for r in a.itertuples():
  url,path=urlrow(r)
  if not Path(path).exists():continue
  x,y,D=center(r)
  if min(x,y,2047-x,1488-y)<15:continue
  with fits.open(path) as h:
   im=h[0].data.astype(float)
   q,med,rms=score(im,x,y)
   # north up, east left
   gx,gy=np.meshgrid(np.arange(-40,41),np.arange(-40,41))
   pix=([-1,-1]*np.stack([gx,gy],axis=-1))@D*.396+[x,y]
   img=map_coordinates(im,pix.transpose(2,0,1)[::-1],order=1,mode='constant',cval=np.nan)
   stamps.append(img);values.append(q)
   out.append(dict(target=r.target,sample=mode,track=r.track,run=r.run,cam=r.cam,field=r.field,band=r.band,time=r.time,pra=r.pra,pde=r.pde,x=x,y=y,score=q[0],offset=med,noise=rms,frac=(q[1:]>=q[0]).mean(),url=url))
 d=pd.DataFrame(out);q=np.array(values)
 d.to_csv(mode+'-image.csv',index=False)
 np.savetxt(mode+'-grid.csv',q,fmt='%.7g',delimiter=',')
 np.save(mode+'-stamps.npy',stamps)
 print(d.pivot_table(index=['target','run'],columns='band',values='score').round(2).to_string()[:1000])
 s=summary(d,q);s.to_csv(mode+'-summary.csv',index=False);print(s[s.bands.isin(['ri','rig','g'])].round(2).to_string(index=False))
if __name__=='__main__':main(sys.argv[1])
