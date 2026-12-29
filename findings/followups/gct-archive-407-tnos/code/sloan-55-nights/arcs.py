"""Topocentric dynamics fit with correlated error floors, treating each site-date as a group."""
from solar import *
from scipy.optimize import least_squares
from scipy.linalg import solve_triangular
training=pd.read_csv('training.csv',dtype={'detection_id':str})
s=pd.read_csv('selected.csv').set_index('catalogue_name')
matched=pd.read_csv('subset.csv',dtype={'site':str})
targets={'NSC0238':'GCT0275','NSC0193':'GCT0232','NSC0283':'GCT0027','NSC0186':'GCT0265','NSC0297':'GCT0304','NSC0293':'GCT0128','NSC0226':'FMG1007','NSC0237':'GCT0290','NSC0244':'GCT0289','NSC0528':'GCT0045'}
def init(name):
 r=s.loc[name]
 return np.array([r.x_au,r.y_au,r.z_au,r.vx_au_d,r.vy_au_d,r.vz_au_d]),r.epoch_mjd_tdb
def rows(name):
 w=training[training.catalogue_name==name].copy().rename(columns=dict(ra_deg='ra',dec_deg='dec',mjd_mid_utc='mjd',station='site',exposure='label',pos_err_arcsec='sigma'))
 y=matched[matched.name==name].copy()
 y=y[y.site.isin(['705','V00','R87'])|((name=='NSC0293')&(y.label=='RL025QY'))]
 y['sigma']=np.where(y.site=='705',.30,.18)
 w['origin']='training';y['origin']='test'
 k=pd.concat([v[['label','mjd','ra','dec','site','sigma','origin']] for v in [w,y]],ignore_index=True)
 k['date']=Time(k.mjd.values,format='mjd').iso.astype(str)
 k['date']=k.date.str[:10]
 return k.sort_values('mjd').reset_index(drop=True)
def geom(d,T):
 t,o,_,ok=sky(d.mjd.values,d.site)
 assert ok.all()
 return Motion(T,t,o,step=2.),axes(d.ra.values,d.dec.values)
def modelerr(q,x,C,b):
 m,(u,e,n)=q
 y=m.path(x)-u
 res=np.stack([(y*e).sum(1),(y*n).sum(1)],axis=-1)*sec
 h=np.stack([.5*(m.path(x+k)-m.path(x-k)) for k in np.linalg.cholesky(C).T],axis=1)*sec
 h=h@np.stack([e,n],axis=-1)
 cov=h.transpose(0,2,1)@h
 eig=np.sqrt(np.linalg.eigvalsh(cov))
 dist=np.sqrt(np.einsum('ni,nij,nj->n',res,np.linalg.inv(cov+np.eye(2)*b[:,None,None]**2),res))
 return res,eig,dist
def floor(d):
 return np.select([d.site=='705',d.site=='V00'],[.25,.18],default=.10)
def fit(d,x0,T,scale=1.):
 m,(u,e,n)=geom(d,T)
 f=floor(d)*scale
 M=np.diag(d.sigma.values**2)+np.outer(f,f)*(d.date.values[:,None]==d.date.values[None,:])
 L=np.linalg.inv(np.linalg.cholesky(M))
 def residuals(x):
  v=m.path(x)-u
  return (L@np.stack([(v*e).sum(1),(v*n).sum(1)],axis=-1)).ravel()*sec
 a=np.array([1e-5]*3+[1e-7]*3)
 def derivative(x):
  return np.stack([(residuals(x+h)-residuals(x-h))/(2*b) for h,b in zip(np.diag(a),a)],axis=1)
 r=least_squares(residuals,x0,jac=derivative,x_scale='jac',ftol=1.e-11,xtol=1.e-13,max_nfev=100)
 assert r.success
 return r.x,np.linalg.inv(r.jac.T@r.jac),r.fun@r.fun
def axis(x):
 return 1./(2/norm(x[:3])-np.sum(x[3:]**2)/gmasses.sum())
def ae(x,C):
 return norm(np.array([(axis(x+k)-axis(x-k))/2 for k in np.linalg.cholesky(C).T]))
def span(d):return (d.mjd.max()-d.mjd.min())/365.25
def run():
 output=[];detail=[];splits=[];models={}
 for name,target in targets.items():
  x0,T=init(name);d=rows(name)
  a=d[d.origin=='training'];b=d[d.origin=='test']
  print(target,len(a),len(b),flush=True)
  for sc in [.5,1.,2.]:
   x,C,chi=fit(a,x0,T,sc)
   y,U,chi2=fit(d,x0,T,sc)
   er=np.hypot(b.sigma.values,sc*floor(b))
   res,sd,n=modelerr(geom(b,T),x,C,er)
   joint,j_sd,_=modelerr(geom(b,T),y,U,er)
   output.append(dict(nsc=name,target=target,scale=sc,train=len(a),test=len(b),test_dates=b.date.nunique(),old_arc=span(a),new_arc=span(d),old_a=axis(x),old_sd=ae(x,C),new_a=axis(y),new_sd=ae(y,U),factor=ae(x,C)/ae(y,U),pred_max=norm(res).max(),radial_max=max(n),joint_max=norm(joint).max(),chi0=chi,chi1=chi2,delta_chi=chi2-chi))
   if sc==1.:
    for suffix,z,G in [('prior',x,C),('joint',y,U)]:
     models[target+'_'+suffix]=z;models[target+'_'+suffix+'C']=G
    models[target+'_T']=T
    k=b.copy();k['name']=target;k[['e','n']]=res;k[['minor','major']]=sd;k['normalized']=n;k[['e_fit','n_fit']]=joint
    detail.append(k)
    for label,z in b.groupby('label'):
     x1,C1,c=fit(d[d.label!=label],x0,T,sc)
     er=np.hypot(z.sigma.values,floor(z))
     rr,ss,nn=modelerr(geom(z,T),x1,C1,er)
     delta=np.linalg.norm(rr[-1]-rr[0])
     splits.append(dict(target=target,label=label,date=z.date.min(),n=len(z),omitted_max=norm(rr).max(),major=max(ss[:,1]),max_radial=max(nn),diff=delta))
 f=pd.DataFrame(output);f.to_csv('fits.csv',index=False)
 pd.concat(detail).to_csv('residuals.csv',index=False)
 v=pd.DataFrame(splits);v.to_csv('splits.csv',index=False)
 np.savez('state.npz',**models)
 print(f[f.scale==1].drop(columns=['scale','train','test_dates']).round(4).to_string(index=False))
 print(v.round(3).to_string(index=False))
if __name__=='__main__':run()
