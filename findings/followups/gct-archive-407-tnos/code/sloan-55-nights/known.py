from catalog import *
from geom import sky,axes,sec
d=catalog()
print('orbits',len(d),flush=True)
u=pd.read_csv('all.csv')
obs=u[((u.sep<4)|u.line.isin(pd.read_csv("subset.csv").line))&(u.elapsed>1)&(u.class1!='itf')].sort_values(['name','mjd']).copy()
obs['date']=obs.mjd.astype(int)
obs=obs.drop_duplicates(['name','date']).reset_index(drop=True)
tm,ob,_,ok=sky(obs.mjd.values,obs.site.values)
assert ok.all()
obs['tdb']=tm
obs[['x','y','z']]=ob
x,v=start(d)
m=d.epoch.values!=61200
if any(m):x[m],v[m]=old(d[m])
found=[]
def record(i,t,x,v):
 a=accel(x,t)
 for row in obs.itertuples():
  if not i-8<=row.tdb<i:continue
  st=np.array([row.x,row.y,row.z])
  y=x-st
  for _ in range(4):
   dt=row.tdb-i-norm(y)/173.1446327
   y=x-st+dt[:,None]*v+.5*dt[:,None]**2*a
  u=axes(row.ra,row.dec)[0]
  sep=norm(y/norm(y)[:,None]-u)*sec
  j=np.argmin(sep)
  found.append([row.name,row.mjd,row.label,row.site,row.sep,d.name.iloc[j],sep[j]])
 return a
for sign,end in [(1,max(tm)+16),(-1,min(tm)-16)]:
 z=x.copy();w=v.copy()
 t=np.arange(61200.,end,4*sign)
 pos=np.stack([eph[0,p].compute(t+2400000.5).T/au for p in [10,1,2,3,4,5,6,7,8]],axis=1)
 for j in range(0,len(t)-2,2):
  if sign<0:a=record(t[j],pos[j],z,w)
  else:a=accel(z,pos[j])
  h=sign*8
  b=accel(z+h*w/2+(.125*h*h)*a,pos[j+1]);c=accel(z+h*w+(.5*h*h)*b,pos[j+2])
  z=z+h*w+h*h*(a+2*b)/6;w=w+h*(a+4*b+c)/6
  if sign>0:record(t[j+2],pos[j+2],z,w)
f=pd.DataFrame(found,columns='obj mjd tag site residual nearest distance'.split()).sort_values('distance')
f.to_csv('neighbors.csv',index=False)
print(f.head(10).round(2).to_string(index=False));print('tested',len(obs),len(f))
