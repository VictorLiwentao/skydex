"""Direct adaptive propagation as a check on interpolated ephemerides. Same fitted orbits."""
from encounters import *
from scipy.integrate import solve_ivp
from astropy.coordinates import SkyCoord, Distance
import astropy.units as u
def independent():
 x,T,C=load('late')
 def rhs(t,z):
  pos=np.array([eph[0,p].compute(t+2400000.5)/au for p in [10,1,2,3,4,5,6,7,8]])
  d=pos-z[:3]
  return np.r_[z[3:],(gmasses/norm(d)**3)@d]
 integ=solve_ivp(rhs,[T,hi+1],x,rtol=1e-12,atol=1e-14,method='DOP853',max_step=9.,dense_output=True)
 assert integ.success
 d=pd.read_csv('passages.csv',dtype={'source_id':str})
 out=[]
 for r in d[(d.phot_g_mean_mag<13)&(d.miss<d.earth+2*d.sig)].itertuples():
  s=SkyCoord(ra=r.ra*u.deg,dec=r.dec*u.deg,pm_ra_cosdec=r.pmra*u.mas/u.yr,pm_dec=r.pmdec*u.mas/u.yr,obstime=Time('J2016.0'))
  def diff(t):
   a=Time(r.mjd+t,format='mjd',scale='utc');tobs=a.tdb.mjd
   target=s.apply_space_motion(new_obstime=a.tdb)
   geo=earth(np.array([tobs]))[0]
   b,e,n=axes(target.ra.degree,target.dec.degree)
   b=unit(b-geo*max(0,r.parallax)/(1000*sec))
   te=tobs
   for j in range(5):
    z=integ.sol(te)[:3]-geo
    te=tobs-norm(z)/173.144632674
   return (unit(z)-b)@np.stack([e,n],axis=1)*sec
  opt=minimize_scalar(lambda t:np.sum(diff(t)**2),method='bounded',bounds=(-.03,.03),options={'xatol':1e-10})
  out.append(dict(id=r.source_id,utc=r.time,delta_s=opt.x*86400,miss_mas=norm(diff(opt.x))*1000,change_mas=(norm(diff(opt.x))-r.miss)*1000))
 a=pd.DataFrame(out);print(a.round(5).head(9).to_string(index=False));a.to_csv('integration.csv',index=False)
if __name__=='__main__':independent()
