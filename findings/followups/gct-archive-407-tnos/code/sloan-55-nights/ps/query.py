from solar import *
from concurrent.futures import ThreadPoolExecutor
import requests,hashlib
s=np.load('state.npz')
targets=['GCT0265','GCT0304','GCT0027','GCT0290','GCT0275','GCT0232']
def path(name,ts):
 t,o,_,ok=sky(ts,['F51']*len(ts));assert ok.all()
 m=Motion(float(s[name+'_T']),t,o,step=2.)
 u=m.path(s[name+'_joint']);r,d=ang(u)
 z=s[name+'_joint'];C=s[name+'_jointC']
 dev=np.stack([.5*(m.path(z+c)-m.path(z-c)) for c in np.linalg.cholesky(C).T],axis=1)*sec
 l=dev@np.stack(axes(r,d)[1:],axis=-1)
 sig=np.sqrt(np.linalg.eigvalsh(l.transpose(0,2,1)@l)[:,1])
 return r,d,sig
def ask(item):
 name,k,a=item;p=Path('ps/raw')/f'{name}-{k}.txt'
 if p.exists():return
 try:
  r=requests.post('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py',files={'file':('targets.dat',''.join(f'{u:.7f} {v:+.7f}\n' for u,v in a))},data=dict(type='warp',format='txt'),timeout=58)
  print(p.name,r.status_code,len(r.content),flush=True)
  if r.ok and r.content.startswith(b'projcell'):p.write_bytes(r.content)
 except Exception as e:print(str(e)[:89],flush=True)
def collate():
 out=[]
 for n in targets:
  files=list(Path('ps/raw').glob(n+'*.txt'))
  if not files:continue
  d=pd.concat([pd.read_csv(f,sep=r'\s+') for f in files]);d=d[d.mjd<57023].copy()
  if not len(d):continue
  t,inv=np.unique(d.mjd.values,return_inverse=True);r,b,u=path(n,t)
  d['pta']=r[inv];d['ptd']=b[inv];d['err']=u[inv];d['sep']=norm(axes(d.pta,d.ptd)[0]-axes(d.ra,d.dec)[0])*sec
  d=d.sort_values('sep').drop_duplicates('mjd')
  d=d[(d.sep<550)&(d['filter'].isin(list('griz')))].sort_values('mjd')
  d['target']=n;out.append(d)
 if out:
  q=pd.concat(out);q.to_csv('ps/warps.csv',index=False);print(q.groupby('target').err.agg(['size','min','max']))
if __name__=='__main__':
 jobs=[]
 for n in targets:
  t=np.arange(55050.,57024.,5.)
  ra,de,_=path(n,t)
  mask=np.einsum('ij,ij->i',axes(ra,de)[0],unit(-eph[0,3].compute(2400000.5+t).T))<.25
  a=np.c_[ra[mask],de[mask]]
  jobs.extend([(n,j,a[j:j+35]) for j in range(0,len(a),35)])
 with ThreadPoolExecutor(3) as e:list(e.map(ask,jobs))
 collate()
