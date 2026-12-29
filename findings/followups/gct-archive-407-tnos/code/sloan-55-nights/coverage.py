from sloan import *
def make():
 d=pd.read_csv('plans.csv')
 r=[]
 for n,a in d.groupby('run'):
  f=Path(trans(n)[1])
  if not f.exists():continue
  with fits.open(f) as hd:
   for v in a.itertuples():
    cam=int(np.floor((v.dec+(1.06 if v.side=='N' else 1.27))/.4198))+1
    for c in range(max(cam-1,1),min(cam+1,6)+1):
     p=hd[(c-1)*5+1].data
     for s in p[abs((p['a']-v.ra+.075+180)%360-180)<.2]:
      x,y=inverse(s,v.ra,v.dec)
      if not (-140<x<2188 and -140<y<1629):continue
      for b in 'ri':
       q=extract(hd,n,c,b,s['field'])
       t=q['mjd']+(y*.0264-27.-(32 if q['mjd']<53736 else 33))/86400.
       r.append(dict(target=v.target,run=n,field=s['field'],cam=c,band=b,time=t,q=q.array[q.array['field']==s['field']].copy()[0]))
 a=pd.DataFrame(r)
 m=np.load('state.npz')
 for target,v in a.groupby('target'):
  a.loc[v.index,['pra','pde']]=predict(m[target+'_joint'],m[target+'_T'].item(),v.time.to_numpy())
 a[['x','y']]=np.array([inverse(v.q,v.pra,v.pde) for v in a.itertuples()])
 a['edge']=np.minimum.reduce([a.x,2047-a.x,a.y,1488-a.y])
 a=a.sort_values('edge',ascending=False).drop_duplicates(['target','run','band'])
 a=a[a.edge>=26].drop(columns=['q'])
 a=a[a.groupby(['target','run']).run.transform('size')==2].sort_values(['target','time'])
 a['track']='other'
 a.to_csv('extra.csv',index=False)
 print(a.groupby('target').size(),flush=True)
 return a
if __name__=='__main__':
 a=make()
 a['prior']=a.target.map({'GCT0290':0,'GCT0275':0,'GCT0232':1,'FMG1007':2})
 a=a.sort_values(['prior','run'])
 with cf.ThreadPoolExecutor(4) as e:list(e.map(get,[urlrow(v) for v in a.itertuples()]))
