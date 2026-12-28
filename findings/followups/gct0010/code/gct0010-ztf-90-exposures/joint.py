from pathlib import Path
import numpy as np,pandas as pd
def score(z):
 c=np.isfinite(z).sum(0)
 h=np.nansum(np.clip(z,-3.5,3.5),axis=0)/np.sqrt(np.maximum(1,c))
 return np.where(c>=.8*len(z),h,np.nan)
def test(q,a,src):
 rows=[]
 for k,m in [('full',q.frame>0),('fresh',q.fresh),('Jul-Dec',q.date>='2026-07'),('fresh Jul-Dec',q.fresh&(q.date>='2026-07')),('g',q.band=='zg'),('r',q.band=='zr'),('i',q.band=='zi'),('g fresh',(q.band=='zg')&q.fresh),('r fresh',(q.band=='zr')&q.fresh)]:
  if not m.sum():continue
  s=pd.DataFrame(np.clip(a[m],-3.5,3.5)).groupby(q.date[m].values).mean().values
  for typ,y in [('by exposure',a[m]),('by date',s)]:
   h=score(y)
   ctrl=h[1:437]
   npos=int((y[:,0]>0).sum())
   rank=int((np.abs(ctrl)>=abs(h[0])).sum())
   chk=(h[0]>5 and len(y)>=8 and npos>=.7*len(y) and rank==0)
   rows.append(dict(data=src,sample=k,method=typ,n=len(y),positive=npos,score=h[0],ctrl=np.nanmax(abs(ctrl)),beats=rank,usable=np.isfinite(ctrl).sum(),pass_all=chk,minus24=h[-5],plus24=h[-2],nsc=h[-1]))
 return pd.DataFrame(rows)
def read(n):
 q=pd.read_csv(n+'-used.csv')
 a=np.loadtxt(n+'-responses.csv',delimiter=',',ndmin=2)
 np.testing.assert_allclose(q.score,a[:,0],rtol=1e-7)
 assert a.shape==(len(q),442) and not q.frame.duplicated().any()
 return q,a
def replay():
 out=[]
 for n in ['S','D','BS','BD']:
  if not Path(n+'-used.csv').exists():continue
  q,a=read(n)
  out.append(test(q,a,n))
  if n.startswith('B'):
   orig,b=read(n[1])
   assert set(orig.frame).isdisjoint(q.frame)
   q.loc[:,'fresh']=~q.date.isin(pd.read_csv('used.csv').date)
   out.append(test(pd.concat([orig,q],ignore_index=True),np.vstack([b,a]),'AB'+n[1]))
 d=pd.concat(out,ignore_index=True)
 d.to_csv('pooled.csv',index=False)
 print(d[(d.method=='by date')&(d['sample'].isin(['fresh','full','fresh Jul-Dec','Jul-Dec']))].round(3).to_string(index=False))
if __name__=='__main__':replay()
