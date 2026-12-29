"""Visibility screen with topocentric astrometric positions, native ICRS axes. Times UTC."""
from analysis import *
import sys
label=sys.argv[1]
primary,alt={'GCT0010':('decam','nsc'),'S44-01':('joint','ground')}[label]
x,T,C=load(primary)
y,T0,_=load(alt)
def inner(u,v):return (u*v).sum(1)
def angle(v,w):return np.rad2deg(np.arcsin(np.clip(inner(unit(v),unit(w)),-1,1)))
def run(site):
 # Half-hour grid from 28 Dec UTC through April, allow a margin on each side.
 day=Time('2026-12-28T00:00:00').mjd
 times=day+np.arange(0,124*48)/48
 t,ob,_,ok=sky(times,[site]*len(times));assert ok.all()
 m=Motion(T,t,ob,step=3.)
 u=m.path(x);ra,de=ang(u);b,e,n=axes(ra,de)
 tt=t+2400000.5
 earth=(eph[0,3].compute(tt)+eph[3,399].compute(tt)).T/au
 sun=eph[0,10].compute(tt).T/au-ob
 moon=(eph[0,3].compute(tt)+eph[3,301].compute(tt)).T/au-ob
 zen=unit(ob-earth)
 h=angle(u,zen);s=angle(sun,zen);hm=angle(moon,zen);sm=90-angle(u,moon)
 good=(h>32)&(s<-18)&(hm<0)
 v=Motion(T0,t,ob,step=3.).path(y)
 delta=norm(u-v)*sec
 dev=np.stack([.5*(m.path(x+k)-m.path(x-k)) for k in np.linalg.cholesky(C).T],axis=1)*sec
 proj=dev@np.stack([e,n],axis=-1)
 sd=np.sqrt(np.linalg.eigvalsh(np.swapaxes(proj,1,2)@proj))
 rate=(u[2:]-u[:-2])*sec
 rate=np.vstack([rate[:1],rate,rate[-1:]])
 a=pd.DataFrame(dict(object=label,site=site,utc=Time(times,format='mjd').isot,ra_deg=ra,dec_deg=de,east_as_hr=inner(rate,e),north_as_hr=inner(rate,n),sigma_major_as=sd[:,1],sigma_minor_as=sd[:,0],alternate_shift_as=delta,alt_deg=h,sun_alt_deg=s,moon_alt_deg=hm,moon_sep_deg=sm))
 intervals=[]
 for k in np.split(np.nonzero(good)[0],np.where(np.diff(np.nonzero(good)[0])>1)[0]+1):
  if len(k)<4:continue
  r=a.iloc[k[len(k)//2]].to_dict()
  r.update(begin=a.utc.iloc[k[0]],end=a.utc.iloc[k[-1]],minutes=30*(len(k)-1))
  intervals.append(r)
 return pd.DataFrame(intervals)
out=pd.concat([run(k) for k in ['I41','W84','T09','950','695']],ignore_index=True)
out.to_csv('windows.csv',index=False,float_format='%.7f')
for site,d in out.groupby('site'):
 print(site,len(d))
 print(d[['utc','ra_deg','dec_deg','east_as_hr','north_as_hr','sigma_major_as','alternate_shift_as','alt_deg','minutes']].head(2).round(4).to_string(index=False))
