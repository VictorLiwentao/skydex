"""Sensitivity to a candidate DECam date. The selection already used the ITF matches."""
from arcs import *
q=pd.read_csv('measurements.csv')
dates={'NSC0186':'2024-03-01','NSC0238':'2023-01-11'}
out=[];pred=[]
for name,date in dates.items():
 target=targets[name];x0,T=init(name)
 a=rows(name);b=a[a.origin=='test'];d=a[a.origin=='training']
 z=q[(q.src=='DECam')&(q.obj==target)&(q.date.isin([date,'2021-04-16']))].copy()
 z=z.rename(columns={'ra_fit':'ra','de_fit':'dec','key':'label'})
 z['site']='W84';z['origin']='image';z['sigma']=.20
 z=z[d.columns]
 models=[('S5',d),('with ITF',a),('add both bands',pd.concat([d,z])),('add both and ITF',pd.concat([a,z]))]+[('add '+r.label,pd.concat([d,z[z.label==r.label]])) for r in z.itertuples()]
 if target=='GCT0265':models.append(('2024 only with S5',pd.concat([d,z[z.date==date]])))
 for label,f in models:
  for s in ([.1,.20,.40] if label.startswith('add both') else [.20]):
   h=f.copy();h.loc[h.origin=='image','sigma']=s
   x,C,chi=fit(h,x0,T)
   for sample,epoch in [('ITF',b),('image',z)]+[(dt,m) for dt,m in z.groupby('date')]:
    rr,sd,n=modelerr(geom(epoch,T),x,C,np.hypot(epoch.sigma.values,floor(epoch)))
    out.append(dict(obj=target,model=label,sigma=s,test=sample,n=len(epoch),span=span(h),max_err=norm(rr).max(),rms=np.sqrt(np.mean(norm(rr)**2)),max_norm=n.max(),s_major=sd[:,1].max(),a=axis(x),a_error=ae(x,C),chi2=chi,dof=2*len(h)-6))
    for k,p in enumerate(epoch.itertuples()):
     pred.append([target,label,s,sample,p.label,p.mjd,rr[k,0],rr[k,1],sd[k,0],sd[k,1],n[k]])
q=pd.DataFrame(out);q.to_csv('orbit-tests.csv',index=False)
pd.DataFrame(pred,columns='obj model sigma test label mjd east north minor major standardized'.split()).to_csv('residuals.csv',index=False)
print(q[(q.test=='ITF')].round(4).to_string(index=False))
