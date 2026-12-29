from downps import *
d=pd.read_csv('warps.csv')
d['rank']=d['filter'].map({'r':0,'i':0,'g':1,'z':2})
d=d[(d.badflag==0)&(d.err<1)].sort_values(['rank','sep']).copy()
d['num']=d.groupby(['target','rank']).cumcount()
print(d.groupby('target')['filter'].value_counts(),flush=True)
d=d[(d['num']<32)&(d['rank']<2)].sort_values(['rank','num'])
d.to_csv('attempted.csv',index=False)
with ThreadPoolExecutor(4) as pool:list(pool.map(work,d.itertuples(index=False)))
