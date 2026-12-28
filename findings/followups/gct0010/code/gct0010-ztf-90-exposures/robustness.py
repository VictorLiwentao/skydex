"""Date-level sensitivity checks. Keep duplicated calendar dates in a single block."""
from joint import read,score
import pandas as pd,numpy as np
import hashlib,json
from pathlib import Path
receipts=[json.loads(x) for x in Path('receipts.jsonl').read_text().splitlines()]
assert len(receipts)==len(set(r['key'] for r in receipts))==180
assert len(set(r['sha256'] for r in receipts))==180
used=set(pd.read_csv('used.csv').filefracday)
newdates=set(pd.read_csv('used.csv').date)
for r in receipts:
 assert int(r['key'][1:]) not in used
 f=Path('ztf')/(r['key']+'.fits')
 if f.exists():assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
def pooled(v,days):
 return pd.DataFrame(np.clip(v,-3.5,3.5)).groupby(days).mean().values
def summarize(name,vals,days):
 a=pooled(vals[:,:437],days)
 h=score(a)
 u=np.array([score(np.delete(a,i,axis=0)) for i in range(len(a))])
 nk=np.nanmax(abs(u[:,1:]),axis=1)
 return dict(group=name,images=len(vals),days=len(a),pos=int((a[:,0]>0).sum()),max_pos_ctrl=int(np.max((a[:,1:]>0).sum(0))),score=h[0],max_ctrl=np.max(abs(h[1:])),beat=int(sum(abs(h[1:])>=abs(h[0]))),jack_min=u[:,0].min(),jack_max=u[:,0].max(),jack_above_max=int(sum(u[:,0]>nk)),jack_gt5=int(sum(u[:,0]>5)))
res=[]
for t in 'SD':
 a,x=read(t);b,y=read('B'+t)
 assert set(a.frame).isdisjoint(b.frame)
 q=pd.concat([a,b],ignore_index=True);v=np.vstack([x,y]);r=q.band=='zr';g=q.band=='zg'
 assert set(q.frame)==set(int(z['key'][1:]) for z in receipts)
 m=(~q.date.isin(newdates))
 for key,mask in [('combined',q.frame>0),('unseen dates',m),('unseen Jul onward',m & (q.date>='2026-07')),('g',g),('r',r),('Stage B r',r&q.frame.isin(b.frame)),('r unseen dates',m&r),('r overlapping dates',~m&r),('r Jul onward',r&(q.date>='2026-07'))]:
  res.append(summarize(t+' '+key,v[mask],q.date[mask].values))
 d=pd.DataFrame(np.clip(v[:,:437],-3.5,3.5)).groupby(q.date.values).mean()
 d.to_csv(t+'-calendar.csv',float_format='%.9g')
r=pd.DataFrame(res)
r.to_csv('robustness.csv',index=False)
print(r.round(3).to_string(index=False))
