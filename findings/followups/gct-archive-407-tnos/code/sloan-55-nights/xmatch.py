from arcs import *
import gzip
from datetime import date
from functools import lru_cache
@lru_cache(None)
def day(y,m):return (date(int(y),int(m),1)-date(1858,11,17)).days-1
def check(path):
 a=pd.concat([pd.read_csv(f+'-image.csv') for f in ('orig','other')]);a=a[a.band=='r'].copy()
 a['date']=a.time.astype(int)
 w={v:list(g.itertuples()) for v,g in a.groupby('date')}
 matches=[]
 with gzip.open(path,'rb') as raw:
  for k,x in enumerate(raw,1):
   if x[77:80]!=b'705':continue
   try:
    y,m,z=x[15:32].split();t=day(y,m)+float(z)
    if int(t) not in w:continue
    ra=15*(int(x[32:34])+int(x[35:37])/60+float(x[38:44])/3600)
    de=(int(x[45:47])+int(x[48:50])/60+float(x[51:56])/3600)*(-1 if x[44:45]==b'-' else 1)
   except:continue
   for v in w[int(t)]:
    if abs(v.time-t)*86400>500:continue
    for sign in [1,-1]:
     sep=((de-v.pde)**2+((v.pra-sign*ra+180)%360-180)**2)**.5*3600
     if sep<15:matches.append((v.target,v.run,v.sample,k,x[5:12].strip().decode(),sign,sep,x.decode().strip()))
 d=pd.DataFrame(matches,columns='target run sample line label sign sep raw'.split())
 print(d.groupby(['target','sample','sign']).label.nunique());print(d[d['sample']=='other'].iloc[:10,:7].to_string(index=False))
 d.to_csv('signed.csv',index=False)
if __name__=='__main__':
 import sys
 check(sys.argv[1])
