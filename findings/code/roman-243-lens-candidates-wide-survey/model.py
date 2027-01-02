"""Pixel-level fit of one Roman cut-out: galaxy light (1 or 2 Sersics) plus either a lensed source (SIE + shear) or unlensed rivals.
Amplitudes are solved linearly (non-negative) at every step."""
import numpy as np
from scipy.optimize import least_squares,nnls
from scipy.signal import fftconvolve
PX=0.055
def grid(n,sub=1):
    c=(n-1)/2.;a=(np.arange(n)-c)*PX;return np.meshgrid(a,a)
def sersic(X,Y,x0,y0,re,n,q,pa):
    ct,st=np.cos(pa),np.sin(pa);u=(X-x0)*ct+(Y-y0)*st;v=-(X-x0)*st+(Y-y0)*ct;r=np.sqrt(q*u*u+v*v/q+1e-6);b=2*n-1/3+0.009876/n
    return np.exp(-b*((r/re)**(1/n)-1))
def sie(X,Y,te,x0,y0,q,pa,g1,g2):
    """deflection of a singular isothermal ellipsoid (Kormann form, mean radius te) plus shear"""
    q=min(max(q,.2),.9999);ct,st=np.cos(pa),np.sin(pa);u=(X-x0)*ct+(Y-y0)*st;v=-(X-x0)*st+(Y-y0)*ct
    s=1e-3;psi=np.sqrt(q*q*(s*s+u*u)+v*v);f=np.sqrt(1-q*q);k=te*np.sqrt(q)/f
    au=k*np.arctan(f*u/(psi+s));av=k*np.arctanh(np.clip(f*v/(psi+q*q*s),-.999999,.999999))
    return au*ct-av*st+g1*(X-x0)+g2*(Y-y0),au*st+av*ct+g2*(X-x0)-g1*(Y-y0)
class Fit:
    def __init__(s,I,sig,psf,mask=None,gain=None):
        s.I=I;s.n=I.shape[0];s.X,s.Y=grid(s.n);s.psf=psf/psf.sum()
        s.w=1/np.sqrt(sig**2+(np.maximum(I,0)*gain if gain is not None else 0)+(0.02*np.maximum(I,0))**2)
        if mask is not None: s.w=s.w*mask
        s.on=s.w>0
        # finer grid for the lensed source and the galaxy centre
        s.F=2;a=((np.arange(s.n*s.F)+.5)/s.F-.5-(s.n-1)/2.)*PX;s.XF,s.YF=np.meshgrid(a,a)
    def conv(s,M): return fftconvolve(M,s.psf,mode='same')
    def bin(s,M): return M.reshape(s.n,s.F,s.n,s.F).mean((1,3))
    def gal(s,p): # x0,y0, (lre,n,q,pa)xk
        return [s.conv(s.bin(sersic(s.XF,s.YF,p[0],p[1],np.exp(p[2+4*k]),p[3+4*k],p[4+4*k],p[5+4*k]))) for k in range((len(p)-2)//4)]
    def src(s,m,q): # m: te,x0,y0,q,pa,g1,g2 ; q: (sx,sy,lre,n,q,pa)xk
        ax,ay=sie(s.XF,s.YF,*m);U,V=s.XF-ax,s.YF-ay
        return [s.conv(s.bin(sersic(U,V,q[6*k],q[6*k+1],np.exp(q[6*k+2]),q[6*k+3],q[6*k+4],q[6*k+5]))) for k in range(len(q)//6)]
    def free(s,q): return [s.conv(s.bin(sersic(s.XF,s.YF,q[6*k],q[6*k+1],np.exp(q[6*k+2]),q[6*k+3],q[6*k+4],q[6*k+5]))) for k in range(len(q)//6)]
    def ring(s,q): # r0,width,q,pa,x0,y0, + m=1,2 modulation handled as separate non-negative templates
        ct,st=np.cos(q[3]),np.sin(q[3]);X,Y=s.XF-q[4],s.YF-q[5];u=X*ct+Y*st;v=-X*st+Y*ct;r=np.sqrt(q[2]*u*u+v*v/q[2]);t=np.arctan2(v,u);g=np.exp(-.5*((r-q[0])/q[1])**2)
        return [s.conv(s.bin(g*h)) for h in ((1+np.cos(t))/2,(1-np.cos(t))/2,(1+np.sin(t))/2,(1-np.sin(t))/2)]
    def solve(s,T):
        A=np.stack([(t*s.w)[s.on] for t in T]+[s.w[s.on]],1);b=(s.I*s.w)[s.on]
        c,_=nnls(np.c_[A,-A[:,-1]],b,maxiter=200);M=sum(ci*t for ci,t in zip(c,T))+c[len(T)]-c[len(T)+1];return c,M
    def run(s,build,p0,lo,hi,nfev=60):
        p0=np.clip(p0,np.array(lo)+1e-6,np.array(hi)-1e-6)
        f=lambda p:((s.I-s.solve(build(p))[1])*s.w)[s.on]
        r=least_squares(f,p0,bounds=(lo,hi),x_scale=np.maximum((np.array(hi)-np.array(lo))*.1,1e-3),max_nfev=nfev,diff_step=1e-3)
        c,M=s.solve(build(r.x));return r.x,2*r.cost,c,M
