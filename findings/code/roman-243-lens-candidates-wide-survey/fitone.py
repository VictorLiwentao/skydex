"""fit one candidate: light-only, lens, and two unlensed rivals. usage as module: run(files,x,y,psf)"""
import sys;sys.path.insert(0,'.')
from nat import *;from model import *
from scipy.ndimage import gaussian_filter
import time
def recentre(D,h):
    yy,xx=np.mgrid[-h:h+1,-h:h+1];cx=cy=0.
    for _ in range(8):
        w=np.maximum(D,0)*np.exp(-((xx-cx)**2+(yy-cy)**2)/18.);cx+=1.5*((w*xx).sum()/w.sum()-cx);cy+=1.5*((w*yy).sum()/w.sum()-cy)
    return cx,cy
def fit(D,S,psf,half=50,rin=0.,mask=None,verbose=False,te0=(.7,1.1,1.6,2.2),seed=0):
    """D,S full native cut-out and sigma; returns dict"""
    h=D.shape[0]//2;I=D[h-half:h+half+1,h-half:h+half+1].astype(float);sg=S[h-half:h+half+1,h-half:h+half+1].astype(float);ok=np.isfinite(sg)&(sg>0);sg=np.where(ok,sg,1.)
    F=Fit(np.where(ok,I,0),np.where(ok,sg,1.),psf,mask=(ok if mask is None else ok&mask));cx,cy=recentre(D,h);cx*=PX;cy*=PX;rg=np.random.default_rng(seed);nd=F.on.sum();out={}
    # 1 galaxy light alone: 2 Sersics, arc pixels clipped
    g0=[cx,cy,np.log(.25),2.5,.8,.5,np.log(1.),1.,.8,.5];gl=[cx-.15,cy-.15,np.log(.03),.5,.2,-7,np.log(.1),.3,.2,-7];gh=[cx+.15,cy+.15,np.log(3),6,1,7,np.log(6),4,1,7]
    w0=F.w.copy();best=None
    for pa in (0.3,1.9):
        g0[5]=g0[9]=pa;F.w=w0.copy()
        for it in range(3):
            p,c2,c,M=F.run(F.gal,g0 if it==0 else p,gl,gh,nfev=25);r=(F.I-M)*w0;rs=gaussian_filter(r,1.5)*5;F.w=np.where(rs>4,0,w0)
        F.w=w0;p2,c2,c,M=F.solve and (p,)+(None,)+F.solve(F.gal(p));c2=(((F.I-M)*w0)**2).sum()
        # solution from clipped pixels
        F.w=np.where(rs>4,0,w0);cc,_=F.solve(F.gal(p));F.w=w0;M=sum(a*b for a,b in zip(cc,F.gal(p)));c2=(((F.I-M)*w0)**2).sum()
        sc=np.abs((F.I-M)*w0)[np.hypot(F.X,F.Y)<2.].clip(None,4).sum()
        if best is None or sc<best[0]: best=(sc,p,M,c2)
    out['gal']=best[1];out['Mgal']=best[2];out['F']=F;out['R']=F.I-best[2];out['cx']=(cx,cy);out['nd']=nd
    return out
class Fit2(Fit):
    """like Fit, but every solve also frees a smooth correction to the galaxy light: rings in elliptical radius with an m=2 term"""
    def basis(s,cx,cy,q,pa,nodes=(.15,.3,.45,.65,.95,1.4,2.,2.8,3.8)):
        ct,st=np.cos(pa),np.sin(pa);X,Y=s.X-cx,s.Y-cy;u=X*ct+Y*st;v=-X*st+Y*ct;r=np.sqrt(q*u*u+v*v/q);t=np.arctan2(Y,X);l=np.log(r+.02);L=np.log(np.array(nodes)+.02);B=[]
        for i in range(len(L)):
            h=np.interp(l,L,np.eye(len(L))[i]);B.append(h)
            B+=[h*np.cos(2*t),h*np.sin(2*t)]
        s.B=np.stack(B);s.setq()
    def setq(s):
        s.on=s.w>0;A=(s.B*s.w)[:,s.on].T;s.Q,Rr=np.linalg.qr(np.c_[A,s.w[s.on]]+1e-9*np.random.default_rng(0).normal(size=(s.on.sum(),len(s.B)+1)))
    def pr(s,a): return a-s.Q@(s.Q.T@a)
    def solve(s,T):
        A=np.stack([s.pr((t*s.w)[s.on]) for t in T],1);b=s.pr((s.I*s.w)[s.on]);c,_=nnls(A,b,maxiter=200);return c,sum(ci*t for ci,t in zip(c,T))
    def res(s,M): return s.pr(((s.I-M)*s.w)[s.on])
    def run(s,build,p0,lo,hi,nfev=60):
        p0=np.clip(p0,np.array(lo)+1e-6,np.array(hi)-1e-6);r=least_squares(lambda p:s.res(s.solve(build(p))[1]),p0,bounds=(lo,hi),x_scale=np.maximum((np.array(hi)-np.array(lo))*.1,1e-3),max_nfev=nfev,diff_step=1e-3)
        c,M=s.solve(build(r.x));return r.x,2*r.cost,c,M
    def corr(s,M):
        """the smooth galaxy correction that goes with model M"""
        A=(s.B*s.w)[:,s.on].T;c=np.linalg.lstsq(np.c_[A,s.w[s.on]],((s.I-M)*s.w)[s.on],rcond=1e-8)[0];return np.tensordot(c[:-1],s.B,1)+c[-1]
def smooth(out,rin=.25):
    """switch to Fit2 and give a first corrected residual with bright patches left out"""
    F=out['F'];F.__class__=Fit2;cx,cy=out['cx'];r=np.hypot(F.X-cx,F.Y-cy);F.w=np.where(r<rin,0,F.w);w0=F.w.copy();g=out['gal'];F.I=out['R'];F.basis(cx,cy,np.clip(g[4],.3,.98),g[5]);z=np.zeros_like(F.w,bool)
    for _ in range(4):
        F.w=np.where(z,0,w0);F.setq();C=F.corr(0*F.I);z=gaussian_filter((F.I-C)*w0,1.3)*3.3>4.5
    F.w=w0;F.setq();out['R1']=F.I-C;return out
def region(out,rout,masks=()):
    """use only pixels within rout arcsec of the galaxy, minus discs (x east-negative image axes in arcsec, radius) around unrelated objects"""
    F=out['F'];cx,cy=out['cx'];ok=np.hypot(F.X-cx,F.Y-cy)<rout
    for a,b,r in masks: ok&=np.hypot(F.X-a,F.Y-b)>r
    F.w=np.where(ok,F.w,0);F.setq();out['nreg']=int(F.on.sum());return out
def lensfit(out,te0=(.6,1.,1.5,2.1),nstart=4,seed=0,ns=1):
    """fit SIE+shear with ns Sersic sources to the image, galaxy light refitted at the end"""
    F=out['F'];cx,cy=out['cx'];R=out['R'];rg=np.random.default_rng(seed);w0=F.w.copy();res=[]
    q,pa=out['gal'][4],out['gal'][5]
    r=np.hypot(F.X-cx,F.Y-cy)
    # start positions of the source: ray-trace the brightest residual back
    sm=gaussian_filter(out['R1']*w0,2);sm[(r<.3)|(r>3.2)|(w0==0)]=0
    for te in te0:
        for k in range(nstart):
            m0=[te,cx,cy,np.clip(q+rg.normal(0,.1),.4,.95),pa+rg.normal(0,.3),rg.normal(0,.03),rg.normal(0,.03)]
            ax,ay=sie(F.X,F.Y,*m0);z=np.where(sm>.5*sm.max());sx=np.median((F.X-ax)[z]);sy=np.median((F.Y-ay)[z])
            s0=[sx+rg.normal(0,.05),sy+rg.normal(0,.05),np.log(.12),1.,.7,rg.uniform(0,3)]
            lo=[te*.5,cx-.08,cy-.08,.3,pa-2,-.25,-.25]+[-3,-3,np.log(.02),.4,.2,-4];hi=[te*1.8,cx+.08,cy+.08,.98,pa+2,.25,.25]+[3,3,np.log(1.),4,1,7]
            try: p,c2,c,M=F.run(lambda p:F.src(p[:7],p[7:]),m0+s0,lo,hi,nfev=12)
            except Exception: continue
            res.append((c2,p,te))
    res.sort(key=lambda a:a[0]);b=None
    for c2,p,te in res[:3]:
        lo=[.2,cx-.12,cy-.12,.3,p[4]-2,-.3,-.3]+[-3,-3,np.log(.02),.4,.2,-7];hi=[4,cx+.12,cy+.12,.98,p[4]+2,.3,.3]+[3,3,np.log(1.),4,1,10]
        p,c2,c,M=F.run(lambda p:F.src(p[:7],p[7:]),p,lo,hi,nfev=40)
        if b is None or c2<b[0]: b=(c2,p,M)
    out['lens']=b[1];out['Mlens']=b[2];out['c2lens']=b[0];out['c2none']=(F.res(0*R)**2).sum();return out
def rivals(out,nb=(1,2),seed=0):
    F=out['F'];cx,cy=out['cx'];R=out['R'];rg=np.random.default_rng(seed);w0=F.w.copy();r=np.hypot(F.X-cx,F.Y-cy);tot={}
    for n in nb:
        p=[];lo=[];hi=[];Rr=out['R1'].copy()
        for k in range(n):
            sm=gaussian_filter(Rr*w0,2);sm[(r<.35)|(r>3.2)|(w0==0)]=0;j=np.unravel_index(sm.argmax(),sm.shape);x,y=F.X[j],F.Y[j];b=None
            for pa in (0,.8,1.6,2.4):
                a=F.run(F.free,[x,y,np.log(.2),1.,.5,pa],[x-.5,y-.5,np.log(.02),.3,.15,-4],[x+.5,y+.5,np.log(2),4,1,7],nfev=15)
                if b is None or a[1]<b[1]: b=a
            p+=list(b[0]);lo+=[x-.6,y-.6,np.log(.02),.3,.12,-7];hi+=[x+.6,y+.6,np.log(2),4,1,10];Rr=Rr-b[3]
        a=F.run(F.free,p,lo,hi,nfev=30);tot[f'blob{n}']=(a[1],a[0],a[3])
    b=None
    for r0 in (.6,1.,1.5,2.1):
        a=F.run(F.ring,[r0,.12,.85,out['gal'][5],cx,cy],[.3,.04,.25,-7,cx-.4,cy-.4],[3.2,.8,1,10,cx+.4,cy+.4],nfev=20)
        if b is None or a[1]<b[1]: b=a
    tot['ring']=(b[1],b[0],b[3]);out['riv']=tot;return out
def show(outs,fn,half=42):
    from PIL import Image,ImageDraw
    rowsI=[];sz=150
    f=1.
    def im(A,lo,hi,a=True):
        x=np.clip((A-lo)/(hi-lo),0,1);x=np.arcsinh(x*8)/np.arcsinh(8) if a else x;im0=Image.new('L',(sz,sz),40);k=int(sz*f);im0.paste(Image.fromarray((255*x[::-1]).astype('u1')).resize((k,k),Image.BICUBIC),((sz-k)//2,(sz-k)//2));return im0
    S=Image.new('L',(sz*6+15,len(outs)*(sz+3)),90)
    for i,(lab,o) in enumerate(outs):
        F=o['F'];c=F.n//2;hh=min(half,c);z=slice(c-hh,c+hh+1);f=(2*hh+1)/(2*half+1);s=1/np.median(F.w[F.on][np.argsort(-F.w[F.on])[:200]]);on=F.w>0;R=gaussian_filter(np.where(on,o['R']-F.corr(o['Mlens']),0),.7)[z,z];hi=max(np.percentile(R,99.7),6*s)
        I=o['R']+o['Mgal'];P=[im(I[z,z],-2*s,np.percentile(I[z,z],99.2)),im(R,-hi*.3,hi,False)]
        if 'Mlens' in o: P+=[im(o['Mlens'][z,z],-hi*.3,hi,False),im(gaussian_filter(np.where(on,o['R']-o['Mlens']-F.corr(o['Mlens']),0),.7)[z,z],-hi*.3,hi,False)]
        if 'riv' in o: k=min(o['riv'],key=lambda a:o['riv'][a][0]);P+=[im(o['riv'][k][2][z,z],-hi*.3,hi,False),im(gaussian_filter(np.where(on,o['R']-o['riv'][k][2]-F.corr(o['riv'][k][2]),0),.7)[z,z],-hi*.3,hi,False)]
        for j,p in enumerate(P): S.paste(p,(j*(sz+3),i*(sz+3)))
        ImageDraw.Draw(S).text((2,i*(sz+3)),str(lab),fill=255)
    S.save(fn)
