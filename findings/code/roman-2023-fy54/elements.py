"""Compute osculating elements (au and degrees) from the ICRS-barycentric solution."""
import math,json
from pathlib import Path
import numpy as np,pandas as pd
def state(role):
    b=pd.read_csv('dynamics/solutions.csv').set_index('role').loc[role]
    z=b[['z'+str(i) for i in range(6)]].to_numpy(float)
    return z
def derive(z,barycentric=False):
    b=pd.read_csv('gm.csv')
    mu=b.GM.sum() if barycentric else b.GM.values[0]
    Y=z.copy()
    if not barycentric:Y=Y-b[['x','y','z','vx','vy','vz']].iloc[0].to_numpy(float)
    e=np.deg2rad(84381.448/3600.)
    c,s=np.cos(e),np.sin(e)
    A=np.array([[1.,0.,0.],[0.,c,s],[0.,-s,c]])
    r=A@Y[:3];v=A@Y[3:]
    norm=np.linalg.norm
    h=np.cross(r,v);u=h/norm(h)
    N=np.cross([0.,0.,1.],u);N/=norm(N)
    i=np.arccos(u[2])
    ev=np.cross(v,h)/mu-r/norm(r);ecc=norm(ev)
    a=1./(2./norm(r)-v@v/mu)
    node=np.arctan2(N[1],N[0])
    peri=np.arctan2(ev@np.cross(u,N),ev@N)
    anomaly=np.arctan2(r@v/np.sqrt(mu*a),1.-norm(r)/a)
    M=anomaly-ecc*np.sin(anomaly)
    deg=lambda x:float(np.rad2deg(x)%360.)
    return dict(epoch=2461200.5,a=float(a),e=float(ecc),i=deg(i),node=deg(node),peri=deg(peri),M0=deg(M),n=deg(np.sqrt(mu/a**3)))
def run():
    v=[]
    for k in ['baseline','old','common','midpoint','no-training','loose','wide']:
        for bary in [False,True]:
            el=derive(state(k),bary)
            v.append(dict(role=k,center='barycentric' if bary else 'heliocentric',**el,q=el['a']*(1-el['e']),years=360./el['n']/365.25))
    q=pd.DataFrame(v)
    q.to_csv('dynamics/elements.csv',index=False)
    print(q.iloc[:4].round(6).to_string(index=False))
if __name__=='__main__':run()
