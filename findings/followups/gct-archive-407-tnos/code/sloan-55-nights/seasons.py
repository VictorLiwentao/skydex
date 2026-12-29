"""Post-selection cross-validation. Omit a calendar year of observations, including entire early seasons."""
from arcs import *
out=[]
for name,target in targets.items():
 if target not in ['GCT0290','GCT0275','FMG1007']:continue
 d=rows(name)
 z,T=init(name)
 for sc in [.5,1.,2.]:
  for year,k in d.groupby(d.date.str[:4]):
   a=d[~d.index.isin(k.index)]
   y,C,chi=fit(a,z,T,sc)
   res,sd,n=modelerr(geom(k,T),y,C,np.hypot(k.sigma.values,sc*floor(k)))
   out.append(dict(target=target,year=year,scale=sc,n=len(k),origin=k.origin.iloc[0],nights=k.date.nunique(),max_error=norm(res).max(),median_error=np.median(norm(res)),max_norm=n.max(),max_major=sd[:,1].max()))
p=pd.DataFrame(out)
p.to_csv('season-test.csv',index=False)
print(p[p.scale==1].round(3).to_string(index=False))
