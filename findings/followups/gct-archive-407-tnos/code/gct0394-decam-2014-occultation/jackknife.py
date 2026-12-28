from geometry import *
def check():
 a=pd.read_csv('late.csv')
 q=pd.read_csv('passages.csv',dtype={'source_id':str})
 r=q[q.source_id=='4064105283421045760'].iloc[0]
 t=np.arange(r.mjd-.35,r.mjd+.36,.025)
 x,T,C=load('late')
 p=[];u=Time(t,format='mjd',scale='utc').tdb.mjd;z=earth(u)
 m=Motion(T,u,z,step=2.)
 for omit in sorted(a.date.unique()):
  b=a[a.date!=omit]
  xx,tt,cc=fit(b,x,T)
  v=geocentric('late',t)
  v[:,:3]=m.path(xx)
  s=one(CubicSpline(t,v),r.mjd,r)
  p.append(dict(omitted=omit,n=len(b),time=s['time'],miss=s['miss'],cross=s['cross'],dt_sec=(s['mjd']-r.mjd)*86400,inside=s['miss']<s['earth']))
 g=pd.DataFrame(p);print(g.inside.sum(),len(g),g.dt_sec.min(),g.dt_sec.max(),g['cross'].min(),g['cross'].max());g.to_csv('omit.csv',index=False)
if __name__=='__main__':check()
