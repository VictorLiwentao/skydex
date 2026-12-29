from measure import *
def select():
 a=pd.concat([pd.read_csv(g+'-image.csv') for g in ('orig','other')],ignore_index=True)
 a=a[a.band.isin(['r','i'])].copy()
 a['id']=a.target+'-'+a.run.astype(str)+'-'+a.band
 choices=[]
 m=np.load('state.npz')
 for target,v in a.groupby('target'):
  options=runs[runs.run.isin([int(p.stem[-6:]) for p in Path('sdss').glob('asTrans*')])].drop_duplicates('run').copy()
  options[['ara','ade']]=predict(m[target+'_joint'],m[target+'_T'].item(),options.mjd.values+.25)
  for b in options.itertuples():
   s=v[(v.run!=b.run)&(abs(v.time-b.mjd-.25)>2)].copy()
   ra0=(s.pra+180)%360-180
   s=s[(ra0>b.start-.2)&(ra0<b.stop+.2)].copy()
   if not len(s):continue
   with fits.open(trans(b.run)[1]) as hd:
    for c in range(1,7):
     row=hd[(c-1)*5+1].data
     w=s[abs(s.pde-np.median(row['d'])-.11)<.15]
     if not len(w):continue
     for f in w.itertuples():
      for t in row[abs((row['a']-f.pra+.075+180)%360-180)<.17]:
       q=extract(hd,b.run,c,f.band,t['field'])
       x,y=inverse(q,f.pra,f.pde)
       edge=min(x,2047-x,y,1488-y)
       if edge<42:continue
       tt=q['mjd']+(y*.0264-27.-(32 if q['mjd']<53736 else 33))/86400.
       choices.append(dict(id=f.id,sample=f.sample,target=target,source=f.run,pra=f.pra,pde=f.pde,run=b.run,time=tt,field=t['field'],band=f.band,cam=c,x=x,y=y,edge=edge))
 p=pd.DataFrame(choices)
 for n,q in p.groupby('target'):
  pred=predict(m[n+'_joint'],m[n+'_T'].item(),q.time.values)
  p.loc[q.index,'sep']=norm(axes(*pred.T)[0]-axes(q.pra.values,q.pde.values)[0])*sec
 p=p[p.sep>45].sort_values('edge',ascending=False).drop_duplicates(['id','run'])
 p=p.groupby('id').head(3)
 p['priority']=p.target.map({'GCT0275':0,'GCT0290':0,'GCT0232':2,'FMG1007':1})
 p=p.sort_values(['sample','priority'],ascending=[True,True])
 p.to_csv('references.csv',index=False);print(p.groupby(['target','sample']).id.agg(['size','nunique']),flush=True)
 return p
if __name__=='__main__':
 p=select()
 with cf.ThreadPoolExecutor(4) as pool:list(pool.map(get,list(dict.fromkeys(urlrow(r) for r in p.itertuples()))))
