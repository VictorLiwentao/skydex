from fit import *
from track import vector,track,radec
from scipy.linalg import null_space
def load():
    g=ground('2023 FY54')
    w=roman(12)
    q=pd.concat([g,w],ignore_index=True)
    q.loc[q.site=='289',['ox','oy','oz']]=vector('-211')(w.t.values)
    m=fit(q)
    z0=kepler('2023 FY54')
    return z0,q,m
def constraints(z0):
    S,V=sun.compute_and_differentiate(e0+2400000.5)
    scale=au/86400.
    N=z0[:3]-S/au
    E=N/norm(N)
    anchor=np.r_[np.zeros(3),E]
    a=anchor@z0-E@V/au
    print('Initial signed velocity',a*scale,'km/s',flush=True)
    F=null_space(anchor[None,:])
    return E,F,E@V/au,scale
def elements(z):
    S,V=sun.compute_and_differentiate(e0+2400000.5)
    p=z[:3]-S/au
    v=z[3:]-V/au
    h=np.cross(p,v)
    en=(-2./norm(p)+(v@v)/GM[0])
    a=-1./en
    e=norm(np.cross(v,h)/GM[0]-p/norm(p))
    peri=a*(1.-e)
    inc=np.rad2deg(np.arccos((np.cos(eps)*h[2]-np.sin(eps)*h[1])/norm(h)))
    return dict(a=a,e=e,peri=peri,inc=inc,radius=norm(p),speed=norm(v)*au/86400.)
def run():
    z0,q,m=load()
    E,F,b,scale=constraints(z0)
    G=(q.site!='289').values
    hold=~G
    best=m.run(z0,hold,quiet=True)[0]
    vr0=scale*(best[3:]@E-b)
    print('best velocity',vr0,flush=True)
    ref=track(q.t.values[6:])
    n,A=axes(*ref.T)
    rho=np.arange(-5.8,5.81,.2)
    results=[]
    for sign in [-1,1]:
        z=best.copy()
        for vr in (rho[rho<vr0][::-1] if sign<0 else np.r_[vr0,rho[rho>=vr0]]):
            d=np.r_[np.zeros(3),E]*(vr/scale+b)
            f=lambda w:m.pred(d+F@w)[0][G].ravel()
            g=lambda w:(m.pred(d+F@w)[1][G]@F).reshape(-1,5)
            opt=least_squares(f,F.T@z,jac=g,method='lm',x_scale='jac',ftol=3.e-9,xtol=2.e-12,max_nfev=10)
            z=d+F@opt.x
            r,D,K,H=m.pred(z)
            h=H[hold];ra,dec=radec(h)
            t=(m.t[hold]-m.t[hold][0])*24.
            dx,dy=np.polyfit(t,np.c_[ra*np.cos(np.deg2rad(dec[0])),dec]*3600,1)[0]
            offset=(A@(h-n)[:,:,None])[:,:,0]*sec
            cov=(D[hold][0]@F)@np.linalg.inv(opt.jac.T@opt.jac)@(D[hold][0]@F).T
            major=np.sqrt(np.linalg.eigvalsh(cov).max())
            el=elements(z)
            rec=dict(vr=vr,cost=2*opt.cost,chi=2*opt.cost/.21**2,conditional=major,err=max(norm(r[G])),
                     ra=ra[0],dec=dec[0],east=dx,north=dy,de=offset[0,0],dn=offset[0,1],
                     **el,**{'z'+str(i):k for i,k in enumerate(z)})
            results.append(rec)
            if len(results)%5==1:print('vr',round(vr,2),'east offset',round(rec['de'],1),'north',round(rec['dn'],2),'cost',round(rec['cost'],3),'r',round(rec['radius'],1),'e',round(rec['e'],3),flush=True)
            pd.DataFrame(results).sort_values('de').to_csv('corridor.csv',index=False)
    d=pd.DataFrame(results);b=d[d.e<1]
    print('bound points',len(b),b.de.min(),b.de.max(),b.err.max(),b.conditional.max())
    for order in range(1,5):
        p=np.polynomial.Polynomial.fit(b.de,b.dn,order)
        print(order,'max fit err',max(abs(p(b.de)-b.dn)))
if __name__=='__main__':run()
