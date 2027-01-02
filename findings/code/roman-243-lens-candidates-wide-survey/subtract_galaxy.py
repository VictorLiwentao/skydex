"""strict re-grade sheets: image, image minus elliptical-isophote model (robust, with m=2 term), ground colour"""
import sys;flt,fn=sys.argv[1],sys.argv[2];N=[int(x) for x in sys.argv[3].split(',')];sys.path.insert(0,'.');sys.argv=['x',flt]
import look2 as lk,numpy as np,os
from crgb import rgb
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
def ellsub(I,rm=60):
    c=I.shape[0]//2;yy,xx=np.mgrid[:I.shape[0],:I.shape[1]]-c;J=gaussian_filter(I,1.);w=np.where(np.hypot(xx,yy)<9,np.clip(J,0,None),0);cx,cy=(w*xx).sum()/w.sum(),(w*yy).sum()/w.sum();x=xx-cx;y=yy-cy
    w=np.where(np.hypot(x,y)<12,np.clip(J,0,None),0);a,b,d=(w*x*x).sum(),(w*y*y).sum(),(w*x*y).sum();pa=.5*np.arctan2(2*d,a-b);e=np.hypot(a-b,2*d)/(a+b);q=np.clip(np.sqrt((1-e)/(1+e))-.05,.3,1)
    X=x*np.cos(pa)+y*np.sin(pa);Y=-x*np.sin(pa)+y*np.cos(pa);r=np.sqrt(q*X*X+Y*Y/q);th=np.arctan2(Y/np.sqrt(q),X*np.sqrt(q));M=np.zeros_like(I);ed=np.r_[np.arange(0,12,1.),np.arange(12,30,1.5),np.arange(30,110,3)];rc=[];cf=[]
    for l,h in zip(ed[:-1],ed[1:]):
        k=(r>=l-.5)&(r<h+.5)
        if k.sum()<6: k=r<h+1
        A=np.stack([np.ones(k.sum()),np.cos(2*th[k]),np.sin(2*th[k])],1) if h>3 else np.ones((k.sum(),1));v=I[k];g=np.ones(len(v),bool)
        for _ in range(6):
            p=np.linalg.lstsq(A[g],v[g],rcond=None)[0];s=v-A@p;m=np.median(s[g]);sd=1.48*np.median(abs(s[g]-m))+1e-6;g=(s<m+1.8*sd)&(s>m-3.5*sd)
            if g.sum()<max(6,.35*len(v)): g=s<np.percentile(s,55)
        rc.append(.5*(l+h));cf.append(np.r_[p,np.zeros(3-len(p))])
    cf=np.array(cf);M=sum(np.interp(r,rc,cf[:,i])*f for i,f in enumerate((1,np.cos(2*th),np.sin(2*th))));return I-M,M
def im(x,sz): return Image.fromarray((255*np.clip(x,0,1)[::-1]).astype('u1')).resize((sz,sz),Image.BICUBIC)
def pan(n,sz,half=46):
    D,s=lk.load(n);m=np.median(s[np.isfinite(s)]);I=np.where(np.isfinite(D),D,0)/m;R,M=ellsub(I);c=I.shape[0]//2;z=slice(c-half,c+half+1);J=gaussian_filter(I,.6)[z,z]
    pk=np.percentile(J[half-22:half+23,half-22:half+23],99);hi=np.clip(pk*.5,10,300);a=np.arcsinh(np.clip(J,-1,None)/hi*8)/np.arcsinh(8)
    R=gaussian_filter(R/np.sqrt(1+np.clip(M,0,None)/60),.9)[z,z];yy,xx=np.mgrid[-half:half+1,-half:half+1];rr=np.hypot(xx,yy);R=np.where(rr<5,0,R);h=np.clip(np.percentile(R[rr<40],98.5),1.5,25);return im(a,sz),im(R/h*.8+.15,sz)
if __name__=='__main__':
    nc=4;sz=128;w=3*sz+6;Z=Image.new('RGB',(nc*w,-(-len(N)//nc)*(sz+4)),(90,90,90));dr=ImageDraw.Draw(Z)
    for k,n in enumerate(N):
        y,x=divmod(k,nc)
        try: a,b=pan(n,sz)
        except Exception as e: print(n,repr(e)[:90]);continue
        Z.paste(a.convert('RGB'),(x*w,y*(sz+4)));Z.paste(b.convert('RGB'),(x*w+sz,y*(sz+4)));f=f'data/dec_{flt}/{int(lk.S.id[n])}.fits'
        if os.path.exists(f): Z.paste(rgb(f,sz),(x*w+2*sz,y*(sz+4)))
        dr.rectangle((x*w,y*(sz+4),x*w+26,y*(sz+4)+11),fill=(0,0,0));dr.text((x*w+2,y*(sz+4)),str(n),fill=(255,255,0))
    Z.save(fn)
