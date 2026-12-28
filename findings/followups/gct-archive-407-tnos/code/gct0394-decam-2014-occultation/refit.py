from analysis import *
def train(label):
 a=pd.read_csv('2014i-ast.csv')
 # estimates summarize each night with a floor of 100 mas plus scatter
 q=ref()
 initial=load('gct')
 d=[]
 for day,r in a.groupby('date'):
  v=r[(r.snr>=4)&(~r.limit)]
  print(day,len(v),v.dra.mean(),v.ddec.mean())
  g=v.iloc[0].copy()
  g.mjd=v.mjd.mean()
  b=pd.DataFrame([g])
  pred=project(*initial,b).iloc[0]
  g.ra=pred.pra+v.dra.mean()/3600/np.cos(np.deg2rad(pred.pde));g.dec=pred.pde+v.ddec.mean()/3600
  g.sigma=np.hypot(.1,v.sigma.mean()/np.sqrt(len(v)))
  g.key='mean-'+day;g['test']='2014i-mean'
  d.append(g)
 a=pd.DataFrame(d)[['key','date','test','band','mjd','ra','dec','sigma']]
 cat=pd.concat([a,q],ignore_index=True)
 x,T,C=fit(cat,*initial[:2],label)
 for name,z in [('before',initial),('after',(x,T,C))]:
  states=z[0]+np.random.default_rng(44095).normal(size=(2048,6))@np.linalg.cholesky(z[2]).T
  el=np.array([elements(b) for b in states])
  print(name,'sd',np.std(el,axis=0)[:5])
 for i in [0,1]:
  xx=fit(cat.drop(i),x,T);test=project(*xx,cat.iloc[[i]]).iloc[0]
  print('leave out',test.date,(test.ra-test.pra)*3600*np.cos(np.deg2rad(test.pde)),(test.dec-test.pde)*3600,test.major)
 q=pd.read_csv('2015VR-ast.csv')
 t=project(x,T,C,q)
 print('2015',np.c_[(q.ra-t.pra)*np.cos(np.deg2rad(q.dec))*3600,(q.dec-t.pde)*3600].round(3))
 epochs=Time(['2027-06-01','2028-06-01','2030-06-01']).mjd
 # Only current IERS observer model within covered dates.
 a=pd.DataFrame(dict(mjd=epochs,ra=270.,dec=-27.))
 try:print(np.c_[project(*initial,a).major,project(x,T,C,a).major])
 except Exception as e:print('no forecast',str(e)[:75])
if __name__=='__main__':train('late')
