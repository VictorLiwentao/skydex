import numpy as np,pandas as pd
a=pd.read_csv('paired.csv');raw,sky=np.load('both.npy')
rows=[]
for (n,s,r),q in a.groupby(['target','sample','run']):
 y=np.nanmean(np.clip((raw-sky)[q.index],-4,4),axis=0)
 rows.append([n,s,r,q.date.iloc[0],y[0],*np.nanpercentile(y[1:],[2.5,97.5]),int((abs(q.sky)>3).any())])
d=pd.DataFrame(rows,columns='target sample run date response p025 p975 flagged'.split())
d['flagged']=d.flagged.astype(bool);d.to_csv('night-bands.csv',index=False)
