"""Propagate the five-parameter Gaia DR3 covariance at geocentric closest approach."""
import numpy as np, pandas as pd, itertools
from encounters import *
from pathlib import Path
def calc():
 f=[pd.read_csv(s,dtype={'Source':str}) for s in ['correlations.csv','iucaa.csv'] if Path(s).exists() and Path(s).stat().st_size>100]
 gaia=pd.concat(f,ignore_index=True).drop_duplicates('Source').set_index('Source')
 stars=pd.read_csv('ranking.csv',dtype={'id':str})
 results=[]
 for r in stars.itertuples():
  if r.id not in gaia.index:continue
  g=gaia.loc[r.id]
  u,e,n=axes(g.RA_ICRS,g.DE_ICRS)
  B=np.stack([e,n]);years=(r.mjd+69.184/86400-57388.5)/365.25
  v=geocentric('joint',np.array([r.mjd-.001,r.mjd,r.mjd+.001]))
  t=unit(B@(v[2,:3]-v[0,:3]))
  J=np.column_stack((np.eye(2),-B@v[1,4:7],np.eye(2)*years))
  sig=g[['e_RA_ICRS','e_DE_ICRS','e_Plx','e_pmRA','e_pmDE']].values.astype(float)
  C=np.eye(5)
  for i,j in itertools.combinations(range(5),2):
   names=['RA','DE','Plx','pmRA','pmDE']
   C[i,j]=C[j,i]=float(g[names[i]+names[j]+'cor'])
  assert np.linalg.eigvalsh(C).min()>0
  U=J@(C*np.outer(sig,sig))@J.T*(r.r*au/sec/1000.)**2
  across=t[::-1]*[1,-1]
  results.append([r.id,r.time,g.RUWE,g.IPDfmp,np.sqrt(across@U@across),np.sqrt(t@U@t),r.cross_sd_km,r.star_diag_km])
 p=pd.DataFrame(results,columns='id time RUWE multi_peak_percent star_cross_km star_along_km orbit_cross_km old_diagonal_km'.split());p.to_csv('projection.csv',index=False)
 print(p.round(2).to_string(index=False))
if __name__=='__main__':calc()
