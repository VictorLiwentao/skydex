from analysis import *
def vary():
 d=pd.read_csv('late.csv')
 a=pd.read_csv('2014i-ast.csv')
 print('precovery',d.mjd.max()-d.mjd.min(),d.mjd.max()-d.iloc[2:].mjd.min())
 print('minutes',d.mjd.iloc[1]-d.mjd.iloc[0])
 x,T,C=load('late')
 t=pd.DataFrame(dict(mjd=Time(['2027-06-01','2028-06-01','2030-06-01']).mjd,ra=270.,dec=-27.))
 scenarios=[]
 for w0 in [0.,.10,.20,.30]:
  for extra in [0.,.08]:
   v=d.copy()
   v.loc[:1,'sigma']=np.hypot(np.sqrt(v.loc[:1,'sigma']**2-.01),w0)
   v.loc[2:,'sigma']=np.hypot(v.loc[2:,'sigma'],extra)
   for key,take in [('published',v.iloc[2:]),('augmented',v),('May8',v.drop(1)),('May9',v.drop(0))]:
    xx,tt,cc=fit(take,x,T)
    p=project(xx,tt,cc,t)
    sims=xx+np.random.default_rng(2030).normal(size=(1024,6))@np.linalg.cholesky(cc).T
    aa=1./(2./norm(sims[:,:3])-norm(sims[:,3:])**2/mu)
    scenarios.append(dict(night_floor=w0,added_prior_floor=extra,which=key,sd_a=aa.std(),sigma27=p.major.iloc[0],sigma28=p.major.iloc[1],sigma30=p.major.iloc[2],ra27=p.pra.iloc[0],dec27=p.pde.iloc[0]))
 sel=pd.DataFrame(scenarios);sel.to_csv('uncertainty.csv',index=False)
 q=sel.pivot(index=['night_floor','added_prior_floor'],columns='which',values='sigma27')
 print(q.round(3))
 sh=[]
 for j in range(2):
  for term in ['ra','dec']:
   for direction in [-1,1]:
    for shift in [0,2,20]:
     v=d.copy()
     v.loc[j,term]+=direction*shift/3600/(np.cos(np.deg2rad(v.dec[j])) if term=='ra' else 1.)
     z=fit(v,x,T)
     p=project(*z,v)
     dq=p[['pra','pde']].values-p[['ra','dec']].values
     dq[:,0]*=np.cos(np.deg2rad(p.dec.to_numpy()))
     chi2=np.sum((dq*3600/p.sigma.values[:,None])**2)
     sh.append([j,term,shift*direction,chi2])
 g=pd.DataFrame(sh,columns=['night','term','shift','chi2']);g.to_csv('displace.csv',index=False)
 print(g.groupby(abs(g['shift'])).chi2.min())
if __name__=='__main__':vary()
