from arcs import *
from fetch import *
from astropy.io import fits
from inverse import inverse,extract
def predict(x,T,dates):
 tm,o,_,ok=sky(dates,['705']*len(dates));return np.stack(ang(Motion(T,tm,o,step=2.).path(x)),1)
def frames(run):
 out=[]
 f=Path(f'sdss/asTrans-{run:06d}.fit')
 if not f.exists():return []
 with fits.open(f) as hd:
  for v in itf[itf.run==run].itertuples():
   for c in range(1,7):
    r=hd[(c-1)*5+1].data
    for s in r[abs((r['a']-v.ra+.075+180)%360-180)<.16]:
     x,y=inverse(s,v.ra,v.dec)
     if not (-100<x<2150 and -100<y<1589):continue
     for b in 'riuzg':
      q=extract(hd,run,c,b,s['field'])
      x,y=inverse(q,v.ra,v.dec)
      mjd=q['mjd']+(y*.0264-27.-(32 if q['mjd']<53736 else 33))/86400
      out.append(dict(target=v.name,track=v.label,run=run,cam=c,field=s['field'],band=b,x0=x,y0=y,edge=min(x,2047-x,y,1488-y),time=mjd,delay=(mjd-v.mjd)*86400))
 return out
def urlrow(r):
 name=f'fpC-{r.run:06d}-{r.band}{r.cam}-{r.field:04d}.fit.gz'
 return f'https://das.sdss.org/imaging/{r.run}/40/corr/{r.cam}/{name}',f'sdss/{name}'
itf=pd.read_csv('residuals.csv',dtype={'site':str})
itf=itf[itf.site=='705'].drop_duplicates('label')
runs=pd.read_csv('stripe82_run_census.csv')
itf=itf.merge(runs.rename(columns={'mjd':'night'})[['night','run','rerun']],left_on=itf.mjd.astype(int),right_on='night').query('rerun==40')
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as e:list(e.map(get,[trans(n) for n in itf.run.unique()]))
 a=pd.DataFrame([f for n in itf.run.unique() for f in frames(n)])
 a=a.sort_values('edge',ascending=False).drop_duplicates(['target','track','band'])
 print(a[a.band=='r'].round(2).to_string(index=False),flush=True)
 a.to_csv('frames.csv',index=False)
 with cf.ThreadPoolExecutor(4) as e:list(e.map(get,[urlrow(r) for r in a.sort_values(['band','target'],ascending=False).itertuples() if r.edge>10]))
