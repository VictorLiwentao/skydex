"""Geocentric shortlist then observer-specific comparison of archive astrometry."""
from analysis import *
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from astropy.time import Time
from datetime import date
from functools import lru_cache
import gzip,hashlib
@lru_cache(None)
def day(y, m):
    return (date(int(y), int(m), 1) - date(1858, 11, 17)).days - 1


def archive(file):
    rows = []
    total = exclude = malformed = valid = 0
    with gzip.open(file, "rb") as raw:
        for total, x in enumerate(raw, 1):
            if not b"1990" <= x[15:19] <= b"2026" or x[14:15] in (
                b"s",
                b"v",
                b"r",
                b"R",
            ):
                exclude += 1
                continue
            try:
                y, m, d = x[15:32].split()
                t = day(y, m) + float(d)
                if x[44:45] not in (b"+", b"-"):
                    raise ValueError("direction")
                ra = 15 * (int(x[32:34]) + int(x[35:37]) / 60 + float(x[38:44]) / 3600)
                de = (int(x[45:47]) + int(x[48:50]) / 60 + float(x[51:56]) / 3600) * (
                    -1 if x[44:45] == b"-" else 1
                )
                if not (0 <= ra < 360 and abs(de) <= 90 and np.isfinite(t)):
                    raise ValueError("invalid degrees")
                rows.append(
                    [total, x[5:12].strip().decode(), x[77:80].decode(), t, ra, de]
                )
                valid += 1
            except (ValueError, UnicodeDecodeError, OverflowError):
                malformed += 1
            if len(rows) >= 50000:
                yield rows
                rows = []
    if rows:
        yield rows
    print("total, excluded, malformed, evaluated", total, exclude, malformed, valid)


import os
def run():
 base=Path('.')
 z=pd.read_csv(base/'Table_S1_catalogue.csv')
 z=z[(z.x_au.notna())&(z.r_bary_au>15)&(z.q_au>7)&(z.category_catalogue.isin(['unmatched','itf','other_search']))].reset_index(drop=True)
 print('candidate records',z.groupby('category_catalogue').size(),flush=True)
 z.to_csv('states.csv',index=False)
 dates=np.arange(47889.,61419.,3.)
 t=Time(dates,format='mjd',scale='utc').tdb.mjd
 earth=(eph[0,3].compute(t+2400000.5)+eph[3,399].compute(t+2400000.5)).T/au
 xyz=np.empty((len(z),len(dates),3))
 for i,r in enumerate(z.itertuples()):
  x=np.array([r.x_au,r.y_au,r.z_au,r.vx_au_d,r.vy_au_d,r.vz_au_d])
  m=Motion(r.epoch_mjd_tdb,t,earth,step=4.)
  xyz[i]=m.path(x)
 print('built orbits',xyz.shape,flush=True)
 # handle nearby earth tracks using 3-day knots and bracketing time in extra dimension
 tv=dates*.002
 tree=cKDTree(np.concatenate([xyz,np.broadcast_to(tv[None,:,None],xyz.shape[:2]+(1,))],axis=2).reshape(-1,4))
 print('built tree',flush=True)
 out=[]; nobs=0
 for j,rows in enumerate(archive(Path('itf.gz'))):
  a=pd.DataFrame(rows,columns=['line','label','site','mjd','ra','dec'])
  vec=axes(a.ra.values,a.dec.values)[0]
  nobs+=len(a);r=np.c_[vec,a.mjd.values*.002]
  hits=tree.query_ball_point(r,.008,workers=2,return_sorted=False)
  both=[(i,k) for i,L in enumerate(hits) if L for k in set(h//len(dates) for h in L)]
  if both:
   i,k=np.array(both).T
   time=a.mjd.values[i];u=(time-dates[0])/3.;h=np.floor(u).astype(int);s=(u-h)[:,None]
   est=unit(xyz[k,h,:]*(1-s)+xyz[k,h+1,:]*s)
   dist=norm(est-vec[i])*sec
   w=dist<120.
   if w.any():
    o=a.iloc[i[w]].copy();o['name']=z.catalogue_name.values[k[w]];o['initial']=dist[w]
    out.append(o)
  if j%30==0:print('block',j,nobs,sum(len(d) for d in out),flush=True)
 b=pd.concat(out,ignore_index=True)
 b.to_csv('rough.csv',index=False)
 u=pd.read_csv(base/'Table_S5_linked_detections.csv')
 res=[]
 for name,p in b.groupby('name'):
  q=z[z.catalogue_name==name].iloc[0]
  a=u[u.catalogue_name==name]
  train=a.mjd_mid_utc.to_numpy()
  p=p.copy()
  if len(a):p['elapsed']=np.min(np.abs(p.mjd.values[:,None]-train[None,:]),axis=1)
  p['class1']=q.category_catalogue
  p['H']=q.H_V
  p['level']=q.evidence_level
  p['fmg']=q.fmg_name
  x=q[['x_au','y_au','z_au','vx_au_d','vy_au_d','vz_au_d']].values.astype(float)
  t,obs,_,ok=sky(p.mjd.values,p.site)
  vec=Motion(q.epoch_mjd_tdb,t,obs,step=2.).path(x)
  v,e,n=axes(p.ra.values,p.dec.values)
  shift=(v-vec)*sec
  p['ok']=ok;p['sep']=norm(shift);p['east']=(shift*e).sum(1);p['north']=(shift*n).sum(1)
  res.append(p)
 d=pd.concat(res).sort_values('sep')
 d.to_csv('all.csv',index=False)
 print(d[d.sep<2].groupby('class1').name.nunique())
 print(d[(d.elapsed>1)&(d.class1!='itf')].groupby('name').head(1).head(20).round(3).to_string(index=False))
if __name__=='__main__':run()
