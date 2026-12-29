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
