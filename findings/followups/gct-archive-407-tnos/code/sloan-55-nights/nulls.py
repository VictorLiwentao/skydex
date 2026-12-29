from arcs import *
w=pd.read_csv('all.csv' if Path('all.csv').exists() else 'sloan.csv',dtype={'site':str})
w=w[(w.site=='705')&(w.ok)&(w.elapsed>300)&(w.class1!='itf')].copy()
w=w[w.groupby(['name','label']).line.transform('size')>=2]
w['date']=Time(w.mjd.values,format='mjd').iso.astype(str);w.date=w.date.str[:10];w['sigma']=.30
w.to_csv('sloan.csv',index=False)
base=pd.read_csv('Table_S5_linked_detections.csv',dtype={'detection_id':str}) if Path('Table_S5_linked_detections.csv').exists() else pd.read_csv('sloan-training.csv')
base=base[base.catalogue_name.isin(w.name)].copy()
base.to_csv('sloan-training.csv',index=False)
s0=pd.read_csv('states.csv') if Path('states.csv').exists() else pd.read_csv('sloan-states.csv')
s0=s0[s0.catalogue_name.isin(w.name)].copy()
s0.to_csv('sloan-states.csv',index=False)
dxy=np.mgrid[-4:5,-4:5].reshape(2,-1).T*4.
dxy=np.vstack([[0.,0.],dxy[norm(dxy)>0]])
out=[];checks=[];alln=[]
for name,v in w.groupby('name'):
 if v.date.nunique()<2:continue
 q=base[base.catalogue_name==name].copy().rename(columns=dict(ra_deg='ra',dec_deg='dec',mjd_mid_utc='mjd',station='site',exposure='label',pos_err_arcsec='sigma'))
 if not len(q):continue
 q['date']=Time(q.mjd.values,format='mjd').iso.astype(str);q.date=q.date.str[:10]
 obj=s0[s0.catalogue_name==name].iloc[0]
 z=obj[['x_au','y_au','z_au','vx_au_d','vy_au_d','vz_au_d']].values.astype(float)
 T=obj.epoch_mjd_tdb
 x0,C,chi=fit(q,z,T)
 print(name,len(q),v.label.nunique(),flush=True)
 for lab,b in v.groupby('label'):
  other=v[~v.date.isin(b.date)].reset_index(drop=True)
  if not len(other):continue
  cols=['mjd','ra','dec','site','date','sigma']
  x,C,chi1=fit(pd.concat([q[cols],b[cols]],ignore_index=True),x0,T)
  m,(u,e,n)=geom(other,T)
  y=m.path(x);shift=norm(y-m.path(z))*sec
  check=shift<85
  if not any(check):continue
  o=other[check].copy().reset_index(drop=True)
  delta=(u-y)*sec
  r=np.stack([(e*delta).sum(1),(n*delta).sum(1)],axis=-1)[check]
  dd=norm(r[:,None,:]-dxy[None,:,:])
  metric=pd.DataFrame(dd).groupby(o.label).max()
  bydate=metric.groupby(o.groupby('label').date.first()).min()
  hits=(bydate<=1.).sum().values
  good_labels=metric.index[metric[0]<=1].tolist()
  checks.append(dict(name=name,seed=lab,search_dates=len(bydate),seed_chi=chi1-chi,closest=metric[0].min(),n0=hits[0],maxctrl=hits[1:].max(),anyctrl=sum(hits[1:]>0),other=' '.join(good_labels)))
  alln.append(hits)
  for i0,l in enumerate(metric.index):
   out.append([name,lab,l,metric.loc[l,0],metric.loc[l].values[1:].min()])
p=pd.DataFrame(checks);pd.DataFrame(out,columns=['name','seed','trial','max_separation','best_control']).to_csv('pair-test.csv',index=False)
p.to_csv('seed-test.csv',index=False)
np.savetxt('control-counts.csv',alln,fmt='%d',delimiter=',')
print(p[p.n0>0].round(3).to_string(index=False))
print('seeds',len(p),'ctrl with match',sum(p.anyctrl),'more than 1 date',int((np.array(alln)[:,1:]>1).sum()))
