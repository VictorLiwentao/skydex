from pathlib import Path
import pandas as pd, numpy as np
def test(y):
 m=np.nanmean(np.clip(y,-4,4),axis=0);m[np.isfinite(y).sum(0)<len(y)*.8]=np.nan
 center=np.nanmedian(m[1:]);sd=1.4826*np.nanmedian(abs(m[1:]-center));w=(m-center)/sd
 return [w[0],np.nanmax(abs(w[1:])),int((abs(w[1:])>=abs(w[0])).sum()),int(np.isfinite(w[1:]).sum())]
def diagnostics():
 a=pd.read_csv('paired.csv');raw,off=np.load('both.npy');d=raw-off
 report=[];dates=[]
 for (t,s),v in a.groupby(['target','sample']):
  dirty=v.groupby('run').sky.apply(lambda k:(abs(k)>3).any())
  v=v.copy()
  v['dirty']=v.run.map(dirty)
  for run,u in v.groupby('run'):
   wi=u.index
   dates.append([t,s,run,u.date.iloc[0],u.dirty.iloc[0],u['diff'].min(),*test(d[wi])])
  for key,u in [('all',v),('clean',v[~v.dirty]),('r',v[v.band=='r']),('i',v[v.band=='i']),('half1',v.sort_values('time').iloc[0::4]),('half2',v.sort_values('time').iloc[2::4])]:
   if not len(u):continue
   wi=u.index;z=test(d[wi]);one=[]
   for night in u.run.unique():
    if len(u[u.run!=night])==0:continue
    x=test(d[u[u.run!=night].index]);one.append(x)
   report.append([t,s,key,len(u),u.run.nunique(),int((u.groupby('run')['diff'].sum()>0).sum()),*z,min([j[0] for j in one],default=np.nan),max([j[2] for j in one],default=np.nan)])
 r=pd.DataFrame(report,columns='target sample group n nights positive score largest beat ctr min_loo worst_loo_count'.split())
 r.to_csv('diagnostics.csv',index=False)
 k=pd.DataFrame(dates,columns='target sample run date flagged min_band score largest beat ctr'.split())
 k['strong']=(k.min_band>0)&(k.score>5)&~k.flagged
 k.to_csv('dates.csv',index=False)
 print(k[k.strong].groupby(['target','sample']).date.agg(['size','min','max']).to_string())
 print(r[(r['sample']=='other')&(r['group'].isin(['all','clean','r','i']))].round(2).to_string(index=False))
if __name__=='__main__':diagnostics()
