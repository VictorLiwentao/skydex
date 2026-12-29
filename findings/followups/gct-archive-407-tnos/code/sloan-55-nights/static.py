from measure import *
def grid(x,y):
 a,b=np.mgrid[-16:16,-16:16].reshape(2,-1)
 off=np.c_[a,b]*10
 p=np.vstack([[0,0],off[(a!=0)|(b!=0)]])+[x,y]
 p+=(p<11)*320-(p>[2036,1477])*320
 return p-[x,y]
def at(im,p):
 i,j=np.rint(p).astype(int).T
 ok=(i>10)&(j>10)&(i<2037)&(j<1478)
 x,y=p[ok].T;i=i[ok];j=j[ok]
 xx,yy=np.meshgrid(np.arange(-9,10),np.arange(-9,10))
 rr=(xx+(i-x)[:,None,None])**2+(yy+(j-y)[:,None,None])**2
 w=np.exp(-rr/8); w=w-(rr>36)*(w.sum((1,2))/(rr>36).sum((1,2)))[:,None,None]
 f=(im[j[:,None,None]+yy,i[:,None,None]+xx]*w).sum((1,2))
 out=np.full(len(p),np.nan);med=np.median(f[1:]);rms=1.4826*np.median(abs(f[1:]-med));out[ok]=(f-med)/rms
 return out
def refs():
 d=pd.concat([pd.read_csv(g+'-image.csv') for g in ('orig','other')],ignore_index=True)
 d=d[d.band.isin(['r','i'])].copy()
 d['id']=d.target+'-'+d.run.astype(str)+'-'+d.band
 d=d.set_index('id')
 dd={}
 for v in d.itertuples():
  x,y,D=center(v)
  dd[v.Index]=grid(x,y)@np.linalg.inv(D)
 r=pd.read_csv('references.csv')
 r['url']=[urlrow(v)[0] for v in r.itertuples()]
 z=np.full((len(r),1024),np.nan);stamp=np.full((len(r),81,81),np.nan,dtype='f4')
 for url,g in r.groupby('url'):
  file=Path('sdss')/url.split('/')[-1]
  if not file.exists():continue
  with fits.open(file) as hd:im=hd[0].data.astype(float)
  for v in g.itertuples():
   x,y,D=center(v)
   z[v.Index]=at(im,(dd[v.id]@D)+[x,y])
   gx,gy=np.meshgrid(np.arange(-40,41),np.arange(-40,41))
   pix=(-np.stack([gx,gy],axis=-1))@D*.396+[x,y]
   stamp[v.Index]=map_coordinates(im,pix.transpose(2,0,1)[::-1],order=1,mode='constant',cval=np.nan)
 r['score']=z[:,0]
 r.to_csv('ref-image.csv',index=False)
 np.save('ref-stamps.npy',stamp)
 np.save('ref-grid.npy',z)
 print('missing',r.score.isna().sum())
def evaluate():
 r=pd.read_csv('ref-image.csv')
 z=np.load('ref-grid.npy')
 a=pd.concat([pd.read_csv(g+'-image.csv') for g in ('orig','other')],ignore_index=True)
 q=np.vstack([np.loadtxt(g+'-grid.csv',delimiter=',') for g in ('orig','other')])
 a=a[a.band.isin(['r','i'])].copy()
 q=q[a.index];a=a.reset_index(drop=True)
 a['id']=a.target+'-'+a.run.astype(str)+'-'+a.band
 base=np.full_like(q,np.nan);stamps=np.load('ref-stamps.npy');st=np.full((len(a),81,81),np.nan)
 for i,k in enumerate(a.id):
  idx=r.index[r.id==k]
  if not len(idx):continue
  base[i]=np.nanmedian(z[idx],axis=0)
  st[i]=np.nanmedian(stamps[idx],axis=0)
 a['sky']=base[:,0];a['diff']=a.score-a.sky
 a['date']=Time(a.time.values,format='mjd').iso.astype(str);a.date=a.date.str[:10]
 a.to_csv('paired.csv',index=False)
 np.save('off.npy',st)
 np.save('both.npy',np.stack([q,base]))
 print(a.groupby(['target','sample']).sky.agg(['size','count','median','max']).round(2))
 valid=np.isfinite(base[:,0])
 print('blank counts',valid.sum(),len(a))
 print(a[a.sky>3][['target','run','band','score','sky','diff']].round(2).to_string(index=False)[:700])
 for key,data in [('diff',q-base),('sky',base),('direct',q)]:
  b=[]
  for (target,sample),u in a[valid].groupby(['target','sample']):
   for g in [u]+[j for _,j in u.groupby(u.date.str[:4])]:
    v=np.clip(data[g.index],-4,4)
    t=np.nanmean(v,axis=0)
    t[np.isfinite(v).sum(0)<.8*len(g)]=np.nan
    c=t[1:];m=np.nanmedian(c);s=1.4826*np.nanmedian(abs(c-m))
    w=(t-m)/s
    b.append([target,sample,'all' if len(g)==len(u) else g.date.iloc[0][:4],len(g),g.run.nunique(),int((pd.Series(v[:,0]).groupby(g.run.values).sum()>0).sum()),w[0],np.nanmax(abs(w[1:])),sum(abs(w[1:])>=abs(w[0])),np.isfinite(w[1:]).sum()])
  out=pd.DataFrame(b,columns='target sample year frames runs positive score maximum beat controls'.split()).drop_duplicates()
  out.to_csv(key+'-results.csv',index=False)
  print(key,out[out.year=='all'].round(2).to_string(index=False))
if __name__=='__main__':
 refs();evaluate()
