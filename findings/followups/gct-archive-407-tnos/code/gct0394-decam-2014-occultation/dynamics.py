"""GCT0394 dynamical consistency test."""
from pathlib import Path
import numpy as np, pandas as pd, sys, rebound as rb, time
from jplephem.spk import SPK
base=Path(__file__).resolve().parent;import os;src=base
p=src;d=np.load('late.npz');X=d['x'];C=d['C']
e=SPK.open(str(src/'de440s.bsp'))
gm=pd.read_csv(p/'gm.csv').GM.to_numpy()
au=149597870.7
def vec(t):
 return np.array([np.concatenate(e[0,i].compute_and_differentiate(2400000.5+t),axis=0)/au for i in [10,1,2,3,4,5,6,7,8]])
u=vec(60760.)
eps=np.radians(23.4392911);rs=np.array([[1,0,0],[0,np.cos(eps),np.sin(eps)],[0,-np.sin(eps),np.cos(eps)]])
def dyn(step,n,span):
 # Group Sun and terrestrial system masses at their common barycenter.
 cm=np.average(u[:5],axis=0,weights=gm[:5])
 sim=rb.Simulation();sim.G=1.
 rng=np.random.default_rng(342559)
 c=np.linalg.cholesky((C+C.T)*.5)
 samples=np.vstack((X,X+c.T,X-c.T,X+rng.normal(size=(30,6))@c.T))[:n]
 for idx,state in enumerate(np.vstack((cm,u[5:],samples))):
  mass=([gm[:5].sum()]+list(gm[5:])+[0.]*n)[idx]
  x,y,z=rs@state[:3];vx,vy,vz=rs@state[3:]
  sim.add(m=mass,x=x,y=y,z=z,vx=vx,vy=vy,vz=vz)
 sim.N_active=5;sim.move_to_com();sim.integrator='whfast';sim.dt=step*365.25;sim.ri_whfast.safe_mode=0;sim.ri_whfast.corrector=0
 en=sim.energy();enmax=0;start=time.monotonic()
 records=[]
 for j,year in enumerate(np.arange(0,span+1,100)):
  if j:sim.integrate(365.25*year,exact_finish_time=0)
  sim.synchronize()
  enmax=max(enmax,abs(sim.energy()/en-1))
  origin=sim.com(first=0,last=5)
  orb=[q.orbit(primary=origin) for q in sim.particles[5:]]
  nep=sim.particles[4].orbit(primary=sim.com(first=0,last=4))
  records.append([[o.a,o.e,o.a*(1-o.e),o.inc*180/np.pi, o.l,o.pomega,o.Omega,nep.l,nep.pomega,sim.particles[k+5]**sim.particles[4]] for k,o in enumerate(orb)])
  if j%1000==0:print(year,round(time.monotonic()-start,2),enmax,flush=True)
 Xs=np.array(records)
 a,b,q,i,L,V,O,Ln,Vn,dist=Xs.transpose(2,0,1)
 rows=[]
 for j,s in [(3,2),(17,11),(14,9),(20,13),(31,20),(37,24)]:
  for m in range((j-s)//2+1):
   th=(j*L-s*Ln-(j-s-2*m)*V-2*m*O)%(np.pi*2)
   gap=np.max(np.diff(np.sort(th,axis=0),axis=0,append=np.min(th,axis=0)[None,:]+np.pi*2),axis=0)
   drift=np.ptp(np.unwrap(th,axis=0),axis=0)/(np.pi*2)
   rows.append([j,s,2*m,np.degrees(gap.max()),drift.min(),drift[0],drift.max()])
 print('a, q, i, distance',a.min(),a.max(),q.min(),q.max(),i.min(),i.max(),dist.min(),enmax,flush=True)
 label='dyn'+str(step)+'-'+str(span)
 pd.DataFrame(rows,columns='p k node maxgap_deg min_wind nominal_wind max_wind'.split()).to_csv(base/(label+'angles.csv'),index=False)
 out=pd.DataFrame(dict(amin=a.min(0),amax=a.max(0),qmin=q.min(0),qmax=q.max(0),imin=i.min(0),imax=i.max(0),dmin=dist.min(0)))
 out['dEmax']=enmax;out.to_csv(base/(label+'.csv'),index=False)
 if span<=1000000:np.savez_compressed(label+'.npz',x=Xs)
if __name__=='__main__':
 sys.path.insert(0,str(p))
 if len(sys.argv)==1:raise ValueError()
 else:dyn(float(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
