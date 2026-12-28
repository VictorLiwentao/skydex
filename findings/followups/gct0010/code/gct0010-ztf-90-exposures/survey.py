from analysis import *
import requests,concurrent.futures as cf
x,T,C=load('decam')
def predict(times,code='I41'):
 return ang(Motion(T,*sky(times,[code]*len(times))[:2],step=3).path(x))
def query(a):
 y,d1,d2,f=a
 date=Time(str(y)+'-01-01').mjd
 p=Path(f'{y}_{d1}_{f}.csv')
 if p.exists():return
 lo,hi=date+d1,date+d2
 t=np.arange(lo,hi+1,1.)
 ra,de=predict(t)
 params={'POS':f'{np.mean([ra.min(),ra.max()]):.5f},{np.mean([de.min(),de.max()]):.5f}','SIZE':f'{max(np.ptp(ra),np.ptp(de))+.18:.4f}','WHERE':f"obsjd >= {lo+2400000.5} AND obsjd < {hi+2400000.5} AND infobits=0 AND filtercode='z{f}' AND maglimit>19.7 AND seeing<3.0",'RESPONSEFORMAT':'csv'}
 try:
  z=requests.get("https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci",params=params,timeout=75)
  print(p,z.status_code,len(z.content),z.text[:32],flush=True)
  if z.ok and 'filefracday' in z.text[:800]:p.write_bytes(z.content)
 except Exception as e:print(p,str(e)[:80])
def plan():
 used=pd.read_csv('used.csv')
 parts=[]
 for f in sorted(Path().glob('202?_*.csv')):
  q=pd.read_csv(f)
  if len(q):parts.append(q)
 q=pd.concat(parts).drop_duplicates(['filefracday','field','ccdid','qid']).copy()
 q=q[~q.filefracday.isin(used.filefracday)&(q.ipac_pub_date.str[:10]<='2026-12-28')].copy()
 q['mjd']=q.obsjd-2400000.5+q.exptime/172800
 ra,de=predict(q.mjd.values)
 dra=(ra-q.crval1)*np.cos(np.deg2rad(q.crval2));dde=(de-q.crval2)
 det=q.cd11*q.cd22-q.cd12*q.cd21
 q['px']=q.crpix1+(dra*q.cd22-dde*q.cd12)/det
 q['py']=q.crpix2+(-dra*q.cd21+dde*q.cd11)/det
 q['date']=q.obsdate.str[:10];q['pta']=ra;q['ptd']=de
 q=q.query('px>80 and px<2992 and py>80 and py<3000').sort_values(['maglimit','filefracday'],ascending=[False,True]).drop_duplicates(['date','filtercode'])
 q['fresh']=~q.date.isin(used.date)
 q=q[(q.filtercode!='zr')|q.fresh].sort_values('mjd')
 print(q.groupby([q.date.str[:4],'filtercode','fresh']).agg(n=('date','size'),d1=('date','min'),d2=('date','max'),depth=('maglimit','mean')))
 q.to_csv('plan.csv',index=False)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3) as p:list(p.map(query,[(2026,a,b,f) for f in ['g','r','i'] for a,b in [(195,290),(0,100),(100,195),(290,362)]]))
 plan()
