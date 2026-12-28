from ghost import *
from checkghost import score
import primerfetch
import ghost
def go():
 ghost.fname=primerfetch.fname
 g=pd.read_csv('comparison.csv')
 out=[]
 for n,k in g.groupby('n'):
  a,b=[k[k.d==v].iloc[0] for v in ['b4','b2']]
  try:
   x,w=patch(a);y,u=patch(b)
   P,Q,V=np.linalg.svd(w.pixel_scale_matrix)
   C=(P@V)*np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))
   stars=[]
   for z,wt in [(x,w),(y,u)]:
    l,m=wt.all_world2pix([[a.ra,a.de]],0)[0]
    i,j=int(round(l)),int(round(m))
    if not (40<i<2007 and 40<j<2007):raise ValueError('edge')
    h=z[j-12:j+13,i-12:i+13].max()
    patch0=stamps(z,wt,a.ra,a.de,C)
    if patch0 is None:raise ValueError('off target')
    stars.append((l,m,h,patch0))
   (l,m,h,v1),(l2,m2,bh,v2)=stars
   delta=np.degrees(np.arccos(np.clip(np.dot(w.pixel_scale_matrix[:,0],u.pixel_scale_matrix[:,0])/(np.linalg.norm(w.pixel_scale_matrix[:,0])*np.linalg.norm(u.pixel_scale_matrix[:,0])),-1,1)))
   tag='PRIMER-'+str(n)
   out.append(dict(pair=tag,ra=a.ra,de=a.de,idx=n,x=l,y=m,x2=l2,y2=m2,peak=h,peak2=bh,dt=(b.mjd-a.mjd)*24,roll=delta))
   np.savez_compressed(Path('proof')/(tag+'-'+str(n)+'.npz'),a=v1,b=v2)
  except Exception as e:print('skip',n,str(e)[:95])
 d=pd.DataFrame(out);s=score(d);d['p']=s[:,0,0];d['q']=s[:,1,0]
 print(d[['idx','dt','roll','peak','peak2','p','q']].round(2).to_string(index=False))
 for use in [d.idx>=0,d.idx>=4]:
  t=np.median(s[use].min(1),axis=0)
  print('n',use.sum(),np.sum(np.all(s[use,:,0]>0,axis=1)),'med',t[0],t.max(),t.argmax(),'other >=',sum(t[12:349]>=t[0]))
 d.to_csv('primer-checks.csv',index=False)
 np.save('primer-rot.npy',s)
if __name__=='__main__':go()
