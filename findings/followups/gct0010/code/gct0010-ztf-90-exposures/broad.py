from survey import *
def job(z):
 d1,d2=z
 p=Path(f'wide{d1}.csv')
 if p.exists():return
 lo,hi=61041+d1,61041+d2
 t=np.arange(lo,hi+1,1.);ra,de=predict(t)
 params={'POS':f'{np.mean([ra.min(),ra.max()]):.5f},{np.mean([de.min(),de.max()]):.5f}','SIZE':f'{max(np.ptp(ra),np.ptp(de))+.12:.4f}','WHERE':f"obsjd >= {lo+2400000.5} AND obsjd < {hi+2400000.5} AND infobits=0 AND maglimit>19.0 AND seeing<3.5",'RESPONSEFORMAT':'csv'}
 try:
  r=requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci',params=params,timeout=36)
  print(p,r.status_code,len(r.content),r.text[:35],flush=True)
  if r.ok and 'filefracday' in r.text[:800]:p.write_bytes(r.content)
 except Exception as e:print(p,str(e)[:90],flush=True)
def added():
 skip=set(pd.read_csv('used.csv').filefracday)|set(pd.read_csv('planA.csv').filefracday)
 w=pd.concat([pd.read_csv(f) for f in list(Path().glob('2026_*.csv'))+list(Path().glob('wide*.csv'))]).drop_duplicates(['filefracday','field','ccdid','qid'])
 q=w[~w.filefracday.isin(skip)&(w.ipac_pub_date.str[:10]<='2026-12-28')].copy()
 q['mjd']=q.obsjd-2400000.5+q.exptime/172800
 ra,de=predict(q.mjd.values)
 dra=(ra-q.crval1)*np.cos(np.deg2rad(q.crval2));dde=de-q.crval2
 det=q.cd11*q.cd22-q.cd12*q.cd21
 q['px']=q.crpix1+(dra*q.cd22-dde*q.cd12)/det
 q['py']=q.crpix2+(-dra*q.cd21+dde*q.cd11)/det
 q['date']=q.obsdate.str[:10];q['pta']=ra;q['ptd']=de
 q=q.query('px>80 and px<2992 and py>80 and py<3000').sort_values('mjd').drop_duplicates('filefracday')
 q['fresh']=~q.date.isin(set(pd.read_csv('used.csv').date)|set(pd.read_csv('planA.csv').date))
 q['primary']=(q.seeing<3)&(q.maglimit>19.7)
 print(q.groupby(['filtercode','primary']).agg(n=('date','size'),nd=('date','nunique'),fresh=('fresh','sum'),start=('date','min'),last=('date','max'),depth=('maglimit','mean')))
 q.to_csv('stageB.csv',index=False)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2) as pool:list(pool.map(job,[(194,237),(237,287),(287,330),(0,72),(125,194),(72,125),(330,362)]))
 added()
