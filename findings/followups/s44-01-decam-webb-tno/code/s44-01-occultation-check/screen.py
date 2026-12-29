"""Screening approximation for potential occultations. No local path or timing prediction."""
from encounters import *
from scipy.spatial import cKDTree
from scipy.stats import norm as normal
def measure(f,t,star):
 v=f(t)
 b=unit(v[:3]);r=v[3]
 years=(t+69.184/86400.-57388.5)/365.25
 # first-order tangent plane, distant source, no radial-velocity term
 vec,e,n=axes(star.ra,star.dec)
 dx=np.array([star.pmra,star.pmdec])*years-max(0,star.parallax)*(np.stack([e,n])@v[4:7])
 delta=np.stack([e,n])@(b-vec)*sec-dx/1000.
 return delta
def one(f,guess,r):
 k=minimize_scalar(lambda off:sum(measure(f,guess+off,r)**2),bounds=(-.18,.18),method='bounded',options={'xatol':2e-10})
 t=guess+k.x;v=f(t)
 diff=measure(f,t,r);rate=(measure(f,t+.0001,r)-measure(f,t-.0001,r))/.0002
 u=unit(rate);n=np.array([-u[1],u[0]])
 h=v[8:].reshape(6,2)
 radius=6378.137*sec/v[3]/au
 return {'mjd':t,'time':Time(t,format='mjd',scale='utc').iso,'east':diff[0],'north':diff[1],'miss':norm(diff),'cross':diff@n,'sig':norm(h@n),'along':norm(h@u),'earth':radius,'r':v[3],'elong':v[7],'v_km_s':norm(rate)*v[3]*au/sec/86400,'time_sd_s':norm(h@u)/norm(rate)*86400}
def compute():
 files=list(out.glob('gaia*.csv'))
 q=pd.concat([pd.read_csv(y,dtype={'source_id':str}) for y in files]).drop_duplicates('source_id').dropna(subset=['pmra','pmdec','parallax']).reset_index(drop=True)
 dates=np.arange(lo-1,hi+1,1/24)
 a=geocentric('joint',dates);p=CubicSpline(dates,a);f=CubicSpline(dates,geocentric('ground',dates))
 # Each record only needs to be near the interpolated path at one date.
 vec,e,n=axes(q.ra.values,q.dec.values)
 v=unit(vec+13.0*(e*q.pmra.values[:,None]+n*q.pmdec.values[:,None])/(1000.*sec))
 nearby=cKDTree(a[:,:3]).query_ball_point(v,10./sec)
 todo=[]
 for j,ks in enumerate(nearby):
  if not ks:continue
  ks=np.sort(ks)
  for sub in np.split(ks,np.flatnonzero(np.diff(ks)>1)+1):
   todo.append((j,sub[np.argmin(norm(a[sub,:3]-v[j]))]))
 print('searched',len(files),len(q),len(todo),flush=True)
 results=[]
 for j,ki in todo:
  r=q.iloc[j];guess=dates[ki];w0=one(p,guess,r)
  if w0['elong']<45 or w0['miss']>2 or w0['mjd']<lo or w0['mjd']>hi:continue
  u0=one(f,w0['mjd'],r)
  results.append(dict(**r.to_dict(),**w0,**{'prior_'+key:v for key,v in u0.items()}))
 d=pd.DataFrame(results)
 if not len(d):return
 d=d.sort_values('phot_g_mean_mag')
 d.to_csv('passages.csv',index=False)
 g=d[(d.ruwe<1.4)&(d.miss<d.earth+2*d.sig)]
 print('within 2x',len(g),'inside nominal',sum(g.miss<g.earth))
 print(g[['source_id','time','phot_g_mean_mag','ruwe','elong','r','earth','miss','sig','prior_miss','prior_sig']].round(4).head(9).to_string(index=False))
if __name__=='__main__':compute()
