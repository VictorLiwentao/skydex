"""Conditional Gaussian forecasts. Fixed nominal path with no new observations."""
from screen import *
import itertools
stars=pd.read_csv('ranking.csv',dtype={'id':str})
windows=pd.read_csv('windows.csv',dtype={'site':str})
w=windows[windows.site=='W84'].copy().reset_index(drop=True)
w['mjd']=Time(w.utc.to_numpy(dtype=str),format="isot").mjd
def derivatives(name):
 z,T,C=load(name)
 t,o,_,ok=sky(w.mjd.values,w.site)
 model=Motion(T,t,o,step=2.);u=model.path(z);b,e,n=axes(*ang(u))
 dev=np.stack([.5*(model.path(z+k)-model.path(z-k)) for k in np.linalg.cholesky(C).T],axis=1)*sec
 return np.swapaxes(dev@np.stack([e,n],axis=2),1,2)
out=[]
for name in ['joint','inflated','ground']:
 a=derivatives(name)
 epochs=stars.mjd.values
 V=geocentric(name,np.r_[epochs,epochs-.001,epochs+.001])
 v,vm,vp=np.split(V,3)
 tangent=np.stack(axes(*ang(v[:,:3]))[1:],axis=2)
 velocity=np.einsum('ni,nij->nj',vp[:,:3]-vm[:,:3],tangent)
 normal=unit(velocity)[:,::-1]*[1,-1]
 b=np.einsum('nij,nj->ni',v[:,8:].reshape(-1,6,2),normal)*v[:,3,None]*au/sec
 for noise in [.03,.05,.10,.15]:
  for how in [0,1,2]:
   candidates=[k for k in itertools.combinations(range(len(w)),how) if how!=2 or w.mjd.iloc[k[1]]-w.mjd.iloc[k[0]]>=7]
   for ids in candidates:
    A=a[list(ids)].reshape(-1,6)
    for corr in ([0,.5] if how==2 else [0]):
     E=noise**2*np.kron((1-corr)*np.eye(how)+corr,np.eye(2))
     c=np.eye(6)-A.T@np.linalg.solve(A@A.T+E,A)
     pred=np.sqrt(np.sum((b@c)*b,axis=1))
     for j,r in enumerate(stars.itertuples()):
      if ids and w.mjd.iloc[ids[-1]]>=r.mjd-1:continue
      out.append([r.id,name,noise,corr,how,'/'.join(w.utc.iloc[i][:10] for i in ids),norm(b[j]),pred[j],np.hypot(r.star_diag_km,pred[j])])
q=pd.DataFrame(out,columns=['id','model','error','correlation','n','dates','initial_km','updated_km','combined_diag_km'])
best=q.sort_values('updated_km').drop_duplicates(['id','model','error','correlation','n'])
best.to_csv('best.csv',index=False)
q[q.id==stars.id.iloc[0]].to_csv('may.csv',index=False)
print(best[(best.error==.05)&(best.id==stars.id.iloc[0])].round(2).to_string(index=False))
print(best[(best.model=='joint')&(best.error==.05)&(best.correlation==0)].groupby('n').updated_km.describe())
