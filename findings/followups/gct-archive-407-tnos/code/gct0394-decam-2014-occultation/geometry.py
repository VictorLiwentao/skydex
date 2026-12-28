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
def models():
 d=pd.read_csv('late.csv')
 x,T,C=load('late')
 q=pd.read_csv('our2025.csv')
 q=q[~q.date.isin(d.date)].copy()
 q['sigma']=np.hypot(q.sigma,.08)
 variants={'with_separate_2025':pd.concat([d,q],ignore_index=True),'May8':d.drop(1),'May9':d.drop(0)}
 b=d.copy();b.loc[:1,'sigma']=np.hypot(b.loc[:1,'sigma'],.20);b.loc[2:,'sigma']=np.hypot(b.loc[2:,'sigma'],.08)
 variants['inflated']=b
 print('New 2025 dates retained',len(q),q.date.nunique(),flush=True)
 for key,v in variants.items():
  xx,tt,cc=fit(v,x,T)
  np.savez(key+'.npz',x=xx,T=tt,C=cc)
 return ['late','gct']+list(variants.keys())
def calculate():
 q=pd.read_csv('passages.csv',dtype={'source_id':str})
 q=q[(q.miss<=q.earth+2*q.sig)&(q.ruwe<1.4)].copy()
 dates=np.arange(lo-1,hi+1,1/12)
 items=[]
 for key in models():
  f=CubicSpline(dates,geocentric(key,dates))
  for r in q.itertuples():
   ans=one(f,r.mjd,r)
   loc=location(ans,r)
   vals=dict(model=key,id=r.source_id,g=r.phot_g_mean_mag,**ans,**loc)
   vals['cross_sd_km']=ans['sig']/ans['earth']*6378.137
   items.append(vals)
 d=pd.DataFrame(items)
 d.to_csv('forecast-tests.csv',index=False)
 print('stars',len(q),q.source_id.nunique())
 print(d[(d.model=='late')&(d['g']<13)][['id','g','time','sig','miss','earth','cross_sd_km','lat','lon','alt','sun_alt']].round(3).head(10).to_string(index=False))
 print(d[(d['g']<10)][['id','model','time','cross','sig','lat','lon']].round(3).head(18).to_string(index=False))
if __name__=='__main__':calculate()
