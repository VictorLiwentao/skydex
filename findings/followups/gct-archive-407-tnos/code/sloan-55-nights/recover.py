from measure import *
def geometry(target,a):
 n=next(k for k in targets if targets[k]==target)
 s0,T=init(n)
 d=rows(n);prior=d[d.origin=='training']
 z,C,_=fit(prior,s0,T)
 tt,ob,_,_=sky(a.time.values,['705']*len(a))
 m=Motion(T,tt,ob,step=2.)
 u=m.path(z)
 r,b=ang(u)
 e=np.stack(axes(r,b)[1:],axis=2)
 c=np.linalg.cholesky(C).T
 h=np.stack([.5*(m.path(z+k)-m.path(z-k)) for k in c],axis=1)*sec@e
 i=np.argmin(abs(a.time.values-54000))
 U,S,V=np.linalg.svd(h[i],full_matrices=False)
 H=np.einsum('ni,mnk->mik',U,h)
 dom=np.arange(-int(np.ceil(S[0]*3.5/.24)),int(np.ceil(S[0]*3.5/.24))+1)*.24
 sub=np.arange(-max(3,int(np.ceil(S[1]*3/.24))),max(3,int(np.ceil(S[1]*3/.24)))+1)*.24
 grid=np.stack(np.meshgrid(dom,sub),2).reshape(-1,2)/S
 return r,b,z,c,U,H,m,e,S,grid
def process(target,a):
 r,b,z,c,U,H,m,e,S,grid=geometry(target,a)
 print(target,S,len(grid),flush=True)
 a=a.reset_index(drop=True)
 a['year']=[q.year for q in Time(a.time.values,format='mjd').datetime]
 a['pra']=r;a['pde']=b
 imgs=[];stats=[];maps=[]
 v0=m.path(z)
 for j,v in enumerate(a.itertuples()):
  x,y,D=center(v)
  with fits.open(urlrow(v)[1]) as h:im=h[0].data.astype(float)
  i0,j0=max(0,int(x)-213),max(0,int(y)-213)
  co=im[j0:int(y)+214,i0:int(x)+214].copy()
  sm=gaussian_filter(co,2.)-gaussian_filter(co,6.)
  med=np.median(sm);sd=1.4826*np.median(abs(sm-med))
  sm=(sm-med)/sd
  loc=np.array([x-i0,y-j0])
  def sample(offset):
   return map_coordinates(sm,(offset@D+loc).T[::-1],order=1,cval=np.nan)
  stats.append(sample(grid@H[j]))
  imgs.append((sm,loc,D))
 a['mode_response']=np.array(stats)[:,np.argmin(norm(grid))]
 data=np.array(stats)
 out=[]
 for year in (2005,2006,2007):
  sel=a.year.values==year
  vals=np.clip(data[sel],-3.,3.)
  avg=np.nanmean(vals,axis=0)
  avg[np.isfinite(vals).sum(0)<np.ceil(.9*len(vals))]=-np.inf
  g=grid[np.argmax(avg)]
  zz=z+g@U.T@c
  vv=m.path(zz)
  off=np.einsum('ij,ijk->ik',vv-v0,e)*sec
  joint=np.stack(axes(*ang(vv))[0],axis=0)
  dif=norm(joint-axes(a.savedra.values,a.savedde.values)[0])*sec
  xy=np.mgrid[-12:13,-12:13].reshape(2,-1).T*4.
  xy=np.vstack([[0.,0.],xy[norm(xy)>0]])
  q=[]
  for (sm,loc,D),w in zip(imgs,off):
   p=(xy+w)@D+loc
   q.append(map_coordinates(sm,p.T[::-1],order=1,cval=np.nan))
  q=np.array(q)
  for yr in [2005,2006,2007,0]:
   test=a.year.values==yr if yr else ~sel
   m1=np.clip(q[test],-3,3);u=np.nanmean(m1,axis=0);u[np.isfinite(m1).sum(0)<len(m1)*.85]=np.nan
   ctr=np.nanmedian(u[1:]);sc=1.4826*np.nanmedian(abs(u[1:]-ctr));v=(u-ctr)/sc
   out.append([target,year,yr or 'other',g[0],g[1],len(m1),np.median(dif[test]),np.max(dif[test]),v[0],np.nanmax(abs(v[1:])),sum(abs(v[1:])>=abs(v[0])),np.isfinite(v[1:]).sum()])
  a['score'+str(year)]=q[:,0];a['offset'+str(year)]=dif
 a.to_csv(target+'-independent.csv',index=False)
 return out
if __name__=='__main__':
 a=pd.read_csv('other-image.csv').rename(columns={'pra':'savedra','pde':'savedde'})
 res=[]
 for target in ['GCT0290','GCT0275','FMG1007']:
  if target=='FMG1007':continue
  res+=process(target,a[a.target==target])
 b=pd.DataFrame(res,columns='target seed test mode1 mode2 frames median_offset max_offset score max_control beat total'.split())
 b.to_csv('independent.csv',index=False);print(b.round(3).to_string(index=False))
