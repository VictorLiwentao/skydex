"""Nonlinear orbit-profile forecast. Constrain the actual geocentric sky angle at the forecast epoch.
Both extrema follow the cost surface by local tangent iterations and independent constrained optimization.
"""
from archivevisits import *
from scipy.optimize import minimize
from scipy.linalg import solve_triangular
def Aaxis(m,z,C):
    r,J,K,H=m.pred(z)
    n=H[-1];a,b=radec(n);_,E=axes(a,b)
    v=K[-1,3:6];x=K[-1,6:24].reshape(3,6)
    G=(x-v[:,None]*(n@x)/(light+n@v))/norm(K[-1,:3]-m.obs[-1])
    B=E@G*sec
    lam,T=np.linalg.eigh(B@C@B.T);a=T[:,1];a*=np.sign(a[0])
    return n,a@E,np.sqrt(lam[1])
def energy(z):
    mu=sum(GM)
    m=norm(z[:3])
    return ((z[3:]@z[3:])*m/mu-2.),np.r_[z[:3]/m*(z[3:]@z[3:]),2*m*z[3:]]/mu
def projected(m,z,n,e):
    r,J,K,H=m.pred(z)
    h=H[-1];v=K[-1,3:6];x=K[-1,6:24].reshape(3,6)
    X=n@h;Y=e@h
    G=(x-v[:,None]*(h@x)/(light+h@v))/norm(K[-1,:3]-m.obs[-1])
    grad=(X*e-Y*n)@G/(X*X+Y*Y)
    return np.arctan2(Y,X)*sec,grad*sec
def profile(role,sigma=1.,bound=True):
    include='old' not in role
    q=combined()
    if not include:q=q.iloc[:6].copy()
    d=pd.concat([q,geocentre(Time(['2027-02-20'],scale='utc'))],ignore_index=True)
    m=fit(d)
    cfg=dict(g=.35,r=.05,rom=.10,night=.15,station=.10) if 'loose' in role else {}
    W=np.linalg.inv(np.linalg.cholesky(covariance(q,**cfg)))
    z,C=state(role)
    n,e,s=Aaxis(m,z,C)
    # Whitening via physical Jacobian QR avoids Cholesky loss from the narrow direction.
    r,J,*_=m.pred(z)
    F=np.linalg.inv(np.linalg.qr(np.einsum('ij,jab->iab',W,J[:-1]).reshape(-1,6))[1])
    val=np.sum((W@r[:-1])**2)
    def residual(b):
        r,J,*_=m.pred(z+F@b)
        y=W@r[:-1];K=np.einsum('ij,jab->iab',W,J[:-1]@F)
        return (y*y).sum(),2*np.einsum('ia,iab->b',y,K)
    def chi(b):
        f,J=residual(b)
        return val+sigma**2-f,-J
    def bind(b):
        f,J=energy(z+F@b)
        return -f,-J@F
    def target(b):
        f,J=projected(m,z+F@b,n,e)
        return sign*f/s,sign*J@F/s
    output=[]
    for sign in [-1,1]:
        b=np.zeros(6)
        # Gauss-Newton continuation optimizing an angle at fixed cost, following the bound if reached.
        active=False
        for it in range(30):
            v=z+F@b
            r,J,*_=m.pred(v)
            f,g=target(b)
            y=(W@r[:-1]).ravel()
            M=np.einsum('ij,jab->iab',W,J[:-1]@F).reshape(-1,6)
            C1=np.linalg.inv(M.T@M)
            d=-C1@(M.T@y)
            h=C1@g
            if active:
                E,G=bind(b)
                d-=C1@G*((G@d+E)/(G@C1@G))
                h-=C1@G*((G@h)/(G@C1@G))
            slack=val+sigma**2-norm(y+M@d)**2
            if slack<0:break
            step=d-h*np.sqrt(slack/(g@h))
            if bound and not active and bind(b+step)[0]<0:
                active=True
                continue
            b+=step
            if norm(step)<1.e-6:break
        optargs=[dict(type='ineq',fun=lambda x:chi(x)[0],jac=lambda x:chi(x)[1])]
        if bound:optargs.append(dict(type='ineq',fun=lambda x:bind(x)[0],jac=lambda x:bind(x)[1]))
        opt=minimize(target,b,jac=True,method='SLSQP',constraints=optargs,
                     options=dict(maxiter=65,ftol=1.e-8))
        dx=norm(opt.x-b)
        best=opt.x if np.isfinite(opt.fun) and chi(opt.x)[0]>-1.e-5 and abs(chi(opt.x)[0])<abs(chi(b)[0])+1.e-6 else b
        v=z+F@best
        f=projected(m,v,n,e)[0];E=energy(v)[0]
        record=dict(role=role,delta=sigma**2,limit='bound' if bound else 'free',direction='west' if sign>0 else 'east',
                    smajor=s,offset=f,energy=E,raw_cost=residual(best)[0],misfit=-chi(best)[0],
                    steps=it+1,verified=opt.success,dx=dx,**elements(v),
                    **{'z'+str(k):a for k,a in enumerate(v)})
        output.append(record)
        print(role,sigma,record['direction'],record['limit'],'linear/angle/E/misfit',np.round([s,f,E,record['misfit']],6),'it',it+1,opt.success,'dx',round(dx,5),flush=True)
    return output
if __name__=='__main__':
    g=[]
    for role in ['baseline','old','loose','old-loose']:
        for s in [1.,3.]:
            p=profile(role,s,bound=False);g.extend(p)
            if max(x['energy'] for x in p)>0:g.extend(profile(role,s,bound=True))
            pd.DataFrame(g).to_csv('dynamics/profile.csv',index=False)
