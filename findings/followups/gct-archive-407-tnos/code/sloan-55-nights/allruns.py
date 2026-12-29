from sloan import *
s=np.load('state.npz')
plans=[]
d=runs[(runs.rerun==40)&(runs.mjd.between(53400,54500))].drop_duplicates('run')
for target in ('GCT0290','GCT0275','GCT0232','FMG1007'):
 a=d.copy();a[['ra','dec']]=predict(s[target+'_joint'],s[target+'_T'].item(),d.mjd.to_numpy()+.25)
 a.ra=(a.ra+180)%360-180
 x=a.dec+np.where(a.side=='N',1.06,1.27)
 a=a[(a.ra>a.start-.3)&(a.ra<a.stop+.3)&(x>-.03)&(x<2.37)&(((x+.02)%.4198)<.275)]
 a=a[~a.run.isin(itf[itf.name==target].run)]
 plans.append(a.assign(target=target))
a=pd.concat(plans)
a.to_csv('plans.csv',index=False);print(a.groupby('target').size(),a.run.nunique(),flush=True)
with cf.ThreadPoolExecutor(3) as e:list(e.map(get,[trans(n) for n in a.run.unique()]))
