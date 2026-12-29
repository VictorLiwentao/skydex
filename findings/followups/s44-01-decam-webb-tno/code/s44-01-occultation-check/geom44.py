"""Close-approach diagnostics. Earth-centered minimum, not a timing solution for any site."""
from screen import *
import erfa
from astropy import units as un
def location(row,star):
 b,e,n=axes(star.ra,star.dec);tm=Time(row['mjd'],format='mjd',scale='utc')
 theta=erfa.c2t06a(tm.tt.jd1,tm.tt.jd2,tm.ut1.jd1,tm.ut1.jd2,0.,0.)
 m=np.array([6378.137,6378.137,6356.752314])
 ray=theta@b
 shift=theta@((row['east']*e+row['north']*n)*row['r']*au/sec)
 a,c=ray/m,shift/m
 det=(a@c)**2-(a@a)*(c@c-1.)
 if det<0:return dict(lat=np.nan,lon=np.nan,alt=np.nan,sun_alt=np.nan)
 p=shift+ray*(np.sqrt(det)-a@c)/(a@a)
 up=unit(p/m**2)
 t=tm.tdb.mjd
 sun=unit(eph[0,10].compute(t+2400000.5)/au-earth(np.array([t]))[0])
 return dict(lat=np.rad2deg(np.arcsin(up[2])),lon=np.rad2deg(np.arctan2(p[1],p[0])),alt=np.rad2deg(np.arcsin(up@ray)),sun_alt=np.rad2deg(np.arcsin(up@(theta@sun))))
import orbit
data=pd.concat([pd.read_csv('astrometry.csv'),pd.read_csv('space.csv')],ignore_index=True)
x,T,C=load('joint')
def model(tag,d,kind):
 d=d.copy()
 if kind:
  d['sigma']=np.hypot(d.sigma,np.where(d.key.str.startswith('jw'),.04,.10))
 z,res,chi,cov=orbit.fit(d,x,0.,0.)
 print(tag,len(d),round(chi,2),flush=True)
 if tag=='nominal':
  print('vs previous state',np.max(np.abs(z-x)),flush=True)
 np.savez(tag+'.npz',x=z,T=T,C=cov)
 return tag
def results():
 q=pd.read_csv('passages.csv',dtype={'source_id':str})
 q=q[(q.ruwe<1.4)&(q.miss<q.earth+2*q.sig)].copy()
 print('Candidates',len(q))
 dense=np.arange(lo-1,hi+1,1/12)
 fields=[]
 for k in ['joint','ground',model('nominal',data,0),model('inflated',data,1)]:
  h=CubicSpline(dense,geocentric(k,dense))
  for r in q.itertuples():
   ans=one(h,r.mjd,r);loc=location(ans,r)
   val=dict(model=k,id=r.source_id,g=r.phot_g_mean_mag,**ans,**loc)
   val['cross_sd_km']=ans['sig']/ans['earth']*6378.137
   fields.append(val)
 d=pd.DataFrame(fields)
 d.to_csv('forecast.csv',index=False)
 f=d[d.model=='joint']
 p=f[(f.sun_alt< -12)&(f.alt>20)]
 print('inside',f.lat.notna().sum(),'nighttime',len(p))
 print(p[['id','g','time','miss','earth','cross_sd_km','alt','sun_alt','lat','lon']].round(3).head(9).to_string(index=False))
 if not len(p):return
 targets=p.id.values
 rows=[]
 for date in sorted(data.date.unique()):
  z=model('omit',data[data.date!=date],0)
  for v in q[q.source_id.isin(targets)].itertuples():
   d0=v.mjd+np.arange(-12,13)/48
   h=CubicSpline(d0,geocentric(z,d0))
   ans=one(h,v.mjd,v)
   rows.append(dict(id=v.source_id,date=date,**ans,**location(ans,v)))
 g=pd.DataFrame(rows)
 g.to_csv('leaveout.csv',index=False)
 print(g.groupby('id').agg(n=('date','size'),on_earth=('lat','count'),early=('time','min'),late=('time','max'),least=('cross','min'),most=('cross','max')))
if __name__=='__main__':results()
